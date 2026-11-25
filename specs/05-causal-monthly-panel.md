# Causal monthly modelling panel

Decision record for the **framed** causal monthly modelling handoff built only from locked
`vectors_species_monthly` and `virus_monthly`. Monthly artifact contracts (grain, inclusion, full columns) are owned solely by [`specs/007-processed-monthlies/spec.md`](007-processed-monthlies/spec.md); this file cites input columns only as causal merge/use rules.

| Field | Value |
|-------|-------|
| Status | Locked — notebook `12` → `causal_monthly_panel.parquet` + manifest; library `vector_guard.causal_panel` |
| Decision date | 2026-11-20 |
| Spec order | `05` (primary modelling panel; monthly aggregates from [`specs/007`](007-processed-monthlies/spec.md)) |
| Depends on | [`specs/007-processed-monthlies/spec.md`](007-processed-monthlies/spec.md) (monthly aggregates), [`specs/004`](004-spatial-temporal-matching/spec.md) (H3 resolution), [`specs/003`](003-virus-dataset-selection/spec.md) (pathogen↔`vector_group` map) |
| Feature workspace | [`specs/001-causal-monthly-panel/`](001-causal-monthly-panel/) (build aids; this file is SSoT) |

## Artifacts

| Role | Path |
|------|------|
| Input | `data/03_processed/vectors_species_monthly.parquet` — contract [`specs/007`](007-processed-monthlies/spec.md) |
| Input | `data/03_processed/virus_monthly.parquet` — contract [`specs/007`](007-processed-monthlies/spec.md) |
| Reference | `VIRUS_VECTOR_TAXON_MAP` / `data/external/pathogen_vector_group.csv` |
| Output | `data/03_processed/causal_monthly_panel.parquet` |
| Manifest | `data/03_processed/causal_monthly_panel_manifest.json` |
| Producer | `src/vector_guard/causal_panel.py` + `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` |

Writers MUST use **only** the locked monthly aggregates (+ pathogen↔`vector_group` map) as merge inputs.

## Grain and join keys

- **Primary key:** `(h3_cell, year, month, scientific_name, pathogen_name)`
- **Vector skeleton:** `(h3_cell, year, month, scientific_name)` with attribute `vector_group` and effort fields `individual_count`, `observation_count`, `sampling_protocol_count` (column meanings: [`specs/007`](007-processed-monthlies/spec.md))
- **Pathogen explode (full factorial):** all pathogens mapped to the row’s `vector_group`; vector groups with no mapped pathogens produce no rows
- **Virus attach:** same `h3_cell` + `pathogen_name`; compare virus `(year, month)` to clock T; pre-aggregate virus to `(h3_cell, year, month, pathogen_name, host_group)` summing `detections_count` (drop empty `h3_cell` / `pathogen_name`; monthly source contract: [`specs/007`](007-processed-monthlies/spec.md))
- **Training eligibility:** vector-covered place-months only (virus-only cells excluded from the skeleton)

## Feature time rule (TIME-F)

For every output row at clock T:

- Virus-derived **features** use only virus months **strictly before** T
- Vector effort at T for the row’s `scientific_name` is allowed
- Virus at T or later MUST NOT enter features

### Past-virus history (v1)

For each host class `{vector_host, final_host}`:

| Column | Meaning |
|--------|---------|
| `ever_before_<class>` | 1 if any prior in-cell detection of this pathogen in that class before T, else 0 |
| `months_since_last_prior_<class>` | Months from T back to most recent prior in that class, or null if none |
| `prior_12m_detection_count_<class>` | Sum of `detections_count` over periods in `[T−12, T)` for that class (0 if none) |

History MUST NOT pool across host classes. `lab` / `unknown` never count.

## Host-class labels (FR-014)

Horizon: **[T, T+24 calendar months]** inclusive (end = same month number, year+2). Same-month virus is included in labels and excluded from features.

| Column | Positive when |
|--------|----------------|
| `pathogen_within_2y_vector_host` | Detection in window with `host_group ==` row `vector_group` |
| `pathogen_within_2y_final_host` | Detection in window with `host_group ∈ {human, bird, livestock, wildlife_mammal}` |

`lab` / `unknown` never count. Modelling runs MUST declare which label column is the target; MUST NOT OR-pool the two into one undifferentiated target.

### Right-censoring (FR-013)

If T+24 is after the last available virus monthly year-month, both primary label fields are **null**, `follow_up_complete` is false, and the row is kept. Supervised training excludes null labels for the chosen target. Do not invent 0/1 from a partial window.

Audit columns: `label_window_end_year`, `label_window_end_month`, `follow_up_complete`.

## Output column order

1. `h3_cell` … 5. `pathogen_name` (PK)  
6. `vector_group`  
7–9. vector effort at T  
10–15. history (`ever_before_*`, `months_since_last_prior_*`, `prior_12m_detection_count_*` × two classes)  
16–17. `pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host`  
18–20. `label_window_end_year`, `label_window_end_month`, `follow_up_complete`

## Modelling consumers

Framed EDA / features / training load **only** this handoff. Declare panel id + 24-calendar-month horizon and exactly one host-class target per run.

## Rebuild

See [`notebooks/01_sources/README.md`](../notebooks/01_sources/README.md) (notebook `12`) and feature quickstart [`001-causal-monthly-panel/quickstart.md`](001-causal-monthly-panel/quickstart.md).
