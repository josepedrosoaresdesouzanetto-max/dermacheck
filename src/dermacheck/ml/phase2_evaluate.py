"""Avaliação posterior ao congelamento. Nenhuma função de ajuste é chamada."""

import argparse
import json
import tempfile
import zipfile
from contextlib import ExitStack
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from dermacheck.source import digest, json_out

from .data import LABELS, load_data
from .evaluate import group_uncertainty, metrics
from .phase2_inference import FrozenPredictor
from .phase2_models import paired
from .train import Memory, save


def infer_batches(model, rows, reader):
    parts = []
    for i in range(0, len(rows), 32):
        parts.append(model.predict([reader(r) for r in rows.iloc[i : i + 32].itertuples()]))
    return np.concatenate(parts)


def evaluate(root, run, ref, external, out):
    lock = json.loads((run / "freeze.json").read_text())
    report = {"freeze_sha256": digest(run / "freeze.json")}
    d, audit = load_data(root)
    if lock["data_sha"] != audit["input_parquet_sha256"] or lock["partition_sha256"] != digest(
        ref / "private/partitions.csv"
    ):
        raise ValueError("Partição ou fonte alterada")
    test = d.query("partition=='test'").reset_index(drop=True)
    bench = d.query("partition=='validation'").iloc[:96]
    private = out / "private"
    private.mkdir()
    screen = json.loads((external / "screen.json").read_text())
    cohort = external / "private/cohort.csv"
    if digest(cohort) != screen["csv_sha256"]:
        raise ValueError("Coorte externa alterada")
    panel = pd.read_csv(cohort).query("eligible").copy()

    def bcn(r):
        path = root / "data/external/bcn2019" / (r.image_id + ".jpg")
        if digest(path) != r.sha256:
            raise ValueError("Arquivo externo alterado")
        return path.read_bytes()

    sq = pd.read_csv(run / "experiments.csv").set_index("id").loc["sq-balanced"].to_dict()
    original = sq | {"id": "sq-balanced", "temperature": 1.0}
    probs = {}
    with ExitStack() as stack:
        archives = {
            a: stack.enter_context(zipfile.ZipFile(root / "data/raw" / a))
            for a in d.archive.unique()
        }

        def read(r):
            return archives[r.archive].read(r.member)

        for name, spec in [("original", original), ("selected", lock)]:
            with Memory() as mem:
                t = perf_counter()
                model = FrozenPredictor(root, run, spec)
                load = perf_counter() - t
                model.predict([read(next(bench.itertuples()))])
                timings = []
                for row in bench.itertuples():
                    t = perf_counter()
                    model.predict([read(row)])
                    timings.append((perf_counter() - t) * 1000)
                t = perf_counter()
                infer_batches(model, bench, read)
                batch_ms = (perf_counter() - t) * 1000 / len(bench)
                p = infer_batches(model, test, read)
                stats, classes, matrix = metrics(test.dx, p)
                save(out, name + "_historic_class", classes)
                save(out, name + "_historic_matrix", matrix)
                probs[name] = p
                individual = test[["image_id", "dx", "split_group"]].copy()
                individual[LABELS] = p
                save(private, name + "_historic", individual)
                ext = infer_batches(model, panel, bcn)
                ext_stats, per, cm = metrics(panel.dx, ext)
                save(out, name + "_bcn_matrix", cm)
                per = per[per.support > 0]
                save(out, name + "_bcn_class", per)
                external_rows = panel[["image_id", "dx", "lesion_id"]].copy()
                external_rows[LABELS] = ext
                save(private, name + "_bcn", external_rows)
            report[name] = {
                "model": spec["id"],
                "historic": stats | group_uncertainty(test.dx, p, test.split_group),
                "external": {
                    "n": len(panel),
                    "accuracy": ext_stats["accuracy"],
                    "macro_f1_supported": per.f1.mean(),
                    "balanced_accuracy": per.recall.mean(),
                    "outside_supported_predictions": int(
                        (np.array(LABELS)[ext.argmax(1)] == "akiec").sum()
                    ),
                },
                "resource": {
                    "load_sec": load,
                    "latency_p50_ms": float(np.median(timings)),
                    "latency_p95_ms": float(np.quantile(timings, 0.95)),
                    "batch32_amortized_ms": batch_ms,
                    "rss_mib": mem.peak / 2**20,
                },
            }
    prior = pd.read_csv(ref / "private/test_vision.csv")
    if prior.image_id.tolist() != test.image_id.tolist():
        raise ValueError("Teste histórico divergente")
    np.testing.assert_allclose(probs["original"], prior[LABELS], atol=1e-4, rtol=1e-4)
    report["historic_paired_delta_ci"] = paired(
        test.dx, probs["original"], probs["selected"], test.split_group
    )
    json_out(out / "evaluation.json", report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--reference", type=Path, default=Path("reports/ml/referencia"))
    parser.add_argument("--external", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("Destino já existe")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp, threadpool_limits(limits=1):
        stage = Path(temp) / "run"
        stage.mkdir()
        evaluate(Path.cwd(), args.run, args.reference, args.external, stage)
        stage.rename(args.out)


if __name__ == "__main__":
    main()
