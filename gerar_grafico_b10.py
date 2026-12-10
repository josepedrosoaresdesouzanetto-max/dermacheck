import os

import matplotlib.pyplot as plt
import pandas as pd

# Dados oficiais da Integração Multibase 1.1 (Total: 42.395 referências de imagens)
bases_data = {
    "ISIC 2019": 15316,
    "MILK10k": 10306,
    "HAM10000": 10015,
    "Fitzpatrick17k": 2494,
    "PAD-UFES-20": 2298,
    "Derm7pt": 1966,
}

df_bases = pd.Series(bases_data)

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

os.makedirs("01_documentacao", exist_ok=True)
caminho_saida = "01_documentacao/grafico_imagens_por_base.png"
plt.savefig(caminho_saida, dpi=300)
print(f"✅ Gráfico corrigido gerado com sucesso em: {caminho_saida}")
