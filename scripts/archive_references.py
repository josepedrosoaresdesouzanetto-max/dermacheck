"""Arquiva a publicação científica e os termos vigentes da versão investigada."""

import argparse
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

from filelock import FileLock

from dermacheck.source import CATALOG, digest, json_out

PAPER = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6091241/fullTextXML"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args().root
    folder = root / "data/references"
    folder.mkdir(parents=True, exist_ok=True)
    with FileLock(root / "data/pipeline.lock", timeout=1200):
        rows = []
        for name, url, version, license_name in [
            ("catalog_v4.json", CATALOG, "4.0", "Termos do dataset no campo termsOfUse"),
            (
                "artigo_HAM10000.xml",
                PAPER,
                "Scientific Data 5, 180161 (2018)",
                "CC BY 4.0 (artigo)",
            ),
        ]:
            path = folder / name
            temp = path.with_suffix(".part")
            if not path.exists():
                subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(temp), url], check=True)
            candidate = path if path.exists() else temp
            if name.endswith(".json"):
                data = json.loads(candidate.read_bytes())["data"]
                if (
                    data["versionNumber"] != 4
                    or "Attribution-NonCommercial" not in data["termsOfUse"]
                ):
                    raise ValueError("Catálogo inesperado")
            else:
                tree = ElementTree.parse(candidate)
                if not any(
                    n.text == "10.1038/sdata.2018.161" for n in tree.findall(".//article-id")
                ):
                    raise ValueError("DOI inesperado")
            if candidate == temp:
                temp.replace(path)
            rows.append(
                {
                    "name": name,
                    "path": path.relative_to(root).as_posix(),
                    "url": url,
                    "version": version,
                    "source": "Harvard Dataverse" if name.endswith(".json") else "Europe PMC",
                    "format": path.suffix[1:],
                    "license": license_name,
                    "bytes": path.stat().st_size,
                    "sha256": digest(path),
                    "acquired_utc": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(),
                    "integrity": "conteúdo estruturado identificado, SHA-256 local",
                    "records": None,
                    "columns": None,
                }
            )
        json_out(root / "data/manifests/references.json", rows)


if __name__ == "__main__":
    main()
