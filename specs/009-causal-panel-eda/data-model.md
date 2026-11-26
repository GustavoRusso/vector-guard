# Data Model: Causal Panel Exploratory Data Analysis

**Feature**: `009-causal-panel-eda` | **Date**: 2026-11-24  
**Panel contract (SSoT)**: [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md)  
**EDA decisions (SSoT)**: [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md) — created during implement; this file must not diverge

## Entities

### 1. CausalMonthlyPanelRow (input, locked)

Owned by `specs/001`. EDA consumes rows as-is.

**PK**: `(h3_cell, year, month, scientific_name, pathogen_name)`

Roles used by EDA (do not redefine meanings here):

| Role | Columns (examples) |
|------|--------------------|
| Identity | PK + `vector_group` |
| Effort @ T | `individual_count`, `observation_count`, `sampling_protocol_count` |
| History (before T) | `ever_before_*`, `months_since_last_prior_*`, `prior_12m_detection_count_*` × `{vector_host, final_host}` |
| Labels | `pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host` |
| Audit | `label_window_end_year`, `label_window_end_month`, `follow_up_complete` |

### 2. InScopeAnalysisSlice (derived view)

Not a persisted table. A filtered view of CausalMonthlyPanelRow for a named analysis block.

| Attribute | Rule |
|-----------|------|
| Base | Full causal panel (no EDA holdout) |
| Coverage / dtypes / missingness profile | May include all rows; print incomplete-follow-up share |
| Target balance / feature–target association | `follow_up_complete == True` and chosen label non-null |
| Chosen label | Exactly one of the two host-class columns per block; never OR-pooled |

### 3. HostClassTargetSummary (derived)

One summary object per host-class label.

| Field | Meaning |
|-------|---------|
| `label_column` | `pathogen_within_2y_final_host` or `pathogen_within_2y_vector_host` |
| `n_eligible` | Count of supervised-eligible rows |
| `n_positive` | Count of positives |
| `positive_rate` | `n_positive / n_eligible` |
| strata | Optional breakdowns by year, pathogen, vector_group |

### 4. H3CoverageAggregate (derived)

| Field | Meaning |
|-------|---------|
| `h3_cell` | Cell id |
| `n_rows` | Row count in slice |
| `positive_rate_<label>` | Optional rate for a declared label on eligible rows in cell |
| map input | Passed to Folium helper as value column |

### 5. ExploratoryFinding

| Field | Meaning |
|-------|---------|
| `observation` | Verified numeric/qualitative finding from notebook evidence |
| `consequence_category` | One of: correct input error; preserve missingness indicator; revise feature definition; collect more data; adjust evaluation split; investigate bias; unresolved data question |
| `rationale` | One-line why |
| `status` | ratified → `specs/decision-01-eda-findings.md` / unresolved → `specs/decision-01-eda-findings.md` open questions |

### 6. EdaDecisionRecord (output document)

Canonical file: `specs/decision-01-eda-findings.md`.

Must include at least:

- Statement: no EDA row holdout; permanent split required before modelling
- Table or list of ratified findings with consequence categories
- Unresolved data questions
- Pointer to primary notebook path

## Relationships

```text
CausalMonthlyPanelRow
  → InScopeAnalysisSlice (filter rules per block)
      → HostClassTargetSummary (per label)
      → H3CoverageAggregate → spatial plot
      → association tables
          → ExploratoryFinding*
              → EdaDecisionRecord (specs/decision-01-eda-findings.md)
```

## Validation rules

- Missing panel file → hard fail (no invented stats).
- OR-pooling the two label columns is forbidden.
- Meaningful nulls in `months_since_last_prior_*` (never prior) must not be treated as data corruption without checking `ever_before_*`.
- Features that would require virus at T or later, or host-class pooling, are out-of-contract and must not be recommended.
