"""EDA helpers for the causal monthly modelling panel."""

from __future__ import annotations

import pandas as pd

HOST_CLASS_LABEL_COLUMNS: frozenset[str] = frozenset(
    {
        "pathogen_within_2y_final_host",
        "pathogen_within_2y_vector_host",
    }
)


def supervised_eligible(panel_df: pd.DataFrame, label_column: str) -> pd.DataFrame:
    """Return rows eligible for supervised target / feature–target summaries.

    Requires ``follow_up_complete == True`` and a non-null ``label_column``.
    ``label_column`` must be exactly one host-class label; never OR-pool.
    """
    if label_column not in HOST_CLASS_LABEL_COLUMNS:
        allowed = ", ".join(sorted(HOST_CLASS_LABEL_COLUMNS))
        raise ValueError(
            f"label_column must be exactly one of {{{allowed}}}; got {label_column!r}"
        )
    if "follow_up_complete" not in panel_df.columns:
        raise KeyError("panel_df missing required column 'follow_up_complete'")
    if label_column not in panel_df.columns:
        raise KeyError(f"panel_df missing required label column {label_column!r}")

    complete = panel_df["follow_up_complete"].fillna(False).astype(bool)
    label_ok = panel_df[label_column].notna()
    return panel_df.loc[complete & label_ok].copy()
