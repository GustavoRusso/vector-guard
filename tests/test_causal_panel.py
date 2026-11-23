"""Unit tests for causal monthly panel helpers (fixtures only)."""

from __future__ import annotations

import pandas as pd
import pytest

from vector_guard.causal_panel import (
    FINAL_HOST_GROUPS,
    add_calendar_months,
    aggregate_virus_by_host,
    assert_causal_panel_contract,
    attach_host_class_history,
    attach_host_class_labels,
    build_causal_monthly_panel,
    build_causal_skeleton,
    month_period,
)


def test_month_period_and_add_calendar_months_label_end():
    """T009: T=2020-03 → inclusive end 2022-03 (= T+24 calendar months)."""
    assert month_period(2020, 3) == 2020 * 12 + 2
    assert add_calendar_months(2020, 3, 24) == (2022, 3)
    assert add_calendar_months(2020, 12, 1) == (2021, 1)
    assert add_calendar_months(2019, 1, 0) == (2019, 1)


def _mini_vectors() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "h3_cell": ["cellA", "cellA"],
            "year": [2020, 2020],
            "month": [3, 4],
            "scientific_name": ["Aedes albopictus", "Aedes albopictus"],
            "vector_group": ["mosquito", "mosquito"],
            "individual_count": [10, 5],
            "observation_count": [2, 1],
            "sampling_protocol_count": [1, 1],
        }
    )


def _mini_pathogen_map() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "pathogen_name": ["West Nile virus", "Usutu virus", "Tick-borne encephalitis virus"],
            "vector_group": ["mosquito", "mosquito", "tick"],
        }
    )


def _mini_virus() -> pd.DataFrame:
    # cellA / WNV: mosquito host before T, human in window, lab ignored
    return pd.DataFrame(
        {
            "h3_cell": [
                "cellA",
                "cellA",
                "cellA",
                "cellA",
                "cellA",
                "cellB",
            ],
            "year": [2019, 2020, 2020, 2021, 2020, 2020],
            "month": [6, 2, 3, 3, 5, 3],
            "pathogen_name": [
                "West Nile virus",
                "West Nile virus",
                "West Nile virus",
                "West Nile virus",
                "West Nile virus",
                "West Nile virus",
            ],
            "host_group": [
                "mosquito",  # prior vector-host (2019-06)
                "human",  # prior final-host (2020-02) relative to Mar 2020
                "mosquito",  # same-month T=2020-03 — label only, not feature
                "human",  # in [T, T+24] for T=2020-03
                "lab",  # must never count
                "human",  # other cell
            ],
            "detections_count": [3, 2, 4, 1, 99, 7],
            "host": ["x"] * 6,
            "country_iso2": ["IT"] * 6,
        }
    )


def test_history_uses_only_virus_before_t_and_no_host_pool():
    """T010: TIME-F — history months strictly before T; classes not pooled."""
    sk = build_causal_skeleton(_mini_vectors(), _mini_pathogen_map())
    sk = sk.loc[
        (sk["year"] == 2020) & (sk["month"] == 3) & (sk["pathogen_name"] == "West Nile virus")
    ]
    virus_agg = aggregate_virus_by_host(_mini_virus())
    hist = attach_host_class_history(sk, virus_agg)
    row = hist.iloc[0]

    # prior mosquito detection 2019-06 counts for vector_host
    assert int(row["ever_before_vector_host"]) == 1
    assert int(row["months_since_last_prior_vector_host"]) == month_period(2020, 3) - month_period(
        2019, 6
    )
    assert int(row["prior_12m_detection_count_vector_host"]) == 3

    # same-month mosquito (2020-03) must NOT appear in history
    # human prior 2020-02 counts for final_host only
    assert int(row["ever_before_final_host"]) == 1
    assert int(row["months_since_last_prior_final_host"]) == 1
    assert int(row["prior_12m_detection_count_final_host"]) == 2

    # lab 99 must not inflate either class
    assert int(row["prior_12m_detection_count_vector_host"]) != 99 + 3


def test_host_class_split_labels_and_exclusions():
    """T011: HOST-V / HOST-F / HOST-X."""
    sk = build_causal_skeleton(_mini_vectors(), _mini_pathogen_map())
    sk = sk.loc[
        (sk["year"] == 2020) & (sk["month"] == 3) & (sk["pathogen_name"] == "West Nile virus")
    ]
    virus_agg = aggregate_virus_by_host(_mini_virus())
    # Max virus far enough that follow-up is complete
    labeled = attach_host_class_labels(sk, virus_agg, virus_max_ym=(2030, 1))
    row = labeled.iloc[0]

    assert bool(row["follow_up_complete"]) is True
    # same-month mosquito counts for vector_host label
    assert int(row["pathogen_within_2y_vector_host"]) == 1
    # human 2021-03 in window → final_host 1
    assert int(row["pathogen_within_2y_final_host"]) == 1
    assert FINAL_HOST_GROUPS == frozenset(
        {"human", "bird", "livestock", "wildlife_mammal"}
    )


def test_right_censoring_null_labels_when_follow_up_incomplete():
    """T012: CENSOR / FR-013 — incomplete window → null labels, not invented 0/1."""
    sk = build_causal_skeleton(_mini_vectors(), _mini_pathogen_map())
    sk = sk.loc[
        (sk["year"] == 2020) & (sk["month"] == 3) & (sk["pathogen_name"] == "West Nile virus")
    ]
    virus_agg = aggregate_virus_by_host(_mini_virus())
    # Max virus 2020-05 → T+24=2022-03 is after max → incomplete
    labeled = attach_host_class_labels(sk, virus_agg, virus_max_ym=(2020, 5))
    row = labeled.iloc[0]
    assert bool(row["follow_up_complete"]) is False
    assert pd.isna(row["pathogen_within_2y_vector_host"])
    assert pd.isna(row["pathogen_within_2y_final_host"])
    assert int(row["label_window_end_year"]) == 2022
    assert int(row["label_window_end_month"]) == 3


def test_skeleton_factorial_and_panel_pk_unique():
    """T013: full factorial explode + unique PK after assemble."""
    sk = build_causal_skeleton(_mini_vectors(), _mini_pathogen_map())
    # mosquito vectors get both mosquito pathogens; tick pathogen not attached
    mos = sk.loc[sk["vector_group"] == "mosquito"]
    assert set(mos["pathogen_name"]) == {"West Nile virus", "Usutu virus"}
    assert "Tick-borne encephalitis virus" not in set(sk["pathogen_name"])
    # 2 vector rows × 2 mosquito pathogens
    assert len(sk) == 4

    panel, manifest = build_causal_monthly_panel(
        _mini_vectors(), _mini_virus(), _mini_pathogen_map()
    )
    assert_causal_panel_contract(panel)
    assert manifest["row_count"] == len(panel)
    assert panel.duplicated(
        subset=["h3_cell", "year", "month", "scientific_name", "pathogen_name"]
    ).sum() == 0


def test_aggregate_virus_by_host_drops_empty_keys():
    virus = _mini_virus().copy()
    virus.loc[len(virus)] = {
        "h3_cell": "",
        "year": 2020,
        "month": 1,
        "pathogen_name": "West Nile virus",
        "host_group": "human",
        "detections_count": 1,
        "host": "x",
        "country_iso2": "IT",
    }
    agg = aggregate_virus_by_host(virus)
    assert (agg["h3_cell"].astype(str).str.strip() == "").sum() == 0
