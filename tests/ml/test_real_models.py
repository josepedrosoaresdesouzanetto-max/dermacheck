import json
import os
from pathlib import Path

import pytest

pytest.importorskip("sklearn")
from dermacheck.ml.review import review


@pytest.mark.real
def test_real_ml_delivery():
    root = Path(os.environ.get("DERMACHECK_ROOT", "."))
    run = Path(os.environ.get("DERMACHECK_ML_RUN", root / "reports/ml/referencia"))
    if not (run / "private/partitions.csv").exists():
        pytest.skip(
            "Execute o experimento e indique DERMACHECK_ML_RUN para a integração com modelos."
        )
    data = review(root, run)
    assert data["images"] == 10015 and data["protected_links_checked"] == 35
    assert len(data["test_replay"]) == 2
    assert json.loads((run / "preflight.json").read_text())["visual_flags"] == 479
