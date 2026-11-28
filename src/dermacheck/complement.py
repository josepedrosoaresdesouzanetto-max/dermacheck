"""Evidence for visual triage and published cross-lesion matches."""

import subprocess
from itertools import combinations

import numpy as np
import pandas as pd
from PIL import Image, ImageFilter

from .source import digest

REFERENCE = (
    "https://raw.githubusercontent.com/kakumarabhishek/Corrected-Skin-Image-Datasets/"
    "ac655ac5a5b93264c57d69d6d520778d915bfc89/DermaMNIST/"
    "HAM10000_DuplicateConfirmation/AnalysesOutputFiles/"
)
REFERENCES = {
    "newly_discovered_duplicates.csv": "fafe916c6a97c4d6c6de3c7c93eae1f7eb601680692c25ea82c8ef595fca73c7",
    "near_duplicates_different_times.csv": "6c4aff9e4b138c25765045783de8a47273051448da13670bad9087f87530492a",
}
METRICS = ["lap_var", "mean_luma", "black_fraction", "white_fraction", "dark_corners", "thin_dark"]
FLAGS = ["low_detail", "dark", "bright", "border", "linear"]
PRIVATE = ["visual.csv", "pair_evidence.csv", "lesion_cases.csv"]
PUBLIC = ["visual_flags.csv", "strata.csv", "confirmation.csv", "missing_patterns.csv"]


def reference_pairs(root, download=False):
    rows = []
    folder = root / "data/references/duplicate_review"
    for name, sha in REFERENCES.items():
        path = folder / name
        if download and not path.exists():
            folder.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(".part")
            subprocess.run(
                ["curl", "-fsSL", "--retry", "3", "-o", str(part), REFERENCE + name], check=True
            )
            if digest(part) != sha:
                raise ValueError(f"Hash da referência inválido: {name}")
            part.replace(path)
        if digest(path) != sha:
            raise ValueError(f"Hash da referência inválido: {name}")
        data = pd.read_csv(path)
        for r in data.itertuples():
            a, b = sorted((r.from_img.removesuffix(".jpg"), r.to_img.removesuffix(".jpg")))
            rows.append(
                (
                    a,
                    b,
                    "published_match" if name.startswith("newly") else "published_control",
                    r.similarity,
                )
            )
    return pd.DataFrame(rows, columns=["left_id", "right_id", "reference", "published_similarity"])


def visual_metrics(grey):
    # Standard resolution for comparing edge energy and narrow dark structures.
    small = grey.resize((150, 112), Image.Resampling.BOX)
    pixels = np.asarray(small, dtype=np.int16)
    lap = (
        pixels[:-2, 1:-1]
        + pixels[2:, 1:-1]
        + pixels[1:-1, :-2]
        + pixels[1:-1, 2:]
        - 4 * pixels[1:-1, 1:-1]
    )
    corners = np.stack([pixels[:16, :16], pixels[:16, -16:], pixels[-16:, :16], pixels[-16:, -16:]])
    closed = np.asarray(
        small.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)), dtype=np.int16
    )
    histogram = np.asarray(grey.histogram(), dtype=float)
    total = histogram.sum()
    return {
        "lap_var": float(lap.var()),
        "mean_luma": float(histogram @ np.arange(256) / total),
        "black_fraction": histogram[:6].sum() / total,
        "white_fraction": histogram[250:].sum() / total,
        "dark_corners": float((corners < 25).mean()),
        "thin_dark": float(((closed - pixels) > 30).mean()),
    }


def visual_flags(images):
    df = images[["image_id", "width", "height", "format", "mode", "pixel_sha256", *METRICS]].copy()
    specs = [
        ("lap_var", 0.01, "low_detail"),
        ("mean_luma", 0.01, "dark"),
        ("mean_luma", 0.99, "bright"),
        ("dark_corners", 0.99, "border"),
        ("thin_dark", 0.99, "linear"),
    ]
    limits = []
    for metric, q, flag in specs:
        cutoff = float(df[metric].quantile(q))
        mask = df[metric].le(cutoff) if q < 0.5 else df[metric].ge(cutoff)
        # For artifact scores zero means the pattern was absent, even at a tied quantile.
        if flag in ("border", "linear"):
            mask &= df[metric].gt(0)
        df[flag] = mask
        limits.append((flag, metric, q, cutoff, int(mask.sum())))
    return df, pd.DataFrame(limits, columns=["flag", "metric", "quantile", "cutoff", "images"])


def pair_evidence(images, meta, local, refs):
    keys = ["left_id", "right_id"]
    by_id = images.set_index("image_id")
    source = meta.set_index("image_id")
    if refs is None:
        refs = pd.DataFrame(columns=[*keys, "reference", "published_similarity"])
    ids = set(refs.left_id) | set(refs.right_id)
    if ids - set(source.index):
        raise ValueError("IDs de referência ausentes na versão local.")
    # Generate exact matches independently of any perceptual preselection.
    exact = set()
    for col in ["sha256", "pixel_sha256"]:
        for _, group in images.loc[images[col].duplicated(keep=False)].groupby(col):
            exact.update(combinations(sorted(group.image_id), 2))
    all_keys = sorted(
        set(local[keys].itertuples(index=False, name=None))
        | set(refs[keys].itertuples(index=False, name=None))
        | exact
    )
    reference = refs.set_index(keys)
    rows = []
    for a, b in all_keys:
        sa, sb = by_id.loc[a], by_id.loc[b]
        dist = (int(sa.dhash, 16) ^ int(sb.dhash, 16)).bit_count()
        x = np.frombuffer(sa.thumbnail, np.uint8).astype(np.int16)
        y = np.frombuffer(sb.thumbnail, np.uint8).astype(np.int16)
        err = float(np.abs(x - y).mean())
        ref, score = reference.loc[(a, b)].tolist() if (a, b) in reference.index else ("", None)
        same_bytes = sa.sha256 == sb.sha256
        same_pixels = sa.pixel_sha256 == sb.pixel_sha256
        eligible = same_pixels or bool(ref) or (dist <= 2 and err <= 4)
        impact = (
            "identidade inconclusiva; agrupar por precaução"
            if ref == "published_control"
            else "manter no mesmo grupo de partição"
            if eligible
            else "triagem perceptual; sem união"
        )
        rows.append(
            (
                a,
                b,
                source.at[a, "lesion_id"],
                source.at[b, "lesion_id"],
                source.at[a, "dx"],
                source.at[b, "dx"],
                source.at[a, "dx_type"],
                source.at[b, "dx_type"],
                sa.sha256,
                sb.sha256,
                same_bytes,
                same_pixels,
                dist,
                err,
                ref,
                score,
                eligible,
                impact,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            *keys,
            "lesion_left",
            "lesion_right",
            "dx_left",
            "dx_right",
            "method_left",
            "method_right",
            "sha_left",
            "sha_right",
            "same_bytes",
            "same_pixels",
            "distance",
            "rgb_mae",
            "reference",
            "published_similarity",
            "group_link",
            "implication",
        ],
    )


def write_findings(raw, images, evidence, out):
    private = out / "reports/private"
    public = out / "reports/tables"

    def write(df, path):
        df.to_csv(path, index=False, encoding="utf-8-sig", lineterminator="\n")

    visual, limits = visual_flags(images)
    write(visual, private / PRIVATE[0])
    write(evidence, private / PRIVATE[1])
    keys = ["dx", "dx_type", "localization", "dataset"]
    different = raw.groupby("lesion_id")[keys].transform("nunique").gt(1)
    cases = raw.loc[different.any(axis=1)].copy()
    for key in keys:
        cases["multiple_" + key] = different.loc[cases.index, key]
    write(cases.sort_values(["lesion_id", "image_id"]), private / PRIVATE[2])
    write(limits, public / PUBLIC[0])
    profile = raw.copy()
    profile["age"] = profile.age.replace("", "(ausente)")
    strata = []
    for by in ["dataset", "dx"]:
        for variable in ["dx", "sex", "age", "localization", "dx_type"]:
            if by == variable:
                continue
            t = (
                profile.groupby([by, variable])
                .agg(images=("image_id", "size"), lesions=("lesion_id", "nunique"))
                .reset_index()
            )
            t["pct_images"] = 100 * t.images / t.groupby(by).images.transform("sum")
            t["group_key"] = by
            t["variable"] = variable
            strata.append(t.rename(columns={by: "group_value", variable: "value"}))
    write(pd.concat(strata, ignore_index=True), public / PUBLIC[1])
    counts = (
        raw.groupby(["dx", "dx_type"])
        .agg(images=("image_id", "size"), lesions=("lesion_id", "nunique"))
        .reset_index()
    )
    write(counts, public / PUBLIC[2])
    missing = raw.assign(
        age_missing=raw.age.eq(""),
        sex_missing=raw.sex.eq("unknown"),
        site_missing=raw.localization.eq("unknown"),
    )
    cols = ["dataset", "dx", "age_missing", "sex_missing", "site_missing"]
    write(
        missing.groupby(cols)
        .agg(images=("image_id", "size"), lesions=("lesion_id", "nunique"))
        .reset_index(),
        public / PUBLIC[3],
    )
