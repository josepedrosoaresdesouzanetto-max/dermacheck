import numpy as np
import pandas as pd
import pytest
from PIL import Image, ImageFilter

from dermacheck.complement import pair_evidence, visual_flags, visual_metrics
from dermacheck.images import similar_pairs, split_groups
from dermacheck.metadata import check_partition


def test_old_partition_column_cannot_hide_overlap(raw):
    ml = raw.assign(split_group=raw.lesion_id, partition=["train", "train", "test"])
    proposal = pd.DataFrame({"image_id": ml.image_id, "partition": ["train", "test", "test"]})
    with pytest.raises(ValueError, match="Sobreposição"):
        check_partition(ml, proposal)


@pytest.mark.parametrize("key", ["lesion_id", "split_group", "image_id"])
def test_missing_group_keys_block_partition(raw, key):
    ml = raw.assign(split_group=raw.lesion_id)
    ml.loc[0, key] = pd.NA
    proposal = pd.DataFrame({"image_id": ml.image_id, "partition": ["train", "train", "test"]})
    with pytest.raises(ValueError, match="Chaves ausentes"):
        check_partition(ml, proposal)


def test_blur_metrics_respond_to_known_blur():
    y, x = np.indices((112, 150))
    im = Image.fromarray(((x // 4 + y // 4) % 2 * 200 + 24).astype(np.uint8))
    assert (
        visual_metrics(im)["lap_var"]
        > visual_metrics(im.filter(ImageFilter.GaussianBlur(3)))["lap_var"]
    )


@pytest.mark.parametrize(("level", "field"), [(0, "black_fraction"), (255, "white_fraction")])
def test_luma_extremes(level, field):
    m = visual_metrics(Image.new("L", (80, 60), level))
    assert m[field] == 1 and m["mean_luma"] == level and m["lap_var"] == 0


def test_dark_line_signal():
    a = np.full((112, 150), 200, np.uint8)
    a[:, 60] = 0
    assert visual_metrics(Image.fromarray(a))["thin_dark"] > 0
    assert visual_metrics(Image.new("L", (150, 112), 200))["thin_dark"] == 0


def test_corners_and_overlapping_flags(images):
    v, t = visual_flags(images)
    assert (t.images >= 0).all()
    assert v.loc[v.image_id.eq("ISIC_0000003"), "bright"].item()
    assert not v.linear.any()
    assert v.border.sum() == 2


def test_published_edges_apply_transitively(raw, images):
    raw = raw.assign(lesion_id=["HAM_0000001", "HAM_0000002", "HAM_0000003"])
    refs = pd.DataFrame(
        [["ISIC_0000002", "ISIC_0000003", "published_control", 0.9]],
        columns=["left_id", "right_id", "reference", "published_similarity"],
    )
    pairs = pair_evidence(images, raw, similar_pairs(images), refs)
    assert pairs.same_bytes.sum() == 1
    assert pairs.loc[pairs.reference.ne(""), "group_link"].all()
    assert split_groups(raw, pairs).nunique() == 1


def test_unknown_reference_rejected(raw, images):
    refs = pd.DataFrame(
        [["missing", "other", "published_match", 1.0]],
        columns=["left_id", "right_id", "reference", "published_similarity"],
    )
    with pytest.raises(ValueError, match="IDs de referência"):
        pair_evidence(images, raw, similar_pairs(images), refs)


def test_decoded_match_independent_of_file_hash(raw, images):
    images = images.copy()
    images.loc[1, "sha256"] = "a" * 64
    evidence = pair_evidence(images, raw, similar_pairs(images), None)
    match = evidence[evidence.same_pixels].iloc[0]
    assert not match.same_bytes and match.group_link
