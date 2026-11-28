"""Originais fixados pela API de versões do Harvard Dataverse."""

import csv
import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import UTC, datetime
from pathlib import Path

DOI = "10.7910/DVN/DBW86T"
CATALOG = (
    f"https://dataverse.harvard.edu/api/datasets/:persistentId/versions/4.0?persistentId=doi:{DOI}"
)
LICENSE = "CC BY-NC 4.0"
CSV = "HAM10000_metadata.csv"
FILES = {
    CSV: (4338392, 690218, "8f85fb1aa29d80a2797247e434deb79d"),
    "HAM10000_images_part_1.zip": (3172585, 1366522108, "4639bfa73ab251610530a97c898e6e46"),
    "HAM10000_images_part_2.zip": (3172584, 1403566547, "da43d6cc50f6613013be07e8986b384b"),
}
ZIP_NAMES = tuple(name for name in FILES if name.endswith(".zip"))


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def json_out(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temp.replace(path)


def verified(path, name):
    _, size, md5 = FILES[name]
    if path.stat().st_size != size or digest(path, "md5") != md5:
        raise ValueError(f"Falha de integridade: {name}")


def acquire(root):
    raw = root / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest = root / "data/manifests/dataset_manifest.json"
    previous = {}
    if manifest.exists():
        previous = {f["name"]: f for f in json.loads(manifest.read_text(encoding="utf-8"))["files"]}
    catalog = json.loads(subprocess.check_output(["curl", "-fsSL", "--retry", "3", CATALOG]))[
        "data"
    ]
    indexed = {f["dataFile"]["id"]: f for f in catalog["files"]}
    if "Attribution-NonCommercial 4.0" not in catalog.get("termsOfUse", ""):
        raise ValueError("Revisar licença da publicação.")
    rows = []
    for name, (file_id, size, md5) in FILES.items():
        item = indexed[file_id]
        if item["restricted"] or item["dataFile"]["checksum"]["value"] != md5:
            raise ValueError(f"Revisar acesso ou versão de {name}")
        url = f"https://dataverse.harvard.edu/api/access/datafile/{file_id}?format=original"
        target = raw / name
        part = raw / (name + ".part")
        if not target.exists():
            received = part.stat().st_size if part.exists() else 0
            if shutil.disk_usage(raw).free < size - received + 100_000_000:
                raise OSError("Espaço insuficiente para aquisição.")
            if received < size:
                subprocess.run(
                    ["curl", "-fsSL", "--retry", "4", "-C", "-", "-o", str(part), url], check=True
                )
            verified(part, name)
            part.replace(target)
        else:
            verified(target, name)
        sha = digest(target)
        count, columns = None, None
        if name == CSV:
            with target.open(encoding="utf-8", newline="") as stream:
                reader = csv.reader(stream)
                columns = len(next(reader))
                count = sum(1 for _ in reader)
        else:
            with zipfile.ZipFile(target) as z:
                count = sum(i.filename.lower().endswith(".jpg") for i in z.infolist())
        old = previous.get(name, {})
        acquired = datetime.fromtimestamp(target.stat().st_mtime, UTC).isoformat()
        if old.get("sha256") == sha:
            acquired = old["acquired_utc"]
        rows.append(
            {
                "name": name,
                "path": target.relative_to(root).as_posix(),
                "source": "Harvard Dataverse / Philipp Tschandl",
                "version": "4.0",
                "url": url,
                "acquired_utc": acquired,
                "format": Path(name).suffix[1:],
                "bytes": size,
                "records": count,
                "columns": columns,
                "sha256": sha,
                "publisher_md5": md5,
                "integrity": "tamanho e MD5 oficial conferidos",
                "license": LICENSE,
                "note": "CSV original de depósito" if name == CSV else "contagem de membros JPEG",
            }
        )
    json_out(manifest, {"doi": DOI, "catalog": CATALOG, "files": rows})


def verify_inputs(root):
    manifest = json.loads(
        (root / "data/manifests/dataset_manifest.json").read_text(encoding="utf-8")
    )
    if [r["name"] for r in manifest["files"]] != list(FILES):
        raise ValueError("Inventário de originais incompleto.")
    for row in manifest["files"]:
        path = root / "data/raw" / row["name"]
        verified(path, row["name"])
        if digest(path) != row["sha256"]:
            raise ValueError(f"SHA-256 divergente: {path.name}")
    return manifest
