"""Examina a árvore de trabalho ou o índice do Git sem enviar dados a terceiros."""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".github/arquivos-revisao.json"
MAX_SIZE = 8 * 1024 * 1024
PRIVATE = {
    "data",
    "02_dados",
    "03_planilhas_excel",
    "05_planilhas_formatadas",
    "private",
    "dermacheck_fap",
}
ORIGINAL = re.compile(
    r"^(?:00_base_unica|01_catalogo_imagens|02_predicoes_teste|06_base_caracteristicas_lesao"
    r"|01_fatores_cancer_por_lesao|02_desempenho_do_modelo|03_base_completa_por_imagem"
    r"|04_caracteristicas_da_lesao)\.",
    re.IGNORECASE,
)
REVIEW = {".xlsx", ".docx", ".pptx", ".pdf", ".png", ".html", ".svg", ".ipynb"}
TEXT = {".py", ".md", ".txt", ".csv", ".json", ".toml", ".yml", ".yaml", ".log", ".sh"}
CONFIG = {
    ".gitignore",
    ".gitattributes",
    ".env.example",
    ".github/CODEOWNERS",
    ".githooks/pre-commit",
}
SECRET_PATTERN = re.compile(
    r"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"
    r"|gh[pousr]_[A-Za-z0-9]{35,}|github_pat_\w{70,}|AKIA[A-Z0-9]{16}"
    r"|(?:^|[^\w])sk-[A-Za-z0-9_-]{35,}"
    r"|(?i:https?://[^/\s:@]+:[^/\s@]+@)"
    r"""|(?im:(?:^|[{,])\s*["']?(?:password|senha|api[_-]?key|access[_-]?token|secret|token)["']?\s*[:=]\s*["']?[^\s"'{}$]{8,})"""
)
IDENTIFIER = re.compile(r"\b(?:PAT_\d+(?:_\d+)*|ISIC_\d{5,}|HAM_\d{5,})\b", re.IGNORECASE)
FIELDS = {
    "id_lesao",
    "id_da_lesao",
    "id_grupo",
    "id_imagem",
    "id_paciente",
    "id_do_paciente",
    "paciente_id",
    "unidade_id",
    "image_id",
    "patient_id",
    "lesion_id",
    "grupo_ml",
    "cpf",
    "email",
    "telefone",
    "nome_paciente",
    "data_nascimento",
}


def normalize(field):
    plain = unicodedata.normalize("NFKD", field.casefold()).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "_", plain).strip("_")


def sensitive(fields):
    keys = set(map(normalize, fields))
    if keys & FIELDS:
        return True
    clinical = {"diagnostico", "diagnostico_nome", "maligno", "cancer_maligno"}
    demographics = {"idade", "idade_anos", "sexo", "fototipo", "local_anatomico"}
    counts = {"n", "total", "unidades", "imagens", "lesoes", "quantidade"}
    return bool(keys & clinical and keys & demographics and not keys & counts)


def inspect_json(obj):
    if isinstance(obj, dict):
        return sensitive(obj) or any(inspect_json(v) for v in obj.values())
    return isinstance(obj, list) and any(inspect_json(v) for v in obj)


def inspect_csv(text):
    for sep in (",", ";", "\t", "|"):
        for row in csv.reader(io.StringIO(text), delimiter=sep):
            if sensitive(row):
                return True
            if len(row) > 1:
                break
    return False


def inspect_workbook(raw):
    """Apenas planilhas agregadas de pequeno porte. Nunca extrair anexos ou avaliar fórmulas."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as package:
            members = package.infolist()
            paths = {m.filename.lower() for m in members}
            if (
                len(paths) != len(members)
                or "xl/workbook.xml" not in paths
                or len(members) > 512
                or sum(m.file_size for m in members) > 16 * 1024**2
            ):
                return "estrutura ou tamanho de planilha fora da política"
            for member in members:
                name = member.filename.lower()
                if not name.endswith((".xml", ".rels")) or name.startswith(
                    ("xl/externallinks/", "xl/connections", "xl/embeddings/", "xl/model/")
                ):
                    return "anexo ou conexão na planilha"
                xml = package.read(member).decode("utf-8-sig")
                if "<!DOCTYPE" in xml or "<!ENTITY" in xml:
                    return "declaração XML não permitida"
                doc = ET.fromstring(xml)
                for node in doc.iter():
                    if node.get("state") in {"hidden", "veryHidden"} or node.get("hidden") in {
                        "1",
                        "true",
                    }:
                        return "conteúdo oculto na planilha"
                    if node.get("TargetMode") == "External":
                        return "conexão externa na planilha"
                    if node.tag.endswith("}pivotCacheRecords") and (
                        len(node) > 500 or int(node.get("count", "0")) > 500
                    ):
                        return "cache de tabela dinâmica acima do limite"
                    if node.tag.endswith("}sheetData") and len(node) > 500:
                        return "planilha acima do limite de linhas"
                    for value in (node.text, node.get("name")):
                        if value and (
                            normalize(value) in FIELDS
                            or IDENTIFIER.search(value)
                            or SECRET_PATTERN.search(value)
                        ):
                            return "campo restrito na planilha"
    except (ValueError, ET.ParseError, zipfile.BadZipFile, RuntimeError, OSError):
        return "planilha inválida ou não inspecionável"
    return None


def check(name, raw, manifest):
    path = PurePosixPath(name)
    ext = path.suffix.lower()
    if (
        ORIGINAL.match(path.name)
        or PRIVATE.intersection(name.casefold().split("/"))
        or (path.name.lower().startswith(".env") and name != ".env.example")
    ):
        return "caminho reservado"
    if len(raw) > MAX_SIZE:
        return "tamanho acima do limite"
    if ext not in TEXT | REVIEW and name not in CONFIG:
        return "formato sem política de publicação"
    if ext in REVIEW and manifest.get(name) != hashlib.sha256(raw).hexdigest():
        return "arquivo novo ou modificado exige revisão de conteúdo"
    if ext == ".xlsx":
        return inspect_workbook(raw)
    if ext in REVIEW - {".ipynb", ".html", ".svg"}:
        return None
    try:
        text = raw.decode("utf-8-sig")
        if "\0" in text:
            return "conteúdo binário inesperado"
        if ext == ".ipynb":
            book = json.loads(text)
            if not isinstance(book["cells"], list):
                return "notebook inválido"
            for cell in book["cells"]:
                for output in cell.get("outputs", []):
                    data = output.get("data", {})
                    data.pop("image/png", None)
                    data.pop("image/jpeg", None)
                    # A listagem simples de nomes das colunas não contém registros.
                    shown = json.dumps(data, ensure_ascii=False)
                    if "text" in output:
                        stream = "".join(output["text"])
                        # O notebook lista o dicionário como uma coluna numerada por linha.
                        shown += re.sub(r"(?im)^\d+: ID da lesão\s*$", "", stream)
                    if re.search(
                        r"ID da lesão|id_paciente|id_imagem|id_lesao|patient_id|lesion_id",
                        shown,
                        re.IGNORECASE,
                    ):
                        return "saída individual no notebook"
            text = json.dumps(book, ensure_ascii=False)
        if SECRET_PATTERN.search(text):
            return "possível credencial"
        if ext == ".csv" and inspect_csv(text):
            return "campo individual no CSV"
        if ext == ".json" and inspect_json(json.loads(text)):
            return "campo individual no JSON"
        if ext == ".json" and name.startswith("reports/"):
            # Nome literal de um teste parametrizado com uma entrada sintética inválida.
            fixture = "test_invalid_inputs_are_rejected[image_id-" + "ISIC_" + "0000002]"
            text = text.replace(fixture, "")
        if ext == ".py" and name.startswith("tests/"):
            # Somente as séries artificiais utilizadas nos testes do projeto.
            text = re.sub(r"\b(?:ISIC|HAM)_000000[1-4]\b", "", text)
        if IDENTIFIER.search(text):
            return "identificador individual"
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, csv.Error):
        return "conteúdo inválido"
    return None


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL)


def files(staged):
    if staged:
        for record in git("ls-files", "--stage", "-z").split(b"\0"):
            if record:
                meta, path = record.split(b"\t", 1)
                mode, oid, stage = meta.decode().split()
                if stage != "0" or mode not in {"100644", "100755"}:
                    raise ValueError("índice inválido")
                yield path.decode(), oid
    else:
        names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
        for name in names.split(b"\0"):
            if name:
                yield name.decode(), None


def read(name, oid):
    if oid:
        if int(git("cat-file", "-s", oid)) > MAX_SIZE:
            raise ValueError("tamanho")
        return git("cat-file", "blob", oid)
    path = ROOT / name
    if path.resolve() != path or not path.is_file() or path.stat().st_size > MAX_SIZE:
        raise ValueError("arquivo irregular")
    return path.read_bytes()


def run(staged, show_paths):
    entries = dict(files(staged))
    manifest = json.loads(read(MANIFEST, entries[MANIFEST]))
    if not isinstance(manifest, dict):
        raise TypeError("manifesto inválido")
    failures = 0
    for name, oid in entries.items():
        try:
            issue = check(name, read(name, oid), manifest)
        except (OSError, ValueError, subprocess.CalledProcessError):
            issue = "arquivo ausente, irregular ou acima do limite"
        if issue:
            failures += 1
            label = ascii(name) if show_paths else f"arquivo {failures}"
            print(f"Bloqueado ({label}) - {issue}")
    print(f"{len(entries)} arquivos verificados, {failures} bloqueios.")
    return int(bool(failures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="ler exclusivamente o índice do Git")
    parser.add_argument(
        "--paths", action="store_true", help="mostrar caminhos apenas no terminal local"
    )
    args = parser.parse_args()
    try:
        sys.exit(run(args.staged, args.paths))
    except (OSError, KeyError, ValueError, TypeError, subprocess.CalledProcessError):
        sys.exit("Falha ao verificar o repositório ou o manifesto. Publicação bloqueada.")
