---
description: "Task list for Causal Monthly Modelling Panel"
---

# Tasks: Causal Monthly Modelling Panel

**Input**: Design documents from `/specs/001-causal-monthly-panel/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/causal-panel-schema.md, quickstart.md

**Tests**: Included — plan.md requires pytest for pure merge/label helpers; quickstart.md requires `uv run pytest tests/test_causal_panel.py`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Library: `src/vector_guard/`
- Notebook: `notebooks/01_sources/`
- Artifacts: `data/03_processed/`
- Decision record: `specs/05-causal-monthly-panel.md`
- Tests: `tests/test_causal_panel.py`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create empty module / test / notebook shells so later phases have fixed paths

- [ ] T001 Create empty library module shell `src/vector_guard/causal_panel.py` with module docstring stating inputs (`vectors_species_monthly`, `virus_monthly` only; MUST NOT read `modelling_panel.parquet`)
- [ ] T002 [P] Create `tests/` package layout and empty `tests/test_causal_panel.py` with a placeholder that imports `vector_guard.causal_panel`
- [ ] T003 [P] Create notebook stub `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` with a title markdown cell only (no merge logic yet)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared period math, host-class constants, virus host aggregation, and contract assertion entry points used by every user story

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Implement `month_period(year, month) -> int` as `year * 12 + (month - 1)` and `add_calendar_months(year, month, delta) -> (year, month)` in `src/vector_guard/causal_panel.py` (research R2; end of label window = T + 24 calendar months)
- [ ] T005 [P] Define host-class constants in `src/vector_guard/causal_panel.py`: `FINAL_HOST_GROUPS = frozenset({"human", "bird", "livestock", "wildlife_mammal"})`; `EXCLUDED_HOST_GROUPS = frozenset({"lab", "unknown"})`; document that vector-host class is `host_group == row.vector_group` (FR-014 / HOST-V, HOST-F, HOST-X)
- [ ] T006 Implement `aggregate_virus_by_host(virus_monthly: DataFrame) -> DataFrame` in `src/vector_guard/causal_panel.py`: drop null/empty `h3_cell` or `pathogen_name`; PK `(h3_cell, year, month, pathogen_name, host_group)`; measure `detections_count` = sum (FR-010 / data-model VirusMonthlyHostAgg)
- [ ] T007 [P] Implement `assert_causal_panel_contract(panel_df) -> None` scaffold in `src/vector_guard/causal_panel.py` that checks required column set/order from `specs/001-causal-monthly-panel/contracts/causal-panel-schema.md` and raises on duplicate PK `(h3_cell, year, month, scientific_name, pathogen_name)`
- [ ] T008 Export foundational symbols from `src/vector_guard/__init__.py` (`month_period`, `add_calendar_months`, `aggregate_virus_by_host`, host-class constants) without wiring full panel build yet

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Leakage-safe features with forward risk label (Priority: P1) 🎯 MVP

**Goal**: Produce parallel handoff `causal_monthly_panel.parquet` (+ manifest) from locked monthly sources only, with virus features strictly before T, vector features at T, and host-class labels over `[T, T+24]` with null censoring

**Independent Test**: Build panel from the two approved monthly sources alone; auditor verifies no feature uses virus at T or later; each host-class label matches presence of qualifying virus in `[T, T+24]` for that pathogen, cell, and host class (or null if follow-up incomplete)

### Tests for User Story 1

> Write these tests FIRST; ensure they FAIL before implementation of the corresponding helpers

- [ ] T009 [P] [US1] Add fixture-based tests in `tests/test_causal_panel.py` for month window endpoints (`add_calendar_months` / label end = T+24 inclusive; e.g. 2020-03 → 2022-03)
- [ ] T010 [P] [US1] Add tests in `tests/test_causal_panel.py` that history features use only virus periods `< T` (TIME-F) and never pool across host classes
- [ ] T011 [P] [US1] Add tests in `tests/test_causal_panel.py` for host-class split: vector-host requires `host_group == vector_group`; final-host requires `host_group ∈ {human, bird, livestock, wildlife_mammal}`; `lab`/`unknown` never count (HOST-V/F/X)
- [ ] T012 [P] [US1] Add tests in `tests/test_causal_panel.py` for right-censoring: when T+24 > max virus year-month, both `pathogen_within_2y_*` are null and `follow_up_complete` is False (CENSOR / FR-013); complete window yields 0/1 not partial invention
- [ ] T013 [P] [US1] Add tests in `tests/test_causal_panel.py` for PK uniqueness after assemble and that full factorial explosion attaches all pathogens mapped to `vector_group` (FACT / FR-006)

### Implementation for User Story 1

- [ ] T014 [US1] Implement `build_causal_skeleton(vectors_species_monthly, pathogen_map) -> DataFrame` in `src/vector_guard/causal_panel.py`: grain start `(h3_cell, year, month, scientific_name)` × all pathogens with matching `vector_group`; retain vector effort fields `individual_count`, `observation_count`, `sampling_protocol_count`; drop vector_groups with zero mapped pathogens (validation rule 6)
- [ ] T015 [US1] Implement `attach_host_class_history(skeleton, virus_host_agg) -> DataFrame` in `src/vector_guard/causal_panel.py` adding for each of `{vector_host, final_host}`: `ever_before_*` (0/1), `months_since_last_prior_*` (int \| null if none), `prior_12m_detection_count_*` (sum over periods in `[period_T - 12, period_T)`; 0 if none) per FR-015 — virus months strictly before T only
- [ ] T016 [US1] Implement `attach_host_class_labels(skeleton, virus_host_agg, virus_max_ym) -> DataFrame` in `src/vector_guard/causal_panel.py` adding `pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host` (0 \| 1 \| null), `label_window_end_year`, `label_window_end_month`, `follow_up_complete` per FR-014/FR-013 (window `[T, T+24]` inclusive; same-month virus included in labels)
- [ ] T017 [US1] Implement `build_causal_monthly_panel(...) -> (panel_df, manifest_dict)` in `src/vector_guard/causal_panel.py` orchestrating aggregate → skeleton → history → labels → `assert_causal_panel_contract`; fill manifest minimum keys from `contracts/causal-panel-schema.md` (`grain`, `sources`, `virus_max_year_month`, `label_horizon_calendar_months`, `row_count`, null/positive rates, `generated_at`)
- [ ] T018 [US1] Export `build_causal_skeleton`, `attach_host_class_history`, `attach_host_class_labels`, `build_causal_monthly_panel`, `assert_causal_panel_contract` from `src/vector_guard/__init__.py`
- [ ] T019 [US1] Fill `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb`: load only `data/03_processed/vectors_species_monthly.parquet` and `virus_monthly.parquet` (+ pathogen map via `VIRUS_VECTOR_TAXON_MAP` / `load_pathogen_vector_group`); call `build_causal_monthly_panel`; write `data/03_processed/causal_monthly_panel.parquet` and `causal_monthly_panel_manifest.json`; MUST NOT write B2 `modelling_panel.parquet`
- [ ] T020 [US1] In `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb`, print evidence counts: input row counts, skeleton row count after explode, output row count (= unique PK count), share with `follow_up_complete == False`, non-null positive rates for both label columns, confirmation B2 was not written (constitution V / quickstart)
- [ ] T021 [US1] Run `uv run pytest tests/test_causal_panel.py -q` and fix until green; then run notebook end-to-end once inputs exist and confirm both output artifacts exist under `data/03_processed/`

**Checkpoint**: User Story 1 fully functional — parallel causal handoff rebuildable and leakage-safe independently

---

## Phase 4: User Story 2 - Documented merge contract (Priority: P2)

**Goal**: Publish a durable decision record so a second person can rebuild from contract alone without re-deriving rules from notebooks

**Independent Test**: Reviewer rebuilds using only the published contract and matches primary-key row count exactly and host-aware positive rates within 0.1 pp per pathogen (SC-003 / SC-006)

### Implementation for User Story 2

- [ ] T022 [US2] Write canonical decision doc `specs/05-causal-monthly-panel.md` covering grain `(h3_cell, year, month, scientific_name, pathogen_name)`, join keys, pathogen explode (full factorial), feature time rule TIME-F, host-class labels FR-014, history FR-015, censoring FR-013, output paths, and explicit “B2 out of scope / STABLE-B2”; do not fork B2 schema into `specs/04`
- [ ] T023 [P] [US2] Update `specs/001-causal-monthly-panel/data-model.md` and `specs/001-causal-monthly-panel/contracts/causal-panel-schema.md` to link to `specs/05-causal-monthly-panel.md` as canonical owner (define-once; link elsewhere — constitution I)
- [ ] T024 [P] [US2] Update `ROADMAP.md` with causal monthly panel status row (handoff + decision `specs/05`) without changing B2 “Done” semantics
- [ ] T025 [US2] Update `notebooks/01_sources/README.md`: add notebook `12` to the sequence table; add `specs/05` to the Specs authority table; document outputs `causal_monthly_panel.parquet` + manifest
- [ ] T026 [P] [US2] Update living doc pointers that list panel decision owners (`README.md` deliverable map and/or `.specify/memory/constitution.md` / `AGENTS.md` canonical table) so `specs/05` is discoverable beside `specs/04` without restating the contract

**Checkpoint**: Contract is checklist-reviewable in &lt; 15 minutes (SC-006); rebuild instructions live in stage README + `specs/05`

---

## Phase 5: User Story 3 - Comparable risk evaluation (Priority: P3)

**Goal**: Enable a modeller to train/evaluate on the causal handoff alone (declare panel + 24-month host-class label) without reading or unioning B2 schema

**Independent Test**: Load only `causal_monthly_panel.parquet` into a modelling workflow and obtain stratified metrics by pathogen using a declared host-class label column without opening B2

### Implementation for User Story 3

- [ ] T027 [US3] Add a short “Causal panel consumer” subsection to `notebooks/04_modeling/README.md` listing required identity/feature/label columns from the causal handoff, requiring an explicit choice of `pathogen_within_2y_vector_host` vs `pathogen_within_2y_final_host`, and forbidding silent union with B2 columns
- [ ] T028 [P] [US3] Document in `specs/05-causal-monthly-panel.md` (and mirror one-line pointer in `notebooks/04_modeling/README.md`) that comparison runs MUST declare panel id + label horizon (24 calendar months vs B2 5y) and MUST NOT OR-pool the two host-class labels (FR-014 / SC-005)
- [ ] T029 [US3] Add a notebook or markdown cell checklist in `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` (or a short section in `specs/001-causal-monthly-panel/quickstart.md`) showing how to filter `follow_up_complete` / non-null chosen label before any train step — without implementing a full `04_modeling` training run (out of scope per quickstart)

**Checkpoint**: Causal handoff is usable as sole training table with documented schema and training gate

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Evidence, stability, and alignment across stories

- [ ] T030 [P] Run second rebuild of `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` and verify identical `row_count` and positive rates within 0.1 pp vs first `causal_monthly_panel_manifest.json` (SC-003)
- [ ] T031 [P] Record pre/post mtime or hash of `data/03_processed/modelling_panel.parquet` around causal rebuild and confirm byte-stable (SC-004 / STABLE-B2)
- [ ] T032 Perform manual audit sample ≥ 50 stratified rows per quickstart.md (SC-001 / SC-002): recompute labels from `virus_monthly` with host-class rules; confirm history months &lt; T
- [ ] T033 Align any drift: if implement changed column names/order, update `specs/05-causal-monthly-panel.md` first, then `specs/001-causal-monthly-panel/contracts/causal-panel-schema.md` and `data-model.md` links
- [ ] T034 Validate end-to-end against `specs/001-causal-monthly-panel/quickstart.md` checklist (pytest + notebook prints + artifact paths)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational — MVP handoff
- **User Story 2 (Phase 4)**: Depends on Foundational; strongest after US1 schema is locked in code (write `specs/05` from implemented contract)
- **User Story 3 (Phase 5)**: Depends on US1 artifact existing and US2 canonical doc for consumer pointers
- **Polish (Phase 6)**: Depends on US1 (rebuild/audit); US2/US3 docs should be stable before final alignment pass

### User Story Dependencies

- **User Story 1 (P1)**: After Foundational — no dependency on US2/US3
- **User Story 2 (P2)**: After Foundational; preferably after US1 column lock so `specs/05` matches parquet
- **User Story 3 (P3)**: After US1 handoff exists; documentation links prefer US2 `specs/05` as SSoT

### Within Each User Story

- US1: tests T009–T013 before/alongside helpers T014–T017; notebook after library; pytest green before claiming done
- US2: write `specs/05` before updating pointers that claim it is canonical
- US3: consumer docs after columns exist in the handoff

### Parallel Opportunities

- T002 ‖ T003 (setup shells)
- T005 ‖ T007 (constants vs assert scaffold) after T004 exists or in parallel if T007 only needs column list
- T009 ‖ T010 ‖ T011 ‖ T012 ‖ T013 (US1 tests)
- T023 ‖ T024 ‖ T026 (doc pointers) after T022
- T028 ‖ T027 (consumer docs) once `specs/05` exists
- T030 ‖ T031 (rebuild vs B2 stability) after US1 notebook works

---

## Parallel Example: User Story 1

```bash
# Launch US1 fixture tests together:
Task: "Add month-window tests in tests/test_causal_panel.py"
Task: "Add history TIME-F tests in tests/test_causal_panel.py"
Task: "Add host-class split tests in tests/test_causal_panel.py"
Task: "Add censoring null tests in tests/test_causal_panel.py"
Task: "Add PK/factorial tests in tests/test_causal_panel.py"

# Then implement library helpers sequentially (history/labels depend on skeleton):
Task: "build_causal_skeleton in src/vector_guard/causal_panel.py"
Task: "attach_host_class_history in src/vector_guard/causal_panel.py"
Task: "attach_host_class_labels in src/vector_guard/causal_panel.py"
Task: "build_causal_monthly_panel + manifest in src/vector_guard/causal_panel.py"
```

---

## Parallel Example: User Story 2

```bash
# After specs/05 exists:
Task: "Link data-model.md + contracts to specs/05"
Task: "Update ROADMAP.md status row"
Task: "Update README/AGENTS/constitution pointers for specs/05"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (library + tests + notebook + parquet/manifest)
4. **STOP and VALIDATE**: pytest + notebook evidence prints + leakage audit sample
5. Demo parallel handoff without touching B2

### Incremental Delivery

1. Setup + Foundational → shared period/host/virus-agg ready
2. US1 → causal parquet usable for exploration
3. US2 → `specs/05` + ROADMAP + sources README (governance lock)
4. US3 → modelling consumer notes for honest comparison
5. Polish → second rebuild, B2 byte-stability, quickstart checklist

### Parallel Team Strategy

1. Shared: Phase 1–2
2. After Foundational:
   - Dev A: US1 library + tests + notebook
   - Dev B: draft `specs/05` outline from contracts (finalize after US1 column freeze)
3. After US1 artifact: US3 consumer docs + polish audits

---

## Notes

- [P] = different files, no incomplete-task dependencies
- Do **not** modify `notebooks/01_sources/10_merge_modelling_panel.ipynb` or B2 outputs
- Do **not** write under `docs/`
- No new third-party libraries without explicit ask (pandas/pyarrow only)
- Commit after each task or logical group when the user requests commits
- Stop at any checkpoint to validate the story independently
