# Research: Causal Panel Exploratory Data Analysis

**Feature**: `009-causal-panel-eda` | **Date**: 2026-11-24

## R1 — Documentation layout (no stage README)

**Decision**: Delete `notebooks/02_eda/README.md`. Put stage how-to (inputs, run instructions, next stage), analyses, and exploratory narrative in one primary notebook. Ratified decisions and binding open questions live only in `specs/decision-01-eda-findings.md`. Update root README, AGENTS.md, ROADMAP.md, and sibling stage READMEs that link to the deleted runbook.

**Rationale**: Locked clarification B; avoids three-way drift (README vs notebook vs specs). Constitution I requires updating living pointers when EDA how-to ownership moves.

**Alternatives considered**:
- Keep thin stage README (clarify option A) — rejected by user.
- Put how-to only in feature/spec docs (option C) — rejected; agents/humans open notebooks to run.
- Put findings in stage README (option D) — rejected; mixes runbook with decisions.

## R2 — Evaluation split during EDA

**Decision**: **No** provisional row holdout for this EDA. Use the full panel subject to stated analysis filters (`follow_up_complete`, non-null chosen label for supervised summaries). `specs/decision-01-eda-findings.md` MUST state that a permanent evaluation split is a prerequisite before modelling train/evaluate.

**Rationale**: Locked clarification D; inventing a temporal holdout now would fake leakage safety and shrink rare-positive strata for descriptive work.

**Alternatives considered**:
- Hold out latest 1 or 2 complete years — rejected by user.
- Month-based cutoff — rejected by user.

## R3 — Notebook granularity

**Decision**: One primary notebook (suggested name `01_causal_panel_eda.ipynb`) covering how-to → profile → targets → coverage/spatial → associations → exploratory summary with links to `specs/decision-01-eda-findings.md`.

**Rationale**: Locked clarification A; single cite target for SC-006.

**Alternatives considered**: Two or three thematic notebooks — rejected for v1.

## R4 — Spatial coverage depth

**Decision**: Require H3 cell coverage counts plus Folium (or equivalent) choropleths of volume and/or positive rate aggregated to `h3_cell`. No country/region atlas.

**Rationale**: Locked clarification B; matches existing `vector_guard.viz` Folium/H3 stack already used in sources QA.

**Alternatives considered**:
- Pathogen/vector-group only — rejected by user.
- Full country/region maps — out of scope.

## R5 — Decision document path

**Decision**: Create `specs/decision-01-eda-findings.md` as canonical EDA decision SSoT. Feature `data-model.md` / contracts link to it and must not diverge. Update AGENTS.md concept table to list EDA findings → `specs/decision-01-eda-findings.md`.

**Rationale**: Locked clarification A; mirrors `specs/001` pattern from causal panel feature.

**Alternatives considered**:
- Keep findings only under `specs/002-…/` — rejected (breaks flat decision convention).
- Append into `specs/001` — rejected (mixes panel contract with EDA outcomes).

## R6 — Shared helpers vs notebook-only

**Decision**: Required module `vector_guard.eda` with at least `supervised_eligible`. Extend `vector_guard.viz` with `choropleth_h3_values(agg_df, value_col, *, h3_col="h3_cell")` accepting a pre-aggregated frame rather than copying interim-detection map builders into the notebook. Optional further profile/association helpers may stay notebook-inline unless reused.

**Rationale**: Constitution III; analyze remediation aligned plan (was “optional eda.py”) with tasks that already required the filter; named choropleth API removes implementer ambiguity.

**Alternatives considered**:
- Notebook-only Folium — rejected (duplication with sources maps).
- Optional `eda.py` — rejected after analyze (I1); filter is shared and testable.
- New mapping library — rejected (ask-before-add; Folium already locked).

## R7 — Association analysis (non-causal)

**Decision**: Use stratified positive rates and simple pairwise association summaries (e.g. correlations among numeric candidates; rate differences / contingency views for binary history flags vs each host-class target). Explicit markdown disclaimer that association ≠ causation and ≠ evaluation feature importance. Model-based importance is out of scope for v1.

**Rationale**: Spec FR-008 / Assumptions; PR-AUC modelling comes later in `04_modeling`.

**Alternatives considered**: Fit a quick tree for importances during EDA — deferred (optional later; risks conflating with modelling stage).

## R8 — Supervised eligibility filters

**Decision**: For target balance and feature–target association blocks, restrict to rows with `follow_up_complete` and non-null chosen label. Coverage/missingness profile may include incomplete-follow-up rows, with those rates printed separately.

**Rationale**: Spec Assumptions / Edge Cases; matches `02_eda` prior runbook intent and `specs/001` right-censoring.

**Alternatives considered**: Drop incomplete rows from all plots — rejected (hides censoring mass).

## R9 — Living doc / constitution alignment after README removal

**Decision**: Treat EDA how-to ownership as **primary notebook under `notebooks/02_eda/`**, not `notebooks/02_eda/README.md`. Constitution bumped to **1.1.0** (EDA exception + `specs/01`–`decision-01` (flat decision series) owners); `AGENTS.md` and root `README.md` pointers updated in analyze remediation (2026-11-25) **before** deleting the stage README. Leave `01_sources` / `03_features` / `04_modeling` README convention unchanged unless separately decided.

**Rationale**: Clarification B + constitution I (edit canonical owner, then fix links; avoid temporary SSoT break).

**Alternatives considered**: Leave AGENTS pointing at deleted README — rejected (broken SSoT). Delete README before constitution amend — rejected (analyze C1).
