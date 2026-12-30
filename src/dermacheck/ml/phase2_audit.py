"""Reconstitui a referência e limita o desenvolvimento ao treino e à validação."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve

from dermacheck.metadata import FEATURES
from dermacheck.source import digest, json_out

from .data import LABELS, load_data
from .evaluate import metrics, reliability, subgroups
from .inference import load_local
from .models import features
from .train import save
from .vision import extract


def development(root, reference):
    data, audit = load_data(root)
    keys = ["image_id", "lesion_id", "split_group", "dx", "partition"]
    frozen = json.loads((reference / "selection.json").read_text())
    split = reference / "private/partitions.csv"
    cv = reference / "private/cv.csv"
    if digest(split) != frozen["partition_sha256"] or digest(cv) != frozen["cv_sha256"]:
        raise ValueError("Manifesto histórico divergente")
    pd.testing.assert_frame_equal(
        data[keys].reset_index(drop=True), pd.read_csv(split), check_dtype=False
    )
    return (
        data.query("partition == 'train'").reset_index(drop=True),
        data.query("partition == 'validation'").reset_index(drop=True),
        audit,
    )


def errors(folder, name, d, p):
    measures, per, matrix = metrics(d.dx, p)
    pred = np.array(LABELS)[p.argmax(1)]
    per["fp"] = matrix[LABELS].sum().to_numpy() - np.diag(matrix[LABELS])
    save(folder, f"{name}_class", per)
    save(folder, f"{name}_matrix", matrix)
    save(folder, f"{name}_confidence", reliability(d.dx, p))
    save(folder, f"{name}_subgroups", subgroups(d, p))
    actual, called = d.dx.eq("mel"), pred == "mel"
    rows = []
    for key in [
        "dataset",
        "sex",
        "localization",
        "age_band",
        "visual_flag",
        "low_detail",
        "dark",
        "bright",
        "border",
        "linear",
    ]:
        for level, group in d.groupby(key, dropna=False, observed=True):
            ix = group.index
            tp = int((actual[ix] & called[ix]).sum())
            rows.append(
                {
                    "variable": key,
                    "level": level,
                    "n": len(ix),
                    "mel": int(actual[ix].sum()),
                    "tp": tp,
                    "fn": int(actual[ix].sum()) - tp,
                    "fp": int(called[ix].sum()) - tp,
                }
            )
    save(folder, f"{name}_mel_strata", pd.DataFrame(rows))
    score = p[:, LABELS.index("mel")]
    frac, mean = calibration_curve(actual, score, n_bins=10, strategy="quantile")
    save(folder, f"{name}_mel_calibration", pd.DataFrame({"mean_score": mean, "observed": frac}))
    return measures


def validation_rows(root, valid):
    q = pd.read_csv(root / "reports/private/visual.csv")
    cols = ["image_id", "low_detail", "dark", "bright", "border", "linear"]
    d = valid.merge(q[cols], validate="one_to_one", on="image_id")
    d["age_band"] = pd.cut(d.age, [-np.inf, 29, 59, np.inf], labels=["0-29", "30-59", "60+"])
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=Path("reports/ml/referencia"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    train, valid, audit = development(root, args.reference)
    args.out.mkdir(parents=True, exist_ok=False)
    valid = validation_rows(root, valid)
    results = {}
    selection = json.loads((args.reference / "selection.json").read_text())
    ledger = pd.read_csv(args.reference / "validation.csv").set_index("id")
    for family in ("vision", "tabular"):
        name = selection[family]
        model = load_local(args.reference / ledger.loc[name, "artifact"], selection["sha256"][name])
        x = extract(root, valid)[0] if family == "vision" else features(valid[FEATURES])
        measures = errors(args.out, family, valid, model.predict_proba(x))
        np.testing.assert_allclose(measures["macro_f1"], ledger.loc[name, "macro_f1"])
        results[family] = measures
    json_out(
        args.out / "baseline.json", {"input": audit, "training": len(train), "validation": results}
    )


if __name__ == "__main__":
    main()
