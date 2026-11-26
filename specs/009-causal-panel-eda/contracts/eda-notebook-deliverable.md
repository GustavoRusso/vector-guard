# Contract: EDA Notebook Deliverable

**Feature**: `009-causal-panel-eda`  
**Consumers**: humans / agents running EDA; `03_features` and `04_modeling` (cite path + narrative)  
**Decision SSoT for findings**: [`specs/decision-01-eda-findings.md`](../../decision-01-eda-findings.md)  
**Panel SSoT**: [`specs/008-causal-monthly-panel/spec.md`](../../008-causal-monthly-panel/spec.md)

## Artifact

| Field | Value |
|-------|-------|
| Path | `notebooks/02_eda/01_causal_panel_eda.ipynb` (primary; sole v1 notebook) |
| Stage README | **Absent** — do not recreate `notebooks/02_eda/README.md` |
| Input | `data/03_processed/causal_monthly_panel.parquet` via `vector_guard.data` path helpers |

## Required sections (markdown + code cells)

1. **How-to** — purpose, input path, next stage (`03_features`), link to `specs/001` and `specs/decision-01-eda-findings.md`
2. **Load + schema profile** — dtypes, head/sample, numeric ranges, categorical levels, missingness, unusual values; print key counts
3. **Targets** — separate blocks for each host-class label; eligible-row filters; positive rates; never OR-pool
4. **Coverage** — time, pathogen, vector_group; H3 cell counts; spatial plot(s) of volume and/or positive rate
5. **Associations** — feature–feature and feature–target; explicit non-causal disclaimer
6. **Exploratory summary** — findings → consequence categories or unresolved; pointer that ratified text lives in `specs/decision-01-eda-findings.md`

## Behavioral rules

- No provisional held-out partition for EDA analyses
- Incomplete follow-up: include in coverage/missingness; exclude from supervised target/association blocks
- Fail if panel missing; do not invent substitute numbers
- Prefer `vector_guard.eda.supervised_eligible` and `vector_guard.viz.choropleth_h3_values` over duplicated filter/chart helpers

## Non-goals

- Rebuilding or rewriting the causal panel
- Model training / hyperparameter tuning
- Country/region atlas maps
- Recreating a stage README runbook
