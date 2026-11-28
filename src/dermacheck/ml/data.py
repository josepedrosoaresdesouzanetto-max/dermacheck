import json

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split

from dermacheck.metadata import DOMAINS, FEATURES, check_partition
from dermacheck.pipeline import EDA_FILE, ML_FILE, validate
from dermacheck.source import CSV, digest

SEED = 2026
LABELS = sorted(DOMAINS["dx"])


def partition(d):
    if d.groupby("split_group").dx.nunique().ne(1).any() or d.split_group.isna().any():
        raise ValueError("Estratificação exige grupos íntegros com classe homogênea.")
    groups = d.groupby("split_group").dx.first().sort_index()
    train, rest = train_test_split(groups.index, test_size=0.30, stratify=groups, random_state=SEED)
    valid, test = train_test_split(
        rest, test_size=0.5, stratify=groups.loc[rest], random_state=SEED
    )
    mapping = {
        g: part
        for part, idx in [("train", train), ("validation", valid), ("test", test)]
        for g in idx
    }
    p = d.split_group.map(mapping)
    check_partition(d, pd.DataFrame({"image_id": d.image_id, "partition": p}))
    return p


def folds(d):
    g = d.groupby("split_group").dx.first().sort_index()
    for a, b in StratifiedKFold(3, shuffle=True, random_state=SEED).split(g.index, g):
        yield (
            np.flatnonzero(d.split_group.isin(g.index[a])),
            np.flatnonzero(d.split_group.isin(g.index[b])),
        )


def load_data(root):
    validate(root)
    d = pd.read_parquet(root / ML_FILE)
    eda = pd.read_parquet(root / EDA_FILE)
    d = d.merge(
        eda[["image_id", "dataset", "missing_fields"]], on="image_id", validate="one_to_one"
    )
    d["partition"] = partition(d)
    keyed = d.set_index("image_id")
    pub = pd.read_csv(root / "reports/private/pair_evidence.csv")
    links = pub[pub.group_link]
    if not links.left_id.map(keyed.partition).eq(links.right_id.map(keyed.partition)).all():
        raise ValueError("Par protegido dividido")
    raw = pd.read_csv(root / "data/raw" / CSV)
    if raw.set_index("image_id").dx.to_dict() != keyed.dx.to_dict():
        raise ValueError("Rótulos divergentes")
    visuals = pd.read_csv(root / "reports/private/visual.csv").set_index("image_id")
    flag = visuals[["low_detail", "dark", "bright", "border", "linear"]].any(axis=1)
    d["visual_flag"] = d.image_id.map(flag)
    if d.visual_flag.isna().any():
        raise ValueError("Triagem visual incompleta")
    receipt = root / "data/manifests/delivery.json"
    audit = {
        "images": len(d),
        "lesions": d.lesion_id.nunique(),
        "groups": d.split_group.nunique(),
        "repeated_lesions": int(d.lesion_id.value_counts().gt(1).sum()),
        "protected_links": len(links),
        "cross_lesion_links": int(links.lesion_left.ne(links.lesion_right).sum()),
        "changed_group_rows": int(d.split_group.ne(d.lesion_id).sum()),
        "visual_flags": int(d.visual_flag.sum()),
        "exact_pairs": int(pub.same_bytes.sum()),
        "missing": {k: int(d[k].isna().sum()) for k in FEATURES},
        "classes": d.dx.value_counts().to_dict(),
        "receipt_sha256": digest(receipt),
        "input_parquet_sha256": json.loads(receipt.read_text())["outputs"][ML_FILE],
    }
    return d, audit
