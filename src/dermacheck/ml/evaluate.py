import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    log_loss,
    precision_recall_fscore_support,
    roc_auc_score,
)

from .data import LABELS, SEED


def metrics(y, p):
    y = np.asarray(y)
    p = np.asarray(p)
    if (
        p.shape != (len(y), len(LABELS))
        or not np.isfinite(p).all()
        or (p < 0).any()
        or not np.allclose(p.sum(1), 1)
    ):
        raise ValueError("Matriz de escores inválida")
    pred = np.asarray(LABELS)[p.argmax(1)]
    truth = y[:, None] == np.array(LABELS)
    precision, rec, f, support = precision_recall_fscore_support(
        y, pred, labels=LABELS, zero_division=0
    )
    cm = confusion_matrix(y, pred, labels=LABELS)
    rows = []
    for i, k in enumerate(LABELS):
        both = 0 < support[i] < len(y)
        rows.append(
            {
                "dx": k,
                "precision": precision[i],
                "recall": rec[i],
                "f1": f[i],
                "support": int(support[i]),
                "fn": int(support[i] - cm[i, i]),
                "ap": average_precision_score(truth[:, i], p[:, i]) if both else None,
                "auc": roc_auc_score(truth[:, i], p[:, i]) if both else None,
            }
        )
    per = pd.DataFrame(rows)
    out = {
        "n": len(y),
        "accuracy": float((y == pred).mean()),
        "balanced_accuracy": float(rec[support > 0].mean()),
        "macro_f1": float(f.mean()),
        "weighted_f1": float(np.average(f, weights=support)),
        "auc_ovr": per.auc.mean(),
        "macro_ap": per.ap.mean(),
        "logloss": log_loss(y, p, labels=LABELS),
        "brier": float(np.square(truth - p).sum(1).mean()),
    }
    return (
        out,
        per,
        pd.DataFrame(cm, index=LABELS, columns=LABELS).rename_axis("actual").reset_index(),
    )


def group_uncertainty(y, p, groups):
    actual = np.searchsorted(LABELS, np.asarray(y))
    pred = p.argmax(1)
    _, idx = np.unique(groups, return_inverse=True)
    counts = np.zeros((idx.max() + 1, 7, 7), np.int64)
    np.add.at(counts, (idx, actual, pred), 1)

    def macro(matrix):
        den = matrix.sum(0) + matrix.sum(1)
        return float(np.divide(2 * matrix.diagonal(), den, out=np.zeros(7), where=den != 0).mean())

    rng = np.random.default_rng(SEED)
    values = [macro(counts[rng.integers(len(counts), size=len(counts))].sum(0)) for _ in range(500)]
    return {
        "replicates": 500,
        "groups": len(counts),
        "low": float(np.quantile(values, 0.025)),
        "high": float(np.quantile(values, 0.975)),
        "equal_group_macro_f1": macro((counts / counts.sum((1, 2))[:, None, None]).sum(0)),
    }


def reliability(y, p):
    conf = p.max(1)
    correct = np.asarray(y) == np.asarray(LABELS)[p.argmax(1)]
    band = np.minimum((conf * 10).astype(int), 9)
    return pd.DataFrame(
        [
            {
                "lower": i / 10,
                "upper": (i + 1) / 10,
                "n": int(sum(band == i)),
                "confidence": float(conf[band == i].mean()),
                "observed": float(correct[band == i].mean()),
                "errors": int((~correct[band == i]).sum()),
            }
            for i in np.unique(band)
        ]
    )


def subgroups(d, p):
    slices = {
        "age": pd.cut(d.age, [-np.inf, 29, 59, np.inf], labels=["0–29", "30–59", "60+"]).astype(
            "string"
        ),
        "sex": d.sex,
        "localization": d.localization,
        "dataset": d.dataset,
        "missing": d.missing_fields.gt(0).astype(str),
        "visual_flag": d.visual_flag.astype(str),
    }
    rows = []
    for key, col in slices.items():
        values = col.fillna("(ausente)")
        for value in sorted(values.unique()):
            m = values.eq(value).to_numpy(dtype=bool)
            s, _, _ = metrics(d.dx[m], p[m])
            rows.append(
                {
                    "variable": key,
                    "level": value,
                    "n": s["n"],
                    "groups": d.split_group[m].nunique(),
                    "classes": d.dx[m].nunique(),
                    "accuracy": s["accuracy"],
                    "macro_f1_fixed": s["macro_f1"],
                }
            )
    return pd.DataFrame(rows)
