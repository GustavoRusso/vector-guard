"""Causal monthly modelling panel (parallel to B2).

Inputs (read-only): ``vectors_species_monthly`` and ``virus_monthly`` only,
plus the pathogen↔vector_group map. MUST NOT read ``modelling_panel.parquet``.

Canonical contract after lock: ``specs/05-causal-monthly-panel.md``.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd

# Host-class membership (FR-014 / HOST-V, HOST-F, HOST-X).
# Vector-host class: virus host_group == row vector_group (mosquito|tick|biting_midge|sandfly).
FINAL_HOST_GROUPS: frozenset[str] = frozenset(
    {"human", "bird", "livestock", "wildlife_mammal"}
)
EXCLUDED_HOST_GROUPS: frozenset[str] = frozenset({"lab", "unknown"})

LABEL_HORIZON_CALENDAR_MONTHS: int = 24
PRIOR_HISTORY_MONTHS: int = 12

CAUSAL_PANEL_PK: list[str] = [
    "h3_cell",
    "year",
    "month",
    "scientific_name",
    "pathogen_name",
]

CAUSAL_PANEL_COLS: list[str] = [
    "h3_cell",
    "year",
    "month",
    "scientific_name",
    "pathogen_name",
    "vector_group",
    "individual_count",
    "observation_count",
    "sampling_protocol_count",
    "ever_before_vector_host",
    "months_since_last_prior_vector_host",
    "prior_12m_detection_count_vector_host",
    "ever_before_final_host",
    "months_since_last_prior_final_host",
    "prior_12m_detection_count_final_host",
    "pathogen_within_2y_vector_host",
    "pathogen_within_2y_final_host",
    "label_window_end_year",
    "label_window_end_month",
    "follow_up_complete",
]

_VECTOR_EFFORT_COLS: list[str] = [
    "individual_count",
    "observation_count",
    "sampling_protocol_count",
]


def month_period(year: int | pd.Series, month: int | pd.Series) -> int | pd.Series:
    """Encode calendar month as ``year * 12 + (month - 1)`` (research R2)."""
    return year * 12 + (month - 1)


def add_calendar_months(
    year: int, month: int, delta: int
) -> tuple[int, int]:
    """Shift ``(year, month)`` by ``delta`` calendar months; month stays in 1..12."""
    period = int(month_period(year, month)) + int(delta)
    out_year, rem = divmod(period, 12)
    return out_year, rem + 1


def period_to_year_month(period: int) -> tuple[int, int]:
    """Inverse of ``month_period``."""
    year, rem = divmod(int(period), 12)
    return year, rem + 1


def _key_present(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return series.notna()
    as_str = series.astype("string")
    return as_str.notna() & (as_str.str.strip() != "")


def aggregate_virus_by_host(virus_monthly: pd.DataFrame) -> pd.DataFrame:
    """Aggregate virus monthly to host_group grain (FR-010).

    PK: ``(h3_cell, year, month, pathogen_name, host_group)``.
    Drops null/empty ``h3_cell`` or ``pathogen_name``. Sums ``detections_count``.
    """
    required = [
        "h3_cell",
        "year",
        "month",
        "pathogen_name",
        "host_group",
        "detections_count",
    ]
    missing = [c for c in required if c not in virus_monthly.columns]
    if missing:
        raise ValueError(f"virus_monthly missing columns: {missing}")

    work = virus_monthly.loc[
        _key_present(virus_monthly["h3_cell"])
        & _key_present(virus_monthly["pathogen_name"])
    ].copy()
    keys = ["h3_cell", "year", "month", "pathogen_name", "host_group"]
    out = (
        work.groupby(keys, dropna=False, as_index=False)["detections_count"]
        .sum()
    )
    out["detections_count"] = out["detections_count"].astype("int64")
    out["year"] = out["year"].astype("int64")
    out["month"] = out["month"].astype("int64")
    return out.reset_index(drop=True)


def assert_causal_panel_contract(panel_df: pd.DataFrame) -> None:
    """Raise if panel violates the causal handoff contract (column order + unique PK)."""
    if list(panel_df.columns) != CAUSAL_PANEL_COLS:
        raise ValueError(
            "causal panel columns mismatch contract order.\n"
            f"expected={CAUSAL_PANEL_COLS}\n"
            f"actual={list(panel_df.columns)}"
        )
    dup = panel_df.duplicated(subset=CAUSAL_PANEL_PK, keep=False)
    if bool(dup.any()):
        n = int(dup.sum())
        raise ValueError(f"causal panel has {n} rows with duplicate PK {CAUSAL_PANEL_PK}")


def pathogen_map_from_taxon_map(taxon_map: Any) -> pd.DataFrame:
    """Build ``(pathogen_name, vector_group)`` frame from ``VIRUS_VECTOR_TAXON_MAP``-like rows."""
    rows = [
        {"pathogen_name": t["pathogen"], "vector_group": t["vector_group"]}
        for t in taxon_map
    ]
    return pd.DataFrame(rows).drop_duplicates().reset_index(drop=True)


def build_causal_skeleton(
    vectors_species_monthly: pd.DataFrame,
    pathogen_map: pd.DataFrame,
) -> pd.DataFrame:
    """Explode vector species-months × pathogens sharing ``vector_group`` (FR-006).

    Rows whose ``vector_group`` has no mapped pathogens are dropped.
    """
    vec_required = [
        "h3_cell",
        "year",
        "month",
        "scientific_name",
        "vector_group",
        *_VECTOR_EFFORT_COLS,
    ]
    missing = [c for c in vec_required if c not in vectors_species_monthly.columns]
    if missing:
        raise ValueError(f"vectors_species_monthly missing columns: {missing}")
    map_missing = [c for c in ("pathogen_name", "vector_group") if c not in pathogen_map.columns]
    if map_missing:
        raise ValueError(f"pathogen_map missing columns: {map_missing}")

    pmap = pathogen_map.loc[:, ["pathogen_name", "vector_group"]].drop_duplicates()
    skeleton = vectors_species_monthly.loc[:, vec_required].merge(
        pmap, on="vector_group", how="inner"
    )
    return skeleton.reset_index(drop=True)


def _virus_max_period(virus_host_agg: pd.DataFrame) -> int:
    if virus_host_agg.empty:
        return -1
    periods = month_period(
        virus_host_agg["year"].astype("int64"),
        virus_host_agg["month"].astype("int64"),
    )
    return int(periods.max())


def _prepare_virus_events(virus_host_agg: pd.DataFrame) -> pd.DataFrame:
    """Tag periods; drop lab/unknown for feature/label use."""
    work = virus_host_agg.copy()
    work = work.loc[~work["host_group"].isin(EXCLUDED_HOST_GROUPS)].copy()
    work["_v_period"] = month_period(
        work["year"].astype("int64"), work["month"].astype("int64")
    )
    work["detections_count"] = work["detections_count"].astype("int64")
    return work


def _attach_history_class(
    skeleton: pd.DataFrame,
    virus_events: pd.DataFrame,
    *,
    class_key: str,
    join_on: list[str],
) -> pd.DataFrame:
    """Attach ever_before / months_since_last_prior / prior_12m for one host class."""
    ever_col = f"ever_before_{class_key}"
    since_col = f"months_since_last_prior_{class_key}"
    prior_col = f"prior_12m_detection_count_{class_key}"

    left = skeleton.loc[:, ["_row_id", "_period", *join_on]].copy()
    merged = left.merge(
        virus_events.loc[:, [*join_on, "_v_period", "detections_count"]],
        on=join_on,
        how="left",
    )
    prior_mask = merged["_v_period"].notna() & (merged["_v_period"] < merged["_period"])
    prior = merged.loc[prior_mask].copy()

    if prior.empty:
        out = skeleton.loc[:, ["_row_id"]].copy()
        out[ever_col] = 0
        out[since_col] = pd.NA
        out[prior_col] = 0
        return out

    last_prior = (
        prior.groupby("_row_id", as_index=False)["_v_period"]
        .max()
        .rename(columns={"_v_period": "_last_prior"})
    )
    window = prior.loc[
        prior["_v_period"] >= (prior["_period"] - PRIOR_HISTORY_MONTHS)
    ]
    prior_12 = (
        window.groupby("_row_id", as_index=False)["detections_count"]
        .sum()
        .rename(columns={"detections_count": prior_col})
    )

    out = skeleton.loc[:, ["_row_id", "_period"]].merge(last_prior, on="_row_id", how="left")
    out = out.merge(prior_12, on="_row_id", how="left")
    out[ever_col] = out["_last_prior"].notna().astype("int64")
    out[since_col] = (out["_period"] - out["_last_prior"]).astype("Int64")
    out.loc[out["_last_prior"].isna(), since_col] = pd.NA
    out[prior_col] = out[prior_col].fillna(0).astype("int64")
    return out.loc[:, ["_row_id", ever_col, since_col, prior_col]]


def attach_host_class_history(
    skeleton: pd.DataFrame,
    virus_host_agg: pd.DataFrame,
) -> pd.DataFrame:
    """Add FR-015 history columns (virus months strictly before T; no host-class pooling)."""
    sk = skeleton.copy()
    sk["_row_id"] = np.arange(len(sk), dtype="int64")
    sk["_period"] = month_period(sk["year"].astype("int64"), sk["month"].astype("int64"))

    virus = _prepare_virus_events(virus_host_agg)

    # Vector-host: join on host_group == vector_group
    virus_vh = virus.rename(columns={"host_group": "vector_group"})
    hist_vh = _attach_history_class(
        sk, virus_vh, class_key="vector_host", join_on=["h3_cell", "pathogen_name", "vector_group"]
    )

    virus_fh = virus.loc[virus["host_group"].isin(FINAL_HOST_GROUPS)].copy()
    hist_fh = _attach_history_class(
        sk, virus_fh, class_key="final_host", join_on=["h3_cell", "pathogen_name"]
    )

    out = sk.merge(hist_vh, on="_row_id", how="left").merge(hist_fh, on="_row_id", how="left")
    return out.drop(columns=["_row_id", "_period"]).reset_index(drop=True)


def _label_any_in_window(
    skeleton: pd.DataFrame,
    virus_events: pd.DataFrame,
    *,
    join_on: list[str],
    end_period: pd.Series,
) -> pd.Series:
    """Return 0/1 per skeleton row: any virus event with period in [T, end] inclusive."""
    left = skeleton.loc[:, ["_row_id", "_period", *join_on]].copy()
    left["_end"] = end_period.to_numpy()
    merged = left.merge(
        virus_events.loc[:, [*join_on, "_v_period"]],
        on=join_on,
        how="left",
    )
    hit = (
        merged["_v_period"].notna()
        & (merged["_v_period"] >= merged["_period"])
        & (merged["_v_period"] <= merged["_end"])
    )
    hit_ids = set(merged.loc[hit, "_row_id"].unique())
    return skeleton["_row_id"].isin(hit_ids).astype("int64")


def attach_host_class_labels(
    skeleton: pd.DataFrame,
    virus_host_agg: pd.DataFrame,
    virus_max_ym: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Add host-class forward labels over [T, T+24] with null censoring (FR-014 / FR-013)."""
    sk = skeleton.copy()
    sk["_row_id"] = np.arange(len(sk), dtype="int64")
    sk["_period"] = month_period(sk["year"].astype("int64"), sk["month"].astype("int64"))

    if virus_max_ym is None:
        max_p = _virus_max_period(virus_host_agg)
    else:
        max_p = int(month_period(virus_max_ym[0], virus_max_ym[1]))

    end_period = sk["_period"] + LABEL_HORIZON_CALENDAR_MONTHS
    end_ym = end_period.map(period_to_year_month)
    sk["label_window_end_year"] = end_ym.map(lambda t: t[0]).astype("int64")
    sk["label_window_end_month"] = end_ym.map(lambda t: t[1]).astype("int64")
    sk["follow_up_complete"] = end_period <= max_p

    virus = _prepare_virus_events(virus_host_agg)
    virus_vh = virus.rename(columns={"host_group": "vector_group"})
    virus_fh = virus.loc[virus["host_group"].isin(FINAL_HOST_GROUPS)].copy()

    # Compute 0/1 only for complete follow-up; incomplete → null
    lab_vh = _label_any_in_window(
        sk, virus_vh, join_on=["h3_cell", "pathogen_name", "vector_group"], end_period=end_period
    )
    lab_fh = _label_any_in_window(
        sk, virus_fh, join_on=["h3_cell", "pathogen_name"], end_period=end_period
    )

    sk["pathogen_within_2y_vector_host"] = lab_vh.astype("Int64")
    sk["pathogen_within_2y_final_host"] = lab_fh.astype("Int64")
    incomplete = ~sk["follow_up_complete"]
    sk.loc[incomplete, "pathogen_within_2y_vector_host"] = pd.NA
    sk.loc[incomplete, "pathogen_within_2y_final_host"] = pd.NA

    return sk.drop(columns=["_row_id", "_period"]).reset_index(drop=True)


def _rate_non_null(series: pd.Series) -> float:
    valid = series.dropna()
    if len(valid) == 0:
        return 0.0
    return float((valid.astype("int64") == 1).mean())


def _null_rate(series: pd.Series) -> float:
    if len(series) == 0:
        return 0.0
    return float(series.isna().mean())


def build_causal_monthly_panel(
    vectors_species_monthly: pd.DataFrame,
    virus_monthly: pd.DataFrame,
    pathogen_map: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Assemble causal panel + manifest from locked monthly sources only."""
    virus_agg = aggregate_virus_by_host(virus_monthly)
    max_p = _virus_max_period(virus_agg)
    max_ym = period_to_year_month(max_p) if max_p >= 0 else (0, 0)

    skeleton = build_causal_skeleton(vectors_species_monthly, pathogen_map)
    with_hist = attach_host_class_history(skeleton, virus_agg)
    panel = attach_host_class_labels(with_hist, virus_agg, virus_max_ym=max_ym)
    panel = panel.loc[:, CAUSAL_PANEL_COLS]
    assert_causal_panel_contract(panel)

    manifest: dict[str, Any] = {
        "grain": list(CAUSAL_PANEL_PK),
        "sources": ["vectors_species_monthly.parquet", "virus_monthly.parquet"],
        "virus_max_year_month": {"year": max_ym[0], "month": max_ym[1]},
        "label_horizon_calendar_months": LABEL_HORIZON_CALENDAR_MONTHS,
        "row_count": int(len(panel)),
        "null_label_rate_vector_host": _null_rate(panel["pathogen_within_2y_vector_host"]),
        "null_label_rate_final_host": _null_rate(panel["pathogen_within_2y_final_host"]),
        "positive_rate_vector_host_non_null": _rate_non_null(
            panel["pathogen_within_2y_vector_host"]
        ),
        "positive_rate_final_host_non_null": _rate_non_null(
            panel["pathogen_within_2y_final_host"]
        ),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "feature_time_rule": "virus features use months strictly before T; vector effort at T allowed",
        "label_defs": {
            "pathogen_within_2y_vector_host": "host_group == vector_group in [T, T+24]",
            "pathogen_within_2y_final_host": (
                "host_group in {human,bird,livestock,wildlife_mammal} in [T, T+24]"
            ),
        },
    }
    return panel, manifest
