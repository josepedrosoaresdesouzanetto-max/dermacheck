import os
from pathlib import Path

import pandas as pd
import pytest

from dermacheck.multibase_acceptance import component_labels
from dermacheck.source import digest


def test_transitive_protection_including_third_lesion():
    pairs = [("c", "b"), ("a", "b"), ("b", "b")]
    assert component_labels(["d", "c", "b", "a"], pairs) == {"a": "a", "b": "a", "c": "a", "d": "d"}


@pytest.mark.real
def test_backlog_artifacts():
    run = Path(os.getenv("DERMACHECK_MULTI_OUT", "data/multibase/entrega-1.1"))
    reports = Path("reports/multibase")
    for name in [
        "perfil",
        "classes",
        "ausencias",
        "fatores",
        "questionario_pad",
        "idade",
        "sexo",
        "localizacao",
    ]:
        assert digest(run / (name + ".csv")) == digest(reports / (name + ".csv"))
    img = pd.read_parquet(run / "multibase_imagens.parquet")
    units = pd.read_parquet(run / "multibase_lesoes.parquet")
    # Cada célula do BI, inclusive categorias nulas, deve representar o mesmo conjunto no Parquet.
    bi = pd.read_csv(run / "multibase_bi.csv")
    cols = list(bi.columns[:-1])
    expected = units.value_counts(subset=cols, dropna=False).rename("n").reset_index()
    pd.testing.assert_frame_equal(
        expected.sort_values(cols).reset_index(drop=True).convert_dtypes(),
        bi.sort_values(cols).reset_index(drop=True).convert_dtypes(),
    )
    tables = reports / "estratos"
    factors = pd.read_csv(tables / "fatores_seis_fontes.csv")
    for (grain, field), rows in factors.groupby(["unidade", "campo"]):
        data = img if grain == "imagem" else units
        assert rows.groupby("base").n.sum().to_dict() == data.base.value_counts().to_dict()
        assert field in data
    pad = units[units.base.eq("pad_ufes20")]
    answers = pad[
        ["fuma", "bebe_alcool", "usa_agrotoxico", "historico_cancer_pele", "historico_cancer"]
    ].count(axis=1)
    for r in pd.read_csv(tables / "b14_cobertura.csv").itertuples():
        s = pad.loc[answers.eq(r.respostas_habitos), r.campo]
        assert (len(s), s.count(), s.isna().sum()) == (r.lesoes, r.preenchido, r.ausente)
    for r in pd.read_csv(tables / "b17_seis_fontes.csv").itertuples():
        s = units if r.base == "TOTAL" else units[units.base.eq(r.base)]
        if r.recorte == "biopsia":
            s = s[s.confirmado_biopsia.eq(True)]
        assert (len(s), s.maligno.count(), s.maligno.eq(True).sum()) == (
            r.unidades,
            r.alvos_conhecidos,
            r.malignas,
        )
