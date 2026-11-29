import io
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image

torch = pytest.importorskip("torch")
from torchvision.models import mobilenet_v3_small

from dermacheck.ml.data import LABELS, folds
from dermacheck.ml.phase2_external import cohort, hashes
from dermacheck.ml.phase2_features import cached, prepare, vectors
from dermacheck.ml.phase2_inference import FrozenPredictor
from dermacheck.ml.phase2_models import (
    class_weights,
    fit_temperature,
    paired,
    tail_model,
    tail_prob,
    temperature,
)
from dermacheck.ml.phase2_review import recount


def test_rgb_preprocess_and_augmentation():
    img = np.zeros((256, 300, 3), np.uint8)
    img[:, :150, 0] = 255
    raw = io.BytesIO()
    Image.fromarray(img).save(raw, "PNG")
    a = prepare(raw.getvalue())
    b = prepare(raw.getvalue(), "a")
    assert a.shape == (3, 224, 224) and torch.isfinite(a).all()
    assert a[0, 100, 50] > a[0, 100, 180] and b[0, 100, 50] < b[0, 100, 180]
    assert torch.equal(b, prepare(raw.getvalue(), "a"))
    assert torch.equal(a, prepare(raw.getvalue()))
    with pytest.raises(OSError):
        prepare(b"")


@pytest.mark.parametrize("partition", ["validation", "test"])
@pytest.mark.parametrize("function", [vectors, cached])
def test_augmentation_partition_guard(partition, function, tmp_path):
    with pytest.raises(ValueError, match="treino"):
        function(tmp_path, pd.DataFrame({"partition": [partition]}), None, True)


def test_tail_architecture_roundtrip(tmp_path):
    torch.manual_seed(22)
    trunk = mobilenet_v3_small(weights=None).features.eval()
    x = torch.randn(2, 3, 224, 224)
    with torch.no_grad():
        z = trunk[:-2](x)
        assert trunk[-2:](z).shape == (2, 576, 7, 7)
    model = tail_model(trunk)
    p = tail_prob(model, z.numpy())
    path = tmp_path / "tail.pt"
    torch.save(model.state_dict(), path)
    clone = tail_model(trunk)
    clone.load_state_dict(torch.load(path, weights_only=True))
    np.testing.assert_array_equal(p, tail_prob(clone, z.numpy()))
    np.testing.assert_allclose(p.sum(1), 1, atol=1e-6)


def test_calibration_heldout_argmax():
    p = np.tile([0.85] + [0.025] * 6, (14, 1))
    y = LABELS * 2
    scale = fit_temperature(y, p)
    assert scale > 1
    changed = temperature(p, scale)
    assert changed[0, 0] < p[0, 0]
    np.testing.assert_array_equal(changed.argmax(1), p.argmax(1))
    np.testing.assert_allclose(temperature(p, 1), p)


@pytest.mark.parametrize(
    "p,scale", [(np.ones((1, 7)), 1), (np.eye(7), 0), (np.eye(6), 1), (np.eye(7), np.nan)]
)
def test_invalid_calibration(p, scale):
    with pytest.raises(ValueError):
        temperature(p, scale)


def test_group_bootstrap_and_recount():
    y = np.repeat(LABELS, 4)
    p = np.eye(7)[np.searchsorted(LABELS, y)]
    g = np.repeat(np.arange(14), 2)
    assert paired(y, p, p, g) == [0, 0]
    mat, f1 = recount(y, p)
    assert f1 == 1 and mat.trace() == len(y)
    bad = np.roll(p, 1, axis=1)
    assert paired(y, bad, p, g) == pytest.approx([1, 1], abs=0.3)


def test_weights_and_folds_preserve_related_views():
    y = pd.Series(LABELS * 4 + ["nv"] * 4)
    assert class_weights(y, 0.5)["nv"] < class_weights(y, 0.5)["mel"]
    with pytest.raises(ValueError):
        class_weights(pd.Series(["nv"]), 1)
    d = pd.DataFrame({"dx": np.repeat(LABELS, 6), "split_group": np.repeat(np.arange(21), 2)})
    for a, b in folds(d):
        assert set(d.split_group[a]).isdisjoint(d.split_group[b])


def test_external_sampling_is_order_invariant():
    meta = pd.DataFrame(
        {
            "image": ["a", "b", "c", "d", "e"],
            "lesion_id": ["BCN_1", "BCN_1", "HAM_2", "BCN_3", "BCN_4"],
        }
    )
    truth = pd.DataFrame(
        {"image": meta.image, "MEL": [1, 1, 1, 0, 0], "NV": [0, 0, 0, 1, 0], "SCC": [0, 0, 0, 0, 1]}
    )
    a, conflicts = cohort(meta, truth)
    b, _ = cohort(meta.iloc[::-1], truth)
    assert conflicts == 0 and a.lesion_id.is_unique and set(a.dx) == {"mel", "nv"}
    assert list(a.image) == list(b.image)
    truth.loc[1, ["MEL", "NV"]] = [0, 1]
    c, conflicts = cohort(meta, truth)
    assert conflicts == 1 and list(c.lesion_id) == ["BCN_3"]


def test_perceptual_screen_checks_reflections():
    a = Image.fromarray(np.random.default_rng(2).integers(0, 255, (80, 70), dtype=np.uint8))
    assert hashes(a)[0] in hashes(a.transpose(Image.Transpose.ROTATE_90))


def test_frozen_artifact_hash_checked_before_load(tmp_path):
    (tmp_path / "head").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="Artefato"):
        FrozenPredictor(
            tmp_path,
            tmp_path,
            {"id": "sq-balanced", "temperature": 1, "artifact": "head", "sha256": "bad"},
        )


@pytest.mark.real
def test_phase2_frozen_real():
    root = Path(os.environ.get("DERMACHECK_ROOT", "."))
    run = Path(os.environ.get("DERMACHECK_PHASE2_RUN", root / "reports/ml/fase2"))
    reference = Path(os.environ.get("DERMACHECK_ML_RUN", root / "reports/ml/referencia"))
    if not (run / "private").exists():
        pytest.skip("Exige ajuste local da fase 2")
    lock = json.loads((run / "freeze.json").read_text())
    baseline = pd.read_csv(reference / "private/partitions.csv")
    assert baseline.groupby("split_group").partition.nunique().max() == 1
    pairs = pd.read_csv(root / "reports/private/pair_evidence.csv").query("group_link")
    part = baseline.set_index("image_id").partition
    assert len(pairs) == 35 and pairs.left_id.map(part).eq(pairs.right_id.map(part)).all()
    assert lock["decision"] == "argmax"
    classifier = FrozenPredictor(root, run)
    with pytest.raises(ValueError, match="Lote vazio"):
        classifier.predict([])
