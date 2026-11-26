# Contract: Causal Monthly Panel Handoff

**Canonical decision (SSoT)**: [`specs/008-causal-monthly-panel/spec.md`](../spec.md)  
**Artifact**: `data/03_processed/causal_monthly_panel.parquet`  
**Manifest**: `data/03_processed/causal_monthly_panel_manifest.json`  
**Producer**: `vector_guard.causal_panel` + `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb`  
**Consumers**: framed `02_eda` ([`specs/009-causal-panel-eda`](../../009-causal-panel-eda/spec.md); findings [`specs/decision-01-eda-findings.md`](../../decision-01-eda-findings.md)) / `03_features` / `04_modeling` runs (this handoff only)

## Inputs (read-only)

| Path | Notes |
|------|-------|
| `data/03_processed/vectors_species_monthly.parquet` | Full contract [`specs/007`](../../007-processed-monthlies/spec.md); merge uses columns cited in [`specs/008`](../spec.md) |
| `data/03_processed/virus_monthly.parquet` | Full contract [`specs/007`](../../007-processed-monthlies/spec.md); merge uses columns cited in [`specs/008`](../spec.md) |
| Pathogen↔group map | `VIRUS_VECTOR_TAXON_MAP` or `data/external/pathogen_vector_group.csv` |

MUST NOT read interim raw tables or any other modelling-panel parquet as merge inputs.

## Output schema (column order)

1. `h3_cell`
2. `year`
3. `month`
4. `scientific_name`
5. `pathogen_name`
6. `vector_group`
7. `individual_count`
8. `observation_count`
9. `sampling_protocol_count`
10. `ever_before_vector_host`
11. `months_since_last_prior_vector_host`
12. `prior_12m_detection_count_vector_host`
13. `ever_before_final_host`
14. `months_since_last_prior_final_host`
15. `prior_12m_detection_count_final_host`
16. `pathogen_within_2y_vector_host`
17. `pathogen_within_2y_final_host`
18. `label_window_end_year`
19. `label_window_end_month`
20. `follow_up_complete`

**Primary key**: `(h3_cell, year, month, scientific_name, pathogen_name)` — MUST be unique.

## Semantic rules (normative)

| Rule ID | Statement |
|---------|-----------|
| TIME-F | Virus-derived feature columns use only virus months with period &lt; T |
| TIME-L | Label positives use virus months with period in `[T, T+24]` inclusive |
| HOST-V | Vector-host class: `host_group == vector_group` |
| HOST-F | Final-host class: `host_group ∈ {human, bird, livestock, wildlife_mammal}` |
| HOST-X | `lab` / `unknown` excluded from labels and history |
| CENSOR | If T+24 &gt; max virus year-month, both label columns are null and `follow_up_complete` is false |
| FACT | Skeleton × all pathogens mapped to the row’s `vector_group` |
| FRAMED-ONLY | Writers MUST produce only `causal_monthly_panel.parquet` (+ manifest) as the modelling handoff |

## Library surface (internal API)

Suggested functions (names may adjust at implement; behavior MUST match):

```text
month_period(year, month) -> int
add_calendar_months(year, month, delta) -> (year, month)
aggregate_virus_by_host(...) -> DataFrame
build_causal_skeleton(vectors_species_monthly, pathogen_map) -> DataFrame
attach_host_class_history(skeleton, virus_host_agg) -> DataFrame
attach_host_class_labels(skeleton, virus_host_agg, virus_max_ym) -> DataFrame
build_causal_monthly_panel(...) -> (panel_df, manifest_dict)
assert_causal_panel_contract(panel_df) -> None  # raises on violation
```

## Manifest minimum keys

```json
{
  "grain": ["h3_cell", "year", "month", "scientific_name", "pathogen_name"],
  "sources": ["vectors_species_monthly.parquet", "virus_monthly.parquet"],
  "virus_max_year_month": {"year": 0, "month": 0},
  "label_horizon_calendar_months": 24,
  "row_count": 0,
  "null_label_rate_vector_host": 0.0,
  "null_label_rate_final_host": 0.0,
  "positive_rate_vector_host_non_null": 0.0,
  "positive_rate_final_host_non_null": 0.0,
  "generated_at": "ISO-8601"
}
```
