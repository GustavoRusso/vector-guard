---
description: "Task list for Causal Panel Exploratory Data Analysis"
---

# Tasks: Causal Panel Exploratory Data Analysis

**Input**: Design documents from `/specs/009-causal-panel-eda/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Optional only — plan allows pytest if `vector_guard.eda` helpers ship; feature spec does not require TDD. No mandatory test phase below; optional helper tests appear under Polish if helpers are added.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Notebook: `notebooks/02_eda/01_causal_panel_eda.ipynb`
- Library: `src/vector_guard/` (`data.py`, `viz.py`, optional `eda.py`)
- Decision SSoT: `specs/decision-01-eda-findings.md`
- Panel contract: `specs/008-causal-monthly-panel/spec.md` (read-only unless a finding forces change)
- Input: `data/03_processed/causal_monthly_panel.parquet`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Fix deliverable paths and empty shells so later phases have stable targets. Living-doc/constitution SSoT for EDA how-to was remediated 2026-11-25 (constitution 1.1.0 + `AGENTS.md` + root README pointers); verify then delete stage README.

- [X] T001 Create notebook stub `notebooks/02_eda/01_causal_panel_eda.ipynb` with title + how-to markdown only (purpose, input path, next stage `03_features`, links to `specs/001` and future `specs/decision-01-eda-findings.md`; no analysis yet; note panel is read-only — MUST NOT rebuild — FR-001)
- [X] T002 [P] Verify constitution 1.1.0 + `AGENTS.md` + root `README.md` already point EDA how-to at `notebooks/02_eda/01_causal_panel_eda.ipynb` and decisions at `specs/decision-01-eda-findings.md`; fix any remaining drift, then delete `notebooks/02_eda/README.md` (FR-012); keep or remove `notebooks/02_eda/.gitkeep` once the notebook exists
- [X] T003 [P] Create skeleton `specs/decision-01-eda-findings.md` with status/date, scope pointer to `specs/001`, empty ratified-findings and unresolved-questions sections, and deliverable pointer to `notebooks/02_eda/01_causal_panel_eda.ipynb` per `contracts/eda-findings-decision.md` (findings filled in US3)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Load path, supervised-row filter, H3 choropleth helper, and the no-holdout split statement that every story must respect

**⚠️ CRITICAL**: No user story analysis work can begin until this phase is complete

- [X] T004 In `specs/decision-01-eda-findings.md`, add the locked evaluation-split statement: **no row holdout** for this EDA; a **permanent evaluation split MUST be locked before modelling** train/evaluate (FR-003 / SC-001)
- [X] T005 Add load cells to `notebooks/02_eda/01_causal_panel_eda.ipynb`: resolve repo root via `vector_guard.data.find_repo_root` / `default_processed_dir`; read `causal_monthly_panel.parquet`; **hard-fail** if missing (print path; do not invent stats — FR-014)
- [X] T006 [P] Implement required `supervised_eligible(panel_df, label_column) -> DataFrame` in `src/vector_guard/eda.py` requiring `follow_up_complete == True` and non-null `label_column` where `label_column` is exactly one of `pathogen_within_2y_final_host` | `pathogen_within_2y_vector_host` (data-model InScopeAnalysisSlice; never OR-pool); raise/clearly error on invalid label names
- [X] T007 [P] Add `choropleth_h3_values(agg_df, value_col, *, h3_col="h3_cell")` in `src/vector_guard/viz.py` accepting a pre-aggregated frame with `h3_cell` + one numeric value column (volume or positive rate) and returning a Folium map (research R4/R6; reuse existing Folium/H3 patterns; no new libraries)
- [X] T008 Export `supervised_eligible` and `choropleth_h3_values` from `src/vector_guard/__init__.py` without adding notebook analysis yet

**Checkpoint**: Foundation ready — profile / coverage / findings stories can proceed

---

## Phase 3: User Story 1 - Profile panel quality (Priority: P1) 🎯 MVP

**Goal**: Trustworthy schema/range/missingness profile plus separate host-class target balances on supervised-eligible rows; no provisional holdout

**Independent Test**: Run the notebook through profile + target sections; reviewer sees printed counts/rates from data and confirms `specs/decision-01-eda-findings.md` already states no holdout + split-before-modelling

### Implementation for User Story 1

- [X] T009 [US1] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, add schema profile: representative sample, dtypes, identity/effort/history/label/audit column groups per `specs/001` roles (FR-004)
- [X] T010 [US1] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, summarize numeric ranges, categorical levels, missing-value rates, and unusual values for candidate features; print every key number; separately print share with `follow_up_complete == False` (FR-005 / Edge Cases)
- [X] T011 [US1] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, for `pathogen_within_2y_final_host` then separately for `pathogen_within_2y_vector_host`, use `supervised_eligible` and print `n_eligible`, `n_positive`, positive rate; if `n_eligible == 0`, print a blocking warning and do not invent rates; NEVER OR-pool the two labels (FR-006 / SC-002)
- [X] T012 [US1] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, add a short markdown note that this EDA uses no row holdout and that modelling must lock a permanent split first (link `specs/decision-01-eda-findings.md`)

**Checkpoint**: User Story 1 independently reviewable — quality profile + dual target rates printed

---

## Phase 4: User Story 2 - Coverage and modelling hypotheses (Priority: P2)

**Goal**: Temporal / subgroup / H3 spatial coverage and feature associations that inform modelling hypotheses without claiming causation or evaluation leakage safety

**Independent Test**: From the notebook alone, list ≥1 hypothesis per major block (time/subgroup/spatial/association) with supporting printed table or plot; non-causal disclaimer present

### Implementation for User Story 2

- [X] T013 [US2] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, compare row volumes and (on supervised-eligible rows) positive rates across time (`year`/`month`) for each host-class label separately (FR-007)
- [X] T014 [US2] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, stratify volumes and positive rates by `pathogen_name` and by `vector_group` for each host-class label (FR-007) — sequential with T013 (same notebook; do not mark parallel)
- [X] T015 [US2] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, compute H3 cell coverage counts and call `choropleth_h3_values` for volume and/or positive rate aggregates (no country/region atlas) (FR-007 / clarification B)
- [X] T016 [US2] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, summarize feature–feature associations among candidate numerics/flags and feature–target associations vs each host-class label on supervised-eligible rows; include explicit markdown that association is not causal evidence (FR-008)
- [X] T017 [US2] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, investigate surprising patterns (effort outliers, meaningful nulls in `months_since_last_prior_*`, rare pathogens) against `specs/001` / source definitions; add an explicit checklist that rejects out-of-contract feature ideas (virus at T or later in features; host-class pooling); record align-vs-open in markdown (FR-009 / Edge Cases)

**Checkpoint**: User Stories 1–2 deliver profile + hypothesis-forming coverage/associations

---

## Phase 5: User Story 3 - Findings into decisions (Priority: P3)

**Goal**: Concise exploratory summary in the notebook; ratified consequences and unresolved questions only in `specs/decision-01-eda-findings.md`

**Independent Test**: Reader lists every decision and unresolved question from `specs/decision-01-eda-findings.md` without re-running analyses; notebook summary does not contradict `decision-01`

### Implementation for User Story 3

- [X] T018 [US3] In `notebooks/02_eda/01_causal_panel_eda.ipynb`, write the exploratory summary section: each material finding mapped to an allowed consequence category or unresolved question; do not transform/discard values solely for nicer plots (FR-010 / FR-011 / SC-003)
- [X] T019 [US3] Fill `specs/decision-01-eda-findings.md` ratified findings + unresolved questions from the notebook evidence; keep the no-holdout / split-before-modelling statement; ensure notebook links to `decision-01` and does not become a conflicting SSoT (FR-013 / contracts/eda-findings-decision.md)
- [X] T020 [P] [US3] Optionally refresh root `README.md` § EDA summary with a short pointer to the notebook + `specs/decision-01-eda-findings.md` (desirable, secondary per Assumptions)

**Checkpoint**: All user stories independently functional — decisions durable in `specs/decision-01-eda-findings.md`

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Living-doc coherence after README removal; optional helper tests; quickstart validation

- [X] T021 [P] Re-verify `AGENTS.md` still matches constitution 1.1.0 (EDA how-to → primary notebook; decisions → `specs/decision-01-eda-findings.md`); fix drift only
- [X] T022 [P] Re-verify root `README.md` deliverable map / run pointers cite the primary notebook + `specs/decision-01-eda-findings.md` (not a deleted stage README); fix drift only
- [X] T023 [P] Update `ROADMAP.md` § Exploratory data analysis status rows for distribution/target/spatial EDA toward Done/Next as appropriate; note decision `specs/decision-01-eda-findings.md`
- [X] T024 [P] Update `notebooks/03_features/README.md` and `notebooks/04_modeling/README.md` (and `notebooks/01_sources/README.md` if it points at `02_eda/README.md`) to cite the EDA notebook + `specs/decision-01-eda-findings.md` instead of any stage README
- [X] T025 [P] Confirm `.specify/memory/constitution.md` remains at ≥1.1.0 with EDA how-to exception and `specs/01`–`decision-01` (flat decision series) owners; no further amend unless drift found
- [X] T026 [P] Add `tests/test_eda_helpers.py` covering `supervised_eligible` filters and invalid label-column validation; run `uv run pytest tests/test_eda_helpers.py -q`
- [X] T027 Run validation from `specs/009-causal-panel-eda/quickstart.md`: notebook executes; no `02_eda/README.md`; `specs/decision-01-eda-findings.md` consistent with summary; living-doc links updated

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — **BLOCKS** all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational
- **User Story 2 (Phase 4)**: Depends on Foundational; practically after US1 load/profile cells exist in the same notebook
- **User Story 3 (Phase 5)**: Depends on US1 + US2 evidence (findings need analyses)
- **Polish (Phase 6)**: Depends on US3 (`specs/decision-01-eda-findings.md` filled) for link accuracy; T021–T025 can draft earlier but must match final paths

### User Story Dependencies

- **US1 (P1)**: After Foundational — MVP alone
- **US2 (P2)**: After Foundational; shares the same notebook file as US1 (sequential edits preferred to avoid conflicts)
- **US3 (P3)**: After US1 + US2 analyses exist

### Parallel Opportunities

- T002 / T003 after T001 path is known
- T006 / T007 in Foundational in parallel
- T013–T017 are sequential (same notebook)
- T021–T026 documentation/test polish tasks marked [P] across different files
- T020 can run beside T019 once summary content is drafted
- Constitution/AGENTS/root README EDA pointers were remediated before implement; T002 verifies then deletes stage README

---

## Parallel Example: Foundational

```bash
# After T004–T005 load path exists:
Task: "Implement supervised_eligible in src/vector_guard/eda.py"
Task: "Extend panel H3 choropleth helper in src/vector_guard/viz.py"
```

## Parallel Example: Polish

```bash
Task: "Update AGENTS.md EDA pointers"
Task: "Update README.md deliverable map"
Task: "Update ROADMAP.md EDA status"
Task: "Retarget 03_features / 04_modeling README links"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1 Setup  
2. Phase 2 Foundational  
3. Phase 3 US1 (profile + dual targets + no-holdout note)  
4. **STOP and VALIDATE** against US1 independent test  
5. Continue to US2/US3 for full EDA deliverable

### Incremental Delivery

1. Setup + Foundational → notebook loads panel; `specs/decision-01-eda-findings.md` states split rule  
2. US1 → quality profile + target rates (MVP)  
3. US2 → coverage, spatial, associations  
4. US3 → summary + filled `specs/decision-01-eda-findings.md`  
5. Polish → living docs + quickstart check

### Parallel Team Strategy

- One owner for the notebook (US1→US3 sequential)  
- Second owner for `eda.py` / `viz.py` during Foundational and for living-doc polish (T021–T025) in parallel after paths stabilize

---

## Notes

- [P] = different files, no incomplete-task dependency  
- Same-notebook tasks (most US1–US3) should run **sequentially** to avoid edit conflicts  
- Do not recreate `notebooks/02_eda/README.md`  
- Do not invent statistics if the parquet is missing  
- Ask before adding any library beyond the locked `pyproject.toml` set  
- Suggested commit cadence: after Foundational, after US1, after US2, after US3+`specs/decision-01-eda-findings.md`, after Polish
