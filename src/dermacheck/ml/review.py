"""Conferência independente do experimento a partir dos arquivos exportados."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits

from dermacheck.metadata import FEATURES
from dermacheck.pipeline import ML_FILE
from dermacheck.source import digest, json_out

from .data import LABELS
from .inference import load_local
from .models import features
from .vision import extract


def require(ok, message):
    if not ok:
        raise ValueError(message)


def review(root, run):
    d = pd.read_parquet(root / ML_FILE)
    private = run / "private"
    split = pd.read_csv(private / "partitions.csv")
    lock = json.loads((run / "selection.json").read_text())
    require(digest(private / "partitions.csv") == lock["partition_sha256"], "Manifesto alterado")
    cv = pd.read_csv(private / "cv.csv")
    require(digest(private / "cv.csv") == lock["cv_sha256"], "Manifesto CV alterado")
    require(
        split.image_id.is_unique and set(split.image_id) == set(d.image_id), "População de partição"
    )
    base = d.merge(split, on=["image_id", "lesion_id", "split_group", "dx"], validate="one_to_one")
    require(len(base) == len(d), "Rótulos ou chaves alterados")
    for group in ("lesion_id", "split_group"):
        require(base.groupby(group).partition.nunique().max() == 1, "Sobreposição de grupo")
    train = base[base.partition == "train"]
    test = base[base.partition == "test"]
    require(set(cv.image_id) == set(train.image_id) and cv.image_id.is_unique, "Contaminação de CV")
    require(
        set(cv.fold) == {0, 1, 2} and cv.groupby("split_group").fold.nunique().max() == 1,
        "Dobras inválidas",
    )
    p = base.set_index("image_id").partition
    pairs = pd.read_csv(root / "reports/private/pair_evidence.csv").query("group_link")
    require(pairs.left_id.map(p).eq(pairs.right_id.map(p)).all(), "Vínculo cortado")
    v = pd.read_csv(run / "validation.csv")
    final = v[v.finalist]
    require(
        final.sort_values("macro_f1", ascending=False, kind="stable").id.iloc[0] == lock["primary"],
        "Seleção divergente",
    )
    searches = pd.read_csv(run / "cv_results.csv")
    for r in final.itertuples():
        scores = searches[searches.family == r.family].groupby("candidate").macro_f1.mean()
        require(r.id == f"{r.family}-{scores.idxmax()}", "Escolha fora da busca")
    saved = pd.read_csv(run / "test.csv").set_index("id")
    checks = []
    with threadpool_limits(limits=1):
        for r in v.itertuples():
            model = load_local(run / r.artifact, r.sha256)
            if r.family != "vision":
                prep = model.named_steps["prep"]
                require(list(prep.feature_names_in_) == FEATURES, "Coluna proibida")
                imputer = prep.named_transformers_["age"].steps[0][1]
                require(imputer.statistics_[0] == train.age.median(), "Imputação divergente")
                scaler = prep.named_transformers_["age"].steps[-1][1]
                require(scaler.n_samples_seen_ == len(train), "Ajuste fora do treino")
            if r.id not in [lock["tabular"], lock["vision"]]:
                continue
            if r.family == "vision":
                require(
                    model.steps[0][1].n_samples_seen_ == len(train), "Escala visual fora do treino"
                )
            raw = pd.read_csv(private / f"test_{r.family}.csv")
            require(
                raw.image_id.tolist() == test.image_id.tolist() and list(raw.dx) == list(test.dx),
                "Teste divergente",
            )
            x = extract(root, test)[0] if r.family == "vision" else features(test[FEATURES])
            prob = model.predict_proba(x)
            np.testing.assert_allclose(raw[LABELS], prob, atol=1e-10, rtol=1e-10)
            pred = np.asarray(LABELS)[prob.argmax(axis=1)]
            cm = (
                pd.crosstab(raw.dx, pred)
                .reindex(index=LABELS, columns=LABELS, fill_value=0)
                .to_numpy()
            )
            stored = pd.read_csv(run / f"matrix_{r.family}.csv").set_index("actual")
            np.testing.assert_array_equal(cm, stored.loc[LABELS, LABELS])
            macro = float((2 * cm.diagonal() / (cm.sum(0) + cm.sum(1))).mean())
            np.testing.assert_allclose(macro, saved.loc[r.id, "macro_f1"])
            truth = raw.dx.to_numpy()[:, None] == np.array(LABELS)
            np.testing.assert_allclose(
                average_precision_score(truth, prob, average="macro"), saved.loc[r.id, "macro_ap"]
            )
            checks.append(
                {
                    "family": r.family,
                    "images": len(raw),
                    "macro_f1_recount": macro,
                    "artifact_sha256": r.sha256,
                }
            )
    return {
        "images": len(d),
        "group_overlaps": 0,
        "protected_links_checked": len(pairs),
        "cv_train_images": len(cv),
        "test_images": len(test),
        "models_checked": len(v),
        "test_replay": checks,
    }


def compare(first, second):
    for name in ("partitions", "cv"):
        require(
            digest(first / "private" / f"{name}.csv") == digest(second / "private" / f"{name}.csv"),
            "Manifestos divergentes",
        )
    a, b = [json.loads((p / "selection.json").read_text()) for p in [first, second]]
    for name in ("primary", "tabular", "vision"):
        require(a[name] == b[name], "Seleção não reproduzida")
    deviations = {}
    for filename, fields in [
        (
            "validation.csv",
            ["id", "params", "cv_macro_f1", "macro_f1", "accuracy", "balanced_accuracy"],
        ),
        ("cv_results.csv", ["family", "candidate", "fold", "params", "macro_f1"]),
        ("test.csv", ["id", "n", "macro_f1", "balanced_accuracy", "macro_ap", "low", "high"]),
    ]:
        tables = [pd.read_csv(base / filename)[fields] for base in [first, second]]
        pd.testing.assert_frame_equal(*tables, rtol=1e-8, atol=1e-8)
    for model in (a["tabular"], a["vision"]):
        family = model.split("-")[0]
        name = f"test_{family}.csv"
        x, y = [pd.read_csv(base / "private" / name) for base in [first, second]]
        pd.testing.assert_frame_equal(
            x[["image_id", "dx", "split_group"]], y[["image_id", "dx", "split_group"]]
        )
        deviations[model] = float(np.abs(x[LABELS].to_numpy() - y[LABELS].to_numpy()).max())
        np.testing.assert_allclose(x[LABELS], y[LABELS], atol=1e-8, rtol=1e-8)
    return {
        "selected": a["primary"],
        "max_probability_delta": deviations,
        "identical_partition_hash": a["partition_sha256"],
        "commits": [a["commit"], b["commit"]],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    result = review(args.root, args.run)
    if args.compare:
        result["second_execution"] = compare(args.run, args.compare)
    json_out(args.run / "independent_review.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
