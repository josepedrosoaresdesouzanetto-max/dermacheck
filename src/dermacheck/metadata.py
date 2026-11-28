"""Contrato de origem, normalização e reconciliação das linhas."""

import csv

import pandas as pd

COLUMNS = ["lesion_id", "image_id", "dx", "dx_type", "age", "sex", "localization", "dataset"]
DOMAINS = {
    "dx": ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"],
    "dx_type": ["histo", "follow_up", "consensus", "confocal"],
    "sex": ["female", "male", "unknown"],
    "localization": [
        "abdomen",
        "acral",
        "back",
        "chest",
        "ear",
        "face",
        "foot",
        "genital",
        "hand",
        "lower extremity",
        "neck",
        "scalp",
        "trunk",
        "unknown",
        "upper extremity",
    ],
    "dataset": ["rosendahl", "vidir_modern", "vidir_molemax", "vienna_dias"],
}
FEATURES = ["age", "sex", "localization"]
ML = ["image_id", "lesion_id", "split_group", "archive", "member", "dx", *FEATURES]
EDA = [*COLUMNS, "archive", "member", "split_group", "missing_fields"]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, []) != COLUMNS:
            raise ValueError("Esquema CSV diferente da versão fixada.")
        for line, row in enumerate(reader, 2):
            if len(row) != len(COLUMNS):
                raise ValueError(f"Quantidade de campos inválida na linha {line}")
    return pd.read_csv(path, dtype="string", keep_default_na=False, skip_blank_lines=False)


def clean(raw):
    data = raw.copy()
    changes = []

    def log(rule, column, mask, reason, replacement):
        changes.append(
            {
                "rule": rule,
                "column": column,
                "affected": int(mask.sum()),
                "before": len(raw),
                "after": len(data),
                "removed": 0,
                "reason": reason,
                "replacement": replacement,
            }
        )

    for col in COLUMNS:
        trimmed = data[col].str.strip()
        log("strip", col, trimmed.ne(data[col]), "Padronizar espaços nas bordas", "texto aparado")
        data[col] = trimmed
    for col, pattern in (("image_id", r"ISIC_[0-9]{7}"), ("lesion_id", r"HAM_[0-9]{7}")):
        if not data[col].str.fullmatch(pattern).fillna(False).all():
            raise ValueError(f"Identificador inválido em {col}")
    if data.empty or data.image_id.duplicated().any():
        raise ValueError("Entrada vazia ou image_id repetido.")
    for col, domain in DOMAINS.items():
        norm = data[col].str.lower()
        log("lower", col, norm.ne(data[col]), "Mapear grafia ao domínio da versão", "minúsculas")
        data[col] = norm
        if not norm.isin(domain).all():
            raise ValueError(f"Categoria inesperada em {col}")
    for col, sentinel in [("age", ""), ("sex", "unknown"), ("localization", "unknown")]:
        mask = data[col].eq(sentinel)
        log("missing", col, mask, f"Origem registra {sentinel!r}", "nulo")
        data[col] = data[col].mask(mask)
    age = pd.to_numeric(data.age, errors="raise")
    if (age.dropna() < 0).any() or (age.dropna() % 1 != 0).any():
        raise ValueError("Idade incompatível com anos inteiros não negativos desta versão.")
    log("integer", "age", age.notna(), "Anos inteiros na versão adquirida", "Int64 anulável")
    data["age"] = age.astype("Int64")
    return data, pd.DataFrame(changes)


def check_partition(ml, assignments):
    """Validate complete image -> partition mapping supplied by a downstream module."""
    if assignments.image_id.duplicated().any() or set(assignments.image_id) != set(ml.image_id):
        raise ValueError("Partição incompleta, duplicada ou com imagens desconhecidas.")
    keys = ["image_id", "lesion_id", "split_group"]
    if ml[keys].isna().any().any() or ml[keys].eq("").any().any():
        raise ValueError("Chaves ausentes impedem validar a partição.")
    view = ml[keys].merge(
        assignments[["image_id", "partition"]], on="image_id", validate="one_to_one"
    )
    if (
        not view.partition.isin(["train", "validation", "test"]).all()
        or view.partition.nunique() < 2
    ):
        raise ValueError("Partições inválidas.")
    for col in ["lesion_id", "split_group"]:
        if view.groupby(col, dropna=False).partition.nunique().gt(1).any():
            raise ValueError(f"Sobreposição em {col}")
