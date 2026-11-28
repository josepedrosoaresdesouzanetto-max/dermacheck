import pandas as pd
import pytest

from dermacheck.metadata import COLUMNS, FEATURES, check_partition, clean, read_csv


def test_clean_preserves_source_and_grain(raw):
    original = raw.copy()
    result, rules = clean(raw)
    pd.testing.assert_frame_equal(raw, original)
    assert list(result) == COLUMNS
    assert result.image_id.tolist() == raw.image_id.tolist()
    assert result.lesion_id.nunique() == 2
    assert result.isna().sum().sum() == 3
    assert str(result.age.dtype) == "Int64"
    assert rules.loc[rules.rule == "missing", "affected"].sum() == 3


def test_normalization_records(raw):
    raw.loc[0, "sex"] = " Female "
    data, rules = clean(raw)
    assert data.loc[0, "sex"] == "female"
    changed = rules.loc[(rules.column == "sex") & rules.rule.isin(["strip", "lower"])]
    assert changed.affected.tolist() == [1, 1]


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("image_id", "ISIC_0000002"),
        ("lesion_id", "HAM_x"),
        ("dx", "inventado"),
        ("dx_type", "suspeita"),
        ("age", "NaN?"),
        ("age", "-5"),
        ("age", "20.25"),
        ("dataset", "nova"),
        ("localization", "incerta"),
        ("sex", "sem documentação"),
    ],
)
def test_invalid_inputs_are_rejected(raw, column, value):
    raw.loc[0, column] = value
    with pytest.raises(ValueError):
        clean(raw)


@pytest.mark.parametrize(
    "content", ["wrong\n", ",".join(COLUMNS) + "\na,b\n", ",".join(COLUMNS) + "\n\n"]
)
def test_malformed_csv_rejected(tmp_path, content):
    p = tmp_path / "invalid.csv"
    p.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        read_csv(p)


def test_predictor_allowlist():
    assert FEATURES == ["age", "sex", "localization"]


@pytest.mark.parametrize(
    "case", ["lesion", "group", "missing", "duplicate", "bad_partition", "single_partition"]
)
def test_partition_guards(raw, case):
    ml = raw.copy()
    ml["split_group"] = ml.lesion_id
    assigned = pd.DataFrame({"image_id": ml.image_id, "partition": ["train", "train", "test"]})
    check_partition(ml, assigned)
    if case == "lesion":
        assigned.loc[1, "partition"] = "test"
    elif case == "group":
        ml["split_group"] = "shared"
    elif case == "missing":
        assigned = assigned.iloc[:-1]
    elif case == "duplicate":
        assigned.loc[1, "image_id"] = assigned.loc[0, "image_id"]
    elif case == "single_partition":
        assigned["partition"] = "test"
    else:
        assigned.loc[2, "partition"] = "foo"
    with pytest.raises(ValueError):
        check_partition(ml, assigned)
