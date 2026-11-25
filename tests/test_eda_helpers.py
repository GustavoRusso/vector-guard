"""Tests for vector_guard.eda helpers."""

from __future__ import annotations

import pandas as pd
import pytest

from vector_guard.eda import supervised_eligible


def _panel_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "follow_up_complete": [True, True, False, True, True],
            "pathogen_within_2y_final_host": [1, 0, 1, None, 0],
            "pathogen_within_2y_vector_host": [0, 1, 0, 1, None],
        }
    )


def test_supervised_eligible_final_host_filters_incomplete_and_null() -> None:
    panel = _panel_frame()
    out = supervised_eligible(panel, "pathogen_within_2y_final_host")
    assert len(out) == 3
    assert out["follow_up_complete"].all()
    assert out["pathogen_within_2y_final_host"].notna().all()


def test_supervised_eligible_vector_host_separate_filter() -> None:
    panel = _panel_frame()
    out = supervised_eligible(panel, "pathogen_within_2y_vector_host")
    assert len(out) == 3
    assert set(out.index.tolist()) == {0, 1, 3}


def test_supervised_eligible_rejects_invalid_label() -> None:
    panel = _panel_frame()
    with pytest.raises(ValueError, match="label_column must be exactly one"):
        supervised_eligible(panel, "pathogen_within_2y_any_host")


def test_supervised_eligible_rejects_or_pool_style_name() -> None:
    panel = _panel_frame()
    with pytest.raises(ValueError):
        supervised_eligible(panel, "pathogen_within_2y_final_host|pathogen_within_2y_vector_host")
