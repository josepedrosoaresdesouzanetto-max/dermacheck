"""Derivação independente de B15–B17. Não escreve na versão 1.1."""

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
K = ["base", "unidade_id"]
CORE = [
    "faixa_etaria",
    "sexo_pad",
    "regiao_corpo",
    "fototipo",
    "fuma",
    "bebe_alcool",
    "usa_agrotoxico",
    "historico_cancer_pele",
    "historico_cancer",
]
NEW = ["regiao_15", "regiao_exposta_ao_sol", "solar_alternativo"]
OTHER = ["tem_agua_encanada", "tem_rede_esgoto", "origem_pai", "origem_mae"]
LOCAL = [
    "idade_valida",
    "grupo_fototipo",
    "lesao_sangra",
    "lesao_doi",
    "lesao_coca",
    "lesao_elevada",
    "lesao_cresceu",
    "lesao_mudou",
    "diametro_1_mm",
    "diametro_2_mm",
    "diametro_maior_mm",
    "elevacao",
    "rede_pigmentar",
    "estrias",
    "pigmentacao",
    "estruturas_regressao",
    "pontos_globulos",
    "veu_azul_esbranquicado",
    "estruturas_vasculares",
    "escore_7_pontos",
] + OTHER
B15 = "02_B15_Base_Analitica"
B16 = "03_B16_Padronizacao"
B17 = "04_B17_Analises_Comparativas"
DIC = "05_Dicionario_de_Dados"
EV = "06_Evidencias_e_Testes"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def csv(x, p):
    x.to_csv(p, index=False, lineterminator="\n", float_format="%.15g")


def concat(s):
    return "|".join(sorted(set(s.dropna()))) or None


def classify(loc, cfg):
    norm = loc.fillna("").str.strip().str.casefold()
    rules = cfg["mapa"]
    alt = cfg["sensibilidade"]
    check(set(norm) <= set(rules), "Local novo sem correspondência")
    check(set(alt) <= set(rules), "Termo alternativo inválido")
    for k, (reg, sol) in rules.items():
        check(
            sol in (None, "sim", "nao") and alt.get(k) in (None, "sim", "nao"), "Categoria inválida"
        )
        if not reg or k in ("", "unknown"):
            check(
                reg is None and sol is None and alt.get(k) is None,
                "Local desconhecido classificado",
            )
    return pd.DataFrame(
        {
            col: norm.map({k: (v + [alt.get(k, v[1])])[i] for k, v in rules.items()})
            for i, col in enumerate(NEW)
        }
    )


def collapse(x):
    g = x.groupby(K)
    check(g.id_grupo.nunique().eq(1).all(), "Grupo ambíguo")
    a = g[["id_grupo"] + NEW + OTHER].first()
    n = g[NEW + OTHER].nunique()
    a[NEW + OTHER] = a[NEW + OTHER].mask(n.gt(1))
    a["modalidade"] = g.modalidade.agg(concat)
    a["locais_fonte"] = g.local_anatomico.agg(concat)
    a["estado_local"] = np.select(
        [n.regiao_15.gt(1), n.regiao_15.eq(0)], ["divergente", "ausente"], default="unico"
    )
    a.loc[n.regiao_15.ne(1), NEW] = None
    a["exposicao_solar_medida"] = pd.Series(pd.NA, index=a.index, dtype="string")
    return a.reset_index()


def age(se):
    return pd.cut(
        se.where(se.gt(0)),
        [0, 30, 45, 60, 75, np.inf],
        right=False,
        labels=["<30", "30-44", "45-59", "60-74", "75+"],
    ).astype(object)


def same(a, b):
    return a.astype("string").fillna("<null>").equals(b.astype("string").fillna("<null>"))


def checks(x, u, e):
    check(not x.duplicated(["base", "id_imagem"]).any(), "Imagem duplicada")
    for t in (u, e):
        check(not t.duplicated(K).any() and not t[K].isna().any().any(), "Chave de unidade")
    check(x.groupby(K).size().to_dict() == u.set_index(K).n_imagens.to_dict(), "Multiplicidades")
    pd.testing.assert_frame_equal(
        u[u.tipo_unidade.eq("lesao_documentada")].reset_index(drop=True).convert_dtypes(),
        e.reset_index(drop=True).convert_dtypes(),
    )
    check(x.idade.where(x.idade.gt(0)).equals(x.idade_valida), "Idade zero")
    check(same(age(x.idade), x.faixa_etaria), "Faixa")
    check(
        same(x.sexo.str.lower().map({"male": "masculino", "female": "feminino"}), x.sexo_pad),
        "Sexo",
    )
    key = x.id_grupo.where(x.base.ne("pad_ufes20"), x.id_imagem.str.rsplit("_", n=1).str[0])
    check(key.equals(x.unidade_id), "Regra acadêmica")
    first = x.drop_duplicates("unidade_id").set_index(K).sort_index()
    target = u.set_index(K).sort_index()
    check(first.index.equals(target.index), "Primeira ocorrência")
    rows = []
    for c in ["maligno", "diagnostico", "particao", "confirmado_biopsia", "idade_valida"] + CORE:
        g = x.groupby(K)[c]
        conflicts = g.nunique().gt(1)
        check(same(g.first().mask(conflicts), target[c]), "Consenso " + c)
        diff = ~(first[c].eq(target[c]) | (first[c].isna() & target[c].isna()))
        rows.append(
            [
                c,
                int(conflicts.sum()),
                int(diff.sum()),
                int(diff[target.tipo_unidade.eq("lesao_documentada")].sum()),
            ]
        )
    return pd.DataFrame(
        rows, columns=["campo", "conflitos", "diferencas_primeira", "diferencas_documentadas"]
    )


def value(s):
    if pd.api.types.is_numeric_dtype(s) or set(s.dropna().unique()) <= {True, False}:
        return s.map(lambda a: None if pd.isna(a) else str(float(a)))
    return s.astype("string")


def compare(z, fields):
    parts = []
    for label, t in [("todas", z), ("biopsia", z[z.confirmado_biopsia.eq(True)])]:
        for c in fields:
            q = t[["base", "maligno"]].assign(valor=value(t[c]))
            q["maligno"] = q.maligno.astype("Int64")
            q = pd.concat([q, q.assign(base="TOTAL")])
            v = (
                q.groupby(["base", "valor"], dropna=False)
                .maligno.agg(unidades="size", alvos_conhecidos="count", positivas="sum")
                .reset_index()
            )
            v["percentual"] = (
                100
                * v.positivas.astype(float)
                / v.alvos_conhecidos.astype(float).replace(0, np.nan)
            )
            v["valor"] = v.valor.astype("string")
            parts.append(v.assign(recorte=label, fator=c))
    return pd.concat(parts, ignore_index=True)[
        [
            "recorte",
            "base",
            "valor",
            "unidades",
            "alvos_conhecidos",
            "positivas",
            "percentual",
            "fator",
        ]
    ]


def verify(table, other):
    key = ["recorte", "base", "fator", "valor"]

    def ordered(x):
        return x.fillna({"valor": "<null>"}).sort_values(key).reset_index(drop=True)

    check(not table.duplicated(key).any(), "Linhas repetidas")
    pd.testing.assert_frame_equal(
        ordered(table), ordered(other[table.columns]), check_dtype=False, rtol=0, atol=1e-10
    )


def sql_check(z, fields, table):
    db = sqlite3.connect(":memory:")
    try:
        src = z[["base", "maligno", "confirmado_biopsia"]].copy()
        for c in fields:
            src[c] = value(z[c])
        src.to_sql("dados", db, index=False)
        rows = []
        for c in fields:
            rows.append(
                pd.read_sql_query(
                    f"""
                WITH a AS (SELECT base, "{c}" valor, maligno m,'todas' recorte FROM dados
                  UNION ALL SELECT base,"{c}",maligno,'biopsia' FROM dados WHERE confirmado_biopsia=1),
                b AS (SELECT * FROM a UNION ALL SELECT 'TOTAL',valor,m,recorte FROM a)
                SELECT recorte,base,valor,COUNT(*) unidades,COUNT(m) alvos_conhecidos,
                COALESCE(SUM(m),0) positivas,AVG(m)*100 percentual,'{c}' fator
                FROM b GROUP BY base,valor,recorte""",
                    db,
                )
            )
        verify(table, pd.concat(rows))
    finally:
        db.close()


def totals(z, bases):
    rows = []
    for cut, t in [("todas", z), ("biopsia", z[z.confirmado_biopsia.eq(True)])]:
        for b in [*bases, "TOTAL"]:
            v = t.maligno if b == "TOTAL" else t.loc[t.base.eq(b), "maligno"]
            rows.append(
                [cut, b, len(v), v.count(), v.eq(True).sum(), 100 * v.mean() if v.count() else None]
            )
    return pd.DataFrame(
        rows, columns=["recorte", "base", "unidades", "alvos_conhecidos", "malignas", "percentual"]
    )


def build(src, out, config=HERE / "criterio.json"):
    src, out = Path(src), Path(out)
    check(not out.exists(), "Use um destino novo")
    hashes = read(HERE / "entrada.json")
    check(
        len(hashes) == 19 and hashes == read(src / "multibase_manifest.json")["produtos"],
        "Manifesto 1.1",
    )
    for n, h in hashes.items():
        check(sha(src / n) == h, "Hash divergente " + n)
    x, u, e = [
        pd.read_parquet(src / ("multibase_" + k + ".parquet")) for k in ("imagens", "lesoes", "eda")
    ]
    dif = checks(x, u, e)
    cfg = read(config)
    x[NEW] = classify(x.local_anatomico, cfg)
    de = (
        x.groupby(["local_anatomico", "regiao_corpo"] + NEW, dropna=False)
        .size()
        .reset_index(name="imagens")
    )
    aux = collapse(x)
    broad = u.merge(aux, on=K, validate="1:1")
    broad["grupo_fototipo"] = broad.fototipo.map(
        {1: "I-II", 2: "I-II", 3: "III-IV", 4: "III-IV", 5: "V-VI", 6: "V-VI"}
    )
    z = broad[broad.tipo_unidade.eq("lesao_documentada")].copy()
    check(len(z) == len(e) and len(broad) == len(u), "Perda de chaves")
    z = z[
        K
        + [
            "id_grupo",
            "modalidade",
            "particao",
            "confirmado_biopsia",
            "n_imagens",
            "maligno",
            "locais_fonte",
            "estado_local",
            "exposicao_solar_medida",
        ]
        + CORE
        + NEW
        + LOCAL
    ]
    for name in (B15, B16, B17, DIC, EV):
        (out / name).mkdir(parents=True)
    private = out / B15 / "base_limpa.parquet"
    z.to_parquet(private, index=False)
    pd.testing.assert_frame_equal(
        pd.read_parquet(private).convert_dtypes(), z.reset_index(drop=True).convert_dtypes()
    )
    csv(dif, out / B15 / "regra_notebook.csv")
    csv(de, out / B16 / "correspondencia.csv")
    for c in ["sexo", "idade"]:
        (out / B16 / (c + ".csv")).write_bytes((src / (c + ".csv")).read_bytes())
    csv(
        pd.DataFrame(
            {
                "campo": z.columns,
                "tipo_pandas": z.dtypes.astype(str).values,
                "ausentes": z.isna().sum().values,
                "distintos": z.nunique().values,
            }
        ),
        out / DIC / "campos.csv",
    )
    bases = sorted(x.base.unique())
    outrows = {}
    for level, t, fields in [
        ("documentadas", z, CORE + NEW),
        ("academicas", broad, CORE + NEW),
        ("complementares", z, LOCAL),
    ]:
        table = compare(t, fields)
        path = out / B17 / (level + ".csv")
        csv(table, path)
        back = pd.read_csv(path, dtype={"valor": str}, keep_default_na=False, na_values=[""])
        sql_check(t, fields, back)
        outrows[level] = len(back)
        if level == "documentadas":
            verify(
                back[back.fator.isin(CORE)],
                pd.read_csv(HERE / "referencia_257.csv", dtype={"valor": str}),
            )
        if level != "complementares":
            summary = totals(t, bases)
            if level == "academicas":
                pd.testing.assert_frame_equal(
                    summary.iloc[:, :5], pd.read_csv(HERE / "referencia_14.csv"), check_dtype=False
                )
            csv(summary, out / B17 / ("geral_" + level + ".csv"))
    info = {
        "versao": cfg["versao"],
        "criterio_sha256": sha(config),
        "imagens": len(x),
        "unidades": len(broad),
        "lesoes": len(z),
        "grafias_com_nulo": len(de),
        "regioes": int(de.regiao_15.nunique()),
        "local": z.estado_local.value_counts().to_dict(),
        "linhas_sql": outrows,
        "referencias_conferidas": [257, 14],
        "produtos_1_1": len(hashes),
    }
    info["hashes"] = {
        p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob("*")) if p.is_file()
    }
    (out / EV / "recibo.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--criterio", type=Path, default=HERE / "criterio.json")
    a = parser.parse_args()
    print(build(a.origem, a.destino, a.criterio))
