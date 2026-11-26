# Feature Specification: Panel Pipeline

**Feature Branch**: `001-panel-pipeline`

**Created**: 2026-11-26

**Status**: Complete (documentation absorb — storage ladder, full notebook DAG, remaining pipeline orchestration; implemented behaviour unchanged; absorbed from former flat `specs/04-reference-data-and-panel-pipeline.md`, deleted)

**Input**: User description: "Documentation-only extract for a Speckit-only layout: create a Speckit feature whose directory MUST be named `001-panel-pipeline` (Feature Branch documentary id `001-panel-pipeline`; short name: panel-pipeline). Its `spec.md` is the single source of truth for the storage ladder, full notebook DAG (`01`–`12` plus handoff into `02_eda` → `03_features` → `04_modeling`), and remaining pipeline orchestration that feed the framed causal monthly panel — as already implemented and documented in `specs/04-reference-data-and-panel-pipeline.md`. Do not change implementation."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (initial pipeline); 2026-11 (multi-source virus extract + subnational centroid reference); 2026-11 (`H3_RESOLUTION=4`); 2026-11 (A3 zone clock); 2026-11 (vectors / virus monthlies); 2026-11 (framed handoff = causal); 2026-11 (interim → [`006`](../006-interim-resolve-normalize/spec.md)); 2026-11 (retire species side table + late priority pivot); 2026-11 (monthlies → [`007`](../007-processed-monthlies/spec.md)); 2026-11 (causal SSoT → [`008`](../008-causal-monthly-panel/spec.md)); 2026-11 (this Speckit absorb: ladder / DAG / orchestration → `001-panel-pipeline`) |
| Spec order | Documentary id **`001-panel-pipeline`** (directory name fixed for Speckit layout); after spatial-temporal matching ([`004`](../004-spatial-temporal-matching/spec.md)); alongside interim ([`006`](../006-interim-resolve-normalize/spec.md)), monthlies ([`007`](../007-processed-monthlies/spec.md)), and causal ([`008`](../008-causal-monthly-panel/spec.md)) |
| Depends on | [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md), [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md), [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md), [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md), [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md), [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) |
| Canonical owner | **This document** — storage ladder (`01_raw` / `external` / `02_interim` / `03_processed`), full notebook DAG (`01`–`12` plus stage handoff), remaining pipeline-scope orchestration |
| Out of ownership | Join strategy / Path A/B / tiers / A3 / H3 resolution → [`specs/004`](../004-spatial-temporal-matching/spec.md); `data/external/` reference CSV contracts → [`specs/005`](../005-reference-external-data/spec.md); interim resolve & normalize (08/09) → [`specs/006`](../006-interim-resolve-normalize/spec.md); processed monthlies (08d/09d) → [`specs/007`](../007-processed-monthlies/spec.md); causal monthly grain / TIME-F / host-class labels / training filter / notebook `12` contract → [`specs/008`](../008-causal-monthly-panel/spec.md); vector / virus raw source selection → [`specs/002`](../002-vector-dataset-selection/spec.md), [`specs/003`](../003-virus-dataset-selection/spec.md); repo layout / deliverable map → [`README.md`](../../README.md); stage how-to / rebuild commands → [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) (and other stage READMEs) |

## Clarifications

### Session 2026-11-26

- Q: Where is the single source of truth for the storage ladder, full notebook DAG, and remaining pipeline orchestration? → A: This Speckit feature (`specs/001-panel-pipeline/spec.md`). Absorb those topics from former flat `specs/04-reference-data-and-panel-pipeline.md`; delete `04` so there is no dual owner.
- Q: Must notebooks, library code, tests, or data files change? → A: No — documentation-only absorb; as-built behaviour stays locked.
- Q: What happens to the large “Locked pipeline decisions” table formerly in `specs/04`? → A: Replace with a short depends-on / decision **index** (paths/names + one-line links only); do not restate sibling contracts.
- Q: Directory / Feature Branch id? → A: MUST be `001-panel-pipeline` (documentary). Do not reuse or merge with obsolete leftover `specs/001-causal-monthly-panel/` (living causal owner is [`008`](../008-causal-monthly-panel/spec.md)); remove that leftover tree if it blocks path creation.
- Q: How should notebooks that exist under `notebooks/01_sources/` but are not listed in this feature’s locked mermaid DAG / Reads–Writes table (e.g. `08b` / `08c` / `09b` / `09c` / `06c` / `11` / `13`) be treated for rebuild authority? → A: **Auxiliaries only** — not required for a from-scratch rebuild; not part of the locked DAG. Stage how-to may still list them for convenience; DAG authority stays here and excludes them unless a future decision adds them.
- Q: How should the unmatched-region / unmatched-host curation loop (notebook `09` writes unmatched lists that notebook `05` consumes, then clean may re-run) appear in this feature’s locked orchestration? → A: **Permanent locked-DAG edges** — include `09 → 05` and the host-alias path `09 → 06b` in the mermaid DAG / orchestration (first-pass graph may be cyclic for curation feedback).
- Q: What commit policy should this feature lock for rebuildable products under `data/02_interim/` and `data/03_processed/`? → A: **As-built guidance** — never commit `01_raw`; always commit `external`; do **not** commit `02_interim` (rebuildable); **prefer commit** `03_processed` when small enough for the repo, otherwise document rebuild in stage how-to (no numeric size cutoff in this spec).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Navigate the storage ladder (Priority: P1)

A contributor needs one place that states what each data layer holds, who typically writes it, and whether it is committed — so rebuilds and PRs do not invent parallel trees or commit raw extracts.

**Why this priority**: Wrong layer placement or commit policy breaks reproducibility and dual-owns artifacts already contracted elsewhere.

**Independent Test**: From this document alone, name each of `01_raw/`, `external/`, `02_interim/`, `03_processed/`, its purpose, typical writers, and commit policy; confirm sibling contracts are linked rather than restated.

**Acceptance Scenarios**:

1. **Given** a rebuilt extract under `data/01_raw/`, **When** a contributor checks commit policy here, **Then** raw extracts MUST NOT be committed (re-fetch documented in README / stage how-to).
2. **Given** a reference CSV under `data/external/`, **When** ownership is checked, **Then** this document points to [`specs/005`](../005-reference-external-data/spec.md) and does not redefine columns; reference tables MUST be committed.
3. **Given** interim or processed products, **When** placement and commit policy are checked, **Then** interim resolve contracts live under [`006`](../006-interim-resolve-normalize/spec.md), monthlies under [`007`](../007-processed-monthlies/spec.md), causal panel under [`008`](../008-causal-monthly-panel/spec.md); this document owns ladder placement plus commit rules: do **not** commit `02_interim`; prefer commit `03_processed` if small, else document rebuild.

---

### User Story 2 - Follow the notebook DAG end-to-end (Priority: P1)

A modeller rebuilding the framed panel needs the ordered construction graph from extracts through causal merge and into `02_eda` → `03_features` → `04_modeling`, with Reads/Writes per step.

**Why this priority**: Skipping or reordering construction steps produces inconsistent panels; stage how-tos must defer here for DAG authority.

**Independent Test**: Trace the mermaid DAG and the Reads/Writes table from notebook `01` through `12` and stage handoff; confirm each Writes path matches the owning sibling contract when the artifact has one.

**Acceptance Scenarios**:

1. **Given** a from-scratch rebuild, **When** the DAG is followed, **Then** extracts → inspect → reference → H3 density → clean → monthlies → causal merge run in the documented dependency order (including locked curation feedback `09 → 05` / `09 → 06b` when unmatched lists drive reference updates) before EDA / features / modeling consume the framed panel.
2. **Given** notebook `12` completes, **When** downstream stages start, **Then** `notebooks/02_eda/` → `03_features/` → `04_modeling/` read the causal monthly panel ([`008`](../008-causal-monthly-panel/spec.md)), not ad-hoc re-merges.
3. **Given** stage READMEs, **When** they describe rebuild order, **Then** they remain how-to and MUST link here for DAG / ladder authority.

---

### User Story 3 - Keep orchestration scope bounded (Priority: P2)

A planner needs pipeline-scope and remaining non-goals at the orchestration level only — without redefining join, interim, monthly, or causal contracts owned by sibling Speckit features.

**Why this priority**: Dual ownership of sibling contracts drifts; orchestration must stay the residual owner after earlier extracts.

**Independent Test**: Confirm the depends-on / decision index links sibling topics; confirm non-goals list only ladder / DAG / orchestration concerns (or one-line links for deferred sibling items).

**Acceptance Scenarios**:

1. **Given** a question about H3 resolution, interim ladders, monthly grain, or causal TIME-F, **When** this document is consulted, **Then** it answers with a path/name + link only (no restated contract).
2. **Given** a proposal to commit `01_raw`, recreate retired side tables, or define ML architecture in this pipeline doc, **When** non-goals are checked, **Then** those proposals are rejected as out of scope here.

---

### Edge Cases

- Path collision with obsolete leftover `specs/001-causal-monthly-panel/` → remove that docs tree first; living causal owner remains [`008`](../008-causal-monthly-panel/spec.md).
- Changing `H3_RESOLUTION` → requires re-running notebook `07` and rebuilding interim + monthlies + causal panel ([`004`](../004-spatial-temporal-matching/spec.md) owns the value; this document owns the rebuild orchestration expectation).
- Source inspect notebooks (`02`, `04`) diagnose quality only — they do not own the modelling table and are not the project EDA deliverable.
- On-disk `01_sources` notebooks **absent** from this feature’s locked DAG / Reads–Writes table (e.g. `08b`, `08c`, `09b`, `09c`, `06c`, `11`, `13`) are **non-authoritative auxiliaries** (QA / viz / experiments): optional, not required for rebuild; how-to may list them, but they are not DAG steps unless a future decision adds them.
- Unmatched region / host lists from notebook `09` feed reference notebooks `05` / `06b` via **locked DAG edges** (`09 → 05`, `09 → 06b`); after reference updates, re-run clean → monthlies → causal as needed.
- Retired species side table / late priority pivot → MUST NOT be recreated; framed consumers use `causal_monthly_panel.parquet` only ([`008`](../008-causal-monthly-panel/spec.md)).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: This document MUST be the sole living canonical owner for the **storage ladder**, the **full notebook DAG** (`01`–`12` plus handoff into `02_eda` → `03_features` → `04_modeling`), and **remaining pipeline-scope orchestration** that feed the framed causal monthly panel. **No implementation code, notebook behaviour, or data file contents are changed by this documentation absorb.**
- **FR-002**: The storage ladder MUST follow [Data ladder](#data-ladder): layer purpose, typical writers, and commit policy for `data/01_raw/`, `data/external/`, `data/02_interim/`, and `data/03_processed/`. Locked commit policy: never commit `01_raw`; always commit `external`; never commit `02_interim` (rebuildable); prefer commit `03_processed` when small enough for the repo, otherwise document rebuild in stage how-to (no numeric size cutoff here).
- **FR-003**: Pipeline ownership MUST include the mermaid DAG and the notebook Reads/Writes table in [Pipeline ownership](#pipeline-ownership) covering construction through causal merge and stage handoff. Notebooks under `notebooks/01_sources/` that are **not** listed there MUST be treated as non-authoritative auxiliaries (optional QA / viz / experiments), not required rebuild steps, unless a future decision adds them to the locked DAG. The locked DAG MUST include unmatched-curation feedback edges from notebook `09` to reference notebooks `05` (regions) and `06b` (hosts).
- **FR-004**: Pipeline scope at the orchestration level MUST be: virus extract + reference + H3 density + clean + monthly aggregates + causal merge (construction notebooks through `12`); framed modelling handoff path `data/03_processed/causal_monthly_panel.parquet` (contract owned by [`008`](../008-causal-monthly-panel/spec.md)).
- **FR-005**: Sibling contracts MUST remain out of ownership — paths/names + one-line links only — per [Depends-on / decision index](#depends-on--decision-index-link-only). Dual ownership of those contracts is forbidden.
- **FR-006**: Remaining non-goals that are ladder / DAG / orchestration concerns MUST be listed in [Non-goals](#non-goals-orchestration--ladder--dag); deferred sibling guardrails MUST be linked, not redefined.
- **FR-007**: Status narrative at the orchestration level MUST state that the pipeline is locked through monthlies + causal panel without restating sibling grain / label / resolve contracts.
- **FR-008**: Other project docs MAY name ladder paths and notebook step ids and MUST link here for DAG / ladder authority. Stage how-tos ([`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) and other stage READMEs) remain how-to and MUST link here. Living pointers that formerly named flat `specs/04` as ladder / DAG owner MUST retarget to this feature; flat `04` MUST be deleted or reduced to a short pointer with no dual definition.

### Key Entities

- **Storage ladder layer**: One of `01_raw`, `external`, `02_interim`, `03_processed` — purpose, writers, commit policy.
- **Pipeline step**: A notebook (or stage folder) with declared Reads and Writes in the DAG.
- **Framed handoff artifact**: `data/03_processed/causal_monthly_panel.parquet` — path cited here for orchestration; contract owned by [`008`](../008-causal-monthly-panel/spec.md).
- **Monthly aggregate artifacts**: `vectors_species_monthly.parquet` / `virus_monthly.parquet` — paths cited in the DAG; contracts owned by [`007`](../007-processed-monthlies/spec.md).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An auditor can name exactly one canonical document for storage ladder / full notebook DAG / remaining pipeline orchestration (this spec); no dual owner with flat `specs/04`.
- **SC-002**: 100% of former `specs/04` content for data ladder, pipeline ownership (DAG + Reads/Writes), pipeline-scope orchestration, remaining orchestration non-goals, and orchestration-level status is recorded here without behaviour change.
- **SC-003**: Living pointers (`AGENTS.md`, constitution living-owners, `notebooks/01_sources/README.md`, Related / Out-of-ownership in `004`–`008` and `01` / `003` notes, `ROADMAP.md` / `README.md` if they cite `04` for this topic) attribute ladder / DAG / orchestration to this feature rather than to flat `specs/04`.
- **SC-004**: The depends-on / decision index links sibling topics without restating their contracts.
- **SC-005**: Join / H3 / A3, `data/external/` CSVs, interim resolve, processed monthlies, and causal panel grain / TIME-F / labels remain solely with their linked owners (no restatement here).

## Assumptions

- Sibling Speckit features `004`–`008` (and `01` / `003`) already own their absorbed contracts; this feature is the residual orchestration / ladder / DAG owner after those extracts.
- Documentation absorb does not alter notebook order, helper signatures, or on-disk products.
- Stage READMEs remain the how-to for rebuild commands; this document is DAG / ladder authority they link to.
- Obsolete leftover `specs/001-causal-monthly-panel/` (if present) is docs-only debris from the former causal feature path; it is not merged into this feature.
- Flat `specs/04-reference-data-and-panel-pipeline.md` is deleted after living pointers retarget (2026-11-26).

## Depends-on / decision index (link only)

Former flat `specs/04` “Locked pipeline decisions” table — **index only**; do not restate sibling contracts.

| Topic | Canonical owner |
|-------|-----------------|
| Geographic keys; Tier 1 paths; Zone eligibility (A3); H3 resolution | [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) |
| Training filter; framed panel row semantics; pathogen explosion; primary host-class labels; temporal grain (causal / TIME-F windows) | [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) (join principles also [`004`](../004-spatial-temporal-matching/spec.md)) |
| Vector raw extract | [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md) |
| Virus raw extract / pathogen ↔ group | [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) |
| Vector interim `source`; virus interim `host_group` classify | [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) |
| Vectors species-monthly; virus monthly | [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md) |
| `data/external/` reference CSV contracts | [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) |
| **Pipeline scope (orchestration)** | **This document** — extract + reference + H3 density + clean + monthlies + causal merge through notebook `12`; framed handoff path under `data/03_processed/` |

## Data ladder

```text
data/
  01_raw/        # extracts only (gitignored); notebooks 01, 01b, 03
  external/      # committed master/lookup tables; notebooks 05, 06, 06b — see specs/005
  02_interim/    # normalized vector / virus row tables; notebooks 08, 09
  03_processed/  # causal monthly panel + manifests; vectors species-monthly; virus monthly; notebooks 08d, 09d, 12
```

| Layer | Contents | Typical writers | Commit? |
|-------|----------|-----------------|---------|
| `01_raw/` | VectorNet DwC-A (`vector/`); SPVECTORSURV DwC-A (`vector_spvectorsurv/`); multi-source `virus_detections.tsv` (+ per-extract `manifest.json`) | Notebooks `01`, `01b`, `03` | **Never** (re-fetch documented in README / stage how-to) |
| `external/` | Countries, subnational centroids, vector taxon → group maps, host → `host_group` aliases, pathogen ↔ group mirror (small) — contract [`specs/005`](../005-reference-external-data/spec.md) | Notebooks `05`, `06`, `06b` | **Always** |
| `02_interim/` | Per-side normalized detections (+ rebuildable unmatched region / host lists); vectors carry `source` — contract [`specs/006`](../006-interim-resolve-normalize/spec.md) | Notebooks `08`, `09` | **Never** (rebuildable) |
| `03_processed/` | Causal monthly panel + manifests; vectors species-monthly; virus monthly — contracts [`007`](../007-processed-monthlies/spec.md) / [`008`](../008-causal-monthly-panel/spec.md) | Notebooks `08d`, `09d`, `12` | **Prefer commit** when small enough for the repo; otherwise document rebuild in stage how-to (no numeric size cutoff in this spec) |

### Consumer pointers (not redefined here)

| Artifact family | Consumed in DAG for | Canonical contract |
|-----------------|----------------------|--------------------|
| `data/external/*.csv` | Clean / resolve / ecology tagging | [`specs/005`](../005-reference-external-data/spec.md) |
| Interim normalized tables | Monthlies + unmatched curation loops | [`specs/006`](../006-interim-resolve-normalize/spec.md) |
| Monthlies | Causal merge inputs | [`specs/007`](../007-processed-monthlies/spec.md) |
| Causal monthly panel | EDA / features / modeling / `train.py` | [`specs/008`](../008-causal-monthly-panel/spec.md) |
| H3 resolution constant | Interim assign + rebuild expectation | [`specs/004`](../004-spatial-temporal-matching/spec.md) § H3 resolution |

## Pipeline ownership

```mermaid
flowchart TD
  extractV["01_extract_vectors"]
  extractSp["01b_extract_spvectorsurv"]
  extractU["03_extract_viruses"]
  edaV["02_inspect_vectors"]
  edaU["04_inspect_viruses"]
  refCountries["05_reference_countries"]
  refTaxa["06_reference_vector_groups"]
  refHosts["06b_reference_host_groups"]
  h3Density["07_h3_resolution_density"]
  cleanV["08_clean_vectors"]
  aggSpecies["08d_aggregate_vectors_species_monthly"]
  cleanU["09_clean_viruses"]
  aggVirus["09d_aggregate_virus_monthly"]
  causal["12_merge_causal_monthly_panel"]
  edaNb["notebooks/02_eda"]
  featuresNb["notebooks/03_features"]
  modelingNb["notebooks/04_modeling"]

  extractV --> edaV
  extractSp --> edaV
  extractSp --> cleanV
  extractU --> edaU
  edaV --> refCountries
  edaU --> refCountries
  edaV --> refTaxa
  edaU --> refHosts
  refTaxa --> refHosts
  edaV --> h3Density
  edaU --> h3Density
  refCountries --> cleanV
  refCountries --> cleanU
  refTaxa --> cleanV
  refHosts --> cleanU
  h3Density --> cleanV
  h3Density --> cleanU
  extractV --> cleanV
  cleanV --> aggSpecies
  cleanU --> aggVirus
  cleanU --> refCountries
  cleanU --> refHosts
  aggSpecies --> causal
  aggVirus --> causal
  causal --> edaNb
  edaNb --> featuresNb
  featuresNb --> modelingNb
```

| Step | Notebook | Writes | Reads |
|------|----------|--------|-------|
| Extract vectors (primary) | `notebooks/01_sources/01_extract_vectors.ipynb` | `data/01_raw/vector/` | VectorNet DwC-A URL — [`specs/002`](../002-vector-dataset-selection/spec.md) |
| Extract vectors (secondary) | `notebooks/01_sources/01b_extract_spvectorsurv.ipynb` | `data/01_raw/vector_spvectorsurv/` | SPVECTORSURV IPT DwC-A URL — [`specs/002`](../002-vector-dataset-selection/spec.md) |
| Extract viruses | `notebooks/01_sources/03_extract_viruses.ipynb` | `data/01_raw/virus/virus_detections.tsv` + `manifest.json` | Multi-source feeds — [`specs/003`](../003-virus-dataset-selection/spec.md) |
| Source inspect vectors | `notebooks/01_sources/02_inspect_vectors.ipynb` | Insights / cleaning rules only | raw VectorNet (+ SPVECTORSURV when present) |
| Source inspect viruses | `notebooks/01_sources/04_inspect_viruses.ipynb` | Insights / cleaning rules only | raw viruses |
| Country + subnational reference | `notebooks/01_sources/05_reference_countries.ipynb` | `data/external/countries.csv`, `data/external/subnational_locations.csv` | Contract [`specs/005`](../005-reference-external-data/spec.md); unmatched regions from `09` (locked DAG edge `09 → 05`) |
| Vector group map + pathogen mirror | `notebooks/01_sources/06_reference_vector_groups.ipynb` | `data/external/vector_taxon_groups.csv`; `pathogen_vector_group.csv` | Contract [`specs/005`](../005-reference-external-data/spec.md) |
| Host → `host_group` aliases | `notebooks/01_sources/06b_reference_host_groups.ipynb` | `data/external/host_groups.csv` | Contract [`specs/005`](../005-reference-external-data/spec.md); unmatched hosts from `09` (locked DAG edge `09 → 06b`) |
| H3 density check | `07_h3_resolution_density.ipynb` | Decision recorded in [`specs/004`](../004-spatial-temporal-matching/spec.md) + `vector_guard.resolve.H3_RESOLUTION`; no world H3 dump | lat/lon from both sides under exact-only and exact+centroid modes |
| Clean vectors | `notebooks/01_sources/08_clean_vectors.ipynb` | `data/02_interim/vectors_normalized.parquet` (incl. `source`) | Contract [`specs/006`](../006-interim-resolve-normalize/spec.md) |
| Aggregate vectors species-monthly | `notebooks/01_sources/08d_aggregate_vectors_species_monthly.ipynb` | `data/03_processed/vectors_species_monthly.parquet` | Contract [`specs/007`](../007-processed-monthlies/spec.md) |
| Clean viruses | `notebooks/01_sources/09_clean_viruses.ipynb` | `viruses_normalized.parquet`; unmatched region/host lists | Contract [`specs/006`](../006-interim-resolve-normalize/spec.md) |
| Aggregate virus monthly | `notebooks/01_sources/09d_aggregate_virus_monthly.ipynb` | `data/03_processed/virus_monthly.parquet` | Contract [`specs/007`](../007-processed-monthlies/spec.md) |
| **Causal monthly panel** | `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` | `data/03_processed/causal_monthly_panel.parquet` + `causal_monthly_panel_manifest.json` | `vectors_species_monthly` + `virus_monthly` + pathogen map — [`specs/008`](../008-causal-monthly-panel/spec.md) |
| EDA | `notebooks/02_eda/` | Descriptive analysis (coverage, missingness, target, plots) | causal monthly panel ([`specs/008`](../008-causal-monthly-panel/spec.md)) |
| Feature prep | `notebooks/03_features/` | Causal panel prep + feature handoff | causal monthly panel |
| Model training | `notebooks/04_modeling/` | Train / tune / compare (see ROADMAP); feeds `train.py` | feature handoff from `03_features` |

Source inspect notebooks (`02`, `04` under `notebooks/01_sources/`) diagnose quality and relevance; they do **not** own the final modelling table and are **not** the project EDA deliverable. Cleaning notebooks apply [`specs/006`](../006-interim-resolve-normalize/spec.md); notebook `12` owns the causal panel contract ([`specs/008`](../008-causal-monthly-panel/spec.md)). Virus raw extract schema, feeds, and taxonomy: [`specs/003`](../003-virus-dataset-selection/spec.md) (notebook `03` implements that contract).

**Auxiliary notebooks:** any other file under `notebooks/01_sources/` that is **not** named in the mermaid DAG or Reads/Writes table above (including but not limited to `06c`, `08b`, `08c`, `09b`, `09c`, `11`, `13`) is **out of the locked DAG** — optional exploration / visualization; stage how-to may mention them, but rebuild authority does not require them.

**Unmatched curation feedback (locked):** notebook `09` writes unmatched region / host lists consumed by `05` / `06b` (`cleanU → refCountries`, `cleanU → refHosts` in the mermaid). After those reference tables are updated, re-run the affected clean → monthly → causal steps so interim and framed products reflect the curated aliases.

## Non-goals (orchestration / ladder / DAG)

- Committing `data/01_raw/` extracts
- Committing `data/02_interim/` rebuildable normalized tables
- Treating auxiliary / visualization notebooks absent from the locked DAG as required construction steps
- Recreating retired side-table / late priority-pivot outputs (framed consumers use `causal_monthly_panel.parquet` only — [`008`](../008-causal-monthly-panel/spec.md))
- Defining ML architecture beyond the causal panel handoff above
- Changing `H3_RESOLUTION` without re-running notebook `07` and rebuilding interim + monthlies + causal panel (value owned by [`004`](../004-spatial-temporal-matching/spec.md); rebuild expectation owned here)
- Shipping full NUTS polygon dumps or calling live geocoders for unmatched free-text — interim guardrails: [`specs/006`](../006-interim-resolve-normalize/spec.md)
- Hard species–pathogen competence matrix as a join filter — join / ecology principles: [`specs/004`](../004-spatial-temporal-matching/spec.md)
- Adding normalized `host_vector_taxon` / persisting `isolation_source` on interim viruses (deferred — [`specs/006`](../006-interim-resolve-normalize/spec.md))

## Status

Pipeline through the **monthly aggregates** (`08d` / `09d` / [`specs/007`](../007-processed-monthlies/spec.md)) and **causal monthly panel** (notebook `12` / [`specs/008`](../008-causal-monthly-panel/spec.md)) is locked at the orchestration level (`H3_RESOLUTION=4` per [`004`](../004-spatial-temporal-matching/spec.md)). Interim resolve & normalize remain locked in [`specs/006`](../006-interim-resolve-normalize/spec.md). Framed consumers use a declared `pathogen_within_2y_*` target per [`008`](../008-causal-monthly-panel/spec.md). Further EDA, models, and `train.py` are tracked in [`ROADMAP.md`](../../ROADMAP.md).

## Related project files

| Path | Role |
|------|------|
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Tier geometry, Path A/B into H3, **H3_RESOLUTION**, ecological link, framed panel principles |
| [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) | Committed `data/external/` reference / master / lookup tables |
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Interim resolve & normalize (08/09 contracts) |
| [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md) | Processed monthly aggregates (`08d` / `09d` contracts) |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Framed causal monthly modelling handoff |
| [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md) | Vector sources (VectorNet primary + SPVECTORSURV secondary) |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Multi-source virus feeds, unified schema, pathogen ↔ vector_group |
| [`README.md`](../../README.md) | Problem statement, layout, deliverable map, run instructions |
| [`ROADMAP.md`](../../ROADMAP.md) | Build status (data foundation Done; EDA / models next) |
| [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) | Dataset construction how-to (links here for DAG / ladder authority) |
