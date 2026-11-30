import json
from pathlib import Path

import pandas as pd
import pytest

from dermacheck import multibase as mb
from dermacheck import multibase_strata as strata
from dermacheck.multibase_review import PRODUCTS, review
from dermacheck.source import digest


@pytest.fixture
def catalog(tmp_path):
    files = json.loads(Path("reports/multibase/inventario.json").read_text(encoding="utf8"))
    for name in ["00_base_unica.csv", "01_catalogo_imagens.csv"]:
        columns = files["originais"]["02_dados/" + name]["columns"]
        values = dict.fromkeys(columns)
        values.update(
            base="ham10000",
            id_grupo="g",
            diagnostico="nv",
            maligno=False,
            modalidade="dermatoscopia",
            particao="treino",
        )
        pd.DataFrame([dict(values, id_imagem=k) for k in ["a", "b"]]).to_csv(
            tmp_path / name, index=False
        )
    return tmp_path


@pytest.mark.parametrize(
    "field,value,expected",
    [
        ("particao", "reservado", "Partição"),
        ("particao", None, "Partição"),
        ("diagnostico", "novo", "Alvo"),
        ("modalidade", "nova", "Modalidade"),
        ("base", "nova", "Fonte"),
        ("id_imagem", "  ", "Chave"),
        ("id_imagem", "b", "Chave"),
        ("id_grupo", " ", "Grupo"),
        ("inesperada", 1, "Colunas"),
    ],
)
def test_invalid_catalog(catalog, field, value, expected):
    for path in catalog.glob("*.csv"):
        frame = pd.read_csv(path)
        frame.loc[0, field] = value
        frame.to_csv(path, index=False)
    with pytest.raises(ValueError, match=expected):
        mb.image_table(catalog)


def test_malformed_input(catalog):
    path = catalog / "00_base_unica.csv"
    with path.open("a", encoding="utf8") as stream:
        stream.write('"truncado')
    with pytest.raises(pd.errors.ParserError):
        mb.image_table(catalog)
    path.unlink()
    with pytest.raises(FileNotFoundError):
        mb.image_table(catalog)


def test_missing_catalog_column(catalog):
    for p in catalog.glob("*.csv"):
        pd.read_csv(p).drop(columns="modalidade").to_csv(p, index=False)
    with pytest.raises(ValueError, match="Colunas"):
        mb.image_table(catalog)


def test_diagnostic_names():
    images = pd.DataFrame({"diagnostico": ["nv", "nv"], "diagnostico_nome": ["Nevo", "Nevo"]})
    units = pd.DataFrame(
        {"diagnostico": ["nv", "nv", None], "diagnostico_nome": ["Nevo", None, None]}
    )
    mb.complete_names(images, units)
    assert units.diagnostico_nome.iloc[:2].tolist() == ["Nevo", "Nevo"]
    assert pd.isna(units.diagnostico_nome.iloc[2])
    images.loc[1, "diagnostico_nome"] = "Outro"
    with pytest.raises(ValueError):
        mb.complete_names(images, units)


def test_strata_failure(tmp_path, monkeypatch):
    out = tmp_path / "publicado"
    frame = pd.DataFrame(
        [
            {k: "x" for k in ["base", "tipo_unidade", "diagnostico", *mb.FACTORS]}
            | {"confirmado_biopsia": True, "maligno": False}
        ]
    )
    monkeypatch.setattr(pd, "read_parquet", lambda _: frame)
    original = strata.write_csv

    def interrupted(data, path):
        if path.name == "b17_seis_fontes.csv":
            raise OSError("interrompido")
        original(data, path)

    monkeypatch.setattr(strata, "write_csv", interrupted)
    with pytest.raises(OSError, match="interrompido"):
        strata.tables(tmp_path, out)
    assert not out.exists()
    out.mkdir()
    (out / "anterior").touch()
    with pytest.raises(FileExistsError):
        strata.tables(tmp_path, out)
    assert list(out.iterdir()) == [out / "anterior"]


def test_incomplete_manifest(tmp_path):
    (tmp_path / "multibase_manifest.json").write_text(
        json.dumps({"produtos": {}, "originais": {}}), encoding="utf8"
    )
    with pytest.raises(ValueError, match="Inventário"):
        review(tmp_path, tmp_path)


def test_tampered_export(tmp_path):
    for name in PRODUCTS:
        (tmp_path / name).touch()
    inventory = {name: digest(tmp_path / name) for name in PRODUCTS}
    (tmp_path / "multibase_manifest.json").write_text(
        json.dumps({"produtos": inventory, "originais": {}}), encoding="utf8"
    )
    (tmp_path / "sexo.csv").write_text("alterado", encoding="utf8")
    with pytest.raises(ValueError, match="Produto alterado sexo.csv"):
        review(tmp_path, tmp_path)
