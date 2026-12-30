import hashlib
import json
import subprocess
import zipfile
from contextlib import ExitStack
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
from filelock import FileLock

from dermacheck.source import digest, json_out

WEIGHT_SHA = "1eeff551a67ae8d565ca33b572fc4b66e3ef357b0eb2863bb9ff47a918cc4088"
WEIGHT_URL = (
    "https://media.githubusercontent.com/media/onnx/models/c5cae0f1942c8d7727372c7b1f6b485aa39e4421/"
    "validated/vision/classification/squeezenet/model/squeezenet1.1-7.onnx"
)
LAYER = "onnx_node!squeezenet0_concat7"
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)


def network(folder):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / "squeezenet.onnx"
    if not path.exists():
        part = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--retry", "3", WEIGHT_URL, "-o", str(part)], check=True)
        if digest(part) != WEIGHT_SHA:
            raise ValueError("Peso oficial divergente")
        part.replace(path)
    if digest(path) != WEIGHT_SHA:
        raise ValueError("Peso ONNX alterado")
    cv2.setNumThreads(4)
    net = cv2.dnn.readNetFromONNX(str(path))
    net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
    net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
    return net


def tensor(content, mask=None):
    bgr = cv2.imdecode(np.frombuffer(content, np.uint8), cv2.IMREAD_COLOR)
    h, w = bgr.shape[:2]
    ratio = 256 / min(h, w)
    scaled = cv2.resize(bgr, (round(w * ratio), round(h * ratio)), interpolation=cv2.INTER_LINEAR)
    top, left = (scaled.shape[0] - 224) // 2, (scaled.shape[1] - 224) // 2
    rgb = scaled[top : top + 224, left : left + 224, ::-1].astype(np.float32) / 255
    if mask == "center":
        rgb[56:168, 56:168] = MEAN
    if mask == "corner":
        rgb[:112, :112] = MEAN
    return ((rgb - MEAN) / STD).transpose(2, 0, 1)


def extract(root, d, mask=None):
    t = perf_counter()
    folder = root / "data/ml_cache"
    folder.mkdir(exist_ok=True, parents=True)
    spec = {
        "source": digest(root / "data/manifests/delivery.json"),
        "weights": WEIGHT_SHA,
        "code": digest(Path(__file__)),
        "opencv": cv2.__version__,
        "mask": mask,
        "ids": hashlib.sha256("\n".join(d.image_id).encode()).hexdigest(),
    }
    key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    cache = folder / (key + ".npy")
    receipt = folder / (key + ".json")
    with FileLock(folder / "embeddings.lock", timeout=1800):
        if (
            receipt.exists()
            and cache.exists()
            and digest(cache) == json.loads(receipt.read_text())["sha256"]
        ):
            return np.load(cache, allow_pickle=False), {
                "cache_hit": True,
                "seconds": perf_counter() - t,
                "rows": len(d),
                "mask": mask,
            }
        net = network(folder)
        rows = list(d[["archive", "member"]].itertuples(index=False, name=None))
        parts = []
        with ExitStack() as stack:
            archives = {
                a: stack.enter_context(zipfile.ZipFile(root / "data/raw" / a))
                for a in d.archive.unique()
            }
            for i in range(0, len(rows), 16):
                batch = np.stack([tensor(archives[a].read(m), mask) for a, m in rows[i : i + 16]])
                net.setInput(batch)
                parts.append(net.forward(LAYER).mean(axis=(2, 3)))
        matrix = np.concatenate(parts)
        if matrix.shape != (len(d), 512) or not np.isfinite(matrix).all():
            raise ValueError("Embedding inesperado")
        temp = cache.with_suffix(".part")
        with temp.open("wb") as f:
            np.save(f, matrix, allow_pickle=False)
        temp.replace(cache)
        json_out(receipt, {"config": spec, "sha256": digest(cache)})
        return matrix, {
            "cache_hit": False,
            "seconds": perf_counter() - t,
            "rows": len(d),
            "mask": mask,
        }
