"""Treinamento e avaliação reproduzível. O diretório final é publicado só após sucesso."""

import argparse
import json
import os
import platform
import subprocess
import tempfile
import threading
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

import cv2
import joblib
import numpy as np
import pandas as pd
import psutil
import sklearn
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits

from dermacheck.metadata import FEATURES
from dermacheck.source import digest, json_out

from .data import LABELS, SEED, folds, load_data
from .evaluate import group_uncertainty, metrics, reliability, subgroups
from .models import SPACES, features, pipeline
from .vision import WEIGHT_SHA, extract


def save(folder, name, frame):
    frame.to_csv(folder / (name + ".csv"), index=False, lineterminator="\n")


def subset(x, idx):
    return x.iloc[idx] if isinstance(x, pd.DataFrame) else x[idx]


class Memory:
    def __enter__(self):
        self.stop = threading.Event()
        self.proc = psutil.Process()
        self.peak = self.proc.memory_info().rss

        def sample():
            while not self.stop.wait(0.03):
                self.peak = max(self.peak, self.proc.memory_info().rss)

        self.thread = threading.Thread(target=sample, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.thread.join()


def compare_family(family, train, valid, xtr, xv, out, ledger, cvlog):
    cv = list(folds(train))
    scores = []
    started = perf_counter()
    for ci, params in enumerate(SPACES[family]):
        group_scores = []
        for number, (a, b) in enumerate(cv):
            tick = perf_counter()
            model = pipeline(family, params)
            model.fit(subset(xtr, a), train.dx.iloc[a])
            pred = model.predict(subset(xtr, b))
            score = f1_score(
                train.dx.iloc[b], pred, labels=LABELS, average="macro", zero_division=0
            )
            cvlog.append(
                {
                    "family": family,
                    "candidate": ci,
                    "fold": number,
                    "params": json.dumps(params, sort_keys=True),
                    "macro_f1": score,
                    "seconds": perf_counter() - tick,
                }
            )
            group_scores.append(score)
        scores.append(np.mean(group_scores))
    best = int(np.argmax(scores))
    search_time = perf_counter() - started
    for ci in sorted({0, best}):
        params = SPACES[family][ci]
        model = pipeline(family, params)
        with Memory() as mem:
            t = perf_counter()
            model.fit(xtr, train.dx)
            fit_time = perf_counter() - t
            t = perf_counter()
            prob = model.predict_proba(xv)
            predict_time = perf_counter() - t
        if list(model.classes_) != LABELS:
            raise ValueError("Ordem das classes divergente")
        identifier = f"{family}-{ci}"
        path = out / "private" / (identifier + ".joblib")
        joblib.dump(model, path, compress=3)
        measures, per, cm = metrics(valid.dx, prob)
        t = perf_counter()
        model[:-1].transform(xv)
        pre = perf_counter() - t
        ledger.append(
            dict(
                id=identifier,
                family=family,
                reference=ci == 0,
                finalist=ci == best,
                params=json.dumps(params, sort_keys=True),
                cv_macro_f1=scores[ci],
                train_macro_f1=f1_score(train.dx, model.predict(xtr), average="macro"),
                **measures,
                fit_seconds=fit_time,
                inference_seconds=predict_time,
                transform_seconds=pre,
                search_seconds=search_time,
                rss_peak_mib=mem.peak / 2**20,
                bytes=path.stat().st_size,
                artifact="private/" + path.name,
                sha256=digest(path),
                status="completed",
            )
        )
        save(out, "validation_class_" + identifier, per)
        save(out, "validation_matrix_" + identifier, cm)
    return best


def experiment(root, out, commit):
    start = perf_counter()
    private = out / "private"
    private.mkdir()
    begin = datetime.now(UTC).isoformat()
    d, audit = load_data(root)
    load_seconds = perf_counter() - start
    json_out(out / "preflight.json", audit)
    save(private, "partitions", d[["image_id", "lesion_id", "split_group", "dx", "partition"]])
    counts = (
        d.groupby(["partition", "dx"])
        .agg(
            images=("image_id", "size"),
            lesions=("lesion_id", "nunique"),
            groups=("split_group", "nunique"),
        )
        .reset_index()
    )
    save(out, "partition_counts", counts)
    train, valid, test = [
        d[d.partition == s].reset_index(drop=True) for s in ["train", "validation", "test"]
    ]
    cv = list(folds(train))
    manifest = train[["image_id", "split_group"]].copy()
    manifest["fold"] = -1
    for i, (a, b) in enumerate(cv):
        if set(train.split_group.iloc[a]) & set(train.split_group.iloc[b]):
            raise ValueError("Vazamento dentro de CV")
        manifest.loc[b, "fold"] = i
    save(private, "cv", manifest)
    xtr, xv = [features(sub[FEATURES]) for sub in (train, valid)]
    ledger, cvlog, embedding_log = [], [], []
    for family in ("dummy", "logistic", "tree", "forest"):
        compare_family(family, train, valid, xtr, xv, out, ledger, cvlog)
    tab = max((r for r in ledger if r["finalist"]), key=lambda r: r["macro_f1"])
    print("Tabular validado:", tab["id"], tab["macro_f1"], flush=True)

    def embeddings(sub, mask=None):
        matrix, entry = extract(root, sub, mask)
        embedding_log.append(entry | {"partition": sub.partition.iloc[0]})
        return matrix

    vtrain, vvalid = embeddings(train), embeddings(valid)
    compare_family("vision", train, valid, vtrain, vvalid, out, ledger, cvlog)
    vis = next(r for r in ledger if r["family"] == "vision" and r["finalist"])
    selected = max([tab, vis], key=lambda r: r["macro_f1"])
    for row in ledger:
        row.update(
            commit=commit,
            seed=SEED,
            utc=begin,
            receipt_sha256=audit["receipt_sha256"],
            dataset="HAM10000 v4.0",
        )
    save(out, "validation", pd.DataFrame(ledger))
    save(out, "cv_results", pd.DataFrame(cvlog))
    pem = joblib.load(out / tab["artifact"])
    perm = permutation_importance(
        pem, xv, valid.dx, n_repeats=12, random_state=SEED, scoring="f1_macro"
    )
    save(
        out,
        "permutation",
        pd.DataFrame(
            {"feature": FEATURES, "mean_f1_drop": perm.importances_mean, "sd": perm.importances_std}
        ),
    )
    vmodel = joblib.load(out / vis["artifact"])
    sample = valid.groupby("dx", group_keys=False).sample(n=8, random_state=SEED).sort_index()
    base = vmodel.predict_proba(vvalid[sample.index])
    perturb = []
    for mask in ("center", "corner"):
        altered = vmodel.predict_proba(embeddings(sample, mask))
        for i, k in enumerate(LABELS):
            rows = sample.dx.eq(k).to_numpy()
            perturb.append(
                {
                    "region": mask,
                    "dx": k,
                    "n": int(rows.sum()),
                    "mean_true_score_drop": float((base[rows, i] - altered[rows, i]).mean()),
                }
            )
    save(out, "occlusion", pd.DataFrame(perturb))
    frozen = {
        "primary": selected["id"],
        "tabular": tab["id"],
        "vision": vis["id"],
        "criterion": "validation macro_f1",
        "sha256": {r["id"]: r["sha256"] for r in (tab, vis)},
        "commit": commit,
        "partition_sha256": digest(private / "partitions.csv"),
        "cv_sha256": digest(private / "cv.csv"),
    }
    json_out(out / "selection.json", frozen)
    # Test inference begins only after configurations, artifacts and selection have been frozen.
    results = []
    for row in (tab, vis):
        model = joblib.load(out / row["artifact"])
        xt = embeddings(test) if row is vis else features(test[FEATURES])
        t = perf_counter()
        prob = model.predict_proba(xt)
        inference_seconds = perf_counter() - t
        measures, per, cm = metrics(test.dx, prob)
        results.append(
            dict(
                id=row["id"],
                **measures,
                inference_seconds=inference_seconds,
                **group_uncertainty(test.dx, prob, test.split_group),
            )
        )
        save(out, "class_" + row["family"], per)
        save(out, "matrix_" + row["family"], cm)
        save(out, "calibration_" + row["family"], reliability(test.dx, prob))
        save(out, "subgroups_" + row["family"], subgroups(test, prob))
        pred = test[["image_id", "dx", "split_group"]].copy()
        pred[LABELS] = prob
        save(private, "test_" + row["family"], pred)
    save(out, "test", pd.DataFrame(results))
    save(out, "embeddings_benchmark", pd.DataFrame(embedding_log))
    from .plots import figures

    figures(out, tab["family"])
    json_out(
        out / "run.json",
        {
            "commit": commit,
            "start_utc": begin,
            "finish_utc": datetime.now(UTC).isoformat(),
            "python": platform.python_version(),
            "sklearn": sklearn.__version__,
            "opencv": cv2.__version__,
            "seed": SEED,
            "hardware": {
                "cpu": platform.processor(),
                "logical": psutil.cpu_count(),
                "ram": psutil.virtual_memory().total,
            },
            "cpu_backend": True,
            "opencl_available": cv2.ocl.haveOpenCL(),
            "cuda_devices": cv2.cuda.getCudaEnabledDeviceCount(),
            "weight_sha": WEIGHT_SHA,
            "load_validate_split_seconds": load_seconds,
            "total_seconds": perf_counter() - start,
            "cv_fits": len(cvlog),
            "bootstrap_reps": 500,
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out.resolve()
    if out.exists():
        raise FileExistsError("Escolha um novo destino para preservar a execução.")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    out.parent.mkdir(parents=True, exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=out.parent) as t,
        threadpool_limits(limits=1),
        Memory() as memory,
    ):
        stage = Path(t) / "run"
        stage.mkdir()
        experiment(root, stage, commit)
        json_out(
            stage / "memory.json",
            {"process_peak_mib": memory.peak / 2**20, "sample_period_seconds": 0.03},
        )
        os.rename(stage, out)


if __name__ == "__main__":
    main()
