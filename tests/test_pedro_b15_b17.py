"""Contrato exclusivo do repasse de Pedro. Dados reais só fora da CI."""

import importlib.util
import os
from pathlib import Path

import pandas as pd
import pytest

root = Path(__file__).resolve().parents[1] / "ENTREGA_FINAL_PEDRO_B15_B16_B17"
path = root / "07_Documentacao_Tecnica" / "pedro.py"
spec = importlib.util.spec_from_file_location("pedro", path)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
cfg = p.read(p.HERE / "criterio.json")


@pytest.mark.parametrize(
    "raw,region,solar",
    [
        (" FOREARM ", "antebraco", "nao"),
        ("EAR", "face_orelha", "sim"),
        ("head/neck", "cabeca_pescoco_amplo", "sim"),
        ("hand", "mao", None),
        ("palms/soles", "acral", "nao"),
        ("unknown", None, None),
        (None, None, None),
        ("Trunk", "tronco_outros", "nao"),
    ],
)
def test_mapa(raw, region, solar):
    row = p.classify(pd.Series([raw]), cfg).iloc[0]
    assert row.iloc[0] == region and row.iloc[1] == solar


def test_regra_nova():
    with pytest.raises(ValueError, match="Local novo"):
        p.classify(pd.Series(["rear"]), cfg)
    with pytest.raises(ValueError, match="desconhecido"):
        p.classify(pd.Series(["unknown"]), dict(cfg, sensibilidade={"unknown": "sim"}))


def test_sensibilidade():
    a = p.classify(pd.Series(["FOREARM", "ear"]), cfg)
    assert a.solar_alternativo.tolist() == ["sim", "sim"]
    assert a.regiao_exposta_ao_sol.tolist() == ["nao", "sim"]


def test_faixas():
    x = p.age(pd.Series([0, None, 29, 30, 44, 45, 59, 60, 74, 75]))
    assert x.iloc[:2].isna().all()
    assert x.tolist()[2:] == ["<30", "30-44", "30-44", "45-59", "45-59", "60-74", "60-74", "75+"]


def test_vistas():
    x = pd.DataFrame(
        {
            "base": ["a", "a", "b"],
            "unidade_id": ["1"] * 3,
            "id_grupo": ["p"] * 3,
            "local_anatomico": ["head/neck", "back", "ear"],
            "modalidade": ["a", "b", "b"],
            **dict.fromkeys(p.OTHER, None),
        }
    )
    x[p.NEW] = p.classify(x.local_anatomico, cfg)
    z = p.collapse(x)
    assert len(z) == 2 and z.modalidade.tolist() == ["a|b", "b"]
    assert z.exposicao_solar_medida.isna().all()
    assert z.loc[0, p.NEW].isna().all() and z.loc[1, "regiao_exposta_ao_sol"] == "sim"


def test_filtros():
    z = pd.DataFrame(
        {
            "base": ["a"] * 3,
            "maligno": [True, None, False],
            "confirmado_biopsia": [False, None, True],
            "campo": ["x", "x", None],
        }
    )
    t = p.compare(z, ["campo"])
    p.sql_check(z, ["campo"], t)
    assert pd.api.types.is_integer_dtype(t.positivas)
    assert set(t[t.recorte.eq("biopsia")].positivas) == {0}
    assert set(t[t.valor.eq("x")].percentual) == {100}
    assert p.totals(z, ["inexistente"]).iloc[0].isna().percentual


def test_protege_destino(tmp_path):
    with pytest.raises(ValueError, match="novo"):
        p.build(tmp_path, tmp_path)


def test_rejeita_entrada(tmp_path):
    (tmp_path / "multibase_manifest.json").write_text('{"produtos":{}}')
    with pytest.raises(ValueError, match="Manifesto"):
        p.build(tmp_path, tmp_path / "new")


def test_publicados():
    for name, digest in p.read(root / p.EV / "recibo.json")["hashes"].items():
        if name not in [p.B15 + "/base_limpa.parquet", p.B17 + "/complementares.csv"]:
            assert p.sha(root / name) == digest
    assert not (root / p.B15 / "base_limpa.parquet").exists()


@pytest.mark.real
def test_replica_pedro(tmp_path):
    info = p.build(os.environ["DERMACHECK_MULTI_OUT"], tmp_path / "run")
    assert info == p.read(root / p.EV / "recibo.json")
    assert info["regioes"] == 15 and info["lesoes"] == 19874
    assert info["local"]["divergente"] == 4
