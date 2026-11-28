"""MobileNetV3 Small no CPU. Ativações espaciais para ajuste fino dos blocos finais."""

import argparse
import hashlib
import io
import json
import subprocess
import tempfile
import zipfile
from contextlib import ExitStack
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
import torchvision
from filelock import FileLock
from PIL import Image, ImageEnhance, ImageOps
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

from dermacheck.source import digest, json_out

from .phase2_audit import development
from .train import Memory

WEIGHT = "047dcff4addef86ea5bc2eff13c9614dc11f47ab1160d0a71a25e7db994f4e1f"
SPEC = MobileNet_V3_Small_Weights.IMAGENET1K_V1
TRANSFORM = SPEC.transforms()
BATCH = 32


def configure():
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)


def backbone(root):
    folder = root / "data/ml_cache/phase2"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "mobile.pth"
    with FileLock(str(path) + ".lock"):
        if not path.exists():
            tmp = path.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "--retry", "3", SPEC.url, "-o", str(tmp)], check=True)
            if digest(tmp) != WEIGHT:
                raise ValueError("Download MobileNet divergente")
            tmp.replace(path)
        if digest(path) != WEIGHT:
            raise ValueError("Pesos MobileNet divergentes")
        model = mobilenet_v3_small(weights=None)
        model.load_state_dict(torch.load(path, weights_only=True, map_location="cpu"))
    return model.features.eval().to(memory_format=torch.channels_last)


def prepare(content, key=None):
    with Image.open(io.BytesIO(content)) as source:
        rgb = source.convert("RGB")
    if key is not None:
        salt = hashlib.sha256(("2026:" + key).encode()).digest()
        rgb = ImageOps.mirror(rgb)
        rgb = ImageEnhance.Brightness(rgb).enhance(0.94 + 0.12 * salt[0] / 255)
        rgb = ImageEnhance.Contrast(rgb).enhance(0.94 + 0.12 * salt[1] / 255)
    return TRANSFORM(rgb)


def vectors(root, rows, model, augmented=False, batch=BATCH):
    if augmented and not rows.partition.eq("train").all():
        raise ValueError("Aumento permitido somente no treino")
    if rows.empty or batch < 1:
        raise ValueError("Lote vazio ou inválido")
    prefix, tail = model[:-2], model[-2:]
    spatial, pooled = [], []
    with ExitStack() as stack, torch.no_grad():
        zips = {
            name: stack.enter_context(zipfile.ZipFile(root / "data/raw" / name))
            for name in rows.archive.unique()
        }
        for start in range(0, len(rows), batch):
            tensors = [
                prepare(zips[r.archive].read(r.member), r.image_id if augmented else None)
                for r in rows.iloc[start : start + batch].itertuples()
            ]
            x = torch.stack(tensors).contiguous(memory_format=torch.channels_last)
            z = prefix(x)
            spatial.append(z.numpy())
            pooled.append(tail(z).mean((2, 3)).numpy())
    return np.concatenate(spatial), np.concatenate(pooled)


def cached(root, rows, model, augmented=False):
    if augmented and not rows.partition.eq("train").all():
        raise ValueError("Aumento permitido somente no treino")
    spec = {
        "ids": hashlib.sha256("\n".join(rows.image_id).encode()).hexdigest(),
        "source": digest(root / "data/manifests/delivery.json"),
        "weight": WEIGHT,
        "code": digest(Path(__file__)),
        "torch": torch.__version__,
        "vision": torchvision.__version__,
        "augmented": augmented,
    }
    key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    folder = root / "data/ml_cache/phase2"
    path, receipt = folder / (key + ".npz"), folder / (key + ".json")
    t = perf_counter()
    with FileLock(str(path) + ".lock", timeout=1800):
        hit = (
            path.exists()
            and receipt.exists()
            and digest(path) == json.loads(receipt.read_text())["sha256"]
        )
        if not hit:
            z, x = vectors(root, rows, model, augmented)
            if z.shape != (len(rows), 96, 7, 7) or x.shape != (len(rows), 576):
                raise ValueError("Formato inesperado das ativações")
            if not np.isfinite(z).all() or not np.isfinite(x).all():
                raise ValueError("Ativações inválidas")
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                np.savez(tmp, z=z, x=x)
            Path(tmp.name).replace(path)
            json_out(receipt, {"sha256": digest(path), "config": spec})
        with np.load(path, allow_pickle=False) as obj:
            result = obj["z"], obj["x"]
    return *result, {
        "key": key,
        "hit": hit,
        "seconds": perf_counter() - t,
        "n": len(rows),
        "bytes": path.stat().st_size,
        "augmented": augmented,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=Path("reports/ml/referencia"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    root = Path.cwd()
    configure()
    train, valid, _ = development(root, args.reference)
    t = perf_counter()
    model = backbone(root)
    load = perf_counter() - t
    bench = []
    sample = train.iloc[:96]
    vectors(root, sample.iloc[:2], model)
    reference = None
    for batch in [1, 16, BATCH]:
        t = perf_counter()
        _, v = vectors(root, sample, model, batch=batch)
        if reference is None:
            reference = v
        np.testing.assert_allclose(reference, v, rtol=3e-4, atol=3e-5)
        bench.append({"batch": batch, "n": len(sample), "seconds": perf_counter() - t})
    timings = []
    with Memory() as mem:
        for frame, aug in [(train, False), (valid, False), (train, True)]:
            for _ in range(2):
                z, x, rec = cached(root, frame, model, aug)
                del z, x
                timings.append(rec | {"partition": frame.partition.iloc[0]})
                print(timings[-1], flush=True)
    json_out(
        args.out / "extraction.json",
        {
            "batch_benchmark": bench,
            "cache": timings,
            "rss_mib": mem.peak / 2**20,
            "load_seconds": load,
            "torch": torch.__version__,
            "torchvision": torchvision.__version__,
            "cuda": torch.cuda.is_available(),
            "gpu_memory_bytes": None,
            "threads": torch.get_num_threads(),
            "weights_bytes": (root / "data/ml_cache/phase2/mobile.pth").stat().st_size,
            "weights_sha256": WEIGHT,
        },
    )


if __name__ == "__main__":
    main()
