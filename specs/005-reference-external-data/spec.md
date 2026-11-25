# Feature Specification: Reference External Data

**Feature Branch**: `005-reference-external-data`

**Created**: 2026-11-25

**Status**: Complete (implemented — committed `data/external/` master / lookup CSVs from notebooks `05`, `06`, `06b`; contracts absorbed from former reference sections of [`specs/04`](../04-reference-data-and-panel-pipeline.md))

**Input**: User description: "Documentation-only extract: create a Speckit feature whose spec.md is the single source of truth for committed reference / master / lookup tables under data/external/, as already implemented and documented in specs/04-reference-data-and-panel-pipeline.md. Do not change implementation. Absorb the reference-data contract from specs/04 into this new feature spec, then leave specs/04 as a short pointer for that topic."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (countries + subnational centroids); 2026-11 (vector taxon groups + pathogen mirror + priority taxa); 2026-11 (host → `host_group` aliases); 2026-11 (virus spelling aliases / unmatched-region curation handoff) |
| Spec order | After vector / virus source selection and spatial-temporal matching strategy; alongside (not replacing) the panel pipeline contract in [`specs/04`](../04-reference-data-and-panel-pipeline.md) |
| Depends on | [`specs/01-vector-dataset-selection.md`](../01-vector-dataset-selection.md), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md), [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) |
| Canonical owner | **This document** (`specs/005-reference-external-data/spec.md`) — what counts as reference data under `data/external/`, commit policy, and per-artifact path / columns / generation / consume |
| Out of ownership | Join strategy / Path A/B / tiers / A3 / temporal grain / H3 resolution selection → [`specs/004`](../004-spatial-temporal-matching/spec.md); resolve ladders / interim schemas (08/09) → [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md); monthly aggregates, species side table, notebook DAG for clean/merge → [`specs/04`](../04-reference-data-and-panel-pipeline.md); causal monthly grain / TIME-F / host-class labels → [`specs/05`](../05-causal-monthly-panel.md); vector source selection → [`specs/01`](../01-vector-dataset-selection.md); virus feeds / pathogen taxonomy authority → [`specs/003`](../003-virus-dataset-selection/spec.md) |

## Clarifications

### Session 2026-11-25

- Q: Where is the single source of truth for committed reference / master / lookup tables under `data/external/`? → A: This Speckit feature. Absorb every reference-data contract detail formerly under “What counts as reference data” and the six CSV generation-rule subsections in [`specs/04`](../04-reference-data-and-panel-pipeline.md), then leave `specs/04` as a short pointer for that topic (no dual owners).
- Q: Does this feature own pathogen ↔ `vector_group` taxonomy? → A: No — code `VIRUS_VECTOR_TAXON_MAP` and [`specs/003`](../003-virus-dataset-selection/spec.md) remain authoritative; this feature owns only the committed CSV mirror and the no-drift rule for that mirror.
- Q: Must implementation notebooks, code, or data files change? → A: No — documentation-only absorb; as-built behaviour stays locked.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Stable country and subnational lookups (Priority: P1)

A data steward needs committed ISO-2 country aliases and subnational / NUTS3 centroid lookups so cleaning can map free-text virus places (and validate vector ISO-2) onto joinable keys without inventing coordinates or relying on live geocoders.

**Why this priority**: Without curated countries and subnational centroids, Path B Tier 1 resolve collapses and country aliases drift across feeds.

**Independent Test**: Load `countries.csv` and `subnational_locations.csv` from `data/external/`; confirm required columns, scope flags, and that unmatched virus region strings from cleaning feed curated alias / centroid rows rather than invented lat/lon at clean time.

**Acceptance Scenarios**:

1. **Given** a virus country string (including ENA-style `Country: region…` country token), **When** country resolve uses `countries.csv`, **Then** `name` / `name_aliases` map to a unique `iso2` when curated, and `in_vectornet_scope` / `europe_med` are available for QA / descriptive splits (not as the sole training gate).
2. **Given** a resolvable `(country_iso2, region_key)` or NUTS id, **When** subnational lookup uses `subnational_locations.csv`, **Then** the row supplies a trusted centroid `(lat, lon)` and provenance `source_authority`.
3. **Given** an unmatched virus region string after clean, **When** the interim unmatched list is inspected, **Then** curation updates `subnational_locations.csv` (or aliases) before any centroid is invented — never invent centroids only inside the virus clean notebook.

---

### User Story 2 - Closed ecological and host maps (Priority: P1)

A modeller needs committed scientific_name → `vector_group` and host_key → `host_group` tables (plus a pathogen↔group CSV mirror of the code taxonomy) so interim tagging and ecological joins use one closed vocabulary.

**Why this priority**: Drift between code taxonomy, taxon maps, and host aliases invents cross-group joins or unstable host-class labels.

**Independent Test**: Load `vector_taxon_groups.csv`, `host_groups.csv`, and `pathogen_vector_group.csv`; confirm closed `vector_group` / `host_group` vocabularies; confirm the pathogen mirror matches `VIRUS_VECTOR_TAXON_MAP` entry-for-entry.

**Acceptance Scenarios**:

1. **Given** VectorNet and SPVECTORSURV `scientificName` inventories, **When** notebook `06` (re)builds the taxon map, **Then** each mapped name has exactly one of mosquito / tick / biting_midge / sandfly and no fifth group is invented for v1.
2. **Given** `VIRUS_VECTOR_TAXON_MAP` in code / [`specs/003`](../003-virus-dataset-selection/spec.md), **When** the pathogen mirror CSV is written, **Then** it has one row per map entry and does not diverge without an explicit dual update.
3. **Given** free-text virus `host` / `isolation_source` strings, **When** `host_groups.csv` is applied at virus clean, **Then** curated keys map to the locked vocabulary excluding `unknown` as a CSV target; unresolved hosts remain `unknown` at classify time.

---

### User Story 3 - Locked late-pivot priority taxa (Priority: P2)

A feature-prep practitioner needs a committed closed list of priority vector taxa (`feature_slug`) so EDA/prep can pivot a stable `vector_count_<feature_slug>` set without one-hotting all scientific names into the merge panel.

**Why this priority**: An open frequency-selected set at train time makes feature columns unstable across rebuilds.

**Independent Test**: Load `priority_vector_taxa.csv`; confirm unique `feature_slug`, group membership consistent with `vector_taxon_groups.csv`, and that merge notebook `10` does not read this file.

**Acceptance Scenarios**:

1. **Given** VectorNet frequency within each `vector_group`, **When** notebook `06` builds priority taxa, **Then** roughly 10–15 taxa per group are kept (high frequency plus dominant competent genera already present as rows).
2. **Given** the locked priority file, **When** EDA/prep runs the late unit-grain pivot, **Then** columns are `vector_count_<feature_slug>` with absent → 0; unmatched taxa may remain in the long species side table for richness / detection counts.
3. **Given** merge / species side-table construction, **When** notebook `10` runs, **Then** it does **not** consume `priority_vector_taxa.csv`.

---

### Edge Cases

- Ambiguous micro-localities below admin scales comparable to H3 res 4–5 → leave unmatched; do not invent centroids.
- Free-text region that resolves only via a secondary candidate → persist the **original** normalized virus spelling as an alias row with the same centroid.
- Unmapped vector taxa → leave out of the ecological join (or flag for review); do not invent a fifth `vector_group`.
- Residual frequent unmatched hosts → guide follow-up curation via rebuildable interim unmatched-host list; do not store `unknown` as curated CSV targets.
- Pathogen taxonomy change → update code map + [`specs/003`](../003-virus-dataset-selection/spec.md) and regenerate the CSV mirror in the same change set.
- H3 cell assignment → computed from lat/lon at a fixed resolution owned elsewhere; never a downloaded worldwide H3 geometry dump under `data/external/`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Committed reference / master / lookup tables for this project MUST live under `data/external/` and MUST be committed to the repository (yes, committed).
- **FR-002**: Reference data in scope MUST include exactly the six artifacts in [Committed artifacts](#committed-artifacts-dataexternal): countries, subnational locations, vector taxon groups, pathogen↔group mirror, host groups, and priority vector taxa.
- **FR-003**: The system MUST NOT treat the following as reference data under `data/external/`: worldwide H3 geometry dumps; full NUTS polygon geometry dumps; live / on-the-fly geocoders for unmatched free-text; raw extracts (those stay under `data/01_raw/` and are not committed).
- **FR-004**: Uber H3 MUST NOT be a downloaded master table. Cell IDs are computed from `(lat, lon)` at a fixed resolution. This feature only notes that H3 is computed; selection narrative and code constant remain owned by [`specs/004`](../004-spatial-temporal-matching/spec.md).
- **FR-005**: `countries.csv` MUST follow the column contract and generation process in [`countries.csv`](#countriescsv).
- **FR-006**: `subnational_locations.csv` MUST follow the column contract and generation / curation process in [`subnational_locations.csv`](#subnational_locationscsv), including alias rows for original virus spellings and the unmatched-region curation handoff from `data/02_interim/virus_unmatched_regions.csv`. Resolve ladders themselves MUST remain defined in [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md).
- **FR-007**: `vector_taxon_groups.csv` MUST map scientific names from VectorNet + SPVECTORSURV inventories to `vector_group` ∈ {`mosquito`, `tick`, `biting_midge`, `sandfly`} per [`vector_taxon_groups.csv`](#vector_taxon_groupscsv).
- **FR-008**: `pathogen_vector_group.csv` MUST be a committed mirror only. Authoritative pathogen↔`vector_group` remains `VIRUS_VECTOR_TAXON_MAP` in `src/vector_guard/data.py` and [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md). The CSV MUST NOT drift from the code map without an explicit dual update ([`pathogen_vector_group.csv`](#pathogen_vector_groupcsv)).
- **FR-009**: `host_groups.csv` MUST map `host_key` → locked `host_group` vocabulary **except** `unknown`, which is a classify-time residual and MUST NOT be a curated CSV target ([`host_groups.csv`](#host_groupscsv)).
- **FR-010**: `priority_vector_taxa.csv` MUST be the locked closed late-pivot feature set (`feature_slug`); MUST NOT be merge panel columns; merge notebook `10` MUST NOT read it ([`priority_vector_taxa.csv`](#priority_vector_taxacsv)).
- **FR-011**: Generation notebooks MUST be `05_reference_countries.ipynb` (countries + subnational), `06_reference_vector_groups.ipynb` (taxon groups + pathogen mirror + priority taxa), and `06b_reference_host_groups.ipynb` (host groups). Consumers are documented at one-line level per artifact; full interim resolve contracts stay in [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md); merge / monthlies / species contracts stay in [`specs/04`](../04-reference-data-and-panel-pipeline.md).
- **FR-012**: This document is the **sole** living canonical owner for `data/external/` reference artifacts and how they are generated. Other project docs MUST link here and MUST NOT restate column / generation contracts. [`specs/04`](../04-reference-data-and-panel-pipeline.md) keeps a short pointer + consume list only for this topic. **No implementation code, notebook behaviour, or data file contents are changed by this documentation absorb.**

### Key Entities

- **Reference artifact**: A small committed CSV under `data/external/` used as a master / lookup table during clean, join, or late feature pivot.
- **Country alias row**: ISO-2 code with canonical English name, alternate spellings, and scope flags.
- **Subnational centroid row**: `(country_iso2, region_key)` → trusted `(lat, lon)` with region type and source authority; may be an alias spelling of the same centroid.
- **Vector taxon mapping**: `scientific_name` → closed `vector_group`.
- **Pathogen mirror row**: `pathogen_name` → `vector_group` exported from the authoritative code map.
- **Host alias row**: normalized `host_key` → closed `host_group` (not `unknown`).
- **Priority taxon row**: locked modelling feature identity (`scientific_name`, `vector_group`, unique `feature_slug`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An auditor can name exactly one canonical document for `data/external/` reference artifacts (this spec); [`specs/04`](../04-reference-data-and-panel-pipeline.md) does not restate those column / generation contracts.
- **SC-002**: 100% of the six committed reference CSVs exist under `data/external/` with the locked column sets defined here.
- **SC-003**: `pathogen_vector_group.csv` row set matches `VIRUS_VECTOR_TAXON_MAP` with zero silent drift (dual update required for any change).
- **SC-004**: `host_groups.csv` contains no curated `host_group=unknown` targets; unresolved hosts remain classify-time `unknown`.
- **SC-005**: `priority_vector_taxa.csv` `feature_slug` values are unique within the file; merge species side-table construction does not consume the file.
- **SC-006**: Unmatched virus region strings never receive invented centroids at clean time without a corresponding curated / alias update to `subnational_locations.csv`.

## Assumptions

- VectorNet remains the primary vector inventory; SPVECTORSURV is the secondary densifier whose `scientificName` values are included in taxon mapping ([`specs/01`](../01-vector-dataset-selection.md)).
- Virus free-text country / region / host strings come from the multi-source extract contract in [`specs/003`](../003-virus-dataset-selection/spec.md).
- Path A/B, tiers, and temporal grain principles are already locked in [`specs/004`](../004-spatial-temporal-matching/spec.md); this feature supplies tables those ladders consume, not the ladders themselves.
- Admin centroid scales used in `subnational_locations.csv` are comparable to H3 resolutions 4–5 (~50–150 km); micro-localities are correctly left unmatched.
- This specify absorb is documentation-only; notebooks `05` / `06` / `06b`, committed CSVs, and consumers stay locked.

## What counts as reference data

**Uber H3 is not a downloaded master table.** Cell IDs are computed from `(lat, lon)` with the `h3` library at a fixed resolution owned by [`specs/004`](../004-spatial-temporal-matching/spec.md). Do not store a worldwide H3 geometry dump for the join under `data/external/`.

**ISO-2 countries, subnational / NUTS3 centroid lookups, name aliases, vector_group maps, host →** `host_group` **aliases, pathogen ↔ group mirror, and priority vector taxa are reference data** and live under `data/external/`.

**Commit policy:** `data/external/` reference CSVs **are committed**.

**Out of reference scope (v1):** full NUTS polygon geometry dumps; on-the-fly geocoders for unmatched free-text; committing raw extracts. NUTS **centroids** (and equivalent admin centroids) **are** in scope via `subnational_locations.csv`.

## Committed artifacts (`data/external/`)

| Artifact | Nature | Path | How generated | Consumed to (one line) |
|----------|--------|------|---------------|------------------------|
| Countries + aliases + scope flags | Static reference CSV | `data/external/countries.csv` | Curated from ISO 3166-1 + virus / VectorNet name aliases observed in EDA (notebook `05`) | Virus `country` → `country_iso2`; validate VectorNet ISO-2; QA / scope flags |
| Subnational / NUTS3 centroids | Static reference CSV | `data/external/subnational_locations.csv` (~7.8k rows incl. virus spelling aliases) | Distinct virus region strings + European NUTS3/NE admin1 centroids + original spelling aliases (notebook `05`; unmatched list from `09`) | `(country_iso2, subnational_region \| nuts_id)` → centroid `(lat, lon)` → Tier 1 H3 |
| Pathogen ↔ `vector_group` | Project config (code) + committed mirror | `VIRUS_VECTOR_TAXON_MAP` in `src/vector_guard/data.py`; mirror `data/external/pathogen_vector_group.csv` | Taxonomy owned by [`specs/003`](../003-virus-dataset-selection/spec.md); **mirror** written by notebook `06` | Tag virus rows; ecological join filter; panel pathogen explosion |
| Vector taxon → `vector_group` | Static reference CSV | `data/external/vector_taxon_groups.csv` | Curated from VectorNet + SPVECTORSURV `scientificName` inventory (notebook `06`) | Tag interim vector rows before aggregate / join |
| Host → `host_group` aliases | Static reference CSV | `data/external/host_groups.csv` | Curated from virus `host` inventory + VectorNet / global vector taxa seeds (notebook `06b`) | Tag virus interim rows with closed `host_group` (EDA / label splits; **not** a merge key for notebook `10`) |
| Priority vector taxa (EDA / prep) | Static reference CSV | `data/external/priority_vector_taxa.csv` | Top / competent genera–species per `vector_group` from VectorNet frequency (notebook `06`) | **Locked** closed set for late unit-grain pivot → `vector_count_<feature_slug>` in EDA/prep / `train.py` handoff — **not** merge panel columns |

### `countries.csv`

Columns:

| Column | Meaning |
|--------|---------|
| `iso2` | ISO 3166-1 alpha-2 code |
| `name` | Canonical English short name |
| `name_aliases` | Pipe- or semicolon-separated alternate spellings seen in virus feeds / VectorNet (e.g. `Czech Republic` / `Czechia`, `Russia` / `Russian Federation`) |
| `in_vectornet_scope` | Boolean / `0|1` — country appears (or is expected) in VectorNet Europe / Mediterranean coverage; used for QA and optional filters, **not** as the sole training gate |
| `europe_med` | Boolean / `0|1` — Europe / Mediterranean basin flag for descriptive splits (replaces hardcoded notebook sets) |

Generation process (notebook `notebooks/01_sources/05_reference_countries.ipynb`):

1. Start from a complete ISO 3166-1 alpha-2 list (library or authoritative public table).
2. Add aliases from unmatched virus `country` tokens (after stripping `Country: region…`) found across all multi-source feeds (ENA, BV-BRC, Pathoplexus, EMPRES-i, ECDC).
3. Mark `in_vectornet_scope` / `europe_med` from VectorNet country inventory (`02_inspect_vectors`) plus the known VectorNet geographic remit.
4. Write `data/external/countries.csv` and note row count / alias coverage in a short cell or sidecar note (optional `manifest` fields later).

**Consumes:** ISO list + virus / VectorNet name aliases from inspect / unmatched country tokens.  
**Consumed by:** virus and vector clean (`09` / `08`) for ISO-2 mapping and validation; QA / scope filters.

### `subnational_locations.csv`

Columns:

| Column | Meaning |
|--------|---------|
| `country_iso2` | ISO 3166-1 alpha-2 of the parent country |
| `region_key` | Normalized match key: lowercased / trimmed region string **or** NUTS/GAUL code (e.g. `emilia-romagna`, `iti43`) |
| `region_type` | One of `admin1`, `admin2`, `nuts3`, `locality` |
| `canonical_name` | Human-readable name for QA / docs |
| `lat` | Representative centroid latitude (WGS84) |
| `lon` | Representative centroid longitude (WGS84) |
| `source_authority` | Provenance of the centroid, e.g. `NUTS_2024`, `GADM`, `GeoNames` |

Generation process (same notebook family as countries — `notebooks/01_sources/05_reference_countries.ipynb`, with a dedicated section or follow-on cells for subnational rows):

1. Inventory distinct `(country, subnational_region)` / `nuts_id` values from the virus raw extract (ENA-style `Country: region`, Pathoplexus `division`, BV-BRC place strings, ECDC NUTS3 codes) and optionally VectorNet `higherGeographyID` for Europe consistency.
2. Normalize to `region_key` under a documented rule (casefold, strip punctuation, map common aliases).
3. Resolve each key to a trusted centroid from NUTS (Europe), GADM admin1/admin2, or GeoNames—**only** when the administrative scale is comparable to H3 res 4–5 (~50–150 km). Skip or leave unmatched ambiguous micro-localities.
4. Write `data/external/subnational_locations.csv` (committed). When a free-text region resolves via a secondary candidate, also persist the **original** normalized virus spelling as an alias row (same centroid). Extend curated `REGION_ALIASES` for high-frequency VectorNet-scope misses. Unmatched virus region strings remain country-only until a curated row is added—**never** invent a centroid in `09_clean_viruses` without updating this file.

**Curation handoff (not a resolve-ladder redefine):** notebook `09` writes rebuildable `data/02_interim/virus_unmatched_regions.csv` (with `in_vectornet_scope`) to guide follow-up curation back into this file / aliases. Field-by-field Path B lookup ladders remain in [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md).

**Consumes:** virus region inventory; NUTS / GADM / GeoNames centroids; unmatched list from `09`.  
**Consumed by:** virus (and optional vector) clean / resolve for Path B centroid → H3.

### `vector_taxon_groups.csv`

Columns:

| Column | Meaning |
|--------|---------|
| `scientific_name` | Exact or normalized vector `scientificName` string (VectorNet bare names and SPVECTORSURV authored forms after normalize) |
| `vector_group` | One of `mosquito`, `tick`, `biting_midge`, `sandfly` |
| `notes` | Optional (genus-level rule, uncertain taxa) |

Generation process (notebook `notebooks/01_sources/06_reference_vector_groups.ipynb`):

1. Inventory distinct `scientificName` values from **both** vector raw extracts (VectorNet + SPVECTORSURV).
2. Map each name (or genus rule) into the four `vector_group` values used by the virus taxonomy table.
3. Leave unmapped taxa out of the ecological join (or flag for manual review); do not invent a fifth group for v1.
4. Write `data/external/vector_taxon_groups.csv`.

**Consumes:** VectorNet + SPVECTORSURV scientific-name inventories.  
**Consumed by:** vector clean (`08`) to tag interim `vector_group`; virus clean may use it for arthropod host heuristics; seeds host-group arthropod aliases in `06b`.

### `pathogen_vector_group.csv`

Committed mirror of the pathogen ↔ `vector_group` map for transparency and merge inputs. **Authoritative source remains** `VIRUS_VECTOR_TAXON_MAP` in `src/vector_guard/data.py` / [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md). The CSV must not drift from the code map without an explicit dual update.

Columns:

| Column | Meaning |
|--------|---------|
| `pathogen_name` | Canonical pathogen name (same vocabulary as the virus extract) |
| `vector_group` | One of `mosquito`, `tick`, `biting_midge`, `sandfly` |

Generation process (notebook `06`, same family as vector taxon groups):

1. Export one row per entry in `VIRUS_VECTOR_TAXON_MAP`.
2. Write `data/external/pathogen_vector_group.csv`.
3. Downstream merge / causal construction uses this table (or the code map) to **explode** observed vector units to pathogen-long / framed panel rows — explosion semantics owned by [`specs/05`](../05-causal-monthly-panel.md) / [`specs/04`](../04-reference-data-and-panel-pipeline.md).

**Consumes:** `VIRUS_VECTOR_TAXON_MAP` only.  
**Consumed by:** ecological join / pathogen explosion / tagging (never as taxonomy authority over the code map).

### `host_groups.csv`

Committed alias table mapping free-text virus host strings to a closed `host_group` vocabulary. Used when cleaning viruses into interim rows; merge notebook `10` does **not** read this file in this milestone.

Columns:

| Column | Meaning |
|--------|---------|
| `host_key` | Normalized match key via `norm_key()` (unique, non-empty) |
| `host_group` | One of the locked vocabulary values **except** `unknown` (unresolved hosts stay `unknown` at classify time) |
| `notes` | Provenance tag (e.g. `vectornet_taxon`, `global_vector_genus`, `curated_vertebrate`, `ecdc_token`, `lab_line`) |

**Locked** `host_group` **vocabulary:**

| Value | Meaning |
|-------|---------|
| `mosquito`, `tick`, `biting_midge`, `sandfly` | Arthropod vector groups (same names as VectorNet `vector_group`) |
| `human` | Human / *Homo sapiens* |
| `livestock` | Non-human domestic mammals (incl. `Domestic - unspecified mammal` and domestic companion mammals) |
| `bird` | Avian hosts (incl. wild birds and avian outbreak tokens) |
| `wildlife_mammal` | Wild non-avian mammals |
| `lab` | Cell lines / culture / clone / vaccine material |
| `unknown` | Blank, placeholder, or unresolved after the full ladder (not stored as a curated CSV target) |

Generation process (notebook `notebooks/01_sources/06b_reference_host_groups.ipynb`):

1. Inventory distinct `host` / `isolation_source` strings and frequencies from raw `virus_detections.tsv`.
2. Seed arthropod aliases from `vector_taxon_groups.csv` plus global non-European vector genera / higher taxa present in virus feeds (`Haemaphysalis`, `Amblyomma`, `Ochlerotatus`, `Culicidae`, `Ixodoidea`, …).
3. Curate high-frequency vertebrate, outbreak-feed (`ecdc_atlas`, `empres_i`), and lab-line aliases into `host_key` → `host_group` rows.
4. Write `data/external/host_groups.csv` (committed). Assert unique `host_key` and valid `host_group` values. Residual frequent unmatched hosts guide follow-up curation; notebook `09` also writes rebuildable `data/02_interim/virus_unmatched_hosts.csv`.

**Consumes:** virus host / isolation_source inventory; `vector_taxon_groups.csv`; global vector genus seeds.  
**Consumed by:** virus clean (`09`) to write interim `host_group`; classify-time ladder details remain in [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md).

### `priority_vector_taxa.csv`

Closed list of VectorNet taxa used as the **locked modelling feature set** after the EDA/prep unit-grain pivot. Do **not** one-hot all ~200+ `scientific_name` values into the panel, and do **not** substitute a frequency-selected open set for the modelling handoff. Merge does **not** read this file.

Columns:

| Column | Meaning |
|--------|---------|
| `scientific_name` | Exact VectorNet `scientific_name` string to match (genus- or species-level as published) |
| `vector_group` | One of `mosquito`, `tick`, `biting_midge`, `sandfly` — must match the taxon’s group in `vector_taxon_groups.csv` |
| `feature_slug` | Stable snake_case token used as late-pivot column suffix (`vector_count_<feature_slug>`); unique within the file |
| `notes` | Optional (e.g. frequency rank, competent genus) |

Generation process (notebook `06`):

1. From VectorNet (or interim vectors), rank `scientific_name` frequency **within each** `vector_group`.
2. Keep roughly **10–15** taxa per group: highest-frequency names plus dominant competent genera that already appear as rows (`Culex`, `Aedes`, `Anopheles`, `Ixodes`, `Culicoides`, `Phlebotomus`, …).
3. Assign a unique `feature_slug` per row (e.g. `culex_pipiens`, `aedes`, `ixodes_ricinus`).
4. Write `data/external/priority_vector_taxa.csv` (committed).
5. At **EDA / prep** (not merge): after filtering the analysis panel, restrict `modelling_panel_species` to those unit keys, pivot this closed set to `vector_count_<feature_slug>` (0 if absent), and left-merge onto analysis rows. Unmatched taxa remain in the long side table and still contribute to panel `vector_detection_count` / `species_richness` at merge.

**Consumes:** VectorNet (or interim) frequency within `vector_group`; consistency with `vector_taxon_groups.csv`.  
**Consumed by:** EDA / feature prep late pivot and `train.py` handoff — **not** notebook `10` merge columns.

## Related documents

| Path | Role relative to this feature |
|------|-------------------------------|
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Interim resolve & normalize (consumes these lookups; owns classify / Path B ladders) |
| [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md) | Monthlies / species / DAG owner; short pointer to this spec for `data/external/` |
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Join strategy that consumes subnational centroids / group maps |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Pathogen taxonomy authority mirrored by `pathogen_vector_group.csv` |
| [`specs/01-vector-dataset-selection.md`](../01-vector-dataset-selection.md) | Vector source inventories feeding taxon mapping |
| [`specs/05-causal-monthly-panel.md`](../05-causal-monthly-panel.md) | Framed panel that uses pathogen explosion / host-class labels downstream of these tables |
| [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) | Runbook order for notebooks `05` / `06` / `06b` |
