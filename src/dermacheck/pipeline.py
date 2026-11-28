"""Build in staging, then publish a receipt that binds every generated artifact."""

import json
import tempfile
from pathlib import Path

import pandas as pd

from .complement import (
    METRICS,
    PRIVATE,
    PUBLIC,
    REFERENCES,
    pair_evidence,
    reference_pairs,
    write_findings,
)
from .images import scan_images, similar_pairs, split_groups
from .metadata import COLUMNS, DOMAINS, EDA, ML, clean, read_csv
from .source import CSV, digest, json_out, verify_inputs

RECEIPT = Path("data/manifests/delivery.json")
EDA_FILE = "data/processed/lesoes_eda.parquet"
ML_FILE = "data/processed/lesoes_ml_metadata.parquet"
BI_FILE = "data/processed/lesoes_bi.csv"


def csv_table(path, frame):
    frame.to_csv(path, index=False, lineterminator="\n", encoding="utf-8-sig")


def build(raw, images, out, references=None):
    tables = out / "reports/tables"
    private = out / "reports/private"
    for path in [tables, private, out / "data/processed", out / "reports/validations"]:
        path.mkdir(parents=True, exist_ok=True)
    clean_data, rules = clean(raw)
    key = set(clean_data.image_id)
    missing = sorted(key - set(images.image_id))
    orphan = sorted(set(images.image_id) - key)
    invalid = images.error.ne("") | images.format.ne("JPEG")
    if missing or orphan or invalid.any() or images.image_id.duplicated().any():
        raise ValueError(
            f"Falha na reconciliação: ausentes={missing[:5]} órfãos={orphan[:5]} "
            f"ilegíveis/formato={invalid.sum()} IDs repetidos={images.image_id.duplicated().sum()}"
        )
    images.drop(columns=["thumbnail", "pixel_sha256", *METRICS]).to_parquet(
        private / "image_inventory.parquet", index=False
    )
    pairs = similar_pairs(images)
    lesion = clean_data.set_index("image_id").lesion_id
    labels = clean_data.set_index("image_id").dx
    pairs["same_lesion"] = pairs.left_id.map(lesion).eq(pairs.right_id.map(lesion))
    pairs["same_dx"] = pairs.left_id.map(labels).eq(pairs.right_id.map(labels))
    csv_table(private / "similar_pairs.csv", pairs)
    evidence = pair_evidence(images, clean_data, pairs, references)
    write_findings(raw, images, evidence, out)
    result = clean_data.merge(
        images[["image_id", "archive", "member"]].astype("string"),
        validate="one_to_one",
        on="image_id",
    )
    result["split_group"] = split_groups(result, evidence)
    result["missing_fields"] = result[COLUMNS].isna().sum(axis=1).astype("int8")
    result = result[EDA].sort_values("image_id").reset_index(drop=True)
    result.to_parquet(out / EDA_FILE, index=False)
    result[ML].to_parquet(out / ML_FILE, index=False)
    csv_table(out / BI_FILE, result[COLUMNS + ["missing_fields"]])
    counts = result.dx.value_counts().rename_axis("dx").reset_index(name="images")
    counts["pct_images"] = counts.images * 100 / len(result)
    counts["lesions"] = counts.dx.map(result.groupby("dx").lesion_id.nunique())
    csv_table(tables / "classes.csv", counts)
    csv_table(tables / "transformations.csv", rules)
    nulls, by_class, distributions, conflicts = [], [], [], []
    for col in COLUMNS:
        null = clean_data[col].isna()
        stripped = raw[col].str.strip()
        nulls.append(
            {
                "column": col,
                "blank": int(stripped.eq("").sum()),
                "unknown": int(stripped.str.lower().eq("unknown").sum()),
                "missing": int(null.sum()),
                "pct": 100 * null.mean(),
                "distinct": clean_data[col].nunique(),
            }
        )
        for label, g in clean_data.groupby("dx"):
            by_class.append(
                {
                    "dx": label,
                    "column": col,
                    "n": len(g),
                    "missing": int(g[col].isna().sum()),
                    "pct": g[col].isna().mean() * 100,
                }
            )
        if col not in ["image_id", "lesion_id"]:
            for value, amount in clean_data[col].value_counts(dropna=False).items():
                distributions.append(
                    {
                        "column": col,
                        "value": "<ausente>" if pd.isna(value) else str(value),
                        "n": int(amount),
                        "pct": amount * 100 / len(raw),
                    }
                )
            for group in (
                clean_data.groupby("lesion_id")[col]
                .nunique(dropna=False)
                .loc[lambda x: x > 1]
                .index
            ):
                values = (
                    clean_data.loc[clean_data.lesion_id.eq(group), col]
                    .astype("string")
                    .fillna("<ausente>")
                )
                conflicts.append(
                    {"lesion_id": group, "column": col, "values": " | ".join(sorted(set(values)))}
                )
    conflict_df = pd.DataFrame(conflicts, columns=["lesion_id", "column", "values"])
    csv_table(private / "within_lesion.csv", conflict_df)
    csv_table(tables / "completeness.csv", pd.DataFrame(nulls))
    csv_table(tables / "missing_by_class.csv", pd.DataFrame(by_class))
    csv_table(tables / "distributions.csv", pd.DataFrame(distributions))
    csv_table(
        tables / "image_formats.csv",
        images.groupby(["format", "width", "height", "mode"]).size().reset_index(name="images"),
    )
    csv_table(
        tables / "collection_classes.csv",
        result.groupby(["dataset", "dx"]).size().reset_index(name="images"),
    )
    patterns = result.groupby("missing_fields").size().reset_index(name="images")
    patterns["pct"] = patterns.images * 100 / len(result)
    csv_table(tables / "missing_fields_per_row.csv", patterns)
    sizes = result.lesion_id.value_counts()
    metrics = {
        "rows": len(raw),
        "columns": len(raw.columns),
        "rows_after": len(result),
        "lesions": len(sizes),
        "repeated_lesions": int(sizes.gt(1).sum()),
        "images_in_repeated": int(sizes[sizes.gt(1)].sum()),
        "duplicate_rows": int(raw.duplicated().sum()),
        "duplicate_image_ids": int(raw.image_id.duplicated().sum()),
        "missing_labels": int(result.dx.isna().sum()),
        "multi_missing": int(result.missing_fields.gt(1).sum()),
        "within_lesion": conflict_df.column.value_counts().to_dict(),
        "missing_images": len(missing),
        "orphan_images": len(orphan),
        "invalid_images": int(invalid.sum()),
        "image_count": len(images),
        "identical_file_groups": int((images.sha256.value_counts() > 1).sum()),
        "identical_file_pairs": int(pairs.same_bytes.sum()),
        "similar_pairs": len(pairs),
        "cross_lesion_pairs": int((~pairs.same_lesion).sum()),
        "cross_label_pairs": int((~pairs.same_dx).sum()),
        "grouped_candidate_pairs": int(pairs.rgb_mae.le(4).sum()),
        "grouped_cross_lesion_pairs": int((pairs.rgb_mae.le(4) & ~pairs.same_lesion).sum()),
        "grouped_cross_label_pairs": int((pairs.rgb_mae.le(4) & ~pairs.same_dx).sum()),
        "split_groups": result.split_group.nunique(),
        "partition_link_pairs": int(evidence.group_link.sum()),
        "partition_cross_lesion_pairs": int(
            (evidence.group_link & evidence.lesion_left.ne(evidence.lesion_right)).sum()
        ),
        "published_match_pairs": int(evidence.reference.eq("published_match").sum()),
        "published_uncertain_pairs": int(evidence.reference.eq("published_control").sum()),
        "partition_method_disagreements": int(
            (evidence.group_link & evidence.method_left.ne(evidence.method_right)).sum()
        ),
        "exif_images": int(images.exif_tags.gt(0).sum()),
        "gps_images": int(images.gps.sum()),
        "xmp_images": int(images.xmp.sum()),
        "iptc_container_images": int(images.iptc.sum()),
        "comment_images": int(images.comment.sum()),
        "flat_images": int(images.flat.sum()),
        "missing_documented_classes": sorted(set(DOMAINS["dx"]) - set(result.dx)),
    }
    json_out(out / "reports/validations/audit.json", metrics)


def prepare(root):
    manifest = verify_inputs(root)
    with tempfile.TemporaryDirectory(dir=root / "data") as temp:
        stage = Path(temp)
        refs = reference_pairs(root)
        build(read_csv(root / "data/raw" / CSV), scan_images(root / "data/raw"), stage, refs)
        files = {
            p.relative_to(stage).as_posix(): digest(p)
            for p in sorted(stage.rglob("*"))
            if p.is_file()
        }
        receipt = {
            "inputs": {r["name"]: r["sha256"] for r in manifest["files"]},
            "review_inputs": REFERENCES,
            "outputs": files,
        }
        (root / RECEIPT).unlink(missing_ok=True)
        for name in files:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            (stage / name).replace(target)
        json_out(root / RECEIPT, receipt)


def validate(root):
    manifest = verify_inputs(root)
    receipt = json.loads((root / RECEIPT).read_text(encoding="utf-8"))
    tables = [
        "classes",
        "transformations",
        "completeness",
        "missing_by_class",
        "distributions",
        "image_formats",
        "collection_classes",
        "missing_fields_per_row",
    ]
    required = {
        EDA_FILE,
        BI_FILE,
        ML_FILE,
        "reports/private/image_inventory.parquet",
        "reports/private/similar_pairs.csv",
        "reports/private/within_lesion.csv",
        "reports/validations/audit.json",
        *(f"reports/tables/{t}.csv" for t in tables),
        *(f"reports/tables/{name}" for name in PUBLIC),
        *(f"reports/private/{name}" for name in PRIVATE),
    }
    if set(receipt["outputs"]) != required:
        raise ValueError("Arquivos do recibo incompatíveis com o contrato.")
    if receipt["inputs"] != {r["name"]: r["sha256"] for r in manifest["files"]}:
        raise ValueError("Linhagem de entrada divergente.")
    refs = reference_pairs(root)
    if receipt.get("review_inputs") != REFERENCES:
        raise ValueError("Linhagem da revisão externa divergente.")
    for name, sha in receipt["outputs"].items():
        if digest(root / name) != sha:
            raise ValueError(f"Produto alterado: {name}")
    raw = read_csv(root / "data/raw" / CSV)
    expected, _ = clean(raw)
    expected = expected.sort_values("image_id").reset_index(drop=True)
    eda = pd.read_parquet(root / EDA_FILE)
    ml = pd.read_parquet(root / ML_FILE)
    if list(eda) != EDA or list(ml) != ML:
        raise ValueError("Esquema de produto incompatível.")
    pd.testing.assert_frame_equal(eda[COLUMNS], expected)
    pd.testing.assert_frame_equal(ml, eda[ML])
    bi = pd.read_csv(
        root / BI_FILE,
        dtype={k: "string" for k in COLUMNS if k != "age"}
        | {"age": "Int64", "missing_fields": "int8"},
    )
    pd.testing.assert_frame_equal(bi, eda[COLUMNS + ["missing_fields"]])
    if not eda.missing_fields.eq(expected.isna().sum(axis=1)).all():
        raise ValueError("Contagem de ausências divergente.")
    inventory = pd.read_parquet(root / "reports/private/image_inventory.parquet")
    locations = (
        inventory[["image_id", "archive", "member"]]
        .astype("string")
        .sort_values("image_id")
        .reset_index(drop=True)
    )
    pd.testing.assert_frame_equal(eda[list(locations)], locations)
    if eda.groupby("lesion_id").split_group.nunique().ne(1).any():
        raise ValueError("Agrupamento inconsistente.")
    groups = eda.set_index("image_id").split_group
    if (
        groups.isna().any()
        or not refs.left_id.map(groups).eq(refs.right_id.map(groups)).fillna(False).all()
    ):
        raise ValueError("Separação de par da revisão publicada.")
    return len(eda)
