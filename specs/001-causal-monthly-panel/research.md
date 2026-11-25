# Research: Causal Monthly Modelling Panel

**Feature**: `001-causal-monthly-panel` | **Date**: 2026-11-20

## R1 — Framed handoff artifact

**Decision**: Publish `causal_monthly_panel.parquet` (+ manifest) as the framed modelling handoff; grain is species-month × pathogen (not unit×pathogen).

**Rationale**: Spec FR-001/FR-012 and constitution single-source rules require one framed contract. Mixing grains in one table would break EDA/features consumers.

**Alternatives considered**:
- Extend a unit×pathogen table with new columns — rejected (different grain).
- Multiple competing panel schemas — rejected (framed path is causal only).

## R2 — Month arithmetic for 24-month windows

**Decision**: Represent clocks as `period = year * 12 + (month - 1)`. Window inclusive end = `period_T + 24`. Prior-12m history uses periods in `[period_T - 12, period_T)`.

**Rationale**: Avoids datetime edge cases; matches monthly grain; auditable (2020-03 → end 2022-03).

**Alternatives considered**:
- pandas `DateOffset(years=2)` — equivalent but heavier and timezone-prone.
- End at December of year+2 — rejected (spec locked option A).

## R3 — Right-censoring sentinel

**Decision**: Use pandas nullable boolean / float with explicit null for incomplete follow-up (`pd.NA` in boolean or float columns); document in manifest `virus_max_year_month`.

**Rationale**: Spec option C — keep rows, null labels, drop at train. Null is distinguishable from 0 (no report in complete window).

**Alternatives considered**:
- Drop incomplete rows at build — rejected (spec).
- Partial-window 0/1 — rejected (biases negatives).

## R4 — Host-class membership

**Decision**:
- `vector_host` positives/history: virus `host_group ==` row `vector_group`.
- `final_host`: `host_group ∈ {human, bird, livestock, wildlife_mammal}`.
- Ignore `{lab, unknown}` for labels and history.

**Rationale**: Locked FR-014; aligns virus host taxonomy with vector ecological group for vector-host outcomes.

**Alternatives considered**:
- Any arthropod host_group for vector-host label — rejected (would credit tick detections on mosquito rows).
- Per-`host_group` columns for all vocabulary values — deferred (explosion; v1 uses two classes).

## R5 — Virus pre-aggregation

**Decision**: Before attach, aggregate virus monthly to `(h3_cell, year, month, pathogen_name, host_group)` summing `detections_count` (drop empty `pathogen_name` / `h3_cell`).

**Rationale**: FR-010; source still has `host` free-text grain.

**Alternatives considered**: Keep `host` in join — rejected (not a label key; sparsity).

## R6 — Pathogen explosion source

**Decision**: Use `VIRUS_VECTOR_TAXON_MAP` / `pathogen_vector_group.csv` mirror — all pathogens with matching `vector_group` for the skeleton row.

**Rationale**: FR-006; same project taxonomy map without reading other modelling-panel artifacts.

**Alternatives considered**: Only pathogens seen in virus_monthly — rejected (spec full factorial).

## R7 — Implementation locus

**Decision**: `vector_guard.causal_panel` pure functions + notebook `12_merge_causal_monthly_panel.ipynb` for I/O and printed QA; pytest on synthetic mini frames.

**Rationale**: Constitution III/V; mirrors `vectors_agg` / `virus_agg` pattern.

**Alternatives considered**: Notebook-only logic — rejected (duplication risk).
- New third-party libs — rejected (not needed).

## R8 — Decision documentation path

**Decision**: After schema lock in code, keep `specs/001-causal-monthly-panel/spec.md` as canonical owner; Speckit `data-model.md` / `contracts/` are implementer aids that must not diverge.

**Rationale**: Constitution I–II; Speckit feature `spec.md` is the living SSoT for this panel.

**Alternatives considered**: Only keep contract inside `001-…/data-model.md` — rejected (breaks project SSoT convention).
