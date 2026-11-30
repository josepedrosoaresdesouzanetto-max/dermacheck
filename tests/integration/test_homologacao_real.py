"""Reconciliação independente da entrega 1.1, usando dados distribuídos e SQL."""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from openpyxl import load_workbook

pytestmark = pytest.mark.real
GROUP = ["base", "unidade_id"]


@pytest.fixture(scope="module")
def release():
    return Path(os.getenv("DERMACHECK_MULTI_OUT", "data/multibase/entrega-1.1"))


def agree(left, right, keys):
    def ordered(frame):
        result = frame.sort_values(keys).reset_index(drop=True)
        # SQL e Arrow representam o mesmo nulo por sentinelas diferentes.
        return result.astype(object).where(result.notna(), None)

    pd.testing.assert_frame_equal(ordered(left), ordered(right[left.columns]), check_dtype=False)


def test_source_to_unit(release):
    manifest = json.loads((release / "multibase_manifest.json").read_text(encoding="utf8"))
    folder = Path(manifest["raiz"]) / "02_dados"
    raw = pd.read_csv(folder / "00_base_unica.csv", low_memory=False)
    units = pd.read_parquet(release / "multibase_lesoes.parquet")
    age = raw.idade.where(raw.idade > 0)
    bands = pd.cut(
        age,
        [-float("inf"), 30, 45, 60, 75, float("inf")],
        right=False,
        labels=["<30", "30-44", "45-59", "60-74", "75+"],
    )
    pd.testing.assert_series_equal(
        bands.astype("string"), raw.faixa_etaria.astype("string"), check_names=False
    )
    details = pd.read_csv(folder / "06_base_caracteristicas_lesao.csv").rename(
        columns={"id_lesao": "unidade_id"}
    )
    pad = pd.read_csv(folder / "originais/PAD-UFES-20_metadata.csv")
    raw["unidade_id"] = raw.id_grupo
    mask = raw.base.eq("pad_ufes20")
    mapping = (pad.patient_id + "_" + pad.lesion_id.astype(str)).set_axis(
        pad.img_id.str.removesuffix(".png")
    )
    raw.loc[mask, "unidade_id"] = raw.loc[mask, "id_imagem"].map(mapping)
    assert raw.unidade_id.notna().all()
    raw["id_paciente"] = raw.id_grupo.where(mask)
    groups = raw.groupby(GROUP)
    fields = [
        "particao",
        "diagnostico",
        "diagnostico_nome",
        "maligno",
        "id_paciente",
        "confirmado_biopsia",
        "idade_valida",
        "sexo_pad",
        "faixa_etaria",
        "regiao_corpo",
        "fototipo",
        "fuma",
        "bebe_alcool",
        "usa_agrotoxico",
        "historico_cancer",
        "historico_cancer_pele",
    ]
    with sqlite3.connect(":memory:") as db:
        raw.to_sql("origem", db, index=False)
        consensus = ", ".join(
            f"CASE WHEN COUNT(DISTINCT {c})=1 THEN MIN({c}) END AS {c}" for c in fields
        )
        expected = pd.read_sql_query(
            f"SELECT base, unidade_id, COUNT(*) AS n_imagens, {consensus} "
            "FROM origem GROUP BY base, unidade_id",
            db,
        )
    agree(expected, units, GROUP)
    supplementary = [c for c in units if c in details and c not in fields + GROUP + ["n_imagens"]]
    expected = units[GROUP].merge(
        details[GROUP + supplementary], on=GROUP, how="left", validate="one_to_one"
    )
    agree(expected, units, GROUP)
    counts = groups[fields].nunique().stack()
    conflicts = counts[counts.gt(1)].rename("valores_distintos").reset_index()
    # A divergência de nome longo é inteiramente determinada pela classe.
    conflicts = conflicts.loc[conflicts.level_2.ne("diagnostico_nome")]
    agree(conflicts, pd.read_csv(release / "conflitos.csv"), GROUP + ["level_2"])
    outside = details.merge(units[GROUP], on=GROUP, how="left", indicator=True)
    agree(
        outside.loc[outside._merge.eq("left_only")].astype({"_merge": str}),
        pd.read_csv(release / "caracteristicas_fora_catalogo.csv"),
        GROUP,
    )
    observed = pd.read_parquet(release / "multibase_imagens.parquet").set_index(
        ["base", "id_imagem"]
    )
    types = pd.Series("lesao_documentada", index=raw.index)
    types[raw.base.eq("fitzpatrick17k")] = "grupo_quase_duplicatas"
    anchored = raw.id_imagem.eq(raw.id_grupo)
    proxy = anchored.groupby([raw.base, raw.unidade_id]).transform("any")
    types[raw.base.eq("isic2019") & proxy] = "identificador_imagem_como_grupo"
    reconstructed = raw.assign(tipo_unidade=types).set_index(["base", "id_imagem"])
    agree(reconstructed.reset_index(), observed.reset_index(), ["base", "id_imagem"])
    expected_eda = units.merge(
        reconstructed.reset_index()
        .loc[types.to_numpy() == "lesao_documentada", GROUP]
        .drop_duplicates(),
        on=GROUP,
        validate="one_to_one",
    )
    agree(expected_eda, pd.read_parquet(release / "multibase_eda.parquet"), GROUP)


def test_distribution_cells(release):
    img = pd.read_parquet(release / "multibase_imagens.parquet")
    eda = pd.read_parquet(release / "multibase_eda.parquet")
    for name in [
        "classes",
        "idade",
        "sexo",
        "localizacao",
        "multibase_bi",
        "questionario_pad",
        "comparacao_origens",
    ]:
        saved = pd.read_csv(release / (name + ".csv"))
        frame = img
        if name == "multibase_bi":
            frame = pd.read_parquet(release / "multibase_lesoes.parquet")
        if name == "questionario_pad":
            frame = eda.loc[eda.base.eq("pad_ufes20")].copy()
            frame["respostas_habitos"] = frame[
                [
                    "fuma",
                    "bebe_alcool",
                    "usa_agrotoxico",
                    "historico_cancer_pele",
                    "historico_cancer",
                ]
            ].count(axis=1)
        if name == "comparacao_origens":
            samples = pd.concat(
                [
                    eda.assign(recorte="todas"),
                    eda.loc[eda.confirmado_biopsia.eq(True)].assign(recorte="biopsia"),
                ]
            )
            frame = pd.concat([samples, samples.assign(base="TOTAL")])
        keys = saved.columns.drop("n").tolist()
        freq = frame.value_counts(subset=keys, dropna=False).rename("n").reset_index()
        agree(freq, saved, keys)
    factors = pd.read_csv(release / "fatores.csv", dtype={"valor": "string"})
    for field, cells in factors.groupby("fator"):
        freq = (
            eda.assign(valor=eda[field].astype("string"))
            .value_counts(subset=["base", "valor"], dropna=False)
            .rename("n")
            .reset_index()
        )
        agree(freq, cells, ["base", "valor"])
    missing = pd.read_csv(release / "ausencias.csv").set_index(["base", "diagnostico", "coluna"])
    expected = []
    for (base, dx), chunk in img.groupby(["base", "diagnostico"]):
        for c in img:
            unknown = (
                chunk[c]
                .astype("string")
                .str.strip()
                .str.lower()
                .isin(["", "unk", "unknown", "desconhecido"])
            )
            expected.append((base, dx, c, len(chunk), chunk[c].isna().sum(), unknown.sum()))
    agree(
        pd.DataFrame(expected, columns=missing.reset_index().columns),
        missing.reset_index(),
        ["base", "diagnostico", "coluna"],
    )
    schema = pd.read_csv("reports/multibase/esquemas.csv")
    for product, fields in schema.groupby("produto"):
        actual = pq.read_schema(release / (product + ".parquet"))
        assert [(f.name, str(f.type)) for f in actual] == list(zip(fields.campo, fields.tipo_arrow))


def test_allowed_partitions(release):
    ml = pd.read_parquet(release / "multibase_ml_metadata.parquet")
    safe = ml.particao_ml.isin(["treino", "validacao", "teste"])
    assert ml.grupo_ml.notna().all()
    expected = ml.groupby(["base", "grupo_ml"]).particao.transform("nunique").eq(1)
    assert safe.equals(expected)
    assert ml.loc[~safe, "particao_ml"].isna().all()
    assert ml.loc[safe, "particao"].equals(ml.loc[safe, "particao_ml"])
    pad = ml.loc[ml.base.eq("pad_ufes20")]
    assert pad.grupo_ml.equals(pad.unidade_id.str.rsplit("_", n=1).str[0])


def test_workbook_source_disagreements(release):
    manifest = json.loads((release / "multibase_manifest.json").read_text(encoding="utf8"))
    folder = Path(manifest["raiz"]) / "02_dados"
    book = load_workbook(folder / "00_base_unica.xlsx", read_only=True, data_only=True)
    try:
        rows = iter(book.active.values)
        columns = next(rows)
        workbook = pd.DataFrame.from_records(rows, columns=columns)
    finally:
        book.close()
    keys = ["base", "id_imagem"]
    csv = pd.read_csv(folder / "00_base_unica.csv", low_memory=False).set_index(
        keys, verify_integrity=True
    )
    workbook = workbook.set_index(keys, verify_integrity=True)
    assert set(workbook.index) == set(csv.index) and list(workbook) == list(csv)
    workbook = workbook.loc[csv.index]
    differences = {}
    for col in csv:
        left, right = workbook[col], csv[col]
        equal = left.eq(right) | (left.isna() & right.isna())
        if pd.api.types.is_numeric_dtype(right):
            numeric = pd.to_numeric(left, errors="coerce")
            equal = np.isclose(numeric, right, atol=1e-12, rtol=1e-12, equal_nan=True) & (
                left.isna() == right.isna()
            )
        if not equal.all():
            differences[col] = int((~equal).sum())
            if col.startswith("diametro"):
                assert left[~equal].map(lambda x: isinstance(x, datetime)).all()
                assert right[~equal].eq(1.2).all()
    assert differences == {
        "diametro_1_mm": 1,
        "diametro_2_mm": 1,
        "prod_score_malignidade": 5629,
        "v8_score_malignidade": 6787,
    }
    exported = pd.read_parquet(release / "multibase_imagens.parquet").set_index(keys)
    agree(csv.reset_index(), exported.reset_index(), keys)


def test_backlog_annexes(release):
    reports = Path("reports/multibase/homologacao_cartoes")
    manifest = json.loads((release / "multibase_manifest.json").read_text(encoding="utf8"))
    folder = Path(manifest["raiz"]) / "02_dados"
    missing = pd.read_csv(reports / "b12_ausencias.csv").set_index("campo")
    for name, rows in missing.groupby("arquivo"):
        source = pd.read_csv(folder / name, low_memory=False)
        assert rows.nulos.to_dict() == source.isna().sum().to_dict()
        assert rows.linhas.eq(len(source)).all()
    img = pd.read_parquet(release / "multibase_imagens.parquet")
    units = pd.read_parquet(release / "multibase_lesoes.parquet")
    for row in pd.read_csv(reports / "b11_graos.csv").itertuples():
        u, i = units[units.base.eq(row.base)], img[img.base.eq(row.base)]
        assert (
            len(i),
            i.maligno.sum(),
            len(u),
            u.n_imagens.max(),
            u.maligno.count(),
            u.maligno.sum(),
        ) == (
            row.imagens,
            row.positivas_imagem,
            row.unidades,
            row.max_imagens,
            row.alvos_conhecidos,
            row.positivas_unidade,
        )
        assert row.media_imagens == pytest.approx(len(i) / len(u))
    eda = pd.read_parquet(release / "multibase_eda.parquet")
    saved = pd.read_csv(reports / "b17_fatores_eda.csv", dtype={"valor": "string"})
    assert not saved.duplicated(["recorte", "base", "fator", "valor"]).any()
    assert set(saved.fator) == {
        "faixa_etaria",
        "sexo_pad",
        "regiao_corpo",
        "fototipo",
        "fuma",
        "bebe_alcool",
        "usa_agrotoxico",
        "historico_cancer_pele",
        "historico_cancer",
    }
    for (field, cut), rows in saved.groupby(["fator", "recorte"]):
        sample = eda if cut == "todas" else eda[eda.confirmado_biopsia.eq(True)]
        assert rows.unidades.sum() == 2 * len(sample)
        for row in rows.itertuples():
            part = sample if row.base == "TOTAL" else sample[sample.base.eq(row.base)]
            values = part[field]
            if field not in ["sexo_pad", "faixa_etaria", "regiao_corpo"]:
                values = pd.to_numeric(values).astype("Float64")
                subset = values.isna() if pd.isna(row.valor) else values.eq(float(row.valor))
            else:
                subset = values.isna() if pd.isna(row.valor) else values.eq(row.valor)
            y = part.loc[subset, "maligno"]
            assert (row.unidades, row.alvos_conhecidos, row.positivas) == (
                len(y),
                y.count(),
                y.sum(),
            )
            assert row.percentual == pytest.approx(100 * y.mean())
