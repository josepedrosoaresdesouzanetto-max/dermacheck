"""Recontagem independente em SQL e comparação entre duas execuções."""

import argparse
import csv
import hashlib
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path

import pandas as pd


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    root = args.root
    raw = root / "data/raw"
    report = read_json(root / "reports/validations/audit.json")
    with (raw / "HAM10000_metadata.csv").open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        db = sqlite3.connect(":memory:")
        cols = next(reader)
        if cols != [
            "lesion_id",
            "image_id",
            "dx",
            "dx_type",
            "age",
            "sex",
            "localization",
            "dataset",
        ]:
            raise ValueError("Cabeçalho CSV inesperado")
        db.execute(
            "CREATE TABLE original (lesion_id, image_id PRIMARY KEY, dx, dx_type, age, sex, localization, dataset)"
        )
        db.executemany("INSERT INTO original VALUES (?,?,?,?,?,?,?,?)", reader)
    observations = db.execute("""
        SELECT count(*), count(DISTINCT lesion_id),sum(age=''),sum(sex='unknown'),
               sum(localization='unknown'),sum(dx_type='follow_up' AND dx='nv')
        FROM original""").fetchone()
    if observations[:2] != (report["rows"], report["lesions"]):
        raise ValueError("Contagem SQL diverge da auditoria")
    expected = db.execute(
        "SELECT dx,count(*),count(DISTINCT lesion_id) FROM original GROUP BY dx ORDER BY dx"
    ).fetchall()
    counts = pd.read_csv(root / "reports/tables/classes.csv").sort_values("dx")
    if expected != list(counts[["dx", "images", "lesions"]].itertuples(index=False, name=None)):
        raise ValueError("Classes divergem da recontagem")
    frame = pd.read_parquet(root / "data/processed/lesoes_eda.parquet")
    if tuple(frame[["age", "sex", "localization"]].isna().sum()) != observations[2:5]:
        raise ValueError("Ausências divergem do SQL")
    sql_labels = dict(db.execute("SELECT image_id,dx FROM original"))
    if sql_labels != dict(zip(frame.image_id, frame.dx, strict=True)):
        raise ValueError("Divergência no vínculo entre imagem e rótulo")
    inventory = pd.read_parquet(root / "reports/private/image_inventory.parquet").set_index(
        ["archive", "member"]
    )
    members = {}
    for archive in sorted(raw.glob("*.zip")):
        with zipfile.ZipFile(archive) as z:
            for item in z.infolist():
                if item.is_dir():
                    continue
                with z.open(item) as stream:
                    members[archive.name, item.filename] = hashlib.file_digest(
                        stream, "sha256"
                    ).hexdigest()
    if members != inventory.sha256.to_dict():
        raise ValueError("Inventário de membros divergente")
    freq = Counter(members.values())
    identical_pairs = sum(n * (n - 1) // 2 for n in freq.values())
    if identical_pairs != report["identical_file_pairs"]:
        raise ValueError("Contagem de pares exatos divergente")
    review = {
        "sql_rows": observations[0],
        "sql_lesions": observations[1],
        "sql_missing_age": observations[2],
        "sql_missing_sex": observations[3],
        "sql_missing_localization": observations[4],
        "sql_follow_up_nv": observations[5],
        "matching_jpeg_hashes": len(members),
        "identical_pairs": identical_pairs,
        "labels_reconciled": len(sql_labels),
    }
    target = root / "reports/validations/revisao_independente.json"
    target.write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    if args.compare:
        receipts = [read_json(p / "data/manifests/delivery.json") for p in [root, args.compare]]
        if receipts[0] != receipts[1]:
            raise ValueError("Recibos das execuções divergem")
        for base in [root, args.compare]:
            for name, expected_hash in receipts[0]["outputs"].items():
                with (base / name).open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != expected_hash:
                        raise ValueError(f"Falha no cotejo das execuções: {name}")
        target = root / "reports/validations/reproducao.json"
        target.write_text(
            json.dumps(
                {"inputs": receipts[0]["inputs"], "identical_outputs": receipts[0]["outputs"]},
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    print(json.dumps(review))


if __name__ == "__main__":
    main()
