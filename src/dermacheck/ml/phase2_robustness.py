"""Diagnóstico pós-congelamento na validação, com oclusões centrais e periféricas."""

import argparse
import io
import json
import zipfile
from contextlib import ExitStack
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw

from .data import LABELS
from .phase2_audit import development
from .phase2_inference import FrozenPredictor
from .train import save


def occlude(raw, region):
    with Image.open(io.BytesIO(raw)) as source:
        rgb = source.convert("RGB")
    if region not in {"center", "corner"}:
        raise ValueError("Região desconhecida")
    side = min(rgb.size) * 224 / 256
    offset = 0.25 if region == "center" else 0
    x = round((rgb.width - side) / 2 + offset * side)
    y = round((rgb.height - side) / 2 + offset * side)
    width = round(side / 2)
    ImageDraw.Draw(rgb).rectangle((x, y, x + width - 1, y + width - 1), fill=(124, 116, 104))
    dest = io.BytesIO()
    rgb.save(dest, "PNG")
    return dest.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--reference", type=Path, default=Path("reports/ml/referencia"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    _, valid, _ = development(root, args.reference)
    sample = valid.groupby("dx", group_keys=False).sample(n=8, random_state=2026).sort_index()
    sq = pd.read_csv(args.run / "experiments.csv").set_index("id").loc["sq-balanced"].to_dict()
    lock = json.loads((args.run / "freeze.json").read_text())
    args.out.mkdir(parents=True, exist_ok=False)
    with ExitStack() as stack:
        z = {
            a: stack.enter_context(zipfile.ZipFile(root / "data/raw" / a))
            for a in sample.archive.unique()
        }
        raw = [z[r.archive].read(r.member) for r in sample.itertuples()]
    rows = []
    specs = [
        ("SqueezeNet", sq | {"id": "sq-balanced", "temperature": 1.0}),
        ("MobileNet" if lock["id"] != "sq-balanced" else "Referência calibrada", lock),
    ]
    for name, spec in specs:
        predictor = FrozenPredictor(root, args.run, spec)
        base = predictor.predict(raw)
        for region in ["center", "corner"]:
            p = predictor.predict([occlude(image, region) for image in raw])
            for k, label in enumerate(LABELS):
                ix = sample.dx.eq(label)
                rows.append(
                    {
                        "model": name,
                        "dx": label,
                        "region": region,
                        "n": int(ix.sum()),
                        "changed_argmax": int((base[ix].argmax(1) != p[ix].argmax(1)).sum()),
                        "mean_true_score_drop": float((base[ix, k] - p[ix, k]).mean()),
                    }
                )
    save(args.out, "occlusion", pd.DataFrame(rows))
    from sklearn.calibration import calibration_curve

    from .evaluate import reliability
    from .phase2_models import temperature

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
    for (label, spec), color in zip(specs, ["#9c402f", "#14677b"], strict=True):
        rows = pd.read_csv(args.run / "private" / (spec["id"] + ".csv"))
        p = temperature(rows[LABELS], spec["temperature"])
        bins = reliability(rows.dx, p)
        frac, mean = calibration_curve(
            rows.dx.eq("mel"), p[:, LABELS.index("mel")], n_bins=10, strategy="quantile"
        )
        axes[0].plot(bins.confidence, bins.observed, "o-", label=label, color=color)
        axes[1].plot(mean, frac, "o-", label=label, color=color)
    for ax, title in zip(
        axes, ["Classe de maior escore", "Melanoma contra as demais classes"], strict=True
    ):
        ax.plot([0, 1], [0, 1], color="0.55", ls="--", linewidth=1)
        ax.set(
            xlim=(0, 1),
            ylim=(0, 1),
            xlabel="Escore médio",
            ylabel="Frequência observada",
            title=title,
        )
        ax.grid(alpha=0.2)
        ax.legend(loc="upper left", frameon=False)
    fig.suptitle("Calibração na validação interna · 1.488 imagens")
    fig.savefig(args.out / "calibracao.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
