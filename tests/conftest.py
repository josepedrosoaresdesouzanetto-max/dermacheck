import io
import zipfile

import pandas as pd
import pytest
from PIL import Image

from dermacheck.images import scan_images
from dermacheck.metadata import COLUMNS


@pytest.fixture
def raw():
    rows = [
        ["HAM_0000001", "ISIC_0000001", "nv", "histo", "20.0", "female", "back", "vidir_modern"],
        ["HAM_0000001", "ISIC_0000002", "nv", "histo", "20.0", "female", "back", "vidir_modern"],
        ["HAM_0000002", "ISIC_0000003", "bkl", "consensus", "", "unknown", "unknown", "rosendahl"],
    ]
    return pd.DataFrame(rows, columns=COLUMNS, dtype="string")


@pytest.fixture
def images(tmp_path, raw):
    with zipfile.ZipFile(tmp_path / "test.zip", "w") as archive:
        for i, image_id in enumerate(raw.image_id):
            im = Image.new("RGB", (18, 18), "white" if i == 2 else "black")
            blob = io.BytesIO()
            im.save(blob, format="JPEG")
            archive.writestr(image_id + ".jpg", blob.getvalue())
    return scan_images(tmp_path, ["test.zip"])
