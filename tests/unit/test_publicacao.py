import hashlib
import importlib.util
import io
import json
import subprocess
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("guard", ROOT / "scripts/verificar_publicacao.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def reviewed(name, raw):
    return {name: hashlib.sha256(raw).hexdigest()}


@pytest.mark.parametrize(
    "name,raw",
    [
        ("private/agg.csv", b"x"),
        ("Data/temp.txt", b"x"),
        ("docs/.env.local", b"x"),
        ("copia/01_catalogo_imagens.csv", b"x"),
        ("amostras.parquet", b"x"),
        ("anexo.zip", b"x"),
        ("tabela.csv", b"base;id_paciente;n\nx;exemplo;1"),
        ("tabela.csv", "ID da lesão,Base".encode("utf-8-sig")),
        ("tabela.csv", b"idade,sexo,diagnostico\n1,a,b"),
        ("tabela.csv", b"origem\timage_id\nx\t123"),
        ("tabela.json", b'[{"linhas":[{"id_imagem":"abc"}]}]'),
        ("tabela.json", b"{"),
        ("teste.txt", b"PAT_" + b"98765_123"),
        ("tests/test_outra.py", b"ISIC_" + b"9988776"),
        ("exemplo.py", b"HAM_" + b"8877665"),
        ("texto.csv", b"\x00\x01"),
        ("config.py", b"ghp_" + b"a" * 36),
        ("config.json", json.dumps({"token": "x" * 16}).encode()),
        ("config.md", b"-----BEGIN " + b"PRIVATE KEY-----"),
    ],
)
def test_rejeita_material_restrito(name, raw):
    assert guard.check(name, raw, {})


@pytest.mark.parametrize("ext", ["pdf", "png", "docx", "pptx", "xlsx", "html", "ipynb", "svg"])
def test_mudanca_de_arquivo_exige_revisao(ext):
    name = f"docs/material.{ext}"
    assert guard.check(name, b"outra versao", reviewed(name, b"original"))


def test_permite_agregado_e_rejeita_notebook_com_linhas():
    assert guard.check("dados.csv", b"diagnostico,sexo,n\nx,b,17", {}) is None
    for output in [{"data": {"text/html": "<th>ID da lesão</th>"}}, {"text": ["id_paciente"]}]:
        nb = json.dumps({"cells": [{"outputs": [output]}]}).encode()
        assert "individual" in guard.check("x.ipynb", nb, reviewed("x.ipynb", nb))


def test_manifesto_da_entrega_corresponde_aos_arquivos():
    manifest = json.loads((ROOT / guard.MANIFEST).read_bytes())
    assert "notebooks/B18-B21.ipynb" in manifest
    for name in manifest:
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT) and path.suffix.lower() in guard.REVIEW
        assert guard.check(name, path.read_bytes(), manifest) is None


def workbook(member, payload):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/workbook.xml", '<workbook xmlns="urn:test"/>')
        z.writestr("xl/" + member, payload)
    return buf.getvalue()


@pytest.mark.parametrize(
    "member,payload",
    [
        ("pivotCache/p.xml", '<pivotCacheRecords xmlns="urn:test" count="501"/>'),
        ("pivotCache/p.xml", '<cacheField name="patient_id"/>'),
        ("worksheets/s.xml", '<sheet state="veryHidden"/>'),
        ("worksheets/s.xml", '<row hidden="1"/>'),
        ("externalLinks/out.xml", "<link/>"),
        ("vbaProject.bin", "x"),
        ("sharedStrings.xml", "<si><t>ID da lesão</t></si>"),
        ("other.xml", "<!DOCTYPE workbook><workbook/>"),
    ],
)
def test_bloqueia_conteudo_interno_mesmo_com_hash(member, payload):
    raw = workbook(member, payload)
    assert guard.check("x.xlsx", raw, reviewed("x.xlsx", raw))


def test_notebook_publicado_preserva_apenas_dimensoes_nas_previews():
    book = json.loads((ROOT / "notebooks/B18-B21.ipynb").read_bytes())
    for i in (3, 4, 5, 8, 14):
        cell = book["cells"][i - 1]
        assert "".join(cell["source"]).startswith('print(f"{len(')
        assert len(cell["outputs"]) == 1
        out = cell["outputs"][0]
        assert out["output_type"] == "stream"
        assert "".join(out["text"]).strip().endswith("colunas.")


def test_indice_independente_da_copia_e_log_sem_conteudo(tmp_path, monkeypatch, capsys):
    # Este repositório temporário não recebe commits nem comunica com remotos.
    monkeypatch.setattr(guard, "ROOT", tmp_path)
    for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY"):
        monkeypatch.delenv(key, raising=False)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    manifest = tmp_path / guard.MANIFEST
    manifest.parent.mkdir()
    manifest.write_text("{}")
    f = tmp_path / "pessoa.csv"
    f.write_text("id_paciente\nexemplo-confidencial")
    guard.git("add", "-f", "--", guard.MANIFEST, "pessoa.csv")
    f.write_text("base,n\nx,18")
    assert guard.run(False, False) == 0
    assert guard.run(True, False) == 1
    log = capsys.readouterr().out
    assert "exemplo-confidencial" not in log and f.name not in log
