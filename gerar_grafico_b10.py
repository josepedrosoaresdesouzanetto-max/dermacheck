from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent
nomes = {
    "isic2019": "ISIC 2019",
    "milk10k": "MILK10k",
    "ham10000": "HAM10000",
    "fitzpatrick17k": "Fitzpatrick17k",
    "pad_ufes20": "PAD-UFES-20",
    "derm7pt": "Derm7pt",
}
classes = pd.read_csv(RAIZ / "reports/multibase/classes.csv")
df_bases = classes.groupby("base")["n"].sum().sort_values(ascending=False)
if set(df_bases.index) != set(nomes) or df_bases.sum() != 42395:
    raise ValueError("Revisar as seis fontes e o total da versão 1.1")
df_bases = df_bases.rename(index=nomes)

plt.figure(figsize=(10, 6))
bars = plt.bar(
    df_bases.index,
    df_bases.values,
    color="#2b5c8f",
    edgecolor="black",
    linewidth=1.2,
)

plt.title(
    "Perfil das Bases: Contagem de Imagens por Base Integrada (B10)\n"
    "Total: 42.395 Referências de Imagens",
    fontsize=13,
    fontweight="bold",
    pad=15,
)
plt.xlabel("Base Científica Integrada", fontsize=11, fontweight="bold")
plt.ylabel("Quantidade de Imagens", fontsize=11, fontweight="bold")
plt.xticks(rotation=15, fontsize=10)
plt.grid(axis="y", linestyle="--", alpha=0.7)

for bar in bars:
    yval = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        yval + 300,
        f"{yval:,}".replace(",", "."),
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
    )

plt.tight_layout()

caminho_saida = RAIZ / "docs/grafico_imagens_por_base.png"
plt.savefig(caminho_saida, dpi=300)
plt.close()
print(caminho_saida.name)
