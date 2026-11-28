import json
import os
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from dermacheck.metadata import check_partition
from dermacheck.pipeline import EDA_FILE, validate
from dermacheck.source import CSV, ZIP_NAMES

pytestmark = pytest.mark.real


@pytest.fixture(scope="module")
def root():
    return Path(os.environ.get("DERMACHECK_ROOT", "."))


def test_real_products_and_digests(root):
    assert validate(root) == 10015


def test_real_source_keys_and_labels(root):
    source = pd.read_csv(root / "data/raw" / CSV, dtype="string", keep_default_na=False)
    d = pd.read_parquet(root / EDA_FILE)
    assert set(source.image_id) == set(d.image_id)
    assert d.lesion_id.nunique() == 7470
    assert (
        source.set_index("image_id").dx.sort_index().equals(d.set_index("image_id").dx.sort_index())
    )


def test_real_archive_members(root):
    d = pd.read_parquet(root / EDA_FILE)
    for name in ZIP_NAMES:
        with zipfile.ZipFile(root / "data/raw" / name) as archive:
            assert set(archive.namelist()) == set(d.loc[d.archive.eq(name), "member"])


def test_real_candidate_groups(root):
    d = pd.read_parquet(root / EDA_FILE)
    mapping = d.set_index("image_id").split_group
    pairs = pd.read_csv(root / "reports/private/similar_pairs.csv")
    selected = pairs.loc[pairs.same_bytes | pairs.rgb_mae.le(4)]
    assert selected.left_id.map(mapping).eq(selected.right_id.map(mapping)).all()
    # Partitions only in memory for the quality test.
    assigned = d[["image_id"]].copy()
    assigned["partition"] = d.split_group.map(lambda x: "train" if int(x[-1]) % 2 else "test")
    check_partition(d, assigned)


def test_real_aggregate_reconciliation(root):
    d = pd.read_parquet(root / EDA_FILE)
    audit = json.loads((root / "reports/validations/audit.json").read_text())
    classes = pd.read_csv(root / "reports/tables/classes.csv")
    assert audit["rows_after"] == len(d) == classes.images.sum()
    assert dict(zip(classes.dx, classes.images, strict=True)) == d.dx.value_counts().to_dict()
    assert audit["multi_missing"] == d.missing_fields.gt(1).sum()
