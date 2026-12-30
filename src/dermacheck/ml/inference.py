from pathlib import Path

import joblib

from dermacheck.source import digest

from .models import features


def load_local(path, expected_sha):
    path = Path(path)
    if digest(path) != expected_sha:
        raise ValueError("SHA-256 do modelo divergente")
    return joblib.load(path)


def predict_metadata(model, frame):
    return model.predict_proba(features(frame))
