"""Species side-table helpers for EDA / modelling prep.

Species side-table grain (``modelling_panel_species``)
------------------------------------------------------
One row per observed VectorNet **unit** × distinct ``scientific_name`` with
``detection_count >= 1`` (Tier 1 + Tier 2, ``spatial_tier`` convention),
produced by notebook ``10``.

Unit keys are ``UNIT_KEY_COLS`` only. The schema is exactly
``SPECIES_LONG_COLS`` — **no** ``pathogen_name``.

The framed modelling handoff is the causal monthly panel
(``specs/05`` / ``causal_monthly_panel.parquet``), not a pathogen-long
unit panel.

Locked modelling species rule
-----------------------------
``FEATURE_COLS`` species counts are the **closed** set from
``priority_vector_taxa.csv``, named ``vector_count_<feature_slug>``, 0-filled when
absent. Attach them only via unit-grain pivot then merge
(``attach_priority_species_features``) when a late pivot is needed.

Frequency pivots over the full species-long table are allowed for exploratory
EDA only — they are **not** the modelling / ``train.py`` handoff contract.
"""

from __future__ import annotations

import pandas as pd

# Observed VectorNet unit (before pathogen explosion). No pathogen_name.
UNIT_KEY_COLS: list[str] = [
    "spatial_tier",
    "h3_cell",
    "country_iso2",
    "year",
    "month",
    "vector_group",
]

# Complete long species schema (unit × scientific_name). No pathogen_name.
SPECIES_LONG_COLS: list[str] = UNIT_KEY_COLS + ["scientific_name", "detection_count"]


def _merge_key_frame(df: pd.DataFrame, keys: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """Copy join keys with NA sentinels so pandas merge matches nulls (Tier 2)."""
    out = df.copy()
    merge_keys: list[str] = []
    for col in keys:
        mk = f"_mk_{col}"
        merge_keys.append(mk)
        if col in {"year", "month"}:
            out[mk] = pd.to_numeric(out[col], errors="coerce").fillna(-1).astype("int64")
        elif pd.api.types.is_numeric_dtype(out[col]):
            out[mk] = out[col].fillna(-1)
        else:
            out[mk] = out[col].astype("string").fillna("__NA__")
    return out, merge_keys


def priority_count_columns(priority_taxa: pd.DataFrame) -> list[str]:
    """Locked modelling columns ``vector_count_<feature_slug>`` from priority taxa."""
    slugs = priority_taxa["feature_slug"].astype(str).tolist()
    return [f"vector_count_{slug}" for slug in slugs]


def validate_species_long(species_long: pd.DataFrame) -> pd.DataFrame:
    """Assert species side-table grain and return a column-ordered copy.

    Grain: observed VectorNet unit × distinct ``scientific_name`` (before
    pathogen explosion). Rejects ``pathogen_name``. Requires
    ``SPECIES_LONG_COLS``; ``detection_count >= 1``; unique unit × name.
    """
    if "pathogen_name" in species_long.columns:
        raise ValueError(
            "species_long must not include pathogen_name "
            "(grain is unit × scientific_name, before pathogen explosion)"
        )
    missing = [c for c in SPECIES_LONG_COLS if c not in species_long.columns]
    if missing:
        raise ValueError(f"species_long missing columns: {missing}")

    out = species_long.loc[:, SPECIES_LONG_COLS].copy()
    if out.empty:
        empty = pd.DataFrame(
            {
                "spatial_tier": pd.Series(dtype="string"),
                "h3_cell": pd.Series(dtype="string"),
                "country_iso2": pd.Series(dtype="string"),
                "year": pd.Series(dtype="int64"),
                "month": pd.Series(dtype="int64"),
                "vector_group": pd.Series(dtype="string"),
                "scientific_name": pd.Series(dtype="string"),
                "detection_count": pd.Series(dtype="int64"),
            }
        )
        return empty

    out["year"] = pd.to_numeric(out["year"], errors="coerce").astype("int64")
    out["month"] = pd.to_numeric(out["month"], errors="coerce").astype("int64")
    out["detection_count"] = pd.to_numeric(out["detection_count"], errors="coerce").astype(
        "int64"
    )

    if int((out["detection_count"].fillna(0) < 1).sum()) > 0:
        raise ValueError(
            "species_long detection_count must be >= 1 "
            "(no zero-filled absent taxa)"
        )
    dup = out.duplicated(UNIT_KEY_COLS + ["scientific_name"], keep=False)
    if bool(dup.any()):
        n_dup = int(out.loc[dup, UNIT_KEY_COLS + ["scientific_name"]].drop_duplicates().shape[0])
        raise ValueError(
            f"species_long grain violated: {n_dup} duplicate unit × scientific_name keys"
        )
    return out.reset_index(drop=True)


def build_species_long_for_units(
    detections: pd.DataFrame,
    units: pd.DataFrame,
    *,
    join_keys: list[str],
) -> pd.DataFrame:
    """Build long species rows for pre-explode ``units`` from detection rows.

    ``join_keys`` are the VectorNet unit keys for this tier (Tier 1:
    ``h3_cell, year, month, vector_group``; Tier 2:
    ``country_iso2, year, month, vector_group``). ``units`` must already carry
    ``UNIT_KEY_COLS`` (including ``spatial_tier`` and tier metadata).
    """
    missing_det = [c for c in join_keys + ["scientific_name"] if c not in detections.columns]
    if missing_det:
        raise ValueError(f"detections missing columns: {missing_det}")
    missing_units = [c for c in UNIT_KEY_COLS if c not in units.columns]
    if missing_units:
        raise ValueError(f"units missing columns: {missing_units}")

    empty = pd.DataFrame(columns=SPECIES_LONG_COLS)
    if units.empty:
        return validate_species_long(empty)

    work = detections.loc[
        detections["scientific_name"].fillna("").astype(str).str.len() > 0,
        join_keys + ["scientific_name"],
    ].copy()
    if work.empty:
        return validate_species_long(empty)

    tall = (
        work.groupby(join_keys + ["scientific_name"], dropna=False)
        .size()
        .rename("detection_count")
        .reset_index()
    )
    tall = tall.loc[tall["detection_count"] >= 1]
    if tall.empty:
        return validate_species_long(empty)

    unit_meta = units.loc[:, UNIT_KEY_COLS].drop_duplicates()
    out = tall.merge(unit_meta, on=join_keys, how="inner")
    return validate_species_long(out)


def assert_species_aligned_to_units(
    species_long: pd.DataFrame,
    units: pd.DataFrame,
) -> None:
    """Cheap alignment asserts vs pre-explode panel skeleton units.

    1. Every species unit key is in the skeleton (species units ⊆ units).
    2. Per unit, ``species_richness`` equals ``nunique(scientific_name)`` in
       the species table (0 when the unit has no species rows).
    """
    species = validate_species_long(species_long)
    if "species_richness" not in units.columns:
        raise ValueError("units must include species_richness for alignment asserts")
    skeleton = units.loc[:, UNIT_KEY_COLS + ["species_richness"]].drop_duplicates(
        UNIT_KEY_COLS
    )

    sp_units, mkeys = _merge_key_frame(
        species.loc[:, UNIT_KEY_COLS].drop_duplicates(), UNIT_KEY_COLS
    )
    sk_keys, _ = _merge_key_frame(skeleton.loc[:, UNIT_KEY_COLS], UNIT_KEY_COLS)
    chk = sp_units.merge(
        sk_keys.loc[:, mkeys].assign(_in_skel=1),
        on=mkeys,
        how="left",
    )
    n_missing = int(chk["_in_skel"].isna().sum())
    if n_missing:
        raise AssertionError(
            f"species unit keys not in panel skeleton: {n_missing} units"
        )

    rich = (
        species.groupby(UNIT_KEY_COLS, dropna=False)["scientific_name"]
        .nunique()
        .rename("_n_species")
        .reset_index()
    )
    left, mkeys = _merge_key_frame(skeleton, UNIT_KEY_COLS)
    right, _ = _merge_key_frame(rich, UNIT_KEY_COLS)
    right = right.drop(columns=UNIT_KEY_COLS)
    cmp = left.merge(right, on=mkeys, how="left")
    cmp["_n_species"] = cmp["_n_species"].fillna(0).astype(int)
    bad = cmp["species_richness"].astype(int) != cmp["_n_species"]
    if bool(bad.any()):
        raise AssertionError(
            f"species_richness mismatch vs species table on {int(bad.sum())} units"
        )


def pivot_priority_species_at_units(
    species_long: pd.DataFrame,
    priority_taxa: pd.DataFrame,
    *,
    unit_keys: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Pivot long species counts to the **locked** priority wide set at unit grain.

    Grain of ``species_long``: one row per unit × ``scientific_name`` (no
    ``pathogen_name``; before pathogen explosion). Column set is exactly
    ``priority_taxa`` → ``vector_count_<feature_slug>`` (absent → ``0``). Not a
    frequency-selected open set. If ``unit_keys`` is given, restrict and
    left-align to those units.
    """
    work = validate_species_long(species_long)

    name_to_slug = (
        priority_taxa.drop_duplicates(subset=["scientific_name"])
        .set_index("scientific_name")["feature_slug"]
        .astype(str)
        .to_dict()
    )
    slugs = priority_taxa["feature_slug"].astype(str).tolist()
    count_cols = [f"vector_count_{slug}" for slug in slugs]
    if unit_keys is not None:
        units = unit_keys.loc[:, UNIT_KEY_COLS].drop_duplicates()
        left, mkeys = _merge_key_frame(units, UNIT_KEY_COLS)
        right, _ = _merge_key_frame(work, UNIT_KEY_COLS)
        # Keep unit keys from the left only (avoid _x/_y suffixes).
        right = right.drop(columns=UNIT_KEY_COLS)
        work = left.merge(right, on=mkeys, how="inner").drop(columns=mkeys)

    work["_slug"] = work["scientific_name"].map(name_to_slug)
    work = work.loc[work["_slug"].notna()].copy()

    if unit_keys is not None:
        base = unit_keys.loc[:, UNIT_KEY_COLS].drop_duplicates().copy()
    else:
        base = work.loc[:, UNIT_KEY_COLS].drop_duplicates().copy()

    if work.empty:
        wide = base.copy()
        for col in count_cols:
            wide[col] = 0
        return wide.reset_index(drop=True)

    tall = (
        work.groupby(UNIT_KEY_COLS + ["_slug"], dropna=False)["detection_count"]
        .sum()
        .reset_index()
    )
    pivoted = (
        tall.pivot_table(
            index=UNIT_KEY_COLS,
            columns="_slug",
            values="detection_count",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
    )
    pivoted.columns = [
        c if c in UNIT_KEY_COLS else f"vector_count_{c}" for c in pivoted.columns
    ]

    base_m, mkeys = _merge_key_frame(base, UNIT_KEY_COLS)
    piv_m, _ = _merge_key_frame(pivoted, UNIT_KEY_COLS)
    piv_m = piv_m.drop(columns=UNIT_KEY_COLS)
    wide = base_m.merge(piv_m, on=mkeys, how="left").drop(columns=mkeys)
    for col in count_cols:
        if col not in wide.columns:
            wide[col] = 0
        wide[col] = wide[col].fillna(0).astype(int)
    return wide.loc[:, UNIT_KEY_COLS + count_cols].reset_index(drop=True)


def attach_priority_species_features(
    panel: pd.DataFrame,
    species_long: pd.DataFrame,
    priority_taxa: pd.DataFrame,
) -> pd.DataFrame:
    """Attach locked priority ``vector_count_*`` via unit-grain pivot, then merge.

    Modelling contract: columns come only from ``priority_taxa`` (closed set).

    Correct order (pathogen-long panel):

    1. Distinct unit keys from ``panel``
    2. Restrict + pivot ``species_long`` at unit grain (priority taxa only)
    3. Left-merge wide counts onto ``panel`` (broadcast across pathogens)

    Do **not** join species-long onto pathogen-long rows before pivoting.
    Do **not** replace the priority set with ad-hoc frequency columns for handoff.
    """
    n_in = len(panel)
    out = panel.copy()
    drop_cols = [c for c in out.columns if c.startswith("vector_count_")]
    if drop_cols:
        out = out.drop(columns=drop_cols)

    unit_keys = out.loc[:, UNIT_KEY_COLS].drop_duplicates()
    wide = pivot_priority_species_at_units(
        species_long, priority_taxa, unit_keys=unit_keys
    )
    count_cols = priority_count_columns(priority_taxa)

    left, mkeys = _merge_key_frame(out, UNIT_KEY_COLS)
    right, _ = _merge_key_frame(wide, UNIT_KEY_COLS)
    right = right.drop(columns=UNIT_KEY_COLS)
    merged = left.merge(right, on=mkeys, how="left").drop(columns=mkeys)
    for col in count_cols:
        merged[col] = merged[col].fillna(0).astype(int)

    if len(merged) != n_in:
        raise AssertionError(
            f"unit-grain species merge changed row count: {n_in} -> {len(merged)} "
            "(likely joined species-long before pivot)"
        )
    return merged.reset_index(drop=True)


def species_long_from_priority_wide(
    panel: pd.DataFrame,
    priority_taxa: pd.DataFrame,
) -> pd.DataFrame:
    """Transitional long table from existing wide ``vector_count_*`` on the panel.

    Dedupes to unit grain, melts non-zero priority counts. Used until
    ``modelling_panel_species.parquet`` is produced by merge notebook 10.
    """
    count_cols = priority_count_columns(priority_taxa)
    missing = [c for c in count_cols if c not in panel.columns]
    if missing:
        raise ValueError(f"panel missing priority columns: {missing[:5]}...")

    slug_to_name = (
        priority_taxa.drop_duplicates(subset=["feature_slug"])
        .set_index("feature_slug")["scientific_name"]
        .to_dict()
    )
    units = panel.loc[:, UNIT_KEY_COLS + count_cols].drop_duplicates(UNIT_KEY_COLS)
    long = units.melt(
        id_vars=UNIT_KEY_COLS,
        value_vars=count_cols,
        var_name="_count_col",
        value_name="detection_count",
    )
    long = long.loc[long["detection_count"].fillna(0).gt(0)].copy()
    long["feature_slug"] = long["_count_col"].str.removeprefix("vector_count_")
    long["scientific_name"] = long["feature_slug"].map(slug_to_name)
    long = long.loc[long["scientific_name"].notna()]
    long["detection_count"] = long["detection_count"].astype(int)
    return validate_species_long(long.loc[:, SPECIES_LONG_COLS])
