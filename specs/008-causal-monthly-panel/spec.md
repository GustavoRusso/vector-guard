# Feature Specification: Causal Monthly Modelling Panel

**Feature Branch**: `008-causal-monthly-panel`

**Created**: 2026-11-18

**Status**: Complete (implemented 2026-11-20; Speckit SSoT — framed causal monthly panel; renumbered 001→008)

**Input**: User description: "Framed modelling panel built only from locked vectors_species_monthly and virus_monthly. Must not use future information relative to each row’s time. This Speckit feature spec.md is the sole living owner."

| Field | Value |
|-------|-------|
| Decision date | 2026-11-20 |
| Spec order | After processed monthlies ([`specs/007`](../007-processed-monthlies/spec.md)); before causal-panel EDA ([`specs/009`](../009-causal-panel-eda/spec.md)); framed modelling handoff; directory id **`008-causal-monthly-panel`** (formerly `001-causal-monthly-panel`) |
| Depends on | [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md) (monthly aggregates), [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) (H3 resolution), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) (pathogen↔`vector_group` map) |
| Canonical owner | **This document** — framed causal monthly panel (grain, TIME-F, host-class labels, history, censoring, artifacts, output column order, consumer rules) |
| Out of ownership | Monthly aggregate grain / inclusion / full columns → [`specs/007`](../007-processed-monthlies/spec.md); H3 resolution / join principles / A3 → [`specs/004`](../004-spatial-temporal-matching/spec.md); interim resolve → [`specs/006`](../006-interim-resolve-normalize/spec.md); storage ladder / full notebook DAG → [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md); EDA scope / notebook deliverable → [`specs/009-causal-panel-eda`](../009-causal-panel-eda/spec.md); ratified EDA findings / open questions → [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md) |

Monthly artifact contracts (grain, inclusion, full columns) are owned solely by [`specs/007`](../007-processed-monthlies/spec.md); this document cites input columns only as causal merge/use rules.

## Clarifications

### Session 2026-11-26

- Q: When renaming `specs/001-causal-monthly-panel/` to `specs/008-causal-monthly-panel/`, what must be retargeted in the same change? → A: **Option B** — Directory rename + retarget all living pointers (constitution, `AGENTS.md`, `README`, `ROADMAP`, `specs/04`, sibling Speckit specs, feature aids) and code/notebook path comments; documentation/path-only, no behaviour change.
- Q: After this path renumber to `008-causal-monthly-panel`, how should Speckit/git feature-branch identity be handled? → A: **Option A** — Path-only: stay on the current git branch; Feature Branch header is documentary `008-…`; no new/renamed git branch required for this renumber.

### Session 2026-11-25

- Q: After absorb into this Speckit feature as sole owner, what happens to the former flat causal decision file? → A: **Delete** after absorb; retarget living pointers (`AGENTS.md`, constitution, `README`, `ROADMAP`, `04`, `004`, `006`, `007`, feature aids) to this `spec.md` (option A).
- Q: Must notebooks, library code, tests, or data files change as part of this promote? → A: **No** — documentation-only absorb; as-built behaviour stays locked (option A).
- Q: How should the panel’s project role be stated? → A: **Causal monthly is the framed modelling panel**; drop competing-panel framing **everywhere in docs** during this promote (docs-only; no code/data changes).
- Q: Which locked details from the former flat decision file must this `spec.md` own after absorb? → A: **Full absorb** (option B) — artifacts, merge rules, TIME-F, history, labels, censoring/audit columns, output column order, and consumer rules; feature aids link here and must not diverge.
- Q: When stripping competing-panel wording, which files are in scope? → A: **Every markdown under the repo** that mentions it, including `001/plan.md`, `tasks.md`, and `research.md` (option C); still documentation-only (no code/data changes).

### Session 2026-11-20

- Q: Output grain (primary key)? → A: `(h3_cell, year, month, scientific_name, pathogen_name)` (option B)
- Q: Pathogen universe / negatives? → A: Full factorial — all pathogens mapped to that taxon’s `vector_group` (option A)
- Q: Same-month virus role (features vs labels)? → A: **Causal features + predictive label.** Virus-derived features use only months **strictly before** T (same-month virus excluded from features). Vector effort at T is allowed as features. Primary label is forward risk `pathogen_within_2y`: pathogen *P* reported in the same `h3_cell` with time in **[T, T+2 years]** (same-month **included** in the label). Forecasting labels may use virus at or after T; features must not.
- Q: Right-censoring when `[T, T+2 years]` extends past the last virus monthly date? → A: Keep the row; set `pathogen_within_2y` to **null** (unlabeled); exclude null labels only at train time (option C)
- Q: How is the end of `[T, T+2 years]` computed at month grain? → A: End = **T + 24 calendar months** (year+2, same month), inclusive (option A). Example: T = 2020-03 → window months 2020-03 through 2022-03 inclusive.
- Q: Must virus-side labels ignore `host_group`? → A: **No.** A pathogen detection is not a valid label signal by itself; it MUST remain tied to the `host_group` in which it was detected (e.g. arthropod vector host vs final/vertebrate host are different outcomes). Do **not** collapse all hosts into one undifferentiated `pathogen_within_2y`. Past-virus feature design is deferred until this host-aware structure is locked; features will be related by host/vector context rather than a single pooled virus history.
- Q: How should `host_group` enter the panel? → A: **Keep grain** `(h3_cell, year, month, scientific_name, pathogen_name)`; use **multiple host-class label columns** (option B): at least `pathogen_within_2y_vector_host` and `pathogen_within_2y_final_host`.
- Q: Past-virus history features for v1? → A: **Minimal host-class history** (option B): for each of `{vector_host, final_host}`, require `ever_before_*`, `months_since_last_prior_*`, and `prior_12m_detection_count_*`, using only virus months **strictly before** T and the same host-class membership rules as FR-014.

## Artifacts

| Role | Path |
|------|------|
| Input | `data/03_processed/vectors_species_monthly.parquet` — contract [`specs/007`](../007-processed-monthlies/spec.md) |
| Input | `data/03_processed/virus_monthly.parquet` — contract [`specs/007`](../007-processed-monthlies/spec.md) |
| Reference | `VIRUS_VECTOR_TAXON_MAP` / `data/external/pathogen_vector_group.csv` |
| Output | `data/03_processed/causal_monthly_panel.parquet` |
| Manifest | `data/03_processed/causal_monthly_panel_manifest.json` |
| Producer | `src/vector_guard/causal_panel.py` + `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` |

Writers MUST use **only** the locked monthly aggregates (+ pathogen↔`vector_group` map) as merge inputs.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Leakage-safe features with forward risk label (Priority: P1)

A modelling practitioner needs the framed training handoff that answers “given vector activity observed in this place and month, how likely is a report of pathogen X in a defined **host context** within the next 24 calendar months?” using **features** available at or before that place-month (no future or same-month virus in features), while the **label** may look forward in a fixed horizon and MUST remain tied to `host_group`.

**Why this priority**: Without causal features, forward-risk training is optimistically biased; without a clear forward label, the table does not answer the project’s risk question.

**Independent Test**: Produce the framed handoff from the two approved monthly sources alone; an auditor can verify that no **feature** for a row uses virus from month T or later, and that each host-class label equals the presence of a qualifying virus report in `[T, T+24 calendar months]` for that pathogen, cell, and host class.

**Acceptance Scenarios**:

1. **Given** the locked vectors species-monthly and virus monthly tables exist, **When** the causal panel is built, **Then** every output row’s **features** use only vector facts at T and virus facts from months **strictly before** T (no virus at T or after T in features).
2. **Given** a row at T for pathogen *P* and a defined host context, **When** the host-aware forward label is computed, **Then** it is 1 iff at least one virus monthly detection of *P* in that **same host_group context** exists in the same `h3_cell` with time in `[T, T+24 calendar months]`, else 0 or null per censoring rules (presence-only: 0 means no report in feeds for that host context, not proven absence).
3. **Given** framed EDA / features / modeling consumers, **When** they load a training table, **Then** they use only this causal monthly handoff (no alternate panel schema).

---

### User Story 2 - Documented merge contract (Priority: P2)

A data steward needs a clear written contract for grain, join keys, inclusion filters, and label meaning so the framed panel can be rebuilt and reviewed without re-deriving rules from notebooks.

**Why this priority**: The project’s constitution requires a single canonical decision record for panel contracts; an undocumented merge will drift.

**Independent Test**: A reviewer can rebuild the table from the two sources using only the published contract and match row counts and key columns within an agreed tolerance.

**Acceptance Scenarios**:

1. **Given** the causal panel contract is published, **When** a second person regenerates the handoff, **Then** primary keys, column meanings, feature time rules, host-class labels, audit columns, and output column order match the contract.
2. **Given** ambiguity about which source columns participate in the join, **When** the contract is read, **Then** join keys and aggregation steps before join are listed explicitly.

---

### User Story 3 - Framed risk evaluation (Priority: P3)

A modeller wants to train or evaluate risk models on the framed causal panel, declaring panel id, 24-calendar-month horizon, and exactly one host-class target per run.

**Why this priority**: Honest evaluation needs a single locked schema and an explicit host-class target; valuable only after P1–P2 are sound.

**Independent Test**: Load only the causal handoff into a modelling workflow and obtain stratified metrics by pathogen.

**Acceptance Scenarios**:

1. **Given** the causal handoff exists, **When** a modelling run uses it as the sole training table, **Then** required identity, feature, and host-class label columns (`pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host`) are present and documented.
2. **Given** a modelling run, **When** comparing or reporting results, **Then** the run declares panel id + 24-calendar-month horizon and exactly one host-class label; host-class labels MUST NOT be OR-pooled.

---

### Edge Cases

- Place-months present in virus monthly but absent from vectors species-monthly (virus-only cells) — excluded from supervised skeleton.
- Vector rows whose `vector_group` has no mapped pathogens in the project taxonomy.
- Virus rows with empty `pathogen_name` or empty `h3_cell` — drop from label/feature virus attachment.
- Multiple virus rows for the same cell-month-pathogen-**host_group** (sum `detections_count` within that host_group only; do not pool across host_groups for the primary label).
- Pathogen detections in arthropod `host_group` values vs final-host `host_group` values MUST remain distinguishable in labels (and in any virus-history features once defined).
- Calendar boundaries (December → January) when comparing month clocks and the +2-year horizon.
- Rows near the end of the virus extract window (right-censoring): if T + 24 calendar months is after the last available virus monthly year-month, keep the row, set both primary labels to null, set `follow_up_complete` to false, and exclude nulls only when fitting supervised models.
- Duplicate logical keys after aggregation (must not appear in the final handoff).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST produce the **framed** modelling handoff — the causal monthly panel — as the project’s sole supervised modelling table contract for EDA / features / training consumers.
- **FR-002**: Panel construction MUST use **only** the locked vectors species-monthly table and the locked virus monthly table as detection sources (plus project taxonomy / pathogen↔vector-group reference needed to interpret those tables). It MUST NOT read interim raw detections or any other modelling-panel parquet as merge inputs. Locked paths: see [Artifacts](#artifacts).
- **FR-003**: **Feature time rule (TIME-F):** For every output row at clock T, **features** MUST NOT incorporate virus facts from year-month **T or later**, and MUST NOT incorporate vector facts from year-months **strictly after** T. Vector effort at T for the row’s `scientific_name` is allowed. Virus-history features MUST use only virus months **strictly before** T.
- **FR-015**: **Required past-virus history features (v1):** For each host class `{vector_host, final_host}` (same membership rules as FR-014), the handoff MUST include:
  - `ever_before_<class>` — 1 if any prior detection of this `pathogen_name` in-cell exists in that host class before T, else 0
  - `months_since_last_prior_<class>` — integer months from T back to the most recent prior detection in that class, or null if none
  - `prior_12m_detection_count_<class>` — sum of aggregated `detections_count` for that pathogen/cell/class over calendar months in `[T−12, T)` (0 if none)
  History features MUST NOT pool across host classes and MUST NOT use `lab` / `unknown` detections.
- **FR-004**: Output grain (primary key) MUST be `(h3_cell, year, month, scientific_name, pathogen_name)` — one modelling row per observed vector taxon place-month crossed with each eligible pathogen.
- **FR-005**: Join / attach keys MUST be: vector skeleton on `(h3_cell, year, month, scientific_name)` with attribute `vector_group` and effort fields `individual_count`, `observation_count`, `sampling_protocol_count` (meanings: [`specs/007`](../007-processed-monthlies/spec.md)); virus attach on same `h3_cell` + `pathogen_name` with virus `(year, month)` compared to T; ecological eligibility via pathogen↔`vector_group` map. `scientific_name` is vector-side only (not joined to virus `host`). Pre-aggregate virus to `(h3_cell, year, month, pathogen_name, host_group)` summing `detections_count` (drop empty `h3_cell` / `pathogen_name`).
- **FR-006**: For each eligible vector place-month × `scientific_name`, the panel MUST attach **all** pathogens mapped to that taxon’s `vector_group` (full factorial / explicit negatives), including pathogens with zero qualifying virus evidence under the label rule. Vector groups with no mapped pathogens produce no rows.
- **FR-007**: **Primary supervised labels** MUST be host-class forward risk columns over **[T, T+24 calendar months]** inclusive (end month = same month number, year + 2), as defined in FR-014. Pooled “any host” `pathogen_within_2y` is **out of scope** as a primary target. Same-month virus (time = T) is **included in label windows** and **excluded from features**.
- **FR-008**: Training eligibility MUST require vector coverage in the row’s place-month (virus-only place-months MUST NOT enter as supervised rows that imply vector context).
- **FR-009**: Because grain already includes `scientific_name`, vector effort fields from the species-monthly source MUST attach at that taxon place-month; `vector_group` remains an attribute used for pathogen explosion.
- **FR-010**: Virus monthly aggregation before label/feature use MUST retain `host_group` as a key dimension: sum `detections_count` within `(h3_cell, year, month, pathogen_name, host_group)`. Aggregation MUST NOT collapse different `host_group` values into one pathogen-only total for the primary label.
- **FR-011**: The handoff MUST ship with a short manifest at `data/03_processed/causal_monthly_panel_manifest.json` (sources used, grain, feature time rule, host-aware label definition, generation timestamp or rebuild pointer).
- **FR-012**: This document (`specs/008-causal-monthly-panel/spec.md`, formerly `specs/001-causal-monthly-panel/spec.md`) is the **sole** living canonical owner for the framed causal monthly panel contract (grain, TIME-F, host-class labels, history, censoring, artifacts, output column order, consumer rules). Other project docs MUST link here and MUST NOT restate those contracts. The former flat decision file is removed after absorb. Living documentation MUST present causal monthly as the only framed modelling panel. Status MUST remain trackable on the project roadmap.
- **FR-019**: **Renumber 001→008 (path-only):** The feature directory MUST be `specs/008-causal-monthly-panel/`. The same change MUST retarget all living pointers (constitution, `AGENTS.md`, `README`, `ROADMAP`, `specs/04`, sibling Speckit specs, feature aids) and one-line code/notebook path comments to that path. Historical Speckit aids (`plan.md`, `tasks.md`, `research.md`) MAY keep archival `001` path strings. MUST NOT change notebooks, library behaviour, tests, or data files beyond path-comment updates. Git/Speckit branch rename is **not** required for this renumber; the Feature Branch header is documentary. A matching `008-causal-monthly-panel` git branch MAY be created later when actively developing this feature.
- **FR-013**: **Right-censoring:** If the inclusive end month (T + 24 calendar months) is after the last available virus monthly year-month, both primary label fields MUST be **null** (unlabeled), `follow_up_complete` MUST be **false**, and the row MUST be kept. Supervised training MUST exclude rows where the chosen primary label is null. The handoff MUST NOT invent a 0/1 label from a partial follow-up window. Audit columns MUST include `label_window_end_year`, `label_window_end_month`, and `follow_up_complete` (true iff end ≤ max virus year-month).
- **FR-014**: **Host-class labels on fixed grain:** Keep primary key `(h3_cell, year, month, scientific_name, pathogen_name)`. The handoff MUST include at least these two label columns (each 1 / 0 / null per FR-013):
  - **`pathogen_within_2y_vector_host`**: 1 iff any virus monthly detection of this `pathogen_name` in the same `h3_cell` falls in `[T, T+24 calendar months]` with `host_group` equal to the row’s **`vector_group`** (one of `mosquito` \| `tick` \| `biting_midge` \| `sandfly`).
  - **`pathogen_within_2y_final_host`**: 1 iff any such detection in the same window has `host_group` in `{human, bird, livestock, wildlife_mammal}`.
  - Detections with `host_group` in `{lab, unknown}` MUST NOT count toward either primary label.
  - A modelling run MUST declare which label column is the supervised target; both may be trained separately but MUST NOT be OR-pooled into a single undifferentiated target.
- **FR-016**: This promote is **documentation-only**. Absorbing the contract into this `spec.md`, deleting the former flat decision file, retargeting living pointers, and removing competing-panel wording from **every markdown file in the repo** that mentions it (including historical `001/plan.md`, `tasks.md`, `research.md`) MUST NOT change notebooks, library code, tests, or data files.
- **FR-017**: **Output column order** MUST be locked as:
  1–5. PK: `h3_cell`, `year`, `month`, `scientific_name`, `pathogen_name`
  6. `vector_group`
  7–9. vector effort at T: `individual_count`, `observation_count`, `sampling_protocol_count`
  10–15. history (`ever_before_*`, `months_since_last_prior_*`, `prior_12m_detection_count_*` × `{vector_host, final_host}`)
  16–17. `pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host`
  18–20. `label_window_end_year`, `label_window_end_month`, `follow_up_complete`
- **FR-018**: Framed EDA / features / training consumers MUST load **only** this handoff. Each modelling run MUST declare panel id + 24-calendar-month horizon and exactly one host-class target. EDA feature scope → [`specs/009-causal-panel-eda`](../009-causal-panel-eda/spec.md); ratified findings → [`specs/decision-01-eda-findings.md`](../decision-01-eda-findings.md).

### Key Entities

- **Vectors species-monthly unit**: Observed vector effort for one taxon in one H3 cell and calendar month, with vector group and count fields as already locked ([`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md)).
- **Virus monthly unit**: Observed pathogen detections in one H3 cell and calendar month, with optional country, host, and host group dimensions as already locked ([`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md)).
- **Causal panel row**: One framed modelling example at `(h3_cell, year, month, scientific_name, pathogen_name)`, with causal features and **host-aware** forward label(s) over a 24-calendar-month window.
- **Virus host context (`host_group`)**: Closed class on virus monthly rows (e.g. arthropod vector vs human / bird / livestock / …). Required to interpret detections as distinct biological outcomes; must not be discarded in the primary label.
- **Pathogen↔vector-group mapping**: Project taxonomy that constrains which pathogens may attach to which vector groups.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of audited sample rows (minimum 50 stratified by pathogen) show **no feature** inputs from virus at month T or later, and no vector inputs after T.
- **SC-002**: For audited sample rows with non-null host-aware primary label(s), each label matches an independent recomputation that requires the same `pathogen_name`, cell, 24-month window, **and** the label’s `host_group` context in 100% of those rows; incomplete follow-up yields nulls and `follow_up_complete == false`.
- **SC-003**: A second rebuild from the same two source tables matches the published primary-key row count exactly and matches host-aware primary-label positive rates within 0.1 percentage points per pathogen (and per host context as defined).
- **SC-004**: After the promote, living docs present causal monthly as the sole framed modelling panel; ownership pointers target only this `spec.md` under `specs/008-causal-monthly-panel/`; no competing panel contract is advertised (including in this feature’s `plan.md`, `tasks.md`, `research.md`).
- **SC-008**: After renumber, no living pointer (constitution, `AGENTS.md`, `README`, `ROADMAP`, `specs/04`, sibling Speckit specs, feature aids, code/notebook path comments) still cites `specs/001-causal-monthly-panel/` as the canonical owner.
- **SC-005**: A modeller can complete a single-pathogen train/evaluate pass using only the causal handoff and one declared host-aware primary label.
- **SC-006**: Grain, join keys, feature time rule, host-aware labels, audit columns, and output column order are each stated in this `spec.md` and are testable by checklist review in under 15 minutes. No living pointer still treats a deleted flat decision file as owner.
- **SC-007**: Feature aids (`data-model.md`, `contracts/`, `quickstart.md`) link to this `spec.md` as SSoT and do not redefine grain, TIME-F, labels, column order, or artifact paths.

## Assumptions

- H3 resolution remains as defined in [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md); locked schemas of vectors species-monthly and virus monthly remain as defined in [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md).
- Pathogen↔vector-group taxonomy remains the project map already used elsewhere; this feature does not redesign virus or vector source selection.
- Default training gate: vector-covered place-months only (aligned with the existing training-filter principle).
- Horizon **2 years** (24 calendar months inclusive) is the framed panel’s primary label horizon; modelling runs MUST declare it.
- Host-class buckets follow the locked virus `host_group` vocabulary ([`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md)).
- v1 past-virus history feature list is locked in FR-015; richer history is out of scope until a later amendment.
- This promote is **documentation-only**: absorb the locked contract into this `spec.md`, delete the former flat decision file, retarget living pointers, and strip competing-panel wording from **all** repo markdown that mentions it; do not change notebooks, library code, tests, or data files.
- Renumber **001→008** is **path-only** (FR-019 / SC-008): move the feature directory and retarget living pointers + code/notebook path comments; no behaviour change; no git branch rename required for this renumber.
- Durable decision record: **this document**. Pipeline DAG / storage ladder remain in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) (link only for causal contract).
- Rebuild how-to: [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) (notebook `12`) and [`quickstart.md`](quickstart.md) (link only; contract lives here).
