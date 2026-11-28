import os
from pathlib import Path

import pandas as pd
import pytest

from dermacheck.complement import FLAGS, METRICS
from dermacheck.pipeline import EDA_FILE

pytestmark = pytest.mark.real


@pytest.fixture(scope="module")
def root():
    return Path(os.environ.get("DERMACHECK_ROOT", "."))


def test_published_and_exact_case_sets(root):
    ev = pd.read_csv(root / "reports/private/pair_evidence.csv")
    eda = pd.read_parquet(root / EDA_FILE).set_index("image_id")
    exact = ev[ev.same_bytes]
    assert len(exact) == 2
    assert exact.sha_left.eq(exact.sha_right).all() and exact.same_pixels.all()
    pub = ev[ev.reference.notna()]
    assert pub.reference.value_counts().to_dict() == {"published_match": 18, "published_control": 2}
    assert pub.lesion_left.ne(pub.lesion_right).all()
    assert pub.left_id.map(eda.split_group).eq(pub.right_id.map(eda.split_group)).all()
    assert (
        ev.left_id.map(eda.dx).eq(ev.dx_left).all()
        and ev.right_id.map(eda.dx).eq(ev.dx_right).all()
    )


def test_visual_completeness_and_flag_totals(root):
    v = pd.read_csv(root / "reports/private/visual.csv")
    d = pd.read_parquet(root / EDA_FILE)
    thresholds = pd.read_csv(root / "reports/tables/visual_flags.csv").set_index("flag")
    assert v.image_id.is_unique and set(v.image_id) == set(d.image_id)
    assert v[METRICS].notna().all().all()
    assert v.format.eq("JPEG").all()
    assert v.pixel_sha256.str.fullmatch("[a-f0-9]{64}").all()
    assert v[FLAGS].sum().to_dict() == thresholds.images.to_dict()


def test_strata_have_correct_denominators(root):
    d = pd.read_parquet(root / EDA_FILE)
    t = pd.read_csv(root / "reports/tables/strata.csv")
    for (key, group, _), g in t.groupby(["group_key", "group_value", "variable"]):
        assert g.images.sum() == d[key].eq(group).sum()
        assert g.pct_images.sum() == pytest.approx(100)
    miss = pd.read_csv(root / "reports/tables/missing_patterns.csv")
    assert miss.images.sum() == len(d)
    assert (
        miss.loc[miss.age_missing & miss.sex_missing & miss.site_missing, "images"].sum()
        == d.missing_fields.eq(3).sum()
    )


def test_original_classification_and_provenance(root):
    d = pd.read_parquet(root / EDA_FILE)
    cases = pd.read_csv(root / "reports/private/lesion_cases.csv")
    assert d.groupby("lesion_id")[["dx", "dx_type"]].nunique().max().eq(1).all()
    assert cases[cases.multiple_localization].lesion_id.nunique() == 2
    assert cases[cases.multiple_dataset].lesion_id.nunique() == 9
    assert not cases.multiple_dx.any() and not cases.multiple_dx_type.any()
