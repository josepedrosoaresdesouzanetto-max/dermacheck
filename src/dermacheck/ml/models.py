import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from dermacheck.metadata import FEATURES

from .data import SEED


def features(d):
    if list(d.columns) != FEATURES:
        raise ValueError(f"Esquema preditivo esperado: {FEATURES}")
    x = d.copy()
    x["age"] = pd.to_numeric(x.age, errors="raise").astype(float)
    for col in ["sex", "localization"]:
        x[col] = x[col].astype(object).where(x[col].notna(), np.nan)
    return x


def pipeline(family, params):
    classifiers = {
        "dummy": DummyClassifier(strategy="prior"),
        "logistic": LogisticRegression(max_iter=1500, random_state=SEED),
        "tree": DecisionTreeClassifier(random_state=SEED),
        "forest": RandomForestClassifier(n_estimators=120, n_jobs=2, random_state=SEED),
        "vision": LogisticRegression(max_iter=1500, random_state=SEED),
    }
    clf = classifiers[family].set_params(**params)
    if family == "vision":
        return make_pipeline(StandardScaler(), clf)
    prep = ColumnTransformer(
        [
            (
                "age",
                make_pipeline(
                    SimpleImputer(strategy="median", add_indicator=True), StandardScaler()
                ),
                ["age"],
            ),
            (
                "categorical",
                make_pipeline(
                    SimpleImputer(strategy="constant", fill_value="(missing)"),
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ),
                ["sex", "localization"],
            ),
        ]
    )
    return Pipeline([("prep", prep), ("classifier", clf)])


# First candidate is the untuned reference.
SPACES = {
    "dummy": [{}],
    "logistic": [{"C": c, "class_weight": w} for c in [1, 0.1] for w in [None, "balanced"]],
    "tree": [
        {"max_depth": depth, "min_samples_leaf": leaf, "class_weight": w}
        for depth, leaf in [(4, 10), (8, 15), (12, 25)]
        for w in [None, "balanced"]
    ],
    "forest": [
        {"max_depth": depth, "min_samples_leaf": leaf, "class_weight": w}
        for depth, leaf in [(8, 5), (None, 5), (10, 15)]
        for w in [None, "balanced"]
    ],
    "vision": [{"C": c, "class_weight": w} for c in [0.01, 0.1] for w in [None, "balanced"]],
}
