"""Integração da exportação acadêmica de outubro de 2026, sem executar seus scripts."""

import argparse
import hashlib
import json
import sqlite3
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd
from openpyxl import load_workbook

from dermacheck.pipeline import ML_FILE
from dermacheck.source import digest, json_out

ZIP_SHA = "71b75be6d88ea8aac8044fa924940f7bd5a544e73ef1d18ae784f9595a74b3e4"
KEY = ["base", "id_imagem"]
GROUP = ["base", "unidade_id"]
FACTORS = ["idade_valida", "faixa_etaria", "sexo_pad", "regiao_corpo", "fototipo"]
HABITS = ["fuma", "bebe_alcool", "usa_agrotoxico", "historico_cancer_pele", "historico_cancer"]
CATALOG = [
    "base",
    "modalidade",
    "id_imagem",
    "id_grupo",
    "diagnostico",
    "diagnostico_nome",
    "maligno",
    "idade",
    "sexo",
    "local_anatomico",
    "fototipo",
    "confirmado_biopsia",
    "particao",
]
IMAGE_FIELDS = [
    *CATALOG,
    "sexo_pad",
    "idade_valida",
    "faixa_etaria",
    "regiao_corpo",
    "grupo_fototipo",
    "tipo_confirmacao",
    "diagnostico_detalhado",
    *HABITS,
    "tem_agua_encanada",
    "tem_rede_esgoto",
    "lesao_coca",
    "lesao_cresceu",
    "lesao_doi",
    "lesao_mudou",
    "lesao_sangra",
    "lesao_elevada",
    "origem_pai",
    "origem_mae",
    "diametro_1_mm",
    "diametro_2_mm",
    "prod_classe_prevista",
    "prod_score_malignidade",
    "prod_encaminhar",
    "v8_classe_prevista",
    "v8_score_malignidade",
    "v8_encaminhar",
]
SOURCES = {"derm7pt", "fitzpatrick17k", "ham10000", "isic2019", "milk10k", "pad_ufes20"}
PARTITIONS = {"treino", "validacao", "teste"}
TARGET = {
    "akiec": True,
    "bcc": True,
    "mel": True,
    "scc": True,
    "bkl": False,
    "df": False,
    "nv": False,
    "vasc": False,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(d, keys):
    require(
        all(d[k].astype("string").str.strip().fillna("").ne("").all() for k in keys)
        and not d.duplicated(keys).any(),
        f"Chave inválida {keys}",
    )


def inventory(root, archive):
    require(digest(archive) == ZIP_SHA, "Versão do ZIP divergente")
    files = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    with zipfile.ZipFile(archive) as z:
        entries = [i for i in z.infolist() if not i.is_dir()]
        require(len(entries) == len(files) and z.testzip() is None, "Inventário/CRC do ZIP")
        records = {}
        for entry in entries:
            name = entry.filename.removeprefix("DermaCheck_FAP/")
            p = files[name]
            sha = digest(p)
            require(hashlib.sha256(z.read(entry)).hexdigest() == sha, "Original divergente " + name)
            rec = {"bytes": p.stat().st_size, "sha256": sha, "zip_timestamp": list(entry.date_time)}
            if p.suffix == ".csv":
                frame = pd.read_csv(p, sep=";" if name.startswith("03_") else ",", low_memory=False)
                rec.update(rows=len(frame), columns=list(frame))
            elif p.suffix in {".xlsx", ".docx"}:
                with zipfile.ZipFile(p) as office:
                    require(office.testzip() is None, "Office corrompido")
                    if p.suffix == ".docx":
                        body = ET.fromstring(office.read("word/document.xml"))
                        rec["text_chars"] = sum(
                            len(n.text or "") for n in body.iter() if n.tag.endswith("}t")
                        )
                if p.suffix == ".xlsx":
                    book = load_workbook(p, read_only=True, data_only=True)
                    for ws in book:
                        if ws.max_row is None:
                            ws.calculate_dimension(force=True)
                    rec["sheets"] = {ws.title: [ws.max_row, ws.max_column] for ws in book}
                    book.close()
            elif p.suffix == ".ipynb":
                rec["cells"] = len(json.loads(p.read_text(encoding="utf-8"))["cells"])
            records[name] = rec
    return records


def image_table(folder):
    d = pd.read_csv(folder / "00_base_unica.csv", low_memory=False)
    cat = pd.read_csv(folder / "01_catalogo_imagens.csv")
    require(list(d) == IMAGE_FIELDS and list(cat) == CATALOG, "Colunas divergentes do contrato")
    unique(d, KEY)
    unique(cat, KEY)
    common = list(cat)
    pd.testing.assert_frame_equal(
        d[common].sort_values(KEY).reset_index(drop=True),
        cat[common].sort_values(KEY).reset_index(drop=True),
        check_dtype=False,
    )
    require(
        d.diagnostico.isin(TARGET).all() and d.diagnostico.map(TARGET).equals(d.maligno),
        "Alvo inesperado",
    )
    require(d.particao.isin(PARTITIONS).all(), "Partição inválida")
    require(d.base.isin(SOURCES).all(), "Fonte desconhecida")
    require(d.modalidade.isin(["clinica", "dermatoscopia"]).all(), "Modalidade desconhecida")
    require(d.id_grupo.astype("string").str.strip().fillna("").ne("").all(), "Grupo ausente")
    require(d.groupby(["base", "id_grupo"]).particao.nunique().eq(1).all(), "Grupo dividido")
    pad = pd.read_csv(folder / "originais/PAD-UFES-20_metadata.csv")
    pad["id_imagem"] = pad.img_id.str.removesuffix(".png")
    unique(pad, ["id_imagem"])
    subset = d.base.eq("pad_ufes20")
    ref = pad.set_index("id_imagem").reindex(d.loc[subset, "id_imagem"])
    require(
        ref.patient_id.tolist() == d.loc[subset, "id_grupo"].tolist(), "Paciente PAD divergente"
    )
    d["unidade_id"] = d.id_grupo
    d.loc[subset, "unidade_id"] = (ref.patient_id + "_" + ref.lesion_id.astype(str)).to_numpy()
    require(
        d.loc[subset, "confirmado_biopsia"].tolist() == ref.biopsed.tolist(),
        "Biópsia PAD divergente",
    )
    require(d.idade.where(d.idade.gt(0)).equals(d.idade_valida), "Padronização etária divergente")
    pd.testing.assert_series_equal(
        d.sexo.str.lower().map({"male": "masculino", "female": "feminino"}),
        d.sexo_pad,
        check_names=False,
    )
    for source, file, key, group in [
        ("ham10000", "HAM10000_metadata.csv", "image_id", "lesion_id"),
        ("milk10k", "MILK10k_metadata.csv", "isic_id", "lesion_id"),
    ]:
        original = pd.read_csv(folder / "originais" / file).set_index(key, verify_integrity=True)
        selected = d[d.base.eq(source)].set_index("id_imagem")
        mapped = original.reindex(selected.index)
        require(
            mapped[group].tolist() == selected.id_grupo.tolist(),
            "Vínculo original divergente " + source,
        )
        if source == "ham10000":
            require(mapped.dx.tolist() == selected.diagnostico.tolist(), "Classe HAM divergente")
    d["tipo_unidade"] = "lesao_documentada"
    d.loc[d.base.eq("fitzpatrick17k"), "tipo_unidade"] = "grupo_quase_duplicatas"
    surrogate = d.base.eq("isic2019") & d.id_grupo.isin(
        d.loc[d.id_grupo.eq(d.id_imagem), "id_grupo"]
    )
    d.loc[surrogate, "tipo_unidade"] = "identificador_imagem_como_grupo"
    d["id_paciente"] = d.id_grupo.where(subset)
    preds = pd.read_csv(folder / "02_predicoes_teste.csv")
    unique(preds, KEY + ["modelo"])
    require(preds.modelo.isin(["producao", "candidato_v8"]).all(), "Modelo desconhecido")
    check = preds.merge(d, on=KEY, validate="many_to_one", suffixes=("_pred", ""), how="left")
    require(
        check.particao.eq("teste").all() and check.diagnostico.eq(check.diagnostico_pred).all(),
        "Predição órfã ou fora do teste",
    )
    for model, prefix in [("producao", "prod"), ("candidato_v8", "v8")]:
        part = check[check.modelo.eq(model)]
        for col, src in [
            ("classe_prevista", "classe_prevista"),
            ("score_malignidade", "score_malignidade"),
            ("encaminhar", "encaminhar_dermatologista"),
        ]:
            key = prefix + "_" + col
            require(
                part[key].eq(part[src]).all() and d[key].notna().sum() == len(part),
                "Predição divergente " + key,
            )
    return d


def collapse(d):
    fields = [
        "tipo_unidade",
        "id_paciente",
        "diagnostico",
        "maligno",
        "particao",
        "confirmado_biopsia",
        *FACTORS,
        *HABITS,
    ]
    grouped = d.groupby(GROUP, sort=True)
    counts = grouped[fields].nunique()
    values = grouped[fields].first().mask(counts.gt(1))
    values["n_imagens"] = grouped.size()
    conflicts = counts.where(counts.gt(1)).stack().rename("valores_distintos").reset_index()
    return values.reset_index(), conflicts


def write_csv(frame, path):
    frame.to_csv(path, index=False, lineterminator="\n")


def complete_names(images, units):
    names = images[["diagnostico", "diagnostico_nome"]].drop_duplicates()
    unique(names, ["diagnostico"])
    require(names.diagnostico_nome.notna().all(), "Nome diagnóstico ausente no catálogo")
    expected = units.diagnostico.map(names.set_index("diagnostico").diagnostico_nome)
    known = units.diagnostico_nome.notna()
    require(
        units.loc[known, "diagnostico_nome"].eq(expected[known]).all(),
        "Nome diagnóstico divergente nos detalhes",
    )
    units["diagnostico_nome"] = units.diagnostico_nome.fillna(expected)


def counts(d, cols):
    return d.groupby(cols, dropna=False, observed=True).size().rename("n").reset_index()


def build(root, archive, out, ham_root):
    inventory_rows = inventory(root, archive)
    folder = root / "02_dados"
    d = image_table(folder)
    receipt = json.loads((ham_root / "data/manifests/delivery.json").read_text(encoding="utf-8"))
    for artifact in [ML_FILE, "reports/private/pair_evidence.csv"]:
        require(
            digest(ham_root / artifact) == receipt["outputs"][artifact],
            "Entrada HAM alterada: " + artifact,
        )
    links = pd.read_csv(ham_root / "reports/private/pair_evidence.csv").query("group_link").copy()
    assignments = d[d.base.eq("ham10000")].set_index("id_imagem").particao
    for side in ["left", "right"]:
        links[side + "_partition"] = links[side + "_id"].map(assignments)
    require(
        len(links) == 35 and links[["left_partition", "right_partition"]].notna().all().all(),
        "Vínculos HAM ausentes",
    )
    links["dividido"] = links.left_partition.ne(links.right_partition)
    write_csv(
        links[["left_id", "right_id", "left_partition", "right_partition", "dividido"]],
        out / "particoes_ham.csv",
    )
    lesions, conflicts = collapse(d)
    details = pd.read_csv(folder / "06_base_caracteristicas_lesao.csv").rename(
        columns={"id_lesao": "unidade_id"}
    )
    unique(details, GROUP)
    joined = details.merge(lesions[GROUP], on=GROUP, how="left", indicator=True)
    extra = [c for c in details if c not in lesions and c not in ["idade", "sexo"]]
    lesions = lesions.merge(details[GROUP + extra], on=GROUP, how="left", validate="one_to_one")
    complete_names(d, lesions)
    write_csv(joined[joined._merge.eq("left_only")], out / "caracteristicas_fora_catalogo.csv")
    write_csv(conflicts, out / "conflitos.csv")
    # EDA conserva os controles. O conjunto de fatores usa uma lista explícita.
    eda = lesions[lesions.tipo_unidade.eq("lesao_documentada")].copy()
    ml = eda[GROUP + ["particao", "maligno"] + FACTORS + HABITS].copy()
    group_map = d.groupby(GROUP).id_grupo.first().rename("grupo_ml")
    ml = ml.join(group_map, on=GROUP, validate="one_to_one")
    previous = pd.read_parquet(
        ham_root / ML_FILE, columns=["lesion_id", "split_group"]
    ).drop_duplicates()
    unique(previous, ["lesion_id"])
    split = previous.set_index("lesion_id").split_group
    require(
        links.lesion_left.map(split).eq(links.lesion_right.map(split)).all(),
        "Grupos técnicos incompatíveis com os vínculos protegidos",
    )
    ham = ml.base.eq("ham10000")
    ml.loc[ham, "grupo_ml"] = ml.loc[ham, "unidade_id"].map(
        previous.set_index("lesion_id").split_group
    )
    require(not ml.grupo_ml.isna().any(), "Grupo técnico HAM incompleto")
    divided = ml.groupby(["base", "grupo_ml"]).particao.transform("nunique").gt(1)
    ml["particao_ml"] = ml.particao.mask(divided)
    # Preserva todos os integrantes de componentes em conflito para revisão.
    json_out(
        out / "particao_auditada.json",
        {
            "pares_divididos": int(links.dividido.sum()),
            "unidades_sem_particao_ml": int(divided.sum()),
            "grupos_afetados": ml.loc[divided, ["base", "grupo_ml"]].drop_duplicates().shape[0],
        },
    )
    products = {"imagens": d, "lesoes": lesions, "eda": eda, "ml_metadata": ml}
    for name, frame in products.items():
        path = out / f"multibase_{name}.parquet"
        frame.to_parquet(path, index=False)
        pd.testing.assert_frame_equal(
            frame.reset_index(drop=True).convert_dtypes(),
            pd.read_parquet(path).convert_dtypes(),
            check_dtype=False,
        )
    bi = counts(lesions, ["base", "tipo_unidade", "diagnostico", "maligno", "particao"])
    write_csv(bi, out / "multibase_bi.csv")
    pd.testing.assert_frame_equal(bi, pd.read_csv(out / "multibase_bi.csv"), check_dtype=False)
    profile = d.groupby("base").agg(
        imagens=("id_imagem", "size"),
        grupos=("id_grupo", "nunique"),
        unidades=("unidade_id", "nunique"),
        pacientes_pad=("id_paciente", "nunique"),
    )
    write_csv(profile.reset_index(), out / "perfil.csv")
    for name, cols in {
        "classes": ["base", "modalidade", "diagnostico", "maligno"],
        "localizacao": ["local_anatomico", "regiao_corpo"],
        "sexo": ["sexo", "sexo_pad"],
        "idade": ["idade", "idade_valida", "faixa_etaria"],
    }.items():
        write_csv(counts(d, cols), out / (name + ".csv"))
    missing = []
    for (base, dx), g in d.groupby(["base", "diagnostico"]):
        for col in d:
            unknown = (
                g[col]
                .astype("string")
                .str.strip()
                .str.lower()
                .isin(["", "unk", "unknown", "desconhecido"])
            )
            missing.append([base, dx, col, len(g), g[col].isna().sum(), unknown.sum()])
    write_csv(
        pd.DataFrame(
            missing, columns=["base", "diagnostico", "coluna", "n", "nulos", "desconhecidos"]
        ),
        out / "ausencias.csv",
    )
    dist = [
        counts(eda, ["base", col]).rename(columns={col: "valor"}).assign(fator=col)
        for col in FACTORS + ["diagnostico"]
    ]
    write_csv(pd.concat(dist), out / "fatores.csv")
    pad = eda[eda.base.eq("pad_ufes20")].copy()
    pad["respostas_habitos"] = pad[HABITS].notna().sum(axis=1)
    write_csv(
        counts(pad, ["respostas_habitos", "maligno", "sexo_pad", "faixa_etaria"]),
        out / "questionario_pad.csv",
    )
    slices = []
    for label, data in [("todas", eda), ("biopsia", eda[eda.confirmado_biopsia.eq(True)])]:
        for group in [data, data.assign(base="TOTAL")]:
            slices.append(counts(group, ["base", "maligno", "faixa_etaria"]).assign(recorte=label))
    write_csv(pd.concat(slices), out / "comparacao_origens.csv")
    mirrors = {}
    for file in sorted(folder.glob("*.csv")):
        plain = pd.read_csv(file, low_memory=False)
        excel = pd.read_csv(
            root / "03_planilhas_excel" / file.name, sep=";", decimal=",", low_memory=False
        )
        pd.testing.assert_frame_equal(plain, excel, check_dtype=False)
        mirrors[file.name] = len(plain)
    formatted = root / "05_planilhas_formatadas"
    predictions = pd.read_csv(folder / "02_predicoes_teste.csv")
    sheets = {}
    for number, sheet, index, expected in [
        ("01", "Todas as lesões", 0, lesions.unidade_id),
        ("02", "Predições", 3, predictions.id_imagem),
        ("03", "Imagens", 0, d.id_imagem),
        ("04", "Lesões", 0, details.unidade_id),
    ]:
        book = load_workbook(
            next(formatted.glob(number + "*.xlsx")), read_only=True, data_only=True
        )
        ids = [row[index] for row in book[sheet].iter_rows(min_row=2, values_only=True)]
        book.close()
        require(Counter(ids) == Counter(expected), "IDs da planilha divergentes " + sheet)
        sheets[sheet] = len(ids)
    json_out(out / "reconciliacao.json", {"espelhos_csv": mirrors, "ids_planilhas": sheets})
    # Reconto independente a partir dos CSV, pela regra documental do nome de foto PAD.
    with sqlite3.connect(":memory:") as sql:
        cat = pd.read_csv(folder / "01_catalogo_imagens.csv")
        cat.to_sql("catalogo", sql, index=False)
        sql.create_function("prefixo", 1, lambda x: x.rsplit("_", 1)[0])
        check = pd.read_sql_query(
            """select base,count(*) imagens,count(distinct id_grupo) grupos,
        count(distinct case when base='pad_ufes20' then prefixo(id_imagem) else id_grupo end) unidades
        from catalogo group by base order by base""",
            sql,
        ).set_index("base")
        pd.testing.assert_frame_equal(check, profile[check.columns], check_dtype=False)
    require(lesions.n_imagens.sum() == len(d) and bi.n.sum() == len(lesions), "Perda de registros")
    json_out(
        out / "multibase_manifest.json",
        {
            "versao": "1.1",
            "zip": digest(archive),
            "raiz": str(root.resolve()),
            "originais": inventory_rows,
            "produtos": {p.name: digest(p) for p in sorted(out.iterdir())},
            "imagens": len(d),
            "unidades": len(lesions),
            "lesoes_documentadas": len(eda),
            "conflitos_campo": len(conflicts),
            "detalhes_fora_catalogo": int(joined._merge.eq("left_only").sum()),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--ham-root", type=Path, default=Path("."))
    args = parser.parse_args()
    require(not args.out.exists(), "Destino deve ser novo")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        stage = Path(tmp) / "run"
        stage.mkdir()
        build(args.root, args.archive, stage, args.ham_root)
        stage.rename(args.out)


if __name__ == "__main__":
    main()
