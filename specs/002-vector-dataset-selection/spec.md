# Feature Specification: Vector Dataset Selection

**Feature Branch**: `002-vector-dataset-selection`

**Created**: 2026-11-26

**Status**: Complete (implemented — VectorNet primary + SPVECTORSURV secondary densifier; separate IPT DwC-A extracts; union in notebook `08`)

**Input**: User description: "Extract from specs/01-vector-dataset-selection.md an already implemented spec named for process order so the flat 01 file can be removed; full absorb of every contract table; retarget living links; directory 002-vector-dataset-selection (avoid clash with 001-panel-pipeline)."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (VectorNet primary); 2026-11 (SPVECTORSURV secondary densifier) |
| Spec order | Before virus dataset selection ([`specs/003`](../003-virus-dataset-selection/spec.md)); before spatial-temporal matching ([`specs/004`](../004-spatial-temporal-matching/spec.md)) |
| Canonical owner | **This document** (`specs/002-vector-dataset-selection/spec.md`) — vector occurrence sources, extract paths, licenses, refresh contract, and cross-source dedup policy |

## Clarifications

### Session 2026-11-26

- Q: Feature directory name given clash with `001-panel-pipeline`? → A: `002-vector-dataset-selection` (sorts before virus `003`; no clash with panel-pipeline documentary id).
- Q: Absorb flat `01` and retarget living links? → A: Yes — full absorb, delete `specs/01-vector-dataset-selection.md`, retarget `AGENTS.md`, `README.md`, constitution, ROADMAP, stage README, and Speckit features that pointed at flat `01`.
- Q: Spec depth? → A: Full absorb — every contract table from flat `01` lives here so other docs only link.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reproducible Europe / Med vector occurrences (Priority: P1)

A data steward needs occurrence-like vector detections with identifiable taxon, place covering Europe (Mediterranean basin acceptable), and detection time, so later stages can join those detections to pathogen outcomes on space and time.

**Why this priority**: Without a joinable vector–place–time extract, Europe-first modelling has no vector activity side of the panel.

**Independent Test**: Rebuild or reload both vector extracts; an auditor can confirm primary and secondary sources are present under separate raw paths, each row carries taxon / place / time fields usable downstream, and provenance manifests record fetch URL and checksum.

**Acceptance Scenarios**:

1. **Given** the VectorNet extract has been run, **When** the primary detections table is loaded, **Then** rows identify taxon at least to genus or species within the medical/veterinary vector groups of interest, and carry coordinates and/or administrative geography plus `eventDate` (or equivalent).
2. **Given** both extracts complete, **When** provenance is inspected, **Then** each raw directory has a `manifest.json` with fetch time, URL, SHA-256, and citation.
3. **Given** free reproducible access is required, **When** refresh runs, **Then** both IPT DwC-A ZIPs download via HTTP without a logged-in GBIF account or async download queue.

---

### User Story 2 - Spain densifier without replacing Europe primary (Priority: P2)

A modelling practitioner needs denser Spanish tick / mosquito surveillance where VectorNet observations are sparse, without replacing the Europe-wide primary source or mixing licenses into a single undisclosed blob.

**Why this priority**: Western / southern mainland Spain tick coverage for Crimean–Congo haemorrhagic fever (and related mosquito sampling) is sparse in VectorNet alone; SPVECTORSURV densifies Spain under a stricter license.

**Independent Test**: Load primary and secondary tables separately and via the combined loader; confirm secondary rows are Spain-scoped, tagged `source=spvectorsurv`, stored under a path that VectorNet wipe cannot delete, and that combined interim / panel consumers treat the union as multi-license.

**Acceptance Scenarios**:

1. **Given** SPVECTORSURV is selected as secondary, **When** extract runs, **Then** it writes only to `data/01_raw/vector_spvectorsurv/` and does **not** replace or wipe `data/01_raw/vector/`.
2. **Given** both sources are loaded, **When** rows are inspected, **Then** every row carries a closed `source` value (`vectornet` or `spvectorsurv`) before interim union.
3. **Given** SPVECTORSURV is CC BY-NC 4.0 and VectorNet is CC BY 4.0, **When** combined interim or panel artifacts are published, **Then** they are treated as **multi-license** (commercial redistribution of SPVECTORSURV rows is not allowed).

---

### User Story 3 - Stable loaders and no cross-source false dedup (Priority: P3)

A downstream clean / interim notebook needs shared loaders and a fixed policy that keeps all rows from both extracts (soft-overlap QA only), so Spain densification is not silently dropped by colliding `occurrenceID` namespaces.

**Why this priority**: Publisher `occurrenceID` namespaces differ; treating them as a join key across sources would incorrectly collapse surveillance rows.

**Independent Test**: Call `load_vector_detections()`, `load_spvectorsurv_detections()`, and `load_all_vector_detections()`; combined frame preserves both sources; no cross-source drop at clean time; soft-overlap QA may report `(rounded lat/lon, scientific_name, year, month)` collisions without deleting rows.

**Acceptance Scenarios**:

1. **Given** both raw extracts exist, **When** the combined loader runs, **Then** it returns the union with explicit `source` and does not require the consumer to re-parse DwC-A ZIP layouts.
2. **Given** soft geographic–taxon–month overlaps between sources, **When** clean / interim runs, **Then** no cross-source hard drop occurs; overlaps remain reportable as soft QA only.
3. **Given** another notebook needs raw vectors, **When** it uses the shared loaders, **Then** it receives the published extract contract without re-implementing IPT download or unzip logic.

---

### Edge Cases

- Country derived from `higherGeographyID` prefix (NUTS/GAUL) rather than a dedicated `countryCode` column on VectorNet observations.
- VectorNet observations archive omitting `degreeOfEstablishment`, `occurrenceStatus`, `higherGeography`, and `dynamicProperties` as published columns.
- SPVECTORSURV series still filling through 2026; refresh cadence is publisher-driven; volume is small relative to VectorNet (~2.6k vs ~120k order of magnitude).
- Portal map aggregation showing SPVECTORSURV points alongside VectorNet — rows are **not** inside the VectorNet observations IPT archive.
- Soft overlaps on rounded coordinates + taxon + year/month across sources (QA only; keep both).
- Future admin-unit establishment snapshots (VectorDistributionStatus) and other national portal datasets — candidates only; not part of the occurrence interim table yet.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST ingest **two** occurrence sources for vector detections that feed training: VectorNet observations as **primary**, and SPVECTORSURV as **secondary densifier** ([Source inventory](#source-inventory)).
- **FR-002**: Each source MUST be ingested as a separate IPT DwC-A extract under its own raw path, tagged with a closed `source` value, and later **unioned** in notebook `08` into `data/02_interim/vectors_normalized.parquet` (interim contract owned by [`specs/006`](../006-interim-resolve-normalize/spec.md)).
- **FR-003**: SPVECTORSURV MUST NOT replace VectorNet and MUST NOT be obtained by downloading the VectorNet Data Portal aggregation or a multi-dataset GBIF dump.
- **FR-004**: Access MUST remain free and reproducible via one HTTP GET of each latest IPT ZIP (no GBIF account, no async download queue, no API key for the selected extracts).
- **FR-005**: Primary extract MUST follow [Selected primary source: VectorNet observations](#selected-primary-source-vectornet-observations-dwc-a) (URL, local path, notebook, loader, core fields).
- **FR-006**: Secondary extract MUST follow [Selected secondary source: SPVECTORSURV](#selected-secondary-source-spvectorsurv) (URL, local path separate from VectorNet wipe scope, notebook, loader).
- **FR-007**: Refresh MUST wipe only the target raw directory (preserving `.gitkeep`), download the latest archive, extract it, and write `manifest.json` (fetch time, URL, SHA-256, citation).
- **FR-008**: Downstream stages MUST load via `vector_guard.data.load_vector_detections()`, `load_spvectorsurv_detections()`, and/or `load_all_vector_detections()` without re-implementing IPT fetch/unzip.
- **FR-009**: Cross-source dedup at clean time MUST NOT drop rows; keep all rows from both extracts; soft-overlap QA MAY report `(rounded lat/lon, scientific_name, year, month)` collisions; publisher `occurrenceID` namespaces MUST NOT be treated as a join key across sources.
- **FR-010**: Combined interim / panel artifacts that include SPVECTORSURV MUST be treated as **multi-license** (VectorNet CC BY 4.0 + SPVECTORSURV CC BY-NC 4.0).
- **FR-011**: This feature MUST NOT implement spatial-temporal joins, interim schemas, monthlies, or causal panel grain (owned by [`004`](../004-spatial-temporal-matching/spec.md) / [`006`](../006-interim-resolve-normalize/spec.md) / [`007`](../007-processed-monthlies/spec.md) / [`008`](../008-causal-monthly-panel/spec.md) / [`001-panel-pipeline`](../001-panel-pipeline/spec.md)).
- **FR-012**: This document is the **sole** living canonical owner for vector occurrence source choice, extract paths, licenses, refresh contract, and cross-source dedup policy. Other project docs MUST link here and MUST NOT restate the inventory / field / discard tables.
- **FR-013**: Candidates listed in [Candidates for future additions](#candidates-for-future-additions) and alternatives in [Discarded alternatives](#discarded-alternatives) MUST remain out of the vector interim occurrence table unless a later decision explicitly adds them.

### Key Entities

- **Vector detection row**: One occurrence of a medical/veterinary vector taxon at a place and time, with optional effort / protocol fields and source provenance.
- **Primary source (VectorNet observations)**: Europe / Mediterranean IPT DwC-A under GBIF dataset UUID `4abd984b-122c-44a0-8c92-b37e2f5299b1`; interim `source=vectornet`.
- **Secondary densifier (SPVECTORSURV)**: Spain surveillance IPT DwC-A under GBIF dataset UUID `fc1dd9e3-ff53-4d57-9d8e-e29afbb955b8`; interim `source=spvectorsurv`.
- **Provenance manifest**: Per-extract rebuild metadata (URL, checksum, citation, fetch time) written beside the unpacked DwC-A.
- **Closed source vocabulary**: `vectornet` \| `spvectorsurv` (interim vocabulary ownership shared with [`specs/006`](../006-interim-resolve-normalize/spec.md)).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A rebuild of each extract yields an unpacked DwC-A plus a provenance manifest an auditor can use to verify URL, checksum, and citation.
- **SC-002**: 100% of rows entering the vector interim union carry a closed `source` of `vectornet` or `spvectorsurv`.
- **SC-003**: Primary and secondary raw paths remain distinct so wiping one extract cannot delete the other.
- **SC-004**: Combined loaders return both sources without cross-source hard dedup drops at clean time.
- **SC-005**: Reviewers can confirm Europe-wide primary coverage plus Spain densification intent from published source inventory and licenses without treating the portal aggregation as an ingest path.
- **SC-006**: No separate `specs/01-vector-dataset-selection.md` decision file remains; living pointers resolve to this document for vector sources / extract contract.

## Assumptions

- The dual-source extract path is already implemented; this specification documents that behavior. Code changes are out of scope unless a later command explicitly authorizes them.
- Interim union, resolve ladders, monthlies, causal panel, and notebook DAG ownership remain in specs [`006`](../006-interim-resolve-normalize/spec.md), [`007`](../007-processed-monthlies/spec.md), [`008`](../008-causal-monthly-panel/spec.md), and [`001-panel-pipeline`](../001-panel-pipeline/spec.md).
- Upstream IPT publishers remain account-free for the selected archives; transient outages are operational issues, not schema changes.
- Presence of a vector occurrence is not proof of pathogen presence; pathogen outcomes are owned by [`specs/003`](../003-virus-dataset-selection/spec.md).
- VectorDistributionStatus snapshots and other national portal datasets are deferred candidates, not required extract paths for this feature.

---

## Decision

Use **two** occurrence sources for vector detections that feed training:

1. **Primary:** [VectorNet observations](https://www.gbif.org/dataset/4abd984b-122c-44a0-8c92-b37e2f5299b1) (Europe / Mediterranean, CC BY 4.0).
2. **Secondary densifier:** [SPVECTORSURV](https://www.gbif.org/dataset/fc1dd9e3-ff53-4d57-9d8e-e29afbb955b8) (Spain surveillance, CC BY-NC 4.0).

Both are ingested as separate IPT DwC-A extracts, tagged with a closed `source` value, and **unioned** in notebook `08` into `data/02_interim/vectors_normalized.parquet`. SPVECTORSURV does **not** replace VectorNet and is **not** obtained by downloading the VectorNet Data Portal aggregation.

### Source inventory

| Role | Dataset | License | Local raw path | Extract notebook |
|------|---------|---------|----------------|------------------|
| Primary | VectorNet observations | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `data/01_raw/vector/` | [`01_extract_vectors.ipynb`](../../notebooks/01_sources/01_extract_vectors.ipynb) |
| Secondary | SPVECTORSURV | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | `data/01_raw/vector_spvectorsurv/` | [`01b_extract_spvectorsurv.ipynb`](../../notebooks/01_sources/01b_extract_spvectorsurv.ipynb) |

Interim `source` vocabulary: [`specs/006`](../006-interim-resolve-normalize/spec.md). Training filter / causal panel: [`specs/008`](../008-causal-monthly-panel/spec.md). Storage ladder / notebook DAG: [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md).

## Requirements that drove the choice

Vector Guard needs occurrence-like records that can be joined later to virus detections on space and time:

1. **Taxon / species** identifiable at least to genus or species within the medical and veterinary vector groups of interest.
2. **Geographic location** with reusable keys (coordinates and/or administrative codes) covering **Europe** (Mediterranean basin acceptable).
3. **Detection time** (`eventDate` or equivalent).
4. **Free access** with a **reproducible download** that does not require a logged-in user account when possible.
5. Preference for **surveillance / expert-validated** data over mixed citizen-science dumps.

## Selected primary source: VectorNet observations DwC-A

| Field | Value |
|-------|-------|
| Dataset | [VectorNet observations](https://www.gbif.org/dataset/4abd984b-122c-44a0-8c92-b37e2f5299b1) (ECDC / EFSA) |
| Resource key | `vectornet_historical_data` |
| GBIF dataset UUID | `4abd984b-122c-44a0-8c92-b37e2f5299b1` |
| DOI | [10.15468/f3k8r9](https://doi.org/10.15468/f3k8r9) |
| Latest download URL | `https://www.gbif.se/ipt/archive.do?r=vectornet_historical_data` |
| Format | Darwin Core Archive (DwC-A ZIP) |
| License | [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Local path | `data/01_raw/vector/` (not committed; re-fetched on demand) |
| Interim `source` value | `vectornet` |
| Extract notebook | [`notebooks/01_sources/01_extract_vectors.ipynb`](../../notebooks/01_sources/01_extract_vectors.ipynb) |
| Loader | [`src/vector_guard/data.py`](../../src/vector_guard/data.py) — `load_vector_detections()` |

### What it provides

VectorNet is the joint ECDC / EFSA network database on the presence and distribution of disease vectors across Europe and the Mediterranean basin. The official **VectorNet observations** IPT DwC-A exposes that database as a single occurrence table plus metadata, registered under the VectorNet GBIF publisher (endorsed by GBIF Sweden) and surfaced on the [VectorNet Data Portal](https://www.vectornetdata.org/).

Coverage relevant to this project:

- **Geographic:** Europe and the Mediterranean basin.
- **Temporal:** roughly 1980–mid-2025 (archive metadata; exact span depends on the refresh).
- **Taxonomic groups:** mosquitoes (`Culicidae`), ticks (`Ixodida`), biting midges (`Ceratopogonidae` / `Culicoides`), sandflies (`Phlebotominae`).
- **Volume:** on the order of ~120k occurrence rows in the published archive.

Core fields used (or expected) for modelling and joins:

| Concept | DwC-A / table fields |
|---------|----------------------|
| Identity | `occurrenceID`, `id` |
| Taxon | `scientificName`, `verbatimIdentification`, `identificationRemarks` |
| Place | `decimalLatitude`, `decimalLongitude`, `higherGeographyID` (often NUTS/GAUL), `locationAccordingTo` |
| Time | `eventDate` |
| Effort | `samplingProtocol`, `sampleSizeValue`, `sampleSizeUnit`, `individualCount`, `lifeStage` |
| Provenance | `bibliographicCitation`, `basisOfRecord`, `associatedTaxa` |

Country is typically derived from the `higherGeographyID` prefix (NUTS/GAUL codes) rather than a dedicated `countryCode` column. The observations archive does **not** include `degreeOfEstablishment`, `occurrenceStatus`, `higherGeography`, or `dynamicProperties` as published columns.

Archive layout after extract: `occurrence.txt` (core table), `meta.xml`, `eml.xml`, plus `manifest.json` written by the extract notebook (fetch time, URL, SHA-256, citation).

### Why VectorNet observations was chosen as primary

- **Institutional fit:** Official ECDC / EFSA One Health vector surveillance under the VectorNet GBIF publisher, aligned with European public-health One Health vector surveillance use cases.
- **Schema fit:** Standardized DwC-A with coordinates, administrative geography IDs, and event dates—enough to support country-, NUTS-, or grid-level aggregation later.
- **Access model:** One HTTP GET of the latest ZIP from the GBIF Sweden IPT; **no GBIF account**, no async download queue, no API key.
- **Surveillance semantics:** Includes sampling protocol / effort fields, not only opportunistic presence points.
- **Publisher status:** Live registration on GBIF.org with DOI `10.15468/f3k8r9`, rather than a parallel Training Organization IPT resource.

### How to refresh

Run all cells in [`notebooks/01_sources/01_extract_vectors.ipynb`](../../notebooks/01_sources/01_extract_vectors.ipynb). The notebook wipes `data/01_raw/vector/` (except `.gitkeep`), downloads the latest IPT archive, extracts it, and writes `manifest.json`.

```python
from vector_guard.data import load_vector_detections

df = load_vector_detections()
```

## Selected secondary source: SPVECTORSURV

| Field | Value |
|-------|-------|
| Dataset | [SPVECTORSURV](https://www.gbif.org/dataset/fc1dd9e3-ff53-4d57-9d8e-e29afbb955b8) — *Monitoring competent vectors of Crimea Congo Haemorragic Fever (ticks), West Nile and Rift Valley Fever in Spain (mosquitos)* (Ministerio de Agricultura, Pesca y Alimentación) |
| Resource key | `spvectorsurv` |
| GBIF dataset UUID | `fc1dd9e3-ff53-4d57-9d8e-e29afbb955b8` |
| DOI | [10.15470/fn1bet](https://doi.org/10.15470/fn1bet) |
| Latest download URL | `https://ipt.gbif.es/archive.do?r=spvectorsurv` |
| Format | Darwin Core Archive (DwC-A ZIP), published aligned with VectorNet column conventions |
| License | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| Local path | `data/01_raw/vector_spvectorsurv/` (not committed; re-fetched on demand; **separate** from VectorNet so `01` wipe cannot delete it) |
| Interim `source` value | `spvectorsurv` |
| Extract notebook | [`notebooks/01_sources/01b_extract_spvectorsurv.ipynb`](../../notebooks/01_sources/01b_extract_spvectorsurv.ipynb) |
| Loader | [`src/vector_guard/data.py`](../../src/vector_guard/data.py) — `load_spvectorsurv_detections()` / `load_all_vector_detections()` |

### What it provides

Expert One Health surveillance (EU4Health / EFSA-coordinated) densifying Spanish vector occurrences that are sparse or absent in VectorNet observations (notably western / southern mainland ticks relevant to Crimean–Congo haemorrhagic fever, plus mosquito sampling as published). Rows appear on the VectorNet Data Portal map because the portal **aggregates** national GBIF datasets; they are **not** inside the VectorNet observations IPT archive.

Coverage relevant to this project:

- **Geographic:** Spain (southern mainland via IREC; Balearic Islands via the University of the Balearic Islands; other Spanish sites as published).
- **Temporal:** project window January 2024–December 2026; published archive currently on the order of ~2.6k occurrences (exact span depends on the refresh).
- **Taxonomic groups:** ticks and mosquitoes as present in the published DwC-A (ingest the full occurrence table; do not tick-filter at extract).
- **Volume:** ~2.6k rows (v1.5-scale); small relative to VectorNet but large relative to Spain VectorNet tick coverage.

### Why secondary (not primary)

- Geography is Spain-only; Europe-wide modelling still depends on VectorNet.
- Series is still filling through 2026; refresh cadence is publisher-driven.
- License is **non-commercial** (CC BY-NC 4.0), stricter than VectorNet’s CC BY 4.0. Redistributing SPVECTORSURV rows commercially is not allowed; the combined interim / panel is **multi-license**.

### How to refresh

Run all cells in [`notebooks/01_sources/01b_extract_spvectorsurv.ipynb`](../../notebooks/01_sources/01b_extract_spvectorsurv.ipynb). The notebook wipes only `data/01_raw/vector_spvectorsurv/` (except `.gitkeep`), downloads the latest Spanish IPT archive, extracts it, and writes `manifest.json`.

```python
from vector_guard.data import load_spvectorsurv_detections, load_all_vector_detections

sp = load_spvectorsurv_detections()
all_vectors = load_all_vector_detections()  # VectorNet + SPVECTORSURV with source
```

### Dedup vs VectorNet

No cross-source drop at clean time. Keep all rows from both extracts; QA may report soft overlaps on `(rounded lat/lon, scientific_name, year, month)`. Publisher `occurrenceID` namespaces differ and are not treated as a join key across sources.

## Candidates for future additions

Sources below are **not** part of the vector interim table yet. They may be joined later if geographic or pathogen coverage needs it.

### VectorDistributionStatus (admin-unit establishment snapshots)

- **What:** Expert establishment / presence–absence status by NUTS or GAUL unit, published as versioned DwC-A snapshots (e.g. [VectorDistributionStatus_2026](https://www.gbif.org/dataset/43411a7a-1503-4391-9791-e33801752053)).
- **Why a candidate, not a selected occurrence source:** Useful later as an optional region-level feature join (`occurrenceRemarks` statuses such as Present / Established / Introduced). It is a single-date map product, not a detection time series, and is out of scope for the occurrence table.

### Other VectorNet portal national datasets

- **What:** Additional Member State / project DwC-A datasets shown on [vectornetdata.org](https://www.vectornetdata.org/) alongside VectorNet observations and SPVECTORSURV.
- **Why deferred:** Each needs its own IPT URL, license review, and taxon-map refresh. Do not substitute a GBIF multi-dataset portal dump for selective IPT extracts.

## Discarded alternatives

The options below were considered during early research and **not** selected as the primary vector source (and are not used as the SPVECTORSURV ingest path).

### Legacy VectorNet IPT `vndatabase` (Training Organization)

- **What:** Parallel DwC-A on `ipt.gbif.org` ([`r=vndatabase`](https://ipt.gbif.org/resource?r=vndatabase), UUID `e497586a-1bdf-4f69-90eb-645d615762c8`, ~277k rows) registered under a Training Organization publisher.
- **Why discarded:** Superseded by the official VectorNet observations dataset on GBIF.org. Larger row count but not the live VectorNet publisher registration used by the VectorNet Data Portal; citation metadata still references a flatfile/test-style resource path.

### GBIF SQL Data Cubes / full occurrence dumps

- **What:** GBIF occurrence warehouse queries and [data cubes](https://techdocs.gbif.org/en/data-use/data-cubes) over global occurrences (SQL-style extracts across many datasets).
- **Why discarded:** Asynchronous download jobs typically need **GBIF user credentials**; queues can take minutes; results mix many publishers and citizen-science observations without VectorNet’s surveillance protocols or consistent absence/effort metadata. Too heavy and too noisy for a Europe-focused vector–virus risk pipeline when curated IPT DwC-As already exist.

### VectorNet Data Portal UI and multi-dataset GBIF downloads

- **What:** The [VectorNet data portal](https://www.vectornetdata.org/) browse UI (aggregates VectorNet observations plus national/regional GBIF datasets); ECDC / VectorNet **static distribution map** portals and PNG/PDF map products; one-shot GBIF downloads that OR many portal dataset keys.
- **Why discarded as ingest:** Useful for human inspection and discovery, but a poor reproducible training input (portal search UI, manual export, image or aggregated polygons, or account-gated multi-dataset jobs). Prefer **checksummed per-dataset IPT DwC-A** refreshes: VectorNet observations for the primary table, and the Spanish IPT for SPVECTORSURV as the selected secondary.

### VectorByte (`VecDyn` / `VecTraits`)

- **What:** Vector ecology data ecosystem ([VectorByte](https://www.vectorbyte.org/blog/welcome-to-the-vector-data-ecosystem))—`VecTraits` (trait / experimental data) and `VecDyn` (population / abundance time series).
- **Why discarded as primary source:** `VecTraits` is oriented to laboratory traits (e.g. thermal response), not Europe-wide surveillance occurrences. `VecDyn` coverage is fragmented relative to the unified ECDC/EFSA VectorNet database for EU/Mediterranean administrative geography. May remain useful later as **auxiliary features**, not as the main vector detection table.

## Related files

| Path | Role |
|------|------|
| [`notebooks/01_sources/01_extract_vectors.ipynb`](../../notebooks/01_sources/01_extract_vectors.ipynb) | Primary VectorNet IPT refresh |
| [`notebooks/01_sources/01b_extract_spvectorsurv.ipynb`](../../notebooks/01_sources/01b_extract_spvectorsurv.ipynb) | Secondary SPVECTORSURV IPT refresh |
| [`src/vector_guard/data.py`](../../src/vector_guard/data.py) | `load_vector_detections()`, `load_spvectorsurv_detections()`, `load_all_vector_detections()` |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Paired pathogen extract / taxonomy |
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Join tiers / Path A/B / H3 |
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Interim union + `source` vocabulary |
| [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) | Storage ladder / notebook DAG |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Training filter / causal panel |
