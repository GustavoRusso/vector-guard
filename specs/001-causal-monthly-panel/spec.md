# Feature Specification: Causal Monthly Modelling Panel

**Feature Branch**: `001-causal-monthly-panel`

**Created**: 2026-11-18

**Status**: Complete (implemented 2026-11-20; decision [`specs/05-causal-monthly-panel.md`](../05-causal-monthly-panel.md))

**Input**: User description: "Alternative modelling panel built only from data/03_processed/vectors_species_monthly.parquet and data/03_processed/virus_monthly.parquet. Must not use future information relative to each row’s time. Analyze and define grain, join keys, labels, and merge rules. Does not replace the locked B2 panel in specs/04; produces a parallel handoff artifact."

## Clarifications

### Session 2026-11-20

- Q: Output grain (primary key)? → A: `(h3_cell, year, month, scientific_name, pathogen_name)` (option B)
- Q: Pathogen universe / negatives? → A: Full factorial — all pathogens mapped to that taxon’s `vector_group` (option A)
- Q: Same-month virus role (features vs labels)? → A: **Causal features + predictive label.** Virus-derived features use only months **strictly before** T (same-month virus excluded from features). Vector effort at T is allowed as features. Primary label is forward risk `pathogen_within_2y`: pathogen *P* reported in the same `h3_cell` with time in **[T, T+2 years]** (same-month **included** in the label). Forecasting labels may use virus at or after T; features must not.
- Q: Right-censoring when `[T, T+2 years]` extends past the last virus monthly date? → A: Keep the row; set `pathogen_within_2y` to **null** (unlabeled); exclude null labels only at train time (option C)
- Q: How is the end of `[T, T+2 years]` computed at month grain? → A: End = **T + 24 calendar months** (year+2, same month), inclusive (option A). Example: T = 2020-03 → window months 2020-03 through 2022-03 inclusive.
- Q: Must virus-side labels ignore `host_group`? → A: **No.** A pathogen detection is not a valid label signal by itself; it MUST remain tied to the `host_group` in which it was detected (e.g. arthropod vector host vs final/vertebrate host are different outcomes). Do **not** collapse all hosts into one undifferentiated `pathogen_within_2y`. Past-virus feature design is deferred until this host-aware structure is locked; features will be related by host/vector context rather than a single pooled virus history.
- Q: How should `host_group` enter the panel? → A: **Keep grain** `(h3_cell, year, month, scientific_name, pathogen_name)`; use **multiple host-class label columns** (option B): at least `pathogen_within_2y_vector_host` and `pathogen_within_2y_final_host`.
- Q: Past-virus history features for v1? → A: **Minimal host-class history** (option B): for each of `{vector_host, final_host}`, require `ever_before_*`, `months_since_last_prior_*`, and `prior_12m_detection_count_*`, using only virus months **strictly before** T and the same host-class membership rules as FR-014.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Leakage-safe features with forward risk label (Priority: P1)

A modelling practitioner needs a second training handoff that answers “given vector activity observed in this place and month, how likely is a report of pathogen X in a defined **host context** within the next 24 calendar months?” using **features** available at or before that place-month (no future or same-month virus in features), while the **label** may look forward in a fixed horizon and MUST remain tied to `host_group`.

**Why this priority**: Without causal features, forward-risk training is optimistically biased; without a clear forward label, the table does not answer the project’s risk question.

**Independent Test**: Produce the parallel handoff from the two approved monthly sources alone; an auditor can verify that no **feature** for a row uses virus from month T or later, and that each host-class label equals the presence of a qualifying virus report in `[T, T+24 calendar months]` for that pathogen, cell, and host class.

**Acceptance Scenarios**:

1. **Given** the locked vectors species-monthly and virus monthly tables exist, **When** the causal panel is built, **Then** every output row’s **features** use only vector facts at T and virus facts from months **strictly before** T (no virus at T or after T in features).
2. **Given** a row at T for pathogen *P* and a defined host context, **When** the host-aware forward label is computed, **Then** it is 1 iff at least one virus monthly detection of *P* in that **same host_group context** exists in the same `h3_cell` with time in `[T, T+24 calendar months]`, else 0 or null per censoring rules (presence-only: 0 means no report in feeds for that host context, not proven absence).
3. **Given** the existing B2 modelling panel, **When** this feature completes, **Then** the B2 panel and its contract remain unchanged and both handoffs can be loaded independently.

---

### User Story 2 - Documented merge contract (Priority: P2)

A data steward needs a clear written contract for grain, join keys, inclusion filters, and label meaning so the alternative panel can be rebuilt and reviewed without re-deriving rules from notebooks.

**Why this priority**: The project’s constitution requires a single canonical decision record for panel contracts; an undocumented merge will drift.

**Independent Test**: A reviewer can rebuild the table from the two sources using only the published contract and match row counts and key columns within an agreed tolerance.

**Acceptance Scenarios**:

1. **Given** the causal panel contract is published, **When** a second person regenerates the handoff, **Then** primary keys, column meanings, feature time rules, and `pathogen_within_2y` match the contract.
2. **Given** ambiguity about which source columns participate in the join, **When** the contract is read, **Then** join keys and aggregation steps before join are listed explicitly.

---

### User Story 3 - Comparable risk evaluation (Priority: P3)

A modeller wants to train or evaluate risk models on the causal panel and compare qualitative conclusions to the existing forward-label panel (B2 / 5-year target) without mixing the two schemas in one fit.

**Why this priority**: The alternative exists to enable honest evaluation with a shorter horizon and species-month grain; comparison is valuable only after P1–P2 are sound.

**Independent Test**: Load only the causal handoff into a modelling workflow and obtain stratified metrics by pathogen without reading the B2 panel.

**Acceptance Scenarios**:

1. **Given** the causal handoff exists, **When** a modelling run uses it as the sole training table, **Then** required identity, feature, and host-class label columns (`pathogen_within_2y_vector_host`, `pathogen_within_2y_final_host`) are present and documented.
2. **Given** both panels exist, **When** comparing results, **Then** each run declares which panel and which label horizon were used; schemas are not silently unioned.

---

### Edge Cases

- Place-months present in virus monthly but absent from vectors species-monthly (virus-only cells) — excluded from supervised skeleton.
- Vector rows whose `vector_group` has no mapped pathogens in the project taxonomy.
- Virus rows with empty `pathogen_name` or empty `h3_cell` — drop from label/feature virus attachment.
- Multiple virus rows for the same cell-month-pathogen-**host_group** (sum `detections_count` within that host_group only; do not pool across host_groups for the primary label).
- Pathogen detections in arthropod `host_group` values vs final-host `host_group` values MUST remain distinguishable in labels (and in any virus-history features once defined).
- Calendar boundaries (December → January) when comparing month clocks and the +2-year horizon.
- Rows near the end of the virus extract window (right-censoring): if T + 24 calendar months is after the last available virus monthly year-month, keep the row, set `pathogen_within_2y` to null, and exclude nulls only when fitting supervised models.
- Duplicate logical keys after aggregation (must not appear in the final handoff).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST produce a parallel modelling handoff (the causal monthly panel) that does **not** replace or rewrite the locked B2 modelling panel contract.
- **FR-002**: Panel construction MUST use **only** the locked vectors species-monthly table and the locked virus monthly table as detection sources (plus project taxonomy / pathogen↔vector-group reference needed to interpret those tables). It MUST NOT read interim raw detections or the B2 panel as merge inputs.
- **FR-003**: **Feature time rule (causal):** For every output row at clock T, **features** MUST NOT incorporate virus facts from year-month **T or later**, and MUST NOT incorporate vector facts from year-months **strictly after** T. Vector effort at T for the row’s `scientific_name` is allowed. Virus-history features MUST use only virus months **strictly before** T.
- **FR-015**: **Required past-virus history features (v1):** For each host class `{vector_host, final_host}` (same membership rules as FR-014), the handoff MUST include:
  - `ever_before_<class>` — 1 if any prior detection of this `pathogen_name` in-cell exists in that host class before T, else 0
  - `months_since_last_prior_<class>` — integer months from T back to the most recent prior detection in that class, or null if none
  - `prior_12m_detection_count_<class>` — sum of aggregated `detections_count` for that pathogen/cell/class over the 12 calendar months strictly before T (0 if none)
  History features MUST NOT pool across host classes and MUST NOT use `lab` / `unknown` detections.
- **FR-004**: Output grain (primary key) MUST be `(h3_cell, year, month, scientific_name, pathogen_name)` — one modelling row per observed vector taxon place-month crossed with each eligible pathogen.
- **FR-005**: Join / attach keys MUST be: vector skeleton on `(h3_cell, year, month, scientific_name)` with attribute `vector_group`; virus attach on `(h3_cell, pathogen_name)` with virus `(year, month)` compared to T; ecological eligibility via pathogen↔`vector_group` map. `scientific_name` is vector-side only (not joined to virus `host`).
- **FR-006**: For each eligible vector place-month × `scientific_name`, the panel MUST attach **all** pathogens mapped to that taxon’s `vector_group` (full factorial / explicit negatives), including pathogens with zero qualifying virus evidence under the label rule.
- **FR-007**: **Primary supervised labels** MUST be host-class forward risk columns over **[T, T+24 calendar months]** inclusive (end month = same month number, year + 2), as defined in FR-014. Pooled “any host” `pathogen_within_2y` is **out of scope** as a primary target. Same-month virus (time = T) is **included in label windows** and **excluded from features**.
- **FR-008**: Training eligibility MUST require vector coverage in the row’s place-month (virus-only place-months MUST NOT enter as supervised rows that imply vector context).
- **FR-009**: Because grain already includes `scientific_name`, vector effort fields from the species-monthly source MUST attach at that taxon place-month; `vector_group` remains an attribute used for pathogen explosion.
- **FR-010**: Virus monthly aggregation before label/feature use MUST retain `host_group` as a key dimension: sum `detections_count` within `(h3_cell, year, month, pathogen_name, host_group)`. Aggregation MUST NOT collapse different `host_group` values into one pathogen-only total for the primary label.
- **FR-011**: The handoff MUST ship with a short manifest or equivalent provenance note (sources used, grain, feature time rule, host-aware label definition, generation timestamp or rebuild pointer).
- **FR-012**: When the causal panel design is locked, the project MUST record it as a decision document distinct from the B2 contract (new decision spec or clearly separated alternative section), and status MUST be trackable on the project roadmap.
- **FR-013**: **Right-censoring:** If the inclusive end month (T + 24 calendar months) is after the last available virus monthly year-month, the affected host-aware primary label field(s) MUST be **null** (unlabeled). Supervised training MUST exclude rows where the chosen primary label is null. The handoff MUST NOT invent a 0/1 label from a partial follow-up window.
- **FR-014**: **Host-class labels on fixed grain:** Keep primary key `(h3_cell, year, month, scientific_name, pathogen_name)`. The handoff MUST include at least these two label columns (each 1 / 0 / null per FR-013):
  - **`pathogen_within_2y_vector_host`**: 1 iff any virus monthly detection of this `pathogen_name` in the same `h3_cell` falls in `[T, T+24 calendar months]` with `host_group` equal to the row’s **`vector_group`** (one of `mosquito` \| `tick` \| `biting_midge` \| `sandfly`).
  - **`pathogen_within_2y_final_host`**: 1 iff any such detection in the same window has `host_group` in `{human, bird, livestock, wildlife_mammal}`.
  - Detections with `host_group` in `{lab, unknown}` MUST NOT count toward either primary label.
  - A modelling run MUST declare which label column is the supervised target; both may be trained separately but MUST NOT be OR-pooled into a single undifferentiated target.

### Key Entities

- **Vectors species-monthly unit**: Observed vector effort for one taxon in one H3 cell and calendar month, with vector group and count fields as already locked.
- **Virus monthly unit**: Observed pathogen detections in one H3 cell and calendar month, with optional country, host, and host group dimensions as already locked.
- **Causal panel row**: One modelling example at least at `(h3_cell, year, month, scientific_name, pathogen_name)`, with causal features and **host-aware** forward label(s) over a 24-calendar-month window.
- **Virus host context (`host_group`)**: Closed class on virus monthly rows (e.g. arthropod vector vs human / bird / livestock / …). Required to interpret detections as distinct biological outcomes; must not be discarded in the primary label.
- **Pathogen↔vector-group mapping**: Project taxonomy that constrains which pathogens may attach to which vector groups.
- **B2 panel (out of scope to modify)**: Existing forward-label pathogen-long handoff (`pathogen_within_5y`); retained for comparison only.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of audited sample rows (minimum 50 stratified by pathogen) show **no feature** inputs from virus at month T or later, and no vector inputs after T.
- **SC-002**: For audited sample rows with non-null host-aware primary label(s), each label matches an independent recomputation that requires the same `pathogen_name`, cell, 24-month window, **and** the label’s `host_group` context in 100% of those rows; incomplete follow-up yields nulls.
- **SC-003**: A second rebuild from the same two source tables matches the published primary-key row count exactly and matches host-aware primary-label positive rates within 0.1 percentage points per pathogen (and per host context as defined).
- **SC-004**: The existing B2 handoff remains loadable and byte-stable relative to its pre-feature baseline (no required schema change to use this feature).
- **SC-005**: A modeller can complete a single-pathogen train/evaluate pass using only the causal handoff and its host-aware primary label without consulting the B2 panel.
- **SC-006**: Grain, join keys, feature time rule, and host-aware label definition are each stated in one canonical place and are testable by checklist review in under 15 minutes.

## Assumptions

- H3 resolution remains as defined in [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md); locked schemas of vectors species-monthly and virus monthly remain as defined in the reference-data / panel pipeline decision record.
- Pathogen↔vector-group taxonomy remains the project map already used elsewhere; this feature does not redesign virus or vector source selection.
- Default training gate: vector-covered place-months only (aligned with the existing training-filter principle).
- Horizon **2 years** (24 calendar months inclusive) is intentional for this alternative panel (distinct from B2’s 5-year primary label); comparison across panels must state the horizon.
- Host-class buckets follow the locked virus `host_group` vocabulary in the reference-data / panel pipeline decision record.
- v1 past-virus history feature list is locked in FR-015; richer history is out of scope until a later amendment.
- This feature delivers the **analysis, contract, and parallel handoff artifact**; swapping production training defaults from B2 to causal is a separate later decision.
- Durable decision record: [`specs/05-causal-monthly-panel.md`](../05-causal-monthly-panel.md) (alongside B2 in [`specs/04`](../04-reference-data-and-panel-pipeline.md); does not overwrite it).
