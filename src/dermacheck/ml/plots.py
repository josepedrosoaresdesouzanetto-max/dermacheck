import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .data import LABELS


def figures(out, tab):
    path = out / "figures"
    path.mkdir()
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
    for family, ax in zip([tab, "vision"], axes, strict=True):
        cm = pd.read_csv(out / f"matrix_{family}.csv").set_index("actual")
        ax.imshow(cm.div(cm.sum(1), axis=0), vmin=0, vmax=1, cmap="Blues")
        for i, j in np.ndindex(cm.shape):
            ax.text(
                j,
                i,
                str(cm.iloc[i, j]),
                ha="center",
                va="center",
                fontsize=8,
                color="white" if cm.iloc[i, j] > cm.iloc[i].sum() * 0.55 else "black",
            )
        ax.set(
            xticks=range(7),
            yticks=range(7),
            xticklabels=LABELS,
            yticklabels=LABELS,
            title=family,
            ylabel="Classe publicada",
            xlabel="Classe prevista",
        )
    fig.suptitle("Teste reservado · contagens e proporção por classe real")
    fig.savefig(path / "confusao.png", dpi=150)
    plt.close(fig)
    p = pd.read_csv(out / "permutation.csv").sort_values("mean_f1_drop")
    fig, ax = plt.subplots(figsize=(7, 3.3), layout="constrained")
    ax.barh(p.feature, p.mean_f1_drop, xerr=p.sd, color="#16756f")
    ax.set(
        title="Importância por permutação na validação",
        xlabel="Queda de Macro F1 (média ± um desvio padrão)",
    )
    fig.savefig(path / "permutacao.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(5, 4), layout="constrained")
    ax.plot([0, 1], [0, 1], "--", color="grey")
    for family in (tab, "vision"):
        t = pd.read_csv(out / f"calibration_{family}.csv")
        ax.plot(t.confidence, t.observed, "o-", label=family)
    ax.set(
        xlim=(0, 1),
        ylim=(0, 1),
        xlabel="Maior escore médio",
        ylabel="Fração de acertos",
        title="Confiabilidade no teste",
    )
    ax.legend()
    fig.savefig(path / "calibracao.png", dpi=150)
    plt.close(fig)
