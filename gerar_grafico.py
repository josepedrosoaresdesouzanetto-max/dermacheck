from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def carregar_dados() -> tuple[pd.DataFrame, str]:
    raiz = Path(__file__).resolve().parent
    base_unica = raiz / "02_dados" / "00_base_unica.csv"

    if base_unica.exists():
        return pd.read_csv(base_unica, low_memory=False), "base"

    distribuicoes = raiz / "reports" / "tables" / "distributions.csv"
    if not distribuicoes.exists():
        raise FileNotFoundError(
            "Não encontrei a base centralizada nem a tabela de distribuições local."
        )

    dados = pd.read_csv(distribuicoes)
    dados = dados[dados["column"] == "dataset"].copy()
    dados["base"] = dados["value"].str.replace("_", " ", regex=False).str.title()
    dados["quantidade"] = dados["n"].astype(int)
    return dados, "base"


print("📊 Carregando dados para gerar o gráfico...")
df, coluna = carregar_dados()
if "quantidade" in df.columns:
    contagem_bases = df.set_index("base")["quantidade"]
else:
    contagem_bases = df[coluna].value_counts()

plt.figure(figsize=(10, 6))
bars = plt.bar(
    contagem_bases.index,
    contagem_bases.values,
    color="#1f77b4",
    edgecolor="black",
    linewidth=1.2,
)

plt.title(
    "Distribuição de Imagens por Base de Origem",
    fontsize=14,
    fontweight="bold",
    pad=15,
)
plt.xlabel("Base Científica de Origem", fontsize=12, fontweight="bold")
plt.ylabel("Quantidade de Imagens", fontsize=12, fontweight="bold")
plt.xticks(rotation=15, fontsize=10)
plt.grid(axis="y", linestyle="--", alpha=0.7)

for bar in bars:
    yval = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        yval + max(contagem_bases.values) * 0.02,
        f"{int(yval):,}".replace(",", "."),
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
    )

plt.tight_layout()

raiz = Path(__file__).resolve().parent
caminho_saida = raiz / "docs" / "grafico_imagens_por_base.png"
caminho_saida.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(caminho_saida, dpi=300)
print(f"✅ Gráfico gerado e salvo com sucesso em: {caminho_saida}")
