import numpy as np
import pandas as pd
import pytest

pytest.importorskip("sklearn")

import joblib

from dermacheck.metadata import FEATURES
from dermacheck.ml.data import LABELS, folds, partition
from dermacheck.ml.evaluate import group_uncertainty, metrics, reliability
from dermacheck.ml.inference import load_local, predict_metadata
from dermacheck.ml.models import features, pipeline
from dermacheck.source import digest


@pytest.fixture
def frame():
    items = []
    for label in LABELS:
        for i in range(20):
            group = f"{label}-{i}"
            for j in range(1 + i % 2):
                items.append(
                    {
                        "image_id": f"{group}-{j}",
                        "lesion_id": group,
                        "split_group": group,
                        "dx": label,
                        "age": i if j == 0 else np.nan,
                        "sex": "female",
                        "localization": "back",
                    }
                )
    return pd.DataFrame(items)


def test_group_split_repeat_and_folds(frame):
    p = partition(frame)
    d = frame.assign(partition=p)
    pd.testing.assert_series_equal(p, partition(frame))
    assert d.groupby("split_group").partition.nunique().max() == 1
    assert d.groupby("partition").dx.nunique().eq(7).all()
    train = d[d.partition == "train"]
    held = []
    for a, b in folds(train):
        assert not set(train.iloc[a].split_group) & set(train.iloc[b].split_group)
        held.extend(b)
    assert sorted(held) == list(range(len(train)))


def test_mixed_group_blocked(frame):
    frame.loc[0, "split_group"] = frame.iloc[-1].split_group
    with pytest.raises(ValueError):
        partition(frame)


@pytest.mark.parametrize(
    "name", ["dx", "dx_type", "image_id", "lesion_id", "split_group", "dataset", "member"]
)
def test_schema_rejects_extras(frame, name):
    with pytest.raises(ValueError, match="Esquema"):
        features(frame[FEATURES].assign(**{name: "extra"}))


@pytest.mark.parametrize("family", ["dummy", "logistic", "tree", "forest"])
def test_fit_and_reload(frame, family, tmp_path):
    train = frame[frame.age.fillna(0) < 15]
    model = pipeline(family, {})
    model.fit(features(train[FEATURES]), train.dx)
    x = frame.iloc[:3][FEATURES].copy()
    x["age"] = [10000, None, 1]
    x["sex"] = [None, "unknown-value", "female"]
    x["localization"] = ["unknown-value", "back", None]
    result = predict_metadata(model, x)
    assert list(model.classes_) == LABELS and result.shape == (3, 7)
    np.testing.assert_allclose(result.sum(1), 1)
    assert (
        model.named_steps["prep"].named_transformers_["age"].steps[0][1].statistics_[0]
        == train.age.median()
    )
    path = tmp_path / "fixture.joblib"
    joblib.dump(model, path)
    np.testing.assert_allclose(predict_metadata(load_local(path, digest(path)), x), result)
    with pytest.raises(ValueError, match="SHA-256"):
        load_local(path, "bad")


def test_metrics_absent_and_false_negative():
    y = [LABELS[0], LABELS[0], LABELS[1]]
    p = np.eye(7)[[0, 1, 1]]
    m, per, cm = metrics(y, p)
    assert cm[LABELS].to_numpy().sum() == 3 and cm.loc[0, LABELS[1]] == 1
    assert m["accuracy"] == pytest.approx(2 / 3)
    assert per.loc[0, "fn"] == 1 and per.loc[0, "recall"] == 0.5
    assert pd.isna(per.loc[2, "auc"])
    assert m["macro_f1"] == pytest.approx(4 / 3 / 7)
    assert reliability(y, p).n.sum() == 3


def test_group_bootstrap_perfect():
    p = np.tile(np.eye(7), (10, 1))
    y = np.tile(LABELS, 10)
    intervals = group_uncertainty(y, p, np.repeat(range(10), 7))
    assert intervals["low"] == intervals["high"] == 1


def test_bad_scores():
    with pytest.raises(ValueError):
        metrics(LABELS, np.ones((7, 7)))
