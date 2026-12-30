"""Recontagem independente de matrizes, integridade, inferência e repetição do treinamento."""

import argparse
import json
import zipfile
from contextlib import ExitStack
from pathlib import Path

import numpy as np
import pandas as pd

from dermacheck.source import digest, json_out

from .data import LABELS, folds
from .phase2_audit import development
from .phase2_inference import FrozenPredictor
from .phase2_models import temperature
from .review import require


def recount(actual, p):
    if not np.isfinite(p).all() or (p < 0).any() or not np.allclose(p.sum(1), 1):
        raise ValueError("Escores inválidos")
    mat = (
        pd.crosstab(np.asarray(actual), np.array(LABELS)[p.argmax(1)])
        .reindex(index=LABELS, columns=LABELS, fill_value=0)
        .to_numpy()
    )
    den = mat.sum(0) + mat.sum(1)
    f1 = np.divide(2 * mat.diagonal(), den, out=np.zeros(7), where=den != 0)
    return mat, float(f1[mat.sum(1) > 0].mean())


def ext_interval(a, b):
    y = a.dx.to_numpy()
    pa, pb = [t[LABELS].to_numpy().argmax(1) for t in (a, b)]
    actual = np.searchsorted(LABELS, y)
    groups = [np.flatnonzero(y == k) for k in sorted(set(y))]
    rng = np.random.default_rng(2026)
    delta = []
    for _ in range(1000):
        ix = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
        values = []
        for pred in [pa, pb]:
            m = np.bincount(7 * actual[ix] + pred[ix], minlength=49).reshape(7, 7)
            supported = m.sum(1) > 0
            values.append((2 * m.diagonal()[supported] / (m.sum(0) + m.sum(1))[supported]).mean())
        delta.append(values[1] - values[0])
    return np.quantile(delta, [0.025, 0.975]).tolist()


def audit(root, ref, run, evaluation, external, replica=None):
    train, valid, base = development(root, ref)
    cv = pd.read_csv(ref / "private/cv.csv").set_index("image_id")
    for number, (a, b) in enumerate(folds(train)):
        require(
            set(train.split_group.iloc[a]).isdisjoint(train.split_group.iloc[b]),
            "Grupos compartilhados em CV",
        )
        require(
            set(cv.index[cv.fold == number]) == set(train.image_id.iloc[b]),
            "Fold histórico divergente",
        )
    lock = json.loads((run / "freeze.json").read_text())
    measure = json.loads((evaluation / "evaluation.json").read_text())
    require(measure["freeze_sha256"] == digest(run / "freeze.json"), "Congelamento divergente")
    ledger = pd.read_csv(run / "experiments.csv").set_index("id", drop=False)
    eligible = ledger[(ledger.delta_low > 0) & (ledger.id != "tail-2027")].copy()
    if ledger.loc["tail-2027", "delta_low"] <= 0:
        eligible = eligible.drop("tail-2026", errors="ignore")
    require(
        lock["id"] == (eligible.macro_f1.idxmax() if len(eligible) else "sq-balanced"),
        "Seleção divergente",
    )
    require(lock["sha256"] == ledger.loc[lock["id"], "sha256"], "Hash do finalista divergente")
    np.testing.assert_allclose(
        lock["temperature"], ledger.loc[lock["id"], "temperature"], rtol=1e-12
    )
    sample = valid.groupby("dx").head(2).sort_index()
    predictions = {}
    with ExitStack() as stack:
        archives = {
            a: stack.enter_context(zipfile.ZipFile(root / "data/raw" / a))
            for a in sample.archive.unique()
        }
        contents = [archives[r.archive].read(r.member) for r in sample.itertuples()]
        for r in ledger.itertuples(index=False):
            spec = r._asdict()
            source = pd.read_csv(run / "private" / (r.id + ".csv"))
            for key in ["image_id", "split_group", "dx"]:
                np.testing.assert_array_equal(source[key], valid[key])
            raw = source[LABELS].to_numpy()
            calibrated = temperature(raw, r.temperature)
            mat, f1 = recount(valid.dx, calibrated)
            stored = pd.read_csv(run / (r.id + "_matrix.csv")).set_index("actual")
            np.testing.assert_array_equal(mat, stored.loc[LABELS, LABELS])
            np.testing.assert_allclose(f1, r.macro_f1)
            correct = np.searchsorted(LABELS, valid.dx)
            np.testing.assert_allclose(
                -np.log(calibrated[np.arange(len(correct)), correct]).mean(), r.logloss, rtol=1e-6
            )
            pred = FrozenPredictor(root, run, spec).predict(contents)
            error = float(np.abs(pred - calibrated[sample.index]).max())
            np.testing.assert_allclose(pred, calibrated[sample.index], atol=2e-5, rtol=2e-5)
            predictions[r.id] = error
    historical = pd.read_csv(ref / "private/partitions.csv").query("partition=='test'")
    cohort = pd.read_csv(external / "private/cohort.csv").query("eligible")
    require(cohort.image_id.is_unique and cohort.lesion_id.is_unique, "Repetição de lesão externa")
    ext = []
    for model in ("original", "selected"):
        for split, expected in [("historic", historical), ("bcn", cohort)]:
            raw = pd.read_csv(evaluation / "private" / f"{model}_{split}.csv")
            for key in ["image_id", "dx"]:
                np.testing.assert_array_equal(raw[key], expected[key])
            mat, score = recount(raw.dx, raw[LABELS].to_numpy())
            np.testing.assert_array_equal(
                mat, pd.read_csv(evaluation / f"{model}_{split}_matrix.csv")[LABELS]
            )
            if split == "bcn":
                ext.append(raw)
                np.testing.assert_allclose(score, measure[model]["external"]["macro_f1_supported"])
            else:
                np.testing.assert_allclose(score, measure[model]["historic"]["macro_f1"])
    report = {
        "validation_predictions_per_model": len(valid),
        "protected_links": base["protected_links"],
        "group_overlaps": 0,
        "folds": 3,
        "models_checked": len(ledger),
        "pixel_replay_per_model": len(sample),
        "max_pixel_replay_delta": predictions,
        "external_lesions": len(cohort),
        "external_stratified_paired_macro_f1_ci": ext_interval(*ext),
        "external_bootstrap_replicates": 1000,
    }
    if replica:
        second = json.loads((replica / "freeze.json").read_text())
        for field in (
            "id",
            "decision",
            "partition_sha256",
            "data_sha",
            "weight_sha256",
            "labels",
            "commit",
        ):
            require(lock[field] == second[field], "Réplica divergente em " + field)
        other = pd.read_csv(replica / "experiments.csv").set_index("id")
        deltas = {}
        for r in ledger.itertuples(index=False):
            a, b = [pd.read_csv(path / "private" / (r.id + ".csv")) for path in (run, replica)]
            pd.testing.assert_frame_equal(
                a[["image_id", "dx", "split_group"]], b[["image_id", "dx", "split_group"]]
            )
            delta = float(np.abs(a[LABELS] - b[LABELS]).max().max())
            np.testing.assert_allclose(a[LABELS], b[LABELS], atol=1e-8, rtol=1e-8)
            np.testing.assert_allclose(
                [r.macro_f1, r.temperature],
                [other.loc[r.id, "macro_f1"], other.loc[r.id, "temperature"]],
            )
            deltas[r.id] = delta
        report["replica_max_score_delta"] = deltas
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg, default in [
        ("reference", "referencia"),
        ("run", "fase2"),
        ("evaluation", "fase2_avaliacao"),
        ("external", "fase2_bcn"),
    ]:
        parser.add_argument("--" + arg, type=Path, default=Path("reports/ml") / default)
    parser.add_argument("--replica", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = audit(
        Path.cwd(), args.reference, args.run, args.evaluation, args.external, args.replica
    )
    if args.out.exists():
        raise FileExistsError("Destino já existe")
    json_out(args.out, report)


if __name__ == "__main__":
    main()
