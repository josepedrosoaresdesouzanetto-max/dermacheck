"""Verificação independente sem importar pedro.py. Uso com originais autorizados."""

import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

d, run, orig = map(Path, sys.argv[1:])
code = Path(__file__).resolve().parent


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


manifest = read(d / "multibase_manifest.json")
for f, info in manifest["originais"].items():
    assert digest(orig / f) == info["sha256"]
for f, h in read(code / "entrada.json").items():
    assert digest(d / f) == h
print("originais", len(manifest["originais"]), "produtos", len(manifest["produtos"]))
receipt = read(run / "06_Evidencias_e_Testes/recibo.json")
for f, h in receipt["hashes"].items():
    assert digest(run / f) == h
assert digest(code / "criterio.json") == receipt["criterio_sha256"]
raw = pd.read_csv(orig / "02_dados/00_base_unica.csv", low_memory=False)
ids = raw.id_grupo.copy()
pad = raw.base.eq("pad_ufes20")
ids.loc[pad] = raw.loc[pad, "id_imagem"].str.rsplit("_", n=1).str[0]
raw["unidade_id"] = ids
key = ["base", "unidade_id"]
x = raw.drop_duplicates("unidade_id").set_index(key)
u = pd.read_parquet(d / "multibase_lesoes.parquet").set_index(key)
z = pd.read_parquet(run / "02_B15_Base_Analitica/base_limpa.parquet").set_index(key)
assert x.index.is_unique and u.index.is_unique and z.index.is_unique
assert set(x.index) == set(u.index)
conservative = ~(
    raw.base.eq("fitzpatrick17k") | (raw.base.eq("isic2019") & raw.id_imagem.eq(raw.id_grupo))
)
assert set(z.index) == set(raw[conservative].set_index(key).index)
print(
    "primeira",
    len(x),
    x.maligno.sum(),
    "ampla",
    len(u),
    u.maligno.count(),
    u.maligno.sum(),
    "documentada",
    len(z),
    z.maligno.sum(),
)
assert z.exposicao_solar_medida.isna().all()
assert z.maligno.equals(x.loc[z.index, "maligno"].astype(bool))
assert z.particao.equals(x.loc[z.index, "particao"])
assert z.id_grupo.equals(x.loc[z.index, "id_grupo"])
rules = read(code / "criterio.json")
for i, c in enumerate(["regiao_15", "regiao_exposta_ao_sol", "solar_alternativo"]):
    a = raw.local_anatomico.fillna("").str.lower()
    raw[c] = [
        rules["sensibilidade"].get(j, rules["mapa"][j][1]) if i == 2 else rules["mapa"][j][i]
        for j in a
    ]
    val = raw.groupby(key)[c].agg(lambda s: tuple(set(s.dropna())))
    u[c] = val.map(lambda s: s[0] if len(s) == 1 else None)
    if i:
        u.loc[u.regiao_15.isna(), c] = None
    assert z[c].fillna("?").equals(u.loc[z.index, c].fillna("?"))
print("regioes", z.regiao_15.nunique(), "solar ausente", z.regiao_exposta_ao_sol.isna().sum())
folder = run / "04_B17_Analises_Comparativas"
for label, data in [("academicas", u), ("documentadas", z), ("complementares", z)]:
    data = data.reset_index()
    with (folder / (label + ".csv")).open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    count = Counter()
    for row in rows:
        k = row["fator"]
        group = data if row["base"] == "TOTAL" else data[data.base.eq(row["base"])]
        if row["recorte"] == "biopsia":
            group = group[group.confirmado_biopsia.eq(True)]
        v = row["valor"]
        sel = (
            group[k].isna()
            if not v
            else group[k].eq(float(v) if v.endswith(".0") or v.replace(".", "", 1).isdigit() else v)
        )
        y = group.loc[sel, "maligno"]
        n = int(row["unidades"])
        assert (n, int(row["alvos_conhecidos"]), int(row["positivas"])) == (
            len(y),
            y.count(),
            y.eq(True).sum(),
        )
        assert (
            abs(float(row["percentual"]) - 100 * y.eq(True).sum() / y.count()) < 1e-10
            if y.count()
            else row["percentual"] == ""
        )
        count[k, row["recorte"], row["base"]] += n
    for k in {r["fator"] for r in rows}:
        for rec, a in [("todas", data), ("biopsia", data[data.confirmado_biopsia.eq(True)])]:
            for b, n in dict(a.base.value_counts(), TOTAL=len(a)).items():
                assert count[k, rec, b] == n
    if label != "complementares":
        for row in pd.read_csv(folder / ("geral_" + label + ".csv")).itertuples():
            q = data if row.base == "TOTAL" else data[data.base.eq(row.base)]
            if row.recorte == "biopsia":
                q = q[q.confirmado_biopsia.eq(True)]
            assert (len(q), q.maligno.count(), q.maligno.eq(True).sum()) == (
                row.unidades,
                row.alvos_conhecidos,
                row.malignas,
            )
            assert (
                abs(row.percentual - q.maligno.mean() * 100) < 1e-10
                if row.alvos_conhecidos
                else pd.isna(row.percentual)
            )
    print(label, len(rows), "linhas conferidas")
print("OK")
