"""Painel externo BCN com diagnóstico de 2019 e aquisição do arquivo ISIC oficial."""

import argparse
import hashlib
import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

from dermacheck.source import digest, json_out

from .train import save

BASE = "https://isic-archive.s3.amazonaws.com/challenges/2019/ISIC_2019_Training_"
TABLES = {
    "Metadata": "d93994a8ed201d474de9a7af7e17ec30929cbc4a5220659ecbde17cbe83e9316",
    "GroundTruth": "aa88e9638fe4df9ef330dc4ba22fa4bd475c44af692fffb870c73091ab25cdcd",
}
CLASSES = ["BCC", "BKL", "DF", "MEL", "NV", "VASC"]
SALT = "DermaCheck-BCN-2026-v1:"


def fetch(url, verify_object=False):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                raw = response.read()
                if verify_object:
                    etag = response.headers["ETag"].strip('"')
                    if (
                        len(raw) != int(response.headers["Content-Length"])
                        or hashlib.md5(raw, usedforsecurity=False).hexdigest() != etag
                    ):
                        raise ValueError("Objeto S3 externo incompleto ou divergente")
                return raw
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def cohort(meta, truth):
    frame = meta.merge(truth, on="image", validate="one_to_one")
    if len(frame) != len(meta) or len(frame) != len(truth):
        raise ValueError("Cobertura incompleta no ISIC")
    labels = list(truth.columns.drop("image"))
    if not frame[labels].isin([0, 1]).all().all() or not frame[labels].sum(axis=1).eq(1).all():
        raise ValueError("Rótulos externos inválidos")
    frame = frame[frame.lesion_id.str.startswith("BCN_", na=False)].copy()
    frame["dx"] = frame[labels].idxmax(axis=1)
    conflict = frame.groupby("lesion_id").dx.nunique()
    if conflict.gt(1).any():
        frame = frame[~frame.lesion_id.isin(conflict[conflict.gt(1)].index)]
    frame = frame[frame.dx.isin(CLASSES)].copy()

    def rank(key):
        return hashlib.sha256((SALT + key).encode()).hexdigest()

    frame["image_rank"] = frame.image.map(rank)
    frame["lesion_rank"] = frame.lesion_id.map(rank)
    chosen = (
        frame.sort_values(["lesion_rank", "image_rank"])
        .drop_duplicates("lesion_id")
        .groupby("dx", sort=True)
        .head(40)
        .copy()
    )
    chosen["dx"] = chosen.dx.str.lower()
    return chosen[["image", "lesion_id", "dx"]].sort_values("image"), int(conflict.gt(1).sum())


def hashes(im):
    g = im.convert("L")
    values = []
    for rotated in [
        g,
        g.transpose(Image.Transpose.ROTATE_90),
        g.transpose(Image.Transpose.ROTATE_180),
        g.transpose(Image.Transpose.ROTATE_270),
    ]:
        for view in [rotated, ImageOps.mirror(rotated)]:
            a = np.asarray(view.resize((9, 8), Image.Resampling.LANCZOS))
            values.append(int.from_bytes(np.packbits(a[:, 1:] > a[:, :-1]).tobytes(), "big"))
    return np.array(values, dtype=np.uint64)


def acquire(root):
    folder = root / "data/external/bcn2019"
    folder.mkdir(parents=True, exist_ok=True)
    tables = []
    for name, sha in TABLES.items():
        path = folder / (name + ".csv")
        if not path.exists():
            path.write_bytes(fetch(BASE + name + ".csv"))
        if digest(path) != sha:
            raise ValueError("Fonte ISIC 2019 divergente")
        tables.append(pd.read_csv(path))
    chosen, conflicts = cohort(*tables)

    def read_image(row):
        key = row.image
        card = folder / (key + ".json")
        if not card.exists():
            json_out(
                card, json.loads(fetch("https://api.isic-archive.com/api/v2/images/" + key + "/"))
            )
        rec = json.loads(card.read_text(encoding="utf-8"))
        acq = rec["metadata"]["acquisition"]
        if (
            not rec["public"]
            or rec["isic_id"] != key
            or "Barcelona" not in rec["attribution"]
            or rec["copyright_license"] != "CC-BY-NC"
            or acq.get("image_type") != "dermoscopic"
        ):
            raise ValueError("Proveniência externa divergente: " + key)
        img = folder / (key + ".jpg")
        info = rec["files"]["full"]
        receipt = img.with_suffix(".sha256")
        if not img.exists() or not receipt.exists():
            tmp = img.with_suffix(".part")
            tmp.write_bytes(fetch(info["url"], verify_object=True))
            receipt.write_text(digest(tmp), encoding="ascii")
            tmp.replace(img)
        if digest(img) != receipt.read_text(encoding="ascii"):
            raise ValueError("Imagem externa alterada")
        raw = img.read_bytes()
        with Image.open(io.BytesIO(raw)) as im:
            im.load()
            if im.size != (acq["pixels_x"], acq["pixels_y"]):
                raise ValueError("Dimensões ou tamanho divergentes")
            pixel = hashlib.sha256(
                im.width.to_bytes(4, "big")
                + im.height.to_bytes(4, "big")
                + im.convert("RGB").tobytes()
            ).hexdigest()
            return {
                "image_id": key,
                "dx": row.dx,
                "lesion_id": row.lesion_id,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "pixel_sha256": pixel,
                "catalog_size_differs": len(raw) != info["size"],
                "views": hashes(im),
                "width": im.width,
                "height": im.height,
                "patient": rec["metadata"]["clinical"].get("patient_id"),
            }

    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(read_image, chosen.itertuples()))
    return pd.DataFrame(records), conflicts


def screen(root, records):
    inv = pd.read_parquet(root / "reports/private/image_inventory.parquet")
    pix = set(
        pd.read_csv(root / "reports/private/visual.csv", usecols=["pixel_sha256"]).pixel_sha256
    )
    ref = np.array([int(x, 16) for x in inv.dhash], dtype=np.uint64)
    own = np.array([a[0] for a in records.views], dtype=np.uint64)
    results = records.copy()
    results["id_overlap"] = records.image_id.isin(inv.image_id)
    results["byte_overlap"] = records.sha256.isin(inv.sha256)
    results["pixel_overlap"] = records.pixel_sha256.isin(pix)
    closest, within = [], []
    for n, views in enumerate(records.views):
        closest.append(int(np.bitwise_count(views[:, None] ^ ref).min()))
        bits = np.bitwise_count(views[:, None] ^ own)
        bits[:, n] = 65
        within.append(int(bits.min()))
    results["min_dhash_ham"] = closest
    results["min_dhash_panel"] = within
    results["eligible"] = ~(
        results[["id_overlap", "byte_overlap", "pixel_overlap"]].any(axis=1)
        | results.min_dhash_ham.le(6)
        | results.min_dhash_panel.le(6)
    )
    return results.drop(columns=["views"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    records, conflict = acquire(root)
    panel = screen(root, records)
    args.out.mkdir(parents=True, exist_ok=False)
    private = args.out / "private"
    private.mkdir()
    save(private, "cohort", panel)
    info = {
        "sample": len(panel),
        "catalog_size_discrepancies": int(panel.catalog_size_differs.sum()),
        "eligible": int(panel.eligible.sum()),
        "conflicting_bcn_lesions": conflict,
        "id_overlap": int(panel.id_overlap.sum()),
        "byte_overlap": int(panel.byte_overlap.sum()),
        "pixel_overlap": int(panel.pixel_overlap.sum()),
        "ham_perceptual": int(panel.min_dhash_ham.le(6).sum()),
        "within_perceptual": int(panel.min_dhash_panel.le(6).sum()),
        "external_patient_id_available": int(panel.patient.notna().sum()),
        "widths": [int(panel.width.min()), int(panel.width.max())],
        "heights": [int(panel.height.min()), int(panel.height.max())],
        "csv_sha256": digest(private / "cohort.csv"),
        "source_sha256": TABLES,
        "by_class": panel.groupby("dx").eligible.agg(["size", "sum"]).to_dict("index"),
    }
    json_out(args.out / "screen.json", info)


if __name__ == "__main__":
    main()
