# Feature Specification: Causal Panel Exploratory Data Analysis

**Feature Branch**: `009-causal-panel-eda`

**Created**: 2026-11-24

**Status**: Complete (implemented 2026-11-25; Speckit id renumbered 002→009)

**Input**: User description: "EDA to explore the data from data/03_processed/causal_monthly_panel.parquet. Explore the data to understand its quality and inform the modeling plan. Perform analyses that influence feature selection or modeling using development data only, not the held-out test set. Examine examples and distributions; turn findings into decisions; findings reflected in a notebook under notebooks/02_eda/. Deliverable: a concise exploratory summary, with decisions and unresolved data questions."

**Note on Input**: The phrase “development data only / held-out test set” is **superseded** by Clarifications (Session 2026-11-24 option D): this EDA uses **no row holdout**; a permanent evaluation split is locked before modelling.

| Field | Value |
|-------|-------|
| Decision date | 2026-11-24 (clarify); 2026-11-25 (implemented); 2026-11-26 (id renumber 002→009) |
| Spec order | After framed causal monthly panel ([`specs/008-causal-monthly-panel`](../008-causal-monthly-panel/spec.md)); directory id **`009-causal-panel-eda`** (formerly `002-causal-panel-eda`) |
| Depends on | [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) (panel contract / input table), [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) (stage handoff into `02_eda`) |
| Canonical owner | **This document** — EDA feature scope, analyses required, notebook deliverable rules, and build aids under `specs/009-causal-panel-eda/` |
| Out of ownership | Ratified EDA findings / open questions / split prerequisite → [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md); panel grain / TIME-F / labels → [`specs/008`](../008-causal-monthly-panel/spec.md); construction DAG → [`specs/001`](../001-panel-pipeline/spec.md); feature matrix / modelling stages → `03_features` / `04_modeling` |

## Clarifications

### Session 2026-11-26

- Q: How should flat decision ledgers under `specs/` be named so they order as a series and stay distinct from Speckit feature folders (`00N-…`, including `006-interim-resolve-normalize`)? → A: Use `decision-NN-…`; the EDA decision SSoT is [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md); living pointers (constitution / AGENTS / README / ROADMAP / stage READMEs / notebook / cross-specs) cite that path.
- Q: When renumbering `specs/002-causal-panel-eda/` to `specs/009-causal-panel-eda/` so EDA sorts after panel-construction Speckit features, what must change? → A: Directory rename + rewrite all internal feature ids/paths to `009-…` + retarget living cross-spec pointers that named `002-…`; leave flat EDA decision SSoT and AGENTS/living-doc pointers at [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md) unchanged; path-only (no git branch rename; Feature Branch header is documentary `009-…`).

### Session 2026-11-24

- Q: Where should stage how-to (notebook order, inputs, next stage) live versus EDA findings and ratified decisions? → A: Remove `notebooks/02_eda/README.md`; put how-to + findings in the notebook; decisions only in `specs/` (option B)
- Q: How many of the most recent complete calendar years should the provisional temporal holdout reserve as held-out (so EDA uses only earlier years)? → A: No row holdout for this EDA; document that a permanent split will be locked before modelling (option D)
- Q: Should the EDA stage use one notebook or several notebooks for profile, targets, associations, and the exploratory summary? → A: One primary notebook for all required EDA analyses and the summary (option A)
- Q: How deep should geographic coverage analysis go in this EDA (beyond pathogen and vector-group breakdowns)? → A: Add H3 cell coverage counts and spatial plots of volume and/or positive rates (option B)
- Q: Where should the canonical EDA decision record (ratified findings, open questions, deferred split prerequisite) live under `specs/`? → A: New top-level [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md) as the decision SSoT (option A)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Profile panel quality on in-scope analysis rows (Priority: P1)

A modelling practitioner opens the framed causal monthly panel and needs a trustworthy picture of field types, numeric ranges, categorical levels, missingness, unusual values, and both host-class target balances, with an explicit note that a permanent evaluation split is not yet locked and will be decided before modelling.

**Why this priority**: Without a quality profile, feature and modelling choices risk decisions based on invented or incomplete understanding of the panel; without documenting the deferred split, later stages may wrongly treat EDA-wide summaries as evaluation-safe.

**Independent Test**: Run the EDA deliverable on the causal panel without inventing a provisional held-out set; a reviewer can verify that the decision record states a permanent split must be locked before modelling, and that every key count, rate, and missingness figure is printed from the data (not guessed).

**Acceptance Scenarios**:

1. **Given** the locked causal monthly panel exists, **When** the EDA profile runs, **Then** it loads that panel as the sole modelling-table input and reports row counts, field types, numeric ranges, categorical levels, missing-value rates, and notable unusual values for the in-scope analysis rows.
2. **Given** dual host-class labels exist, **When** target analysis runs, **Then** each of `pathogen_within_2y_final_host` and `pathogen_within_2y_vector_host` is summarized separately (never OR-pooled), including class balance among rows eligible for supervised use of that label.
3. **Given** no permanent evaluation split is locked yet, **When** EDA completes, **Then** the decision record states that this EDA used no row holdout and that a permanent split MUST be locked before modelling uses the panel for train/evaluate.

---

### User Story 2 - Compare coverage and form modelling hypotheses (Priority: P2)

The practitioner needs to see how distributions and target rates vary across time, important subgroups (for example pathogen, vector group, geography), and how candidate features relate to each other and to each declared target — enough to form hypotheses for feature selection and modelling, without treating association as causation and without claiming evaluation leakage safety until a permanent split exists.

**Why this priority**: Coverage gaps, subgroup imbalance, and feature–target patterns drive split, feature, and metric choices; skipping them leaves modelling uninformed.

**Independent Test**: From the EDA notebook alone, a reviewer can list at least one hypothesis about coverage or association per major analysis block and see the supporting summary or plot; no claim that a feature causes an outcome is required for acceptance.

**Acceptance Scenarios**:

1. **Given** rows with complete follow-up for a chosen target, **When** temporal and subgroup comparisons run, **Then** the deliverable shows how volumes and positive rates differ across time, pathogen, vector group, and H3 cell coverage (with spatial plots of volume and/or positive rates), and flags surprising patterns for checking against source definitions and collection practices.
2. **Given** candidate features on the panel, **When** relationship analysis runs, **Then** pairwise feature associations and feature–target associations are summarized, with explicit language that correlation or importance-style rankings are not causal evidence.
3. **Given** a surprising pattern (for example extreme effort values or sparse pathogens), **When** it is investigated, **Then** the notebook records whether it aligns with known source or merge rules or remains an open data question.

---

### User Story 3 - Turn findings into decisions and open questions (Priority: P3)

The practitioner (and later feature/modelling stages) need a short exploratory summary that maps each material finding to a consequence — correct an input error, preserve meaningful missingness, revise a feature definition, collect more data, adjust the evaluation split, or investigate potential bias — plus unresolved questions that must not be silently ignored.

**Why this priority**: Plots without decisions do not change the modelling plan; decisions without a written trail will drift across stages.

**Independent Test**: A reader can open the EDA summary section and, without re-running analyses, list every recorded decision and every unresolved data question with a one-line rationale.

**Acceptance Scenarios**:

1. **Given** completed profile and association analyses, **When** the exploratory summary is written, **Then** each material finding has an explicit consequence from the allowed decision types (or is marked unresolved), and values are not transformed or discarded solely to improve plot appearance or model scores.
2. **Given** the EDA stage owns this deliverable, **When** work completes, **Then** analyses, how-to (inputs, run instructions, next stage), and the exploratory summary live in one primary notebook under `notebooks/02_eda/` (no stage README), and ratified modelling or data-contract consequences plus unresolved binding questions are recorded only in [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md).

---

### Edge Cases

- Rows with `follow_up_complete` false or null host-class labels (right-censored): include in coverage profiles as needed; exclude from supervised target-rate and feature–target association analyses for that label.
- Extremely rare pathogens or taxa with zero or near-zero positives in development data.
- Meaningful nulls (for example `months_since_last_prior_*` when never detected before) vs accidental missingness.
- Extreme vector-effort outliers that may reflect protocol or aggregation quirks rather than true abundance.
- Empty in-scope analysis set or missing causal panel artifact — EDA MUST fail with an explicit error; it MUST NOT invent substitute statistics.
- Patterns that look predictive but violate the causal feature time rule or pool host classes — flag as out-of-contract; do not recommend them as features.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: EDA MUST use the locked causal monthly modelling panel as its primary input table and MUST NOT rebuild or silently alter that panel’s grain, labels, or feature time rules.
- **FR-002**: For this EDA feature, analyses MAY use the full eligible panel (subject to label/follow-up filters). The work MUST NOT invent a provisional held-out test partition solely for EDA.
- **FR-003**: The EDA decision record MUST state that **no row holdout** was applied for this EDA and that a **permanent evaluation split MUST be locked before modelling** train/evaluate. Downstream modelling MUST NOT treat EDA-wide summaries as proof that evaluation rows were unused.
- **FR-004**: The deliverable MUST review representative records and document field types for identity, effort, history, label, and audit columns on the panel.
- **FR-005**: The deliverable MUST summarize numeric ranges, categorical levels, missing-value rates, and unusual values for candidate features on the in-scope analysis rows.
- **FR-006**: The deliverable MUST inspect both host-class targets separately (`pathogen_within_2y_final_host` and `pathogen_within_2y_vector_host`), including class balance on supervised-eligible rows; it MUST NOT OR-pool the two targets into one undifferentiated outcome.
- **FR-007**: The deliverable MUST compare distributions and/or positive rates across time and important subgroups (at least pathogen and vector group). It MUST also include H3 cell coverage counts and spatial plots of volume and/or positive rates (not a full country/region atlas).
- **FR-008**: The deliverable MUST check relationships among candidate features and between features and each declared target, and MUST state that association is not causal evidence.
- **FR-009**: Surprising patterns MUST be checked against published source and panel definitions (collection practices, presence-only zeros, host-class rules, right-censoring) before recommending data changes.
- **FR-010**: For each material finding, the exploratory summary MUST record a consequence in one of these categories: correct an input error; preserve a meaningful missingness indicator; revise a feature definition; collect more data; adjust the evaluation split; investigate a potential bias; or mark as an unresolved data question.
- **FR-011**: The work MUST NOT transform or discard values solely to make plots or prospective model scores look better.
- **FR-012**: Analyses, stage how-to (inputs, run instructions, next stage), and the concise exploratory summary MUST be delivered in **one primary notebook** under `notebooks/02_eda/`. The stage MUST NOT keep a `notebooks/02_eda/README.md` runbook; remove it if present and point root/layout links at that notebook instead. Additional notebooks are out of scope for v1 unless a later decision splits the stage.
- **FR-013**: Ratified consequences that change modelling inputs, splits, or feature definitions, and unresolved data questions that bind downstream stages, MUST be recorded only in [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md) (canonical EDA decision SSoT). The notebook MAY link to that document and MAY include a short findings narrative, but MUST NOT be a second conflicting source of truth for decisions. The feature workspace under `specs/009-causal-panel-eda/` holds build aids only.
- **FR-014**: EDA MUST NOT invent results when computation fails or data are missing; every key count, rate, and balance figure in the summary MUST come from executed analysis on the panel.
- **FR-015**: Scope exclusions: dataset construction (`01_sources`), locked late feature-matrix handoff (`03_features`), and model train/tune/compare (`04_modeling`) remain out of scope except as consumers of the EDA summary and decisions.

### Key Entities

- **Causal monthly panel row**: One observation at grain `(h3_cell, year, month, scientific_name, pathogen_name)` with vector effort at T, host-class past-virus history before T, dual host-class forward labels, and follow-up audit fields (contract owned by the causal panel decision record).
- **In-scope analysis rows**: Panel rows used for a given EDA summary after applying stated filters (for example complete follow-up / non-null label); for this feature there is no EDA-time held-out exclusion.
- **Host-class target**: One of the two binary forward-risk labels over the locked 24-calendar-month horizon; analyzed one at a time.
- **Exploratory finding**: A verified observation from in-scope panel analysis, paired with a decision consequence or an unresolved question.
- **EDA decision record**: Canonical written list of ratified EDA consequences and open questions for downstream feature and modelling stages, owned by `specs/decision-01-eda-findings.md`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reviewer can confirm from the decision record that this EDA applied no row holdout and that locking a permanent evaluation split is an explicit prerequisite before modelling train/evaluate.
- **SC-002**: The deliverable covers both host-class targets separately with printed positive rates and eligible-row counts for each.
- **SC-003**: The exploratory summary lists every material finding with a mapped consequence or unresolved question; a reviewer finds zero material findings left without a stated next action category.
- **SC-004**: Within one focused review session (about 30 minutes), a modeller who did not run the analyses can state the top data-quality risks and the modelling implications recorded in the summary.
- **SC-005**: No summary statistic required by FR-004–FR-008 is missing or marked as guessed; failed computations are called out as blocked, not filled with placeholder numbers.
- **SC-006**: Downstream feature and modelling stages can cite the single primary EDA notebook (for how-to and narrative) and `specs/decision-01-eda-findings.md` (for ratified rules and open questions) without needing to re-derive split or target-handling rules from plots alone; no `notebooks/02_eda/README.md` is required.

## Assumptions

- The causal monthly panel and its contract already exist and are the framed modelling handoff; EDA does not redesign grain, TIME-F, or host-class label definitions unless a finding forces a documented contract change.
- “Important subgroups” for v1 means pathogen and vector group, plus H3 cell coverage counts and spatial plots of volume and/or positive rates; country/region-stratified atlases are out of scope for this EDA.
- Supervised target and feature–target analyses prefer rows with complete follow-up and a non-null chosen label; incomplete-follow-up rows may still appear in coverage and missingness profiles.
- A permanent evaluation split is deferred past this EDA; modelling stages own locking it. EDA-wide descriptive statistics are therefore not a substitute for leakage-safe evaluation design.
- Model-based feature importance from fitted predictive models is optional context only; association and stratified rates are the required relationship analyses for this feature.
- Updating the short root README “EDA summary” stub after findings exist is desirable but secondary to the notebook narrative and `specs/decision-01-eda-findings.md`.
- Creating `specs/decision-01-eda-findings.md` includes linking it from living docs that currently point at `notebooks/02_eda/README.md` for EDA how-to (root README / agent conventions), redirecting those pointers to the primary notebook and the decision doc as appropriate.
- Construction QA notebooks under `01_sources` are not substitutes for this deliverable.
- This feature’s documentation layout (no `02_eda` stage README; how-to in notebook; decisions in `specs/`) supersedes the generic “stage how-to in `notebooks/*/README.md`” convention for the EDA stage only; other stages keep their existing runbooks unless separately changed.
