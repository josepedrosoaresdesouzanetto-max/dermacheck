import zipfile

import pandas as pd
import pytest

from dermacheck.images import scan_images, similar_pairs, split_groups
from dermacheck.metadata import EDA, ML
from dermacheck.pipeline import BI_FILE, EDA_FILE, ML_FILE, build
from dermacheck.source import digest


def test_full_build_repeated(raw, images, tmp_path):
    out = tmp_path / "output"
    build(raw, images, out)
    before = {p.relative_to(out): digest(p) for p in out.rglob("*") if p.is_file()}
    build(raw, images, out)
    assert before == {p.relative_to(out): digest(p) for p in out.rglob("*") if p.is_file()}
    eda = pd.read_parquet(out / EDA_FILE)
    assert list(eda) == EDA
    assert list(pd.read_parquet(out / ML_FILE)) == ML
    assert len(pd.read_csv(out / BI_FILE)) == len(raw)
    assert eda.missing_fields.tolist() == [0, 0, 3]
    assert len(pd.read_csv(out / "reports/private/similar_pairs.csv").query("same_bytes")) == 1


@pytest.mark.parametrize("case", ["missing", "orphan", "duplicate", "unreadable"])
def test_reconciliation_blocks_publication(raw, images, tmp_path, case):
    if case == "missing":
        images = images.iloc[1:]
    elif case == "orphan":
        images.loc[0, "image_id"] = "other"
    elif case == "duplicate":
        images = pd.concat([images, images.iloc[:1]])
    else:
        images.loc[0, "error"] = "OSError"
    with pytest.raises(ValueError):
        build(raw, images, tmp_path / "out")
    assert not (tmp_path / "out" / EDA_FILE).exists()


def test_exact_hash_and_collision(raw, images):
    pairs = similar_pairs(images)
    assert len(pairs) == 3
    assert pairs.same_bytes.sum() == 1
    # New lesion ID on a byte-identical image must connect both lesion IDs.
    raw.loc[1, "lesion_id"] = "HAM_0000004"
    groups = split_groups(raw, pairs)
    assert groups.iloc[0] == groups.iloc[1]
    assert groups.iloc[2] != groups.iloc[0]


def test_corrupt_jpeg(tmp_path):
    with zipfile.ZipFile(tmp_path / "sample.zip", "w") as archive:
        archive.writestr("ISIC_0000001.jpg", b"broken")
    images = scan_images(tmp_path, ["sample.zip"])
    assert images.loc[0, "error"] and images.loc[0, "sha256"]
