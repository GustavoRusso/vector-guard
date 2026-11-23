# Data Model: Causal Monthly Modelling Panel

**Feature**: `001-causal-monthly-panel` | **Date**: 2026-11-20  
**Canonical decision (SSoT)**: [`specs/05-causal-monthly-panel.md`](../05-causal-monthly-panel.md) — this file is an implementer aid and must not diverge

## Entities

### 1. VectorsSpeciesMonthly (input, locked)

| Field | Type | Notes |
|-------|------|-------|
| `h3_cell` | string | H3 at project resolution |
| `year` | int | |
| `month` | int | 1–12 |
| `scientific_name` | string | Taxon |
| `vector_group` | string | `mosquito` \| `tick` \| `biting_midge` \| `sandfly` |
| `individual_count` | number | Effort |
| `observation_count` | number | Effort |
| `sampling_protocol_count` | number | Effort |

**PK**: `(h3_cell, year, month, scientific_name, vector_group)` as produced by notebook `08d`.

### 2. VirusMonthly (input, locked)

| Field | Type | Notes |
|-------|------|-------|
| `h3_cell` | string | |
| `country_iso2` | string | Not a join key for causal panel |
| `year`, `month` | int | |
| `pathogen_name` | string | |
| `host_group` | string | Closed vocabulary |
| `host` | string | Dropped after host_group agg |
| `detections_count` | number | |

### 3. VirusMonthlyHostAgg (derived)

Aggregate of VirusMonthly:

**PK**: `(h3_cell, year, month, pathogen_name, host_group)`  
**Measure**: `detections_count` = sum  
**Filters**: drop null/empty `h3_cell` or `pathogen_name`

### 4. PathogenGroupMap (reference)

From `VIRUS_VECTOR_TAXON_MAP` / `pathogen_vector_group.csv`: `(pathogen_name, vector_group)`.

### 5. CausalMonthlyPanelRow (output)

**PK**: `(h3_cell, year, month, scientific_name, pathogen_name)`

| Field | Type | Role |
|-------|------|------|
| `h3_cell` | string | key |
| `year` | int | key / clock T |
| `month` | int | key / clock T |
| `scientific_name` | string | key |
| `pathogen_name` | string | key |
| `vector_group` | string | attribute from vector skeleton |
| `individual_count` | number | vector feature @ T |
| `observation_count` | number | vector feature @ T |
| `sampling_protocol_count` | number | vector feature @ T |
| `ever_before_vector_host` | int 0/1 | history |
| `months_since_last_prior_vector_host` | int \| null | history |
| `prior_12m_detection_count_vector_host` | number | history |
| `ever_before_final_host` | int 0/1 | history |
| `months_since_last_prior_final_host` | int \| null | history |
| `prior_12m_detection_count_final_host` | number | history |
| `pathogen_within_2y_vector_host` | 0 \| 1 \| null | label |
| `pathogen_within_2y_final_host` | 0 \| 1 \| null | label |
| `label_window_end_year` | int | audit |
| `label_window_end_month` | int | audit |
| `follow_up_complete` | bool | True iff end ≤ max virus year-month |

### 6. CausalMonthlyPanelManifest (output)

JSON sidecar: source paths/hashes if available, grain, feature time rule, label defs, `virus_max_year_month`, row counts, positive rates, null rates, generation timestamp, code version note.

## Relationships

```text
VectorsSpeciesMonthly --explode pathogens via PathogenGroupMap--> skeleton
VirusMonthly --> VirusMonthlyHostAgg
skeleton + VirusMonthlyHostAgg --asof rules--> CausalMonthlyPanelRow
```

- Skeleton: one vector species-month row × all pathogens with same `vector_group`.
- Virus attach: same `h3_cell` + `pathogen_name`; compare virus period to T.
- Vector-host class: `host_group == vector_group`.
- Final-host class: `host_group ∈ {human, bird, livestock, wildlife_mammal}`.

## Validation rules

1. PK unique; no duplicate keys after assemble.
2. Every row has non-null vector effort fields from skeleton (may be 0).
3. History columns never use virus period ≥ T.
4. Labels use virus period in `[T, T+24]` only when `follow_up_complete`; else both primary labels null.
5. `lab` / `unknown` never increment labels or history.
6. Rows with no mapped pathogens for `vector_group` produce zero exploded rows (dropped from panel).
7. B2 `modelling_panel.parquet` is not an input or output of this pipeline.

## State / lifecycle

N/A (batch rebuild artifact). Manifest records each rebuild.
