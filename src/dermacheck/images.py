"""Inspeção em memória dos JPEGs em ZIP. Nunca materializa EXIF textual."""

import hashlib
import io
import itertools
import zipfile
from collections import defaultdict
from pathlib import PurePosixPath

import numpy as np
import pandas as pd
from PIL import Image

from .complement import visual_metrics
from .source import ZIP_NAMES


def scan_images(raw, archives=ZIP_NAMES):
    rows = []
    for archive in archives:
        with zipfile.ZipFile(raw / archive) as z:
            for entry in z.infolist():
                if entry.is_dir():
                    continue
                name = entry.filename
                row = {
                    "image_id": PurePosixPath(name).stem,
                    "archive": archive,
                    "member": name,
                    "bytes": entry.file_size,
                    "error": "",
                    "format": "",
                    "width": 0,
                    "height": 0,
                    "sha256": "",
                    "dhash": "",
                    "exif_tags": 0,
                    "gps": False,
                    "xmp": False,
                    "iptc": False,
                    "comment": False,
                    "flat": False,
                    "mode": "",
                    "thumbnail": b"",
                }
                try:
                    content = z.read(entry)  # zipfile verifica CRC ao atingir o fim.
                    row["sha256"] = hashlib.sha256(content).hexdigest()
                    with Image.open(io.BytesIO(content)) as im:
                        im.verify()
                    with Image.open(io.BytesIO(content)) as im:
                        im.load()
                        exif = im.getexif()
                        grey = im.convert("L")
                        row.update(visual_metrics(grey))
                        rgb = im.convert("RGB")
                        h = hashlib.sha256(
                            im.width.to_bytes(4, "big") + im.height.to_bytes(4, "big")
                        )
                        h.update(rgb.tobytes())
                        row["pixel_sha256"] = h.hexdigest()
                        small = np.array(grey.resize((9, 8), Image.Resampling.LANCZOS))
                        bits = np.packbits(small[:, 1:] > small[:, :-1]).tobytes()
                        thumbnail = rgb.resize((32, 32), Image.Resampling.LANCZOS)
                        row.update(
                            thumbnail=thumbnail.tobytes(),
                            format=im.format,
                            mode=im.mode,
                            width=im.width,
                            height=im.height,
                            dhash=bits.hex(),
                            exif_tags=len(exif),
                            gps=34853 in exif,
                            xmp="xmp" in im.info or b"ns.adobe.com/xap" in content,
                            iptc="photoshop" in im.info,
                            comment="comment" in im.info,
                            flat=grey.getextrema()[0] == grey.getextrema()[1],
                        )
                except (OSError, ValueError, SyntaxError, zipfile.BadZipFile) as err:
                    row["error"] = type(err).__name__
                rows.append(row)
    return pd.DataFrame(rows).sort_values(["image_id", "archive", "member"]).reset_index(drop=True)


def similar_pairs(images):
    """Three disjoint bit bands guarantee recall within Hamming distance two."""
    groups = defaultdict(list)
    pairs = []
    thumbs = {
        r.image_id: np.frombuffer(r.thumbnail, dtype=np.uint8).astype("int16")
        for r in images.itertuples()
        if r.thumbnail
    }
    for row in images.itertuples():
        if not row.dhash:
            continue
        value = int(row.dhash, 16)
        keys = [
            (0, value >> 42),
            (1, (value >> 21) & ((1 << 21) - 1)),
            (2, value & ((1 << 21) - 1)),
        ]
        candidates = set(itertools.chain.from_iterable(groups[key] for key in keys))
        for other, previous, sha in sorted(candidates):
            distance = (value ^ previous).bit_count()
            if distance <= 2:
                # Independent color-distance check limits collisions on smooth backgrounds.
                delta = float(np.abs(thumbs[other] - thumbs[row.image_id]).mean())
                pairs.append((other, row.image_id, distance, sha == row.sha256, delta))
        for key in keys:
            groups[key].append((row.image_id, value, row.sha256))
    return pd.DataFrame(pairs, columns=["left_id", "right_id", "distance", "same_bytes", "rgb_mae"])


def split_groups(frame, pairs):
    parents = {v: v for v in frame.lesion_id.unique()}

    def find(value):
        while parents[value] != value:
            parents[value] = parents[parents[value]]
            value = parents[value]
        return value

    lesions = frame.set_index("image_id").lesion_id.to_dict()
    links = pairs["group_link"] if "group_link" in pairs else pairs.same_bytes | pairs.rgb_mae.le(4)
    for pair in pairs.loc[links].itertuples():
        a, b = sorted([find(lesions[pair.left_id]), find(lesions[pair.right_id])])
        parents[b] = a
    return frame.lesion_id.map(lambda v: find(v)).astype("string")
