"""Gráfico opcional para o relatório. Requer Matplotlib 3.10.8."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "reports/tables/classes.csv")
    fig, ax = plt.subplots(figsize=(9, 4.7), layout="constrained")
    positions = np.arange(len(data))
    for offset, col, color, label in [
        (-0.18, "images", "#13686d", "Imagens"),
        (0.18, "lesions", "#d28939", "Lesões distintas"),
    ]:
        values = 100 * data[col] / data[col].sum()
        bars = ax.barh(positions + offset, values, 0.32, color=color, label=label)
        ax.bar_label(
            bars, labels=[f"{x:.1f}%".replace(".", ",") for x in values], padding=4, fontsize=8
        )
    ax.set(
        yticks=positions,
        yticklabels=data.dx,
        xlim=(0, 83),
        xlabel="Participação no total da respectiva unidade (%)",
    )
    ax.invert_yaxis()
    ax.set_title("HAM10000 · distribuição por imagem e por lesão", loc="left", fontweight="bold")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    folder = root / "reports/figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder / "classes_por_unidade.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
