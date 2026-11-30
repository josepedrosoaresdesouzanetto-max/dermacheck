import json
import os
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from dermacheck import multibase as mb
from dermacheck.source import digest


@pytest.mark.parametrize("ids", [["x", "x"], ["x", None]])
def test_duplicate_or_missing_ids(ids):
    with pytest.raises(ValueError, match="Chave"):
        mb.unique(pd.DataFrame({"base": ["a", "a"], "id": ids}), ["base", "id"])


def test_cross_source_ids():
    mb.unique(pd.DataFrame({"base": ["a", "b"], "id": ["x", "x"]}), ["base", "id"])


def test_checked_inventory(tmp_path, monkeypatch):
    root = tmp_path / "package"
    root.mkdir()
    path = root / "table.csv"
    path.write_text("id\n1\n", encoding="utf-8")
    archive = tmp_path / "export.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.write(path, "DermaCheck_FAP/table.csv")
    monkeypatch.setattr(mb, "ZIP_SHA", digest(archive))
    assert mb.inventory(root, archive)["table.csv"]["rows"] == 1
    path.write_text("id\n2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Original"):
        mb.inventory(root, archive)


def test_conflict_and_null_consensus():
    d = pd.DataFrame(
        {
            "base": ["a", "a", "b"],
            "unidade_id": ["x"] * 3,
            "idade_valida": [58, 60, 50],
            "maligno": [True, False, False],
            "diagnostico": ["mel", "nv", "nv"],
        }
    )
    for col in [
        "tipo_unidade",
        "id_paciente",
        "particao",
        "confirmado_biopsia",
        *mb.FACTORS,
        *mb.HABITS,
    ]:
        if col not in d:
            d[col] = None
    d["sexo_pad"] = ["feminino", None, None]
    result, conflicts = mb.collapse(d)
    assert result.n_imagens.tolist() == [2, 1]
    assert pd.isna(result.maligno.iloc[0]) and pd.isna(result.idade_valida.iloc[0])
    assert result.sexo_pad.iloc[0] == "feminino"
    assert set(conflicts.iloc[:, 2]) == {"idade_valida", "maligno", "diagnostico"}


@pytest.mark.real
def test_multibase_release():
    path = Path(os.getenv("DERMACHECK_MULTI_OUT", "data/multibase/entrega-1.1"))
    manifest = json.loads((path / "multibase_manifest.json").read_text(encoding="utf-8"))
    for name, sha in manifest["produtos"].items():
        assert digest(path / name) == sha
    image = pd.read_parquet(path / "multibase_imagens.parquet")
    units = pd.read_parquet(path / "multibase_lesoes.parquet")
    ml = pd.read_parquet(path / "multibase_ml_metadata.parquet")
    assert set(image.diagnostico) == set(mb.TARGET)
    assert image.diagnostico.map(mb.TARGET).equals(image.maligno)
    assert image.groupby(mb.GROUP).size().to_dict() == units.set_index(mb.GROUP).n_imagens.to_dict()
    assert not set(ml) & {
        "diagnostico",
        "tipo_confirmacao",
        "confirmado_biopsia",
        "prod_score_malignidade",
    }
    assert ml.groupby(["base", "grupo_ml"]).particao_ml.nunique().max() == 1
    assert len(ml) == manifest["lesoes_documentadas"]
    assert pd.read_csv(path / "multibase_bi.csv").n.sum() == len(units)
