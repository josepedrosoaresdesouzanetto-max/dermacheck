"""Compare verified baseline, working delivery and an independent rebuild on disk."""

import argparse
import json
from pathlib import Path

import pandas as pd

from dermacheck.pipeline import EDA_FILE, ML_FILE, RECEIPT
from dermacheck.source import digest, json_out


def receipt(root):
    return json.loads((root / RECEIPT).read_text(encoding="utf-8"))


def compare(current, old, clean):
    before = receipt(old)
    after = receipt(current)
    if after != receipt(clean) or before["inputs"] != after["inputs"]:
        raise ValueError("Manifestos de entrada ou recibos divergentes.")
    for base, manifest in [(old, before), (current, after), (clean, after)]:
        for name, sha in manifest["outputs"].items():
            if digest(base / name) != sha:
                raise ValueError(f"Hash divergente em {base.name}: {name}")
    for name in after["inputs"]:
        expected = before["inputs"][name]
        if any(digest(base / "data/raw" / name) != expected for base in (current, clean)):
            raise ValueError(f"Original divergente: {name}")
    delta = {}
    for name in (EDA_FILE, ML_FILE):
        x, y = (pd.read_parquet(base / name) for base in (old, current))
        if list(x) != list(y):
            raise ValueError(f"Alteração de esquema: {name}")
        pd.testing.assert_frame_equal(x.drop(columns="split_group"), y.drop(columns="split_group"))
        delta[name] = int(x.split_group.ne(y.split_group).sum())
    changes = [
        {"path": k, "before": v, "after": after["outputs"][k]}
        for k, v in before["outputs"].items()
        if after["outputs"][k] != v
    ]
    return {
        "baseline_inputs": before["inputs"],
        "review_inputs": after["review_inputs"],
        "original_outputs": len(before["outputs"]),
        "current_outputs": len(after["outputs"]),
        "changed": changes,
        "new": sorted(set(after["outputs"]) - set(before["outputs"])),
        "identical_to_clean": after["outputs"],
        "changed_group_rows": delta,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--clean", type=Path, required=True)
    a = parser.parse_args()
    summary = compare(a.root, a.baseline, a.clean)
    json_out(a.root / "reports/validations/comparacao_complementar.json", summary)


if __name__ == "__main__":
    main()
