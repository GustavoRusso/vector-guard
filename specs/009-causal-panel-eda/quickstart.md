# Quickstart: Validate Causal Panel EDA

**Feature**: `009-causal-panel-eda`  
**Contracts**: [eda-notebook-deliverable.md](./contracts/eda-notebook-deliverable.md), [eda-findings-decision.md](./contracts/eda-findings-decision.md)  
**Data model**: [data-model.md](./data-model.md)

## Prerequisites

- DevContainer / `.venv` with `uv sync` complete (Python 3.12+)
- Locked input present: `data/03_processed/causal_monthly_panel.parquet`  
  (rebuild via `notebooks/01_sources/` notebook `12` if missing; contract [`specs/008`](../008-causal-monthly-panel/spec.md))

## Run

1. Open `notebooks/02_eda/01_causal_panel_eda.ipynb` and run all cells.
2. Confirm there is **no** `notebooks/02_eda/README.md`.
3. Confirm `specs/decision-01-eda-findings.md` exists and matches the notebook’s exploratory summary (no contradictions).

## Expected evidence prints

- Total panel row count and column dtypes
- Missingness rates for effort, history, labels, audit fields
- For **each** host-class label: `n_eligible`, `n_positive`, positive rate (never a pooled OR rate)
- Share of rows with `follow_up_complete == False`
- H3 cell count (coverage) and at least one spatial plot of volume and/or positive rate
- At least one feature–target association summary with a non-causal disclaimer

## Decision-record checks (SC-001 / SC-003 / SC-006)

1. `specs/decision-01-eda-findings.md` states no EDA row holdout and that a permanent split is required before modelling.
2. Every material finding in the notebook summary maps to a consequence category or unresolved question in `decision-01`.
3. Root README / AGENTS.md point EDA how-to at the primary notebook (not a deleted stage README) and decisions at `specs/decision-01-eda-findings.md`.

## Optional automated checks

If `vector_guard.eda` helpers ship:

```bash
uv run pytest tests/test_eda_helpers.py -q
```

## Failure modes

- Missing parquet → notebook/helpers raise; do not invent stats
- Only one host-class target analyzed → incomplete vs FR-006 / SC-002
- Stage README reintroduced → violates FR-012
