"""B28. Executar com 00_base_unica.csv, base_limpa.parquet e pasta externa nova."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
B22 = ROOT / "ENTREGA_GILMAR_B22_B26"


def ajuste(pad, fator):
    """Logística por fator no treino PAD, ajustada por idade contínua e região."""
    z = pad[[fator, "idade_valida", "regiao_corpo", "maligno"]].dropna()
    x = np.column_stack(
        [
            np.ones(len(z)),
            z[fator].astype(float),
            z.idade_valida / 10,
            pd.get_dummies(z.regiao_corpo, drop_first=True).astype(float),
        ]
    )
    y = z.maligno.astype(float).values
    beta = np.zeros(x.shape[1])
    for _ in range(60):
        prob = 1 / (1 + np.exp(-x @ beta))
        info = (x.T * (prob * (1 - prob))) @ x
        passo = np.linalg.solve(info, x.T @ (y - prob))
        beta += passo
        if np.linalg.norm(passo) < 1e-8:
            se = np.sqrt(np.linalg.inv(info)[1, 1])
            return (*np.exp(beta[1] + np.array([0, -1.96, 1.96]) * se), len(z))
    raise ArithmeticError("Ajuste sem convergência")


def gerar(imagens, b15):
    # Mesmo recorte de B13 para as frequências do perfil e do painel.
    df = pd.read_csv(imagens, low_memory=False)
    pad = df.base.eq("pad_ufes20")
    df["chave"] = df.id_grupo.where(~pad, df.id_imagem.str.rsplit("_", n=1).str[0])
    tecnica = df.base.eq("fitzpatrick17k") | (df.base.eq("isic2019") & df.id_grupo.eq(df.id_imagem))
    doc = df[~tecnica].drop_duplicates(["base", "chave"])
    limpa = pd.read_parquet(b15)
    if len(doc) != 19874 or doc.maligno.sum() != 8751 or len(limpa) != len(doc):
        raise ValueError("Universo de lesões diferente do validado para a versão 1.1")
    coef = pd.read_csv(B22 / "B22_OR.csv", sep=";", decimal=",")
    coef = coef[coef.modelo.eq("com_base")].set_index("termo")["OR"]
    linhas = []

    def linha(fator, campo, tipo, origem, com, sem, nota, app, odds, lo=None, hi=None, treino=None):
        linhas.append(
            {
                "fator": fator,
                "campo": campo,
                "tipo": tipo,
                "fonte": origem,
                "n": len(com) + len(sem),
                "com": com.mean(),
                "sem": sem.mean(),
                "diferenca_pp": 100 * (com.mean() - sem.mean()),
                "OR": odds,
                "ressalva": nota,
                "pergunta": app,
                "pos_com": com.sum(),
                "n_com": len(com),
                "pos_sem": sem.sum(),
                "n_sem": len(sem),
                "IC95_inf": lo,
                "IC95_sup": hi,
                "n_ajuste": treino,
            }
        )

    perfis = [
        (
            "Idade ≥ 60 anos",
            "faixa_etaria",
            ["60-74", "75+"],
            "idade_10anos",
            "OR por década. Gradiente positivo em ambos os recortes.",
            "Sim, situa o perfil etário.",
        ),
        (
            "Cabeça e pescoço",
            "regiao_corpo",
            ["cabeca_pescoco"],
            "regiao_corpo_cabeca_pescoco",
            "Demais regiões como referência bruta. OR vs. tronco. Contraste menor em carcinomas.",
            "Sim, registrar região anatômica.",
        ),
        (
            "Sexo masculino",
            "sexo_pad",
            ["masculino"],
            "sexo_pad_masculino",
            "Mesmo sentido nos recortes. Difere por fonte.",
            "Opcional, para análise de subgrupos.",
        ),
    ]
    for nome, campo, grupo, termo, nota, app in perfis:
        z = doc.dropna(subset=[campo])
        sim = z[campo].isin(grupo)
        linha(
            nome,
            campo,
            "Lesão" if campo == "regiao_corpo" else "Paciente",
            "B13 • " + str(z.base.nunique()) + " bases",
            z.maligno[sim],
            z.maligno[~sim],
            nota,
            app,
            coef[termo],
            treino=12453,
        )

    sintomas = [
        ("Coceira", "lesao_coca", "Mesma direção nos recortes. Seleção PAD.", "Sim, como relato."),
        (
            "Sangramento",
            "lesao_sangra",
            "Inverte entre recortes. Só 7 negativos com o sinal.",
            "Sim, como alerta.",
        ),
        (
            "Dor",
            "lesao_doi",
            "Inverte entre recortes. Só 6 negativos com dor.",
            "Sim, como alerta.",
        ),
        (
            "Crescimento",
            "lesao_cresceu",
            "Inverte entre recortes. Faltam 387 respostas.",
            "Sim, sem considerar protetor.",
        ),
        (
            "Mudança",
            "lesao_mudou",
            "Mesma direção. Faltam 381 respostas.",
            "Sim, para registrar evolução.",
        ),
        (
            "Agrotóxico",
            "usa_agrotoxico",
            "Mesmo sentido, fraco em carcinomas. Faltam 712.",
            "Não priorizar, seleção forte.",
        ),
        (
            "Tabagismo",
            "fuma",
            "Só 4 negativos fumantes. Efeito fraco em carcinomas.",
            "Não priorizar, estimativa instável.",
        ),
        (
            "Histórico de câncer de pele",
            "historico_cancer_pele",
            "Inverte. Faltam 712 respostas.",
            "Opcional, contexto clínico.",
        ),
    ]
    pad = limpa[limpa.base.eq("pad_ufes20")]
    for nome, campo, nota, app in sintomas:
        tipo = (
            "Lesão"
            if campo.startswith("lesao")
            else ("Paciente" if campo.startswith("historico") else "Hábito")
        )
        linha(
            nome,
            campo,
            tipo,
            "PAD-UFES-20",
            pad.loc[pad[campo].eq(True), "maligno"],
            pad.loc[pad[campo].eq(False), "maligno"],
            nota,
            app,
            *ajuste(pad[pad.particao.eq("treino")], campo),
        )
    return pd.DataFrame(linhas).sort_values("diferenca_pp", key=abs, ascending=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for nome in ("imagens", "b15", "saida"):
        parser.add_argument(nome, type=Path)
    args = parser.parse_args()
    resultado = gerar(args.imagens, args.b15)
    args.saida.mkdir(parents=True, exist_ok=True)
    resultado.to_csv(
        args.saida / "ranking_B28.csv",
        sep=";",
        decimal=",",
        index=False,
        float_format="%.9f",
        lineterminator="\n",
        encoding="utf-8-sig",
    )
