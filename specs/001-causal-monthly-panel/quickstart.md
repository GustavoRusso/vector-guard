# Quickstart: Validate Causal Monthly Panel

**Feature**: `001-causal-monthly-panel`  
**Contract**: [contracts/causal-panel-schema.md](./contracts/causal-panel-schema.md)  
**Data model**: [data-model.md](./data-model.md)

## Prerequisites

- DevContainer / `.venv` with `uv sync` complete (Python 3.12+)
- Locked inputs present:
  - `data/03_processed/vectors_species_monthly.parquet`
  - `data/03_processed/virus_monthly.parquet`
- Optional: snapshot hash or mtime of `data/03_processed/modelling_panel.parquet` before rebuild (B2 stability check)

## Rebuild

1. Open and run all cells in `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb`  
   (or call `vector_guard.causal_panel.build_causal_monthly_panel` from a short script once implemented).
2. Confirm outputs:
   - `data/03_processed/causal_monthly_panel.parquet`
   - `data/03_processed/causal_monthly_panel_manifest.json`

## Expected notebook prints (evidence)

- Input row counts for both source tables
- Skeleton row count after pathogen explode
- Output row count (= unique PK count)
- Share of rows with `follow_up_complete == False`
- Non-null positive rates for `pathogen_within_2y_vector_host` and `pathogen_within_2y_final_host`
- Confirmation that B2 `modelling_panel.parquet` was not written

## Automated checks

```bash
uv run pytest tests/test_causal_panel.py -q
```

Fixture tests SHOULD cover: month window endpoints, history &lt; T, host-class split, censor → null, PK uniqueness.

## Manual audit (SC-001 / SC-002)

1. Sample ≥ 50 rows stratified by `pathogen_name` with non-null labels.
2. For each sample, recompute labels from `virus_monthly` with host-class rules; expect 100% match.
3. Confirm history columns use only virus months before T.

## Second rebuild (SC-003)

Re-run the notebook; expect identical `row_count` and positive rates within 0.1 pp per pathogen vs first manifest (same inputs).

## Training gate (before any supervised fit)

1. Load **only** the causal handoff (do not union with B2).
2. Declare one target: `pathogen_within_2y_vector_host` **or** `pathogen_within_2y_final_host`.
3. Keep rows with `follow_up_complete` and non-null chosen label.
4. Record panel id + 24-calendar-month horizon in run notes.

See also [`notebooks/04_modeling/README.md`](../../notebooks/04_modeling/README.md) § Causal panel consumer and [`specs/05`](../05-causal-monthly-panel.md).

## Out of scope for this quickstart

- Training models on the new panel (`04_modeling`)
- Changing default consumers from B2 to causal
- Editing `specs/04` B2 contract
