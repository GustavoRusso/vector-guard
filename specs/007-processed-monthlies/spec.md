# Feature Specification: Processed Monthlies

**Feature Branch**: `007-processed-monthlies`

**Created**: 2026-11-25

**Status**: Complete (implemented — notebooks `08d` / `09d` + `vector_guard.vectors_agg` / `vector_guard.virus_agg`; contracts absorbed from monthly-aggregate sections of flat `specs/04-reference-data-and-panel-pipeline.md`)

**Input**: User description: "Documentation-only extract for a Speckit-only layout: create a Speckit feature whose spec.md is the single source of truth for processed monthly aggregates — the generation and contracts of vectors_species_monthly.parquet and virus_monthly.parquet — as already implemented and documented in specs/04-reference-data-and-panel-pipeline.md. Do not change implementation. Absorb locked monthly decisions and the full Processed aggregates section from specs/04 into this feature; thin specs/04 to pointers; update living pointers. Suggested short name: processed-monthlies."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (vectors species-monthly H3 aggregate); 2026-11 (virus monthly H3 aggregate) |
| Spec order | After interim resolve ([`specs/006`](../006-interim-resolve-normalize/spec.md)); before causal monthly handoff ([`specs/008`](../008-causal-monthly-panel/spec.md)); alongside remaining pipeline DAG owner [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) |
| Depends on | [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) (interim inputs), [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) (`H3_RESOLUTION` / join principles), [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) |
| Canonical owner | **This document** (`specs/007-processed-monthlies/spec.md`) — generation and contracts of `vectors_species_monthly.parquet` and `virus_monthly.parquet` (grain, inclusion rules, columns, helpers, producer notebooks) |
| Out of ownership | Interim resolve & normalize (08/09) → [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md); H3 resolution / join principles / A3 → [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md); `data/external/` reference CSVs → [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md); causal monthly panel grain / TIME-F / host-class labels / notebook `12` → [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md); storage ladder, full notebook DAG (`01`–`12`), pipeline-scope orchestration, retired side-table decisions → [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) |

## Clarifications

### Session 2026-11-25

- Q: Where is the single source of truth for processed monthly aggregates (`vectors_species_monthly` / `virus_monthly`)? → A: This Speckit feature. Absorb locked “Vectors species-monthly” / “Virus monthly” decisions and the full “Processed aggregates (from interim)” section from former flat `specs/04` (no dual owners). **Done (2026-11-26):** residual ladder / DAG owner is [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md); flat `04` deleted.
- Q: Must notebooks, code, or data files change? → A: No — documentation-only absorb; as-built behaviour stays locked.
- Q: Are these monthlies only causal-panel intermediates? → A: No — they are **reusable products**: required inputs to the causal panel ([`specs/008`](../008-causal-monthly-panel/spec.md)) and valuable as standalone analysis / feature inputs.
- Q: Outside this feature, what may other specs still say about `vectors_species_monthly` / `virus_monthly`? → A: Paths/names + link here; consumers may cite columns they use in *their* contract, but must not redefine monthly grain, inclusion rules, or full column tables (clarify Option B).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Publish vectors species-monthly effort table (Priority: P1)

A modeller needs an additive H3 × month × species vector-effort table from interim vectors so the causal panel skeleton and standalone species-composition analyses share one locked grain — without pathogen explode or Tier-2 country fallback.

**Why this priority**: Species composition and effort counts are the framed causal skeleton; dual definitions of grain or inclusion rules break supervised rows and feature prep.

**Independent Test**: Rebuild `data/03_processed/vectors_species_monthly.parquet` from `vectors_normalized.parquet` via notebook `08d` / `aggregate_vectors_species_monthly`; verify primary key uniqueness, required columns in locked order, and that rows missing any key are absent.

**Acceptance Scenarios**:

1. **Given** multi-source interim vectors (`source` ∈ {`vectornet`, `spvectorsurv`}), **When** notebook `08d` aggregates, **Then** one row exists per `(h3_cell, year, month, scientific_name, vector_group)` with `individual_count`, `observation_count`, and `sampling_protocol_count`.
2. **Given** interim rows missing `h3_cell`, `year`, `month`, `scientific_name`, or `vector_group`, **When** aggregation runs, **Then** those rows are dropped (unmapped taxa stay interim-only).
3. **Given** the aggregate product, **When** consumers inspect it, **Then** there is **no** pathogen explode, **no** panel labels, and **no** Tier-2 country-only rows.

---

### User Story 2 - Publish virus monthly detection table (Priority: P1)

A modeller needs an additive H3 × month × pathogen × host virus-detection table from interim viruses so causal label / history construction and standalone virus analysis share one locked grain.

**Why this priority**: Host-class labels and TIME-F history in [`specs/008`](../008-causal-monthly-panel/spec.md) consume this table; drifting inclusion rules (especially empty host keys) corrupt labels.

**Independent Test**: Rebuild `data/03_processed/virus_monthly.parquet` from `viruses_normalized.parquet` via notebook `09d` / `aggregate_virus_monthly`; verify grain uniqueness, `detections_count` sums, and that empty `country_iso2` / `pathogen_name` / `host_group` / `host` remain valid group keys when `h3_cell` + time are present.

**Acceptance Scenarios**:

1. **Given** interim viruses with non-empty `h3_cell` and non-null `year` / `month`, **When** notebook `09d` aggregates, **Then** one row exists per `(h3_cell, country_iso2, year, month, pathogen_name, host_group, host)` with `detections_count`.
2. **Given** rows with empty `country_iso2`, `pathogen_name`, `host_group`, or `host` but valid H3 + time, **When** aggregation runs, **Then** those empty values remain valid group keys (not dropped solely for emptiness).
3. **Given** the aggregate product, **When** consumers inspect it, **Then** there is **no** Tier-2 country-only path, **no** pathogen explode, and **no** panel labels.

---

### User Story 3 - Reuse monthlies beyond the causal merge (Priority: P2)

An analyst needs the same locked monthlies as standalone analysis / feature inputs without re-aggregating interim tables ad hoc.

**Why this priority**: Re-deriving grain in notebooks drifts from the causal inputs and doubles rebuild cost.

**Independent Test**: Load both parquet paths independently of notebook `12`; confirm schemas match this contract and that [`specs/008`](../008-causal-monthly-panel/spec.md) lists these paths as its only monthly merge inputs.

**Acceptance Scenarios**:

1. **Given** both monthlies published under `data/03_processed/`, **When** causal merge (`12`) runs, **Then** it consumes these files (plus pathogen map) and does not restate monthly grain/column contracts.
2. **Given** a standalone EDA or feature notebook, **When** it needs species effort or virus detection counts at H3 × month, **Then** it loads these products rather than inventing a parallel aggregate.

---

### Edge Cases

- Unmapped vector taxa (null/empty `vector_group`) → excluded from `vectors_species_monthly` (remain interim-only).
- Missing `h3_cell` on either side → excluded (H3-only products; no Tier-2 country fallback).
- Virus rows with empty `pathogen_name` / `host_group` / `host` / `country_iso2` but valid H3 + time → kept as group keys; causal consumers may drop empty keys later per [`specs/008`](../008-causal-monthly-panel/spec.md).
- `individual_count`: numeric-coerce DwC `individualCount`; NaNs skipped by sum (not inventing zeros from non-numeric strings beyond coerce).
- `sampling_protocol_count`: distinct non-null `sampling_protocol` values only.
- Changing `H3_RESOLUTION` without rebuilding interim + monthlies → out of scope here; forbidden by pipeline non-goals in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) / [`specs/004`](../004-spatial-temporal-matching/spec.md).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: This document MUST be the sole living canonical owner for processed monthly aggregates (`vectors_species_monthly.parquet` / `virus_monthly.parquet` — grain, inclusion rules, full column contracts, helpers, producer notebooks `08d` / `09d`). **No implementation code, notebook behaviour, or data file contents are changed by this documentation absorb.**
- **FR-002**: Vectors species-monthly MUST follow [Vectors species-monthly contract](#vectors-species-monthly-contract-vectors_species_monthlyparquet): additive H3-only training / analysis aggregate from interim vectors; grain `(h3_cell, year, month, scientific_name, vector_group)`; path `data/03_processed/vectors_species_monthly.parquet`; producer notebook `08d` + helper `vector_guard.vectors_agg.aggregate_vectors_species_monthly`.
- **FR-003**: Virus monthly MUST follow [Virus monthly contract](#virus-monthly-contract-virus_monthlyparquet): additive H3-only analysis aggregate from interim viruses; grain `(h3_cell, country_iso2, year, month, pathogen_name, host_group, host)`; path `data/03_processed/virus_monthly.parquet`; producer notebook `09d` + helper `vector_guard.virus_agg.aggregate_virus_monthly`.
- **FR-004**: Both monthlies MUST be treated as **reusable products**: required inputs to the causal panel ([`specs/008`](../008-causal-monthly-panel/spec.md)) and valid standalone analysis / feature inputs. Consumers MUST NOT invent parallel aggregates with different grain or inclusion rules.
- **FR-005**: Neither monthly MUST perform pathogen explode, panel label construction, or Tier-2 country-only aggregation (those remain with [`specs/008`](../008-causal-monthly-panel/spec.md) / join principles in [`specs/004`](../004-spatial-temporal-matching/spec.md)).
- **FR-006**: Interim input schemas and resolve ladders MUST defer to [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md). Locked `H3_RESOLUTION` and join / A3 principles MUST defer to [`specs/004`](../004-spatial-temporal-matching/spec.md). Reference CSV contracts MUST defer to [`specs/005`](../005-reference-external-data/spec.md).
- **FR-007**: Storage ladder, full `01`–`12` notebook DAG, pipeline-scope orchestration, and retired side-table decisions MUST remain out of ownership (link only) in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md).
- **FR-008**: Other project docs MAY name monthly paths / artifact names and MUST link here. They MAY cite individual columns they consume when defining *their own* contracts (e.g. causal merge). They MUST NOT redefine monthly grain, inclusion rules, or full column tables. Ladder / DAG owner [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) may name monthly paths in the DAG and MUST link here. Dual ownership of monthly grain / inclusion / full columns is forbidden.

### Key Entities

- **Vectors species-monthly row**: One observed species-month of vector effort in an H3 cell — keys `h3_cell`, `year`, `month`, `scientific_name`, `vector_group`; measures `individual_count`, `observation_count`, `sampling_protocol_count`.
- **Virus monthly row**: One pathogen × host detection count in an H3 cell-month — keys `h3_cell`, `country_iso2`, `year`, `month`, `pathogen_name`, `host_group`, `host`; measure `detections_count`.
- **Interim vector / virus tables**: Upstream normalized detections owned by [`specs/006`](../006-interim-resolve-normalize/spec.md); inputs only.
- **Causal monthly panel**: Downstream framed handoff owned by [`specs/008`](../008-causal-monthly-panel/spec.md); primary consumer of both monthlies.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An auditor can name exactly one canonical document for processed monthly aggregates (this spec); other specs do not redefine monthly grain / inclusion / full column contracts (paths + links + consumer column citations only).
- **SC-002**: 100% of locked “Vectors species-monthly” / “Virus monthly” decision content and the former “Processed aggregates (from interim)” section from `specs/04` are recorded here without behaviour change.
- **SC-003**: Living pointers (`AGENTS.md`, constitution living-owners, `notebooks/01_sources/README.md`, Related / Out-of-ownership in `004` / `005` / `006` / `05`) attribute monthly aggregates to this feature rather than to `specs/04`.
- **SC-004**: Both parquet paths remain independently loadable as reusable products for causal merge and for standalone analysis / feature work.
- **SC-005**: Interim resolve, H3 / A3 principles, `data/external/` CSVs, causal panel grain / TIME-F / labels, and storage ladder / full DAG / retired side-table decisions remain solely with their linked owners (no restatement here).

## Assumptions

- Interim tables `vectors_normalized.parquet` and `viruses_normalized.parquet` already exist per [`specs/006`](../006-interim-resolve-normalize/spec.md).
- `H3_RESOLUTION=4` is locked in [`specs/004`](../004-spatial-temporal-matching/spec.md); monthlies inherit cells assigned at clean time.
- Documentation absorb does not alter notebook `08d` / `09d` behaviour or helper signatures.
- Causal merge semantics stay in [`specs/008`](../008-causal-monthly-panel/spec.md); this feature only supplies the monthly inputs.
- Flat `specs/04` residual ladder / DAG was extracted to [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) and deleted (2026-11-26).

## Locked decisions (monthlies only)

| Decision | Choice |
|----------|--------|
| Vectors species-monthly | Additive H3-only training aggregate from interim vectors: `(h3_cell, year, month, scientific_name, vector_group)` → `individual_count` / `observation_count` / `sampling_protocol_count`; notebook `08d` → `data/03_processed/vectors_species_monthly.parquet` (framed species grain; further feature engineering deferred to `03_features` / `train.py`) |
| Virus monthly | Additive H3-only analysis aggregate from interim viruses: `(h3_cell, country_iso2, year, month, pathogen_name, host_group, host)` → `detections_count`; notebook `09d` → `data/03_processed/virus_monthly.parquet` |

## Processed aggregates (from interim)

Interim resolve contracts and 08/09 schemas: [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md). Ecological join principle: [`specs/004`](../004-spatial-temporal-matching/spec.md#ecological-taxonomic-link). At causal construction: aggregate interim vectors at `(spatial key, year, month, vector_group)`; explode to pathogens via `pathogen_vector_group.csv` / `VIRUS_VECTOR_TAXON_MAP`; attach labels within the same `vector_group` ([`specs/008`](../008-causal-monthly-panel/spec.md)). Species composition for the framed panel comes from `vectors_species_monthly.parquet`.

### Vectors species-monthly contract (`vectors_species_monthly.parquet`)

Written by notebook `08d` from `vectors_normalized.parquet` (VectorNet + SPVECTORSURV). Additive **vector-only** training / analysis table — no pathogen explode.

**Grain:** one row per `(h3_cell, year, month, scientific_name, vector_group)`.

**Inclusion rules:**

- Input = multi-source interim vectors (`source` ∈ `{vectornet, spvectorsurv}`).
- Drop rows missing any key: null/empty `h3_cell`, `year`, `month`, `scientific_name`, or `vector_group` (unmapped taxa stay interim-only).
- **No** Tier-2 country fallback (H3-only).
- **No** pathogen explode / labels.

**Columns** (complete; order as written by `08d` / `vector_guard.vectors_agg`):

| Column | Meaning |
|--------|---------|
| `h3_cell` | H3 cell ID at `H3_RESOLUTION` |
| `year` | Calendar year of the interim vector observation |
| `month` | Calendar month (1–12) |
| `scientific_name` | Interim taxon string |
| `vector_group` | Ecological class from `vector_taxon_groups.csv` |
| `individual_count` | Sum of numeric-coerced DwC `individualCount` (`pd.to_numeric(..., errors="coerce")`; NaNs skipped by sum) |
| `observation_count` | Number of interim rows in the group |
| `sampling_protocol_count` | Number of distinct non-null `sampling_protocol` values in the group |

Helper: `vector_guard.vectors_agg.aggregate_vectors_species_monthly`.

**Path:** `data/03_processed/vectors_species_monthly.parquet`  
**Producer:** `notebooks/01_sources/08d_aggregate_vectors_species_monthly.ipynb`

### Virus monthly contract (`virus_monthly.parquet`)

Written by notebook `09d` from `viruses_normalized.parquet`. Additive **virus-side** analysis table — input to the causal monthly panel and reusable for standalone analysis.

**Grain:** one row per `(h3_cell, country_iso2, year, month, pathogen_name, host_group, host)`.

**Inclusion rules:**

- Input = interim viruses (`viruses_normalized.parquet`).
- Keep rows with non-empty `h3_cell` and non-null `year` / `month`.
- Do **not** require non-empty `country_iso2`, `pathogen_name`, `host_group`, or `host` (empty values remain valid group keys).
- **No** Tier-2 country-only rows (H3 required).
- **No** pathogen explode / panel labels.

**Columns** (complete; order as written by `09d` / `vector_guard.virus_agg`):

| Column | Meaning |
|--------|---------|
| `h3_cell` | H3 cell ID at `H3_RESOLUTION` |
| `country_iso2` | ISO-2 country of the interim virus row |
| `year` | Calendar year of the interim virus detection |
| `month` | Calendar month (1–12) |
| `pathogen_name` | Canonical pathogen from `VIRUS_VECTOR_TAXON_MAP` |
| `host_group` | Closed host class from interim classify |
| `host` | Free-text host string from interim |
| `detections_count` | Number of interim virus rows in the group |

Helper: `vector_guard.virus_agg.aggregate_virus_monthly`.

**Path:** `data/03_processed/virus_monthly.parquet`  
**Producer:** `notebooks/01_sources/09d_aggregate_virus_monthly.ipynb`

## Produces / consumes (08d / 09d only)

| Step | Notebook | Writes | Reads |
|------|----------|--------|-------|
| Aggregate vectors species-monthly | `notebooks/01_sources/08d_aggregate_vectors_species_monthly.ipynb` | `data/03_processed/vectors_species_monthly.parquet` | `data/02_interim/vectors_normalized.parquet` |
| Aggregate virus monthly | `notebooks/01_sources/09d_aggregate_virus_monthly.ipynb` | `data/03_processed/virus_monthly.parquet` | `data/02_interim/viruses_normalized.parquet` |

Full end-to-end `01`–`12` DAG remains in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) / [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md).

## Non-goals

- Changing `H3_RESOLUTION` or rebuilding policy beyond linking to [`specs/004`](../004-spatial-temporal-matching/spec.md) / [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md)
- Owning interim resolve contracts ([`specs/006`](../006-interim-resolve-normalize/spec.md)) or `data/external/` CSVs ([`specs/005`](../005-reference-external-data/spec.md))
- Owning causal monthly grain / TIME-F / host-class labels / notebook `12` ([`specs/008`](../008-causal-monthly-panel/spec.md))
- Owning storage ladder, full notebook DAG, pipeline-scope orchestration, or retired side-table decisions ([`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md))
- Pathogen explode, panel labels, or Tier-2 country-only monthly products
- EDA / features / modeling stage contracts

## Related documents

| Path | Role relative to this feature |
|------|-------------------------------|
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Interim inputs (`vectors_normalized` / `viruses_normalized`) |
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Join principles + locked `H3_RESOLUTION` / A3 |
| [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) | `data/external/` lookups used upstream of interim |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Primary consumer of both monthlies |
| [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) | Storage ladder / full DAG / pipeline orchestration; links here for monthlies |
| [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md) | Vector raw extracts feeding interim → species-monthly |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Virus raw extract + pathogen ↔ `vector_group` authority |
| [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) | Runbook order including `08d` / `09d` |
