# Cartões B12, B13 e B14
# Calcula os números que estão em docs/cartoes_B12_B14.md e gera os gráficos do B13.
#
# Para rodar:  python gerar_cartoes_B12_B14.py caminho/da/pasta/02_dados
# Se não passar o caminho, ele procura a pasta 02_dados do lado do script ou nas pastas acima.

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

raiz = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    pasta_dados = Path(sys.argv[1])
else:
    # procura a 02_dados na pasta do script e nas pastas acima dela
    pasta_dados = raiz / "02_dados"
    for pasta in raiz.parents:
        if pasta_dados.exists():
            break
        pasta_dados = pasta / "02_dados"
if not (pasta_dados / "00_base_unica.csv").exists():
    sys.exit("Não achei a pasta 02_dados. Rode passando o caminho dela.")
pasta_graficos = raiz / "docs"
pasta_graficos.mkdir(parents=True, exist_ok=True)

nomes_bases = {
    "ham10000": "HAM10000",
    "isic2019": "ISIC 2019",
    "milk10k": "MILK10k",
    "pad_ufes20": "PAD-UFES-20",
    "derm7pt": "Derm7pt",
    "fitzpatrick17k": "Fitzpatrick17k",
}
# Derm7pt não tem idade, e o Fitzpatrick17k não tem idade, sexo nem região
bases_com_idade = ["HAM10000", "ISIC 2019", "MILK10k", "PAD-UFES-20"]
bases_com_sexo = bases_com_idade + ["Derm7pt"]

regioes = {
    "cabeca_pescoco": "Cabeça e pescoço",
    "membro_superior": "Membros superiores",
    "membro_inferior": "Membros inferiores",
    "tronco": "Tronco",
    "acral": "Palmas e plantas",
    "genital_oral": "Genital/oral",
}
questionario = [
    "fuma",
    "bebe_alcool",
    "usa_agrotoxico",
    "historico_cancer_pele",
    "historico_cancer",
    "tem_agua_encanada",
    "tem_rede_esgoto",
]
cores = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]

plt.rcParams["font.size"] = 10
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False


def porcentagem(coluna):
    return round(100 * coluna.mean(), 1)


def milhar(n):
    return f"{n:,}".replace(",", ".")


def salvar(fig, titulo, nota, arquivo, topo=0.95):
    fig.suptitle(titulo, x=0.02, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.02, 0.015, nota, fontsize=8.5, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, topo))
    fig.savefig(pasta_graficos / arquivo, dpi=200)
    print("  salvo em:", pasta_graficos / arquivo)


print("Lendo as bases...")
# só a célula vazia conta como ausente, senão o pandas também transforma "NA", "None" etc. em NaN
base = pd.read_csv(
    pasta_dados / "00_base_unica.csv",
    low_memory=False,
    keep_default_na=False,
    na_values=[""],
)
carac = pd.read_csv(
    pasta_dados / "06_base_caracteristicas_lesao.csv",
    low_memory=False,
    keep_default_na=False,
    na_values=[""],
)
base["maligno"] = base["maligno"].astype(str) == "True"
base["nome_base"] = base["base"].map(nomes_bases)
carac["nome_base"] = carac["base"].map(nomes_bases)

# Contagem por lesão, igual ao notebook 02. No PAD-UFES-20 o id_grupo é o paciente,
# então a lesão vem do id_imagem sem o último pedaço depois do "_".
eh_pad = base["base"] == "pad_ufes20"
base["lesao"] = base["id_grupo"]
base.loc[eh_pad, "lesao"] = base.loc[eh_pad, "id_imagem"].str.rsplit("_", n=1).str[0]

# Recorte conservador (contrato da Engenharia multibase 1.1): só entra lesão documentada.
# Na ISIC 2019, quando o id_grupo é igual ao id_imagem a foto não tem id de lesão.
# No Fitzpatrick17k o id_grupo junta fotos parecidas e não é uma lesão, então ele fica
# de fora e é contado à parte, por unidade.
eh_fitz = base["base"] == "fitzpatrick17k"
sem_id_lesao = (base["base"] == "isic2019") & (base["id_grupo"] == base["id_imagem"])
todas_unidades = base.drop_duplicates("lesao")
les = base[~eh_fitz & ~sem_id_lesao].drop_duplicates("lesao")  # primeira foto de cada lesão

# Fitzpatrick17k por unidade: grupo com foto maligna e benigna fica indeterminado
fitz_img = base[eh_fitz]
conflito = fitz_img.groupby("id_grupo")["maligno"].nunique() > 1
fitz_un = fitz_img.drop_duplicates("id_grupo")
fitz_ok = fitz_un[~fitz_un["id_grupo"].isin(conflito[conflito].index)]

print(milhar(len(base)), "imagens |", milhar(len(todas_unidades)), "unidades no total")
print("ISIC 2019 sem id de lesão:", milhar(sem_id_lesao.sum()), "fotos")
print("Recorte conservador:", milhar(len(les)), "lesões documentadas")
print(
    "Fitzpatrick17k:",
    milhar(len(fitz_un)),
    "unidades |",
    conflito.sum(),
    "indeterminadas |",
    milhar(fitz_ok["maligno"].sum()),
    "malignas em",
    milhar(len(fitz_ok)),
    "com alvo conhecido",
)


# ------------------------------------------------------------------
# B12 - qualidade dos dados
# ------------------------------------------------------------------
print("\n===== B12 =====")

ausentes = (
    base.drop(columns=["nome_base", "lesao"]).isna().groupby(base["nome_base"]).mean()
)
print("\n% de imagens sem o dado (base 00):")
print((100 * ausentes.T[list(nomes_bases.values())]).round(1).to_string())

ausentes06 = carac.drop(columns="nome_base").isna().groupby(carac["nome_base"]).mean()
print("\n% de lesões sem o dado (base 06):")
print((100 * ausentes06.T).round(1).to_string())
derm = carac[carac["base"] == "derm7pt"]
print("Derm7pt sem diagnóstico:", derm["diagnostico"].isna().sum())

print("\nGrafias de sexo:", base["sexo"].value_counts(dropna=False).to_dict())
print(
    "Grafias de local (contando o vazio):",
    base["local_anatomico"].nunique(dropna=False),
)
idade = pd.to_numeric(base["idade"], errors="coerce")
print("Idade = 0:", base.loc[idade == 0, "nome_base"].value_counts().to_dict())
print("% de imagens com fototipo:", porcentagem(base["fototipo"].notna()))
print(
    "% de malignas por imagem:",
    porcentagem(base["maligno"]),
    "| por lesão documentada:",
    porcentagem(les["maligno"]),
)

print("\nCoisas que não estavam no dicionário:")
fitz = base[base["base"] == "fitzpatrick17k"].groupby("id_grupo")
print(
    "Fitzpatrick17k: id_grupo com mais de um diagnóstico:",
    (fitz["diagnostico"].nunique() > 1).sum(),
    "| com maligna e benigna juntas:",
    (fitz["maligno"].nunique() > 1).sum(),
    "| maior grupo:",
    fitz.size().max(),
    "fotos",
)

pad_img = base[eh_pad]
sem_quest = pad_img["fuma"].isna()
sem_tudo = (
    sem_quest
    & pad_img["sexo"].isna()
    & pad_img["fototipo"].isna()
    & pad_img["diametro_1_mm"].isna()
)
print(
    "PAD-UFES-20: imagens sem questionário:",
    sem_quest.sum(),
    "| dessas, sem sexo, fototipo e diâmetro também:",
    sem_tudo.sum(),
)
diametro_zero = (pad_img["diametro_1_mm"] == 0) & (pad_img["diametro_2_mm"] == 0)
print("PAD-UFES-20: diâmetro 0 x 0 mm:", diametro_zero.sum())
print(
    "Local 'unknown':",
    base.loc[base["local_anatomico"] == "unknown", "nome_base"]
    .value_counts()
    .to_dict(),
)
idades_por_lesao = base.groupby("lesao")["idade_valida"].nunique()
print("Lesões com idades diferentes entre as fotos:", (idades_por_lesao > 1).sum())
print(
    "Bases sem a informação de biópsia:",
    sorted(base.loc[base["confirmado_biopsia"].isna(), "nome_base"].unique()),
)


# ------------------------------------------------------------------
# B13 - distribuição dos fatores em cada base (por lesão)
# ------------------------------------------------------------------
print("\n===== B13 =====")

resumo = les.groupby("nome_base")["maligno"].agg(lesoes="size", malignas="sum")
# o Fitzpatrick17k entra no gráfico 1 por unidade, sem as indeterminadas
resumo.loc["Fitzpatrick17k"] = [len(fitz_ok), fitz_ok["maligno"].sum()]
resumo["pct"] = (100 * resumo["malignas"] / resumo["lesoes"]).round(1)
resumo = resumo.sort_values("pct")
print(resumo.to_string())

com_idade = les[les["nome_base"].isin(bases_com_idade)].dropna(subset=["idade_valida"])
medias = com_idade.groupby(["nome_base", "maligno"])["idade_valida"].mean().unstack()
print("\nIdade média (False = benigna, True = maligna):")
print(medias.round(1).to_string())
faixa = les[les["faixa_etaria"] == "30-44"].groupby("nome_base")["maligno"].mean()
print("% de malignas entre 30 e 44 anos:", (100 * faixa).round(0).to_dict())

# Gráfico 1 - % de malignas por base
fig, ax = plt.subplots(figsize=(8, 5))
cor_barras = ["#9a9a9a" if nome == "Fitzpatrick17k" else cores[0] for nome in resumo.index]
ax.barh(resumo.index, resumo["pct"], color=cor_barras)
for i, nome in enumerate(resumo.index):
    pct = resumo.loc[nome, "pct"]
    malignas = milhar(int(resumo.loc[nome, "malignas"]))
    total = milhar(int(resumo.loc[nome, "lesoes"]))
    unidade = "unidades" if nome == "Fitzpatrick17k" else "lesões"
    ax.text(pct + 1, i, f"{pct:.0f}%  ({malignas} de {total} {unidade})", va="center")
ax.set_xlim(0, 118)
ax.set_xticks(range(0, 101, 20))
ax.set_xlabel("% de malignas")
salvar(
    fig,
    "% de lesões malignas por base de origem",
    f"Recorte conservador ({milhar(len(les))} lesões). Fitzpatrick17k, em cinza, conta "
    f"unidades, e {conflito.sum()} indeterminadas ficam de fora.",
    "grafico_B13_1_pct_malignas_por_base.png",
)

# Gráfico 2 - histograma de idade, malignas x benignas
fig, eixos = plt.subplots(2, 2, figsize=(8, 5))
faixas = list(range(0, 101, 10))
for ax, nome in zip(eixos.flat, bases_com_idade):
    dados = com_idade[com_idade["nome_base"] == nome]
    benignas = dados.loc[~dados["maligno"], "idade_valida"]
    malignas = dados.loc[dados["maligno"], "idade_valida"]
    ax.hist(
        [benignas, malignas],
        bins=faixas,
        color=cores[:2],
        label=["Benignas", "Malignas"],
    )
    ax.set_title(nome, fontsize=10, fontweight="bold", loc="left")
    ax.set_xticks(faixas[:-1])
eixos[0, 0].legend(frameon=False, fontsize=8)
salvar(
    fig,
    "Idade das lesões malignas e benignas, por base",
    "Nº de lesões por faixa de 10 anos. Derm7pt e Fitzpatrick17k não têm idade.",
    "grafico_B13_2_histograma_idade_por_base.png",
)

com_sexo = les[les["nome_base"].isin(bases_com_sexo)].dropna(subset=["sexo_pad"])

# Gráfico 3 - distribuição por sexo (barra empilhada)
dist = pd.crosstab(com_sexo["nome_base"], com_sexo["sexo_pad"], normalize="index")
dist = 100 * dist.loc[bases_com_sexo[::-1]]
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(dist.index, dist["feminino"], color=cores[0], label="Feminino")
ax.barh(
    dist.index,
    dist["masculino"],
    left=dist["feminino"],
    color=cores[1],
    label="Masculino",
)
for i, nome in enumerate(dist.index):
    fem = dist.loc[nome, "feminino"]
    mas = dist.loc[nome, "masculino"]
    ax.text(
        fem / 2,
        i,
        f"{fem:.0f}%",
        ha="center",
        va="center",
        color="white",
        fontweight="bold",
    )
    ax.text(
        fem + mas / 2,
        i,
        f"{mas:.0f}%",
        ha="center",
        va="center",
        color="white",
        fontweight="bold",
    )
ax.set_xlim(0, 100)
ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, 1.08))
salvar(
    fig,
    "Distribuição das lesões por sexo, em cada base",
    "No PAD-UFES-20, o sexo só existe nas lesões com questionário (ver B14).",
    "grafico_B13_3_sexo_por_base.png",
)

# Gráfico 4 - % de malignas por sexo
taxa = com_sexo.groupby(["nome_base", "sexo_pad"])["maligno"].mean().unstack()
taxa = 100 * taxa.loc[bases_com_sexo]
x = list(range(len(taxa)))
x_fem = [i - 0.2 for i in x]
x_mas = [i + 0.2 for i in x]
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(x_fem, taxa["feminino"], width=0.38, color=cores[0], label="Feminino")
ax.bar(x_mas, taxa["masculino"], width=0.38, color=cores[1], label="Masculino")
for i in x:
    ax.text(
        x_fem[i],
        taxa["feminino"].iloc[i] + 1.5,
        f"{taxa['feminino'].iloc[i]:.0f}%",
        ha="center",
        fontsize=9,
    )
    ax.text(
        x_mas[i],
        taxa["masculino"].iloc[i] + 1.5,
        f"{taxa['masculino'].iloc[i]:.0f}%",
        ha="center",
        fontsize=9,
    )
ax.set_xticks(x, taxa.index)
ax.set_ylim(0, 105)
ax.set_ylabel("% de lesões malignas")
ax.legend(frameon=False)
salvar(
    fig,
    "% de lesões malignas por sexo, em cada base",
    "Fitzpatrick17k não tem sexo.",
    "grafico_B13_4_pct_malignas_por_sexo.png",
)

com_regiao = les[les["nome_base"].isin(bases_com_sexo)].dropna(subset=["regiao_corpo"])

# Gráfico 5 - distribuição por região do corpo (barra empilhada)
dist = pd.crosstab(
    com_regiao["nome_base"], com_regiao["regiao_corpo"], normalize="index"
)
dist = 100 * dist.reindex(
    index=bases_com_sexo[::-1], columns=list(regioes), fill_value=0
)
fig, ax = plt.subplots(figsize=(8, 5))
inicio = pd.Series(0.0, index=dist.index)
for cor, regiao in zip(cores, regioes):
    ax.barh(dist.index, dist[regiao], left=inicio, color=cor, label=regioes[regiao])
    for i, nome in enumerate(dist.index):
        valor = dist.loc[nome, regiao]
        if valor >= 7:  # nas fatias pequenas o número não cabe
            ax.text(
                inicio[nome] + valor / 2,
                i,
                f"{valor:.0f}%",
                ha="center",
                va="center",
                color="white",
                fontweight="bold",
                fontsize=9,
            )
    inicio = inicio + dist[regiao]
ax.set_xlim(0, 100)
ax.legend(frameon=False, ncol=3, fontsize=8, loc="upper left", bbox_to_anchor=(0, 1.14))
salvar(
    fig,
    "Distribuição das lesões por região do corpo, em cada base",
    "% das lesões com região informada. Fitzpatrick17k não tem região.",
    "grafico_B13_5_regiao_por_base.png",
    topo=0.93,
)

# Gráfico 6 - % de malignas por região (mapa de calor)
taxa = com_regiao.pivot_table(
    index="regiao_corpo", columns="nome_base", values="maligno", aggfunc="mean"
)
n = com_regiao.pivot_table(
    index="regiao_corpo", columns="nome_base", values="maligno", aggfunc="size"
)
taxa = 100 * taxa.reindex(index=list(regioes), columns=bases_com_sexo)
n = n.reindex(index=list(regioes), columns=bases_com_sexo)
fig, ax = plt.subplots(figsize=(8, 5))
# com menos de 30 lesões a % fica muito instável, então a célula fica sem cor
ax.imshow(taxa.where(n >= 30), cmap="Blues", vmin=0, vmax=100, aspect="auto")
for i in range(len(regioes)):
    for j in range(len(bases_com_sexo)):
        if pd.isna(n.iat[i, j]):
            ax.text(j, i, "—", ha="center", va="center", color="#888888")
        else:
            cor = "white" if taxa.iat[i, j] >= 50 and n.iat[i, j] >= 30 else "black"
            ax.text(
                j,
                i,
                f"{taxa.iat[i, j]:.0f}%\nn = {milhar(int(n.iat[i, j]))}",
                ha="center",
                va="center",
                color=cor,
                fontsize=9,
            )
ax.set_xticks(range(len(bases_com_sexo)), bases_com_sexo)
ax.set_yticks(range(len(regioes)), list(regioes.values()))
ax.tick_params(length=0)
for borda in ax.spines.values():
    borda.set_visible(False)
salvar(
    fig,
    "% de lesões malignas por região do corpo, em cada base",
    "Células com menos de 30 lesões ficam sem cor.",
    "grafico_B13_6_pct_malignas_por_regiao.png",
)


# ------------------------------------------------------------------
# B14 - questionário do PAD-UFES-20 (por lesão)
# ------------------------------------------------------------------
print("\n===== B14 =====")

pad = les[les["base"] == "pad_ufes20"].copy()
respostas = pad[questionario].notna().sum(axis=1)
# conferindo se o questionário vem sempre inteiro ou sempre vazio
print(
    "Questionário todo preenchido ou todo vazio:",
    respostas.isin([0, len(questionario)]).all(),
)
pad["grupo"] = "Sem questionário"
pad.loc[respostas > 0, "grupo"] = "Com questionário"

tabela = pad.groupby("grupo")["maligno"].agg(lesoes="size", malignas="sum")
tabela.loc["PAD-UFES-20 total"] = [len(pad), pad["maligno"].sum()]
tabela["pct_malignas"] = (100 * tabela["malignas"] / tabela["lesoes"]).round(1)
tabela["benignas"] = tabela["lesoes"] - tabela["malignas"]
print(tabela.to_string())

com = pad[pad["grupo"] == "Com questionário"]
print(
    "\nBenignas que têm o questionário:",
    com.loc[~com["maligno"], "diagnostico"].value_counts().to_dict(),
)
for fator in ["fuma", "usa_agrotoxico", "historico_cancer_pele"]:
    sim = com[com[fator].astype(str) == "True"]
    nao = com[com[fator].astype(str) == "False"]
    print(
        f"  {fator}: benignas com o fator = {(~sim['maligno']).sum()}, "
        f"% malignas com = {porcentagem(sim['maligno'])}, sem = {porcentagem(nao['maligno'])}"
    )

print("\nQuem respondeu, por diagnóstico:")
print(pd.crosstab(pad["diagnostico"], pad["grupo"]).to_string())
print("\nBiópsia:")
print(pd.crosstab(pad["confirmado_biopsia"], pad["grupo"]).to_string())

# abre os 6 gráficos do B13 na tela (o script só termina quando fechar as janelas)
plt.show()
