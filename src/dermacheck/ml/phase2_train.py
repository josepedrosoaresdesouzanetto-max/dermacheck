"""Treinamento e seleção da Fase 2. Usa apenas treino e validação."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
import torch
from threadpoolctl import threadpool_limits

from dermacheck.source import digest, json_out

from .data import LABELS
from .evaluate import metrics
from .phase2_audit import development, errors, validation_rows
from .phase2_features import WEIGHT, backbone, cached, configure
from .phase2_models import fit_temperature, frozen, paired, tail_prob, temperature, train_tail
from .train import Memory, save
from .vision import WEIGHT_SHA, extract


def experiment(root, ref, out):
    start = perf_counter()
    configure()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=root).strip()
    train, valid, audit = development(root, ref)
    valid = validation_rows(root, valid)
    private = out / "private"
    private.mkdir()
    trunk = backbone(root)
    z, x, _ = cached(root, train, trunk)
    za, xa, _ = cached(root, train, trunk, True)
    zv, xv, _ = cached(root, valid, trunk)
    sq, sqv = [extract(root, rows)[0] for rows in [train, valid]]
    ledger, probs = [], {}
    results = {}
    reference = json.loads((ref / "selection.json").read_text())
    candidates = [
        ("sq-balanced", 1, False),
        ("mobile-balanced", 1, False),
        ("mobile-natural", 0, False),
        ("mobile-sqrt", 0.5, False),
        ("mobile-sqrt-aug", 0.5, True),
        ("tail-2026", 0.5, True),
        ("tail-2027", 0.5, True),
    ]
    for name, exponent, aug in candidates:
        seed = 2027 if name == "tail-2027" else 2026
        t = perf_counter()
        arch = "squeezenet1.1" if name.startswith("sq") else "mobilenet_v3_small"
        fine = name.startswith("tail")
        history = []
        with Memory() as memory:
            if fine:
                model, inner, calib, history, epochs = train_tail(trunk, train, z, za, seed)
                cy = train.dx.iloc[inner]
                path = private / (name + ".pt")
                torch.save(model.state_dict(), path)
                p = tail_prob(model, zv)
                cv = []
                params = {
                    "head_lr": 0.002,
                    "block_lr": 0.00035,
                    "weight_decay": 0.01,
                    "batch": 48,
                    "epochs": epochs,
                    "max_epochs": 6,
                    "patience": 2,
                }
            else:
                xt, val = (sq, sqv) if arch == "squeezenet1.1" else (x, xv)
                model, calib, cv = frozen(train, xt, xa if aug else None, exponent)
                cy = train.dx
                path = private / (name + ".joblib")
                joblib.dump(model, path, compress=3)
                p = model.predict_proba(val)
                if name == "sq-balanced":
                    original = ref / "private" / (reference["vision"] + ".joblib")
                    if digest(original) != reference["sha256"][reference["vision"]]:
                        raise ValueError("Campeão histórico divergente")
                    np.testing.assert_allclose(
                        p, joblib.load(original).predict_proba(val), atol=1e-10
                    )
                params = {"C": 0.01}
            scale = fit_temperature(cy, calib)
            raw = metrics(valid.dx, p)[0]
            scaled = metrics(valid.dx, temperature(p, scale))[0]
            use_scale = scaled["logloss"] < raw["logloss"] and scaled["brier"] < raw["brier"]
            applied = scale if use_scale else 1.0
            probs[name] = p
            public = errors(out, name, valid, temperature(p, applied))
            indiv = valid[["image_id", "dx", "split_group"]].copy()
            indiv[LABELS] = p
            save(private, name, indiv)
            ci = paired(valid.dx, probs["sq-balanced"], p, valid.split_group)
            row = dict(
                id=name,
                architecture=arch,
                seed=seed,
                augmentation=aug,
                weight_exponent=exponent,
                **public,
                raw_logloss=raw["logloss"],
                raw_brier=raw["brier"],
                temperature_fit=scale,
                scaled_logloss=scaled["logloss"],
                scaled_brier=scaled["brier"],
                temperature=applied,
                delta_low=ci[0],
                delta_high=ci[1],
                head_bytes=path.stat().st_size,
                sha256=digest(path),
                artifact="private/" + path.name,
                seconds=perf_counter() - t,
                rss_mib=memory.peak / 2**20,
                status="completed",
                dataset="HAM10000 v4.0",
                data_sha=audit["input_parquet_sha256"],
                commit=commit,
                parameters=json.dumps(params),
                calibration_n=len(cy),
                cv_scores=json.dumps(cv),
                selection_split="validation",
                inner_strategy="fold0 early stopping" if fine else "3 grouped folds",
                weight_sha256=WEIGHT if arch.startswith("mobile") else WEIGHT_SHA,
            )
        ledger.append(row)
        results[name] = row
        if history:
            save(out, name + "_epochs", pd.DataFrame(history))
        print(name, "F1", row["macro_f1"], "seconds", row["seconds"], flush=True)
    save(out, "experiments", pd.DataFrame(ledger))
    eligible = [
        r
        for r in ledger
        if r["id"] != "tail-2027"
        and r["delta_low"] > 0
        and (r["id"] != "tail-2026" or results["tail-2027"]["delta_low"] > 0)
    ]
    chosen = max(eligible or [results["sq-balanced"]], key=lambda r: r["macro_f1"])
    # Temperatura escalar e política argmax podem ser verificadas separadamente.
    sweep = []
    for name in dict.fromkeys(["sq-balanced", chosen["id"]]):
        for multiplier in [1.0, 1.15, 1.30]:
            scores = temperature(probs[name], results[name]["temperature"])
            scores[:, LABELS.index("mel")] *= multiplier
            s, per, _ = metrics(valid.dx, scores / scores.sum(1, keepdims=True))
            m = per.set_index("dx").loc["mel"]
            sweep.append(
                {
                    "id": name,
                    "multiplier": multiplier,
                    "macro_f1": s["macro_f1"],
                    "mel_precision": m.precision,
                    "mel_recall": m.recall,
                    "mel_fn": int(m.fn),
                }
            )
    save(out, "decision_sensitivity", pd.DataFrame(sweep))
    json_out(
        out / "freeze.json",
        {
            "id": chosen["id"],
            "artifact": chosen["artifact"],
            "sha256": chosen["sha256"],
            "temperature": chosen["temperature"],
            "labels": LABELS,
            "weight_sha256": chosen["weight_sha256"],
            "decision": "argmax",
            "commit": commit,
            "partition_sha256": reference["partition_sha256"],
            "data_sha": audit["input_parquet_sha256"],
            "development_seconds": perf_counter() - start,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=Path("reports/ml/referencia"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("Destino já existe")
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp, threadpool_limits(limits=1):
        out = Path(temp) / "run"
        out.mkdir()
        experiment(Path.cwd(), args.reference, out)
        os.rename(out, args.out)


if __name__ == "__main__":
    main()
