# EDA findings — causal monthly panel

**Status**: Ratified from notebook evidence (2026-11-25)  
**Date**: 2026-11-25  
**Panel contract**: [`specs/008-causal-monthly-panel/spec.md`](008-causal-monthly-panel/spec.md)  
**Deliverable**: [`notebooks/02_eda/01_causal_panel_eda.ipynb`](../notebooks/02_eda/01_causal_panel_eda.ipynb)

## Scope

Exploratory analysis of the locked causal monthly modelling panel (`causal_monthly_panel.parquet`). Does not redefine panel grain, TIME-F, or host-class labels (owned by [`specs/008-causal-monthly-panel`](008-causal-monthly-panel/spec.md)).

## Evaluation split

**No row holdout** was used for this EDA (FR-003 / SC-001). Analyses may use the full panel subject to stated filters (`follow_up_complete`, non-null chosen label for supervised summaries).

A **permanent evaluation split MUST be locked before modelling** train/evaluate. Do not treat EDA-wide rates as evaluation-safe.

## Ratified findings

| Observation | Consequence category | Rationale |
|-------------|----------------------|-----------|
| EDA used the full panel (no provisional holdout) | Adjust the evaluation split | Clarification D; inventing a temporal holdout now would fake leakage safety and shrink rare-positive strata for descriptive work |
| On supervised-eligible rows: `pathogen_within_2y_final_host` positive rate ≈ **0.73%** (1,890 / 257,516); `pathogen_within_2y_vector_host` ≈ **0.16%** (415 / 257,516); labels never OR-pooled | Investigate a potential bias | Extreme class imbalance; keep dual-target framing and PR-AUC orientation for modelling |
| Incomplete follow-up share ≈ **3.3%** of rows; excluded from supervised target/association blocks | Preserve a meaningful missingness indicator | Right-censoring is contractually expected (`follow_up_complete`) |
| `months_since_last_prior_*` nulls align with `ever_before_* == 0` (never prior); not treated as corruption | Preserve a meaningful missingness indicator | Matches [`specs/008`](008-causal-monthly-panel/spec.md) history semantics |
| Mosquito dominates volume (~181k rows); biting_midge ~72k; tick ~11.5k; sandfly ~2.4k | Collect more data | Thin tick/sandfly strata → unstable subgroup positive rates |
| Calendar span **1957–2026** with uneven yearly volume; **2,200** H3 cells | Adjust the evaluation split | Permanent split must respect long, uneven calendar structure and spatial clustering |
| History flags / prior-12m counts associate more strongly with labels than raw effort counts (Spearman / rate diffs in notebook) | Revise a feature definition | Candidate emphasis for `03_features` — association ≠ causation |
| Virus-at-T (or later) features, host-class OR-pooling, and treating never-prior nulls as data errors are **rejected** | *(out-of-contract — do not adopt)* | Violates TIME-F / host-class rules / meaningful missingness |

## Unresolved questions

1. How should the permanent evaluation split allocate calendar time (and possibly space) so rare positives and thin vector-groups remain evaluable without leakage?
2. Should modelling down-weight or separately evaluate tick/sandfly strata given low row volume?
3. Are extreme `individual_count` tails measurement artifacts or real pooling of trap effort that needs Winsorization / transforms in feature prep (without beautifying plots here)?
