# Feature Specification: Virus Dataset Selection

**Feature Branch**: `003-virus-dataset-selection`

**Created**: 2026-11-25

**Status**: Complete (implemented — multi-source extract, 6 feeds, 26-pathogen taxonomy, unified 19-column TSV)

**Input**: User description: "Document the virus detections multi-source extract as currently implemented using former specs/02-virus-dataset-selection.md as the definition. Do not change code. Clarify: absorb all of that document into this Speckit feature and remove the standalone 02 file so this spec is the single source of truth; do not edit specs/008-causal-monthly-panel or specs/009-causal-panel-eda."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (initial ENA selection); 2026-11 (multi-source expansion implemented) |
| Spec order | After vector dataset selection ([`specs/002`](../002-vector-dataset-selection/spec.md)); before spatial-temporal matching ([`specs/004`](../004-spatial-temporal-matching/spec.md)) |
| Canonical owner | **This document** (`specs/003-virus-dataset-selection/spec.md`) — virus feeds, unified raw schema, pathogen↔vector-group taxonomy |

## Clarifications

### Session 2026-11-25

- Q: Where is the single source of truth for virus dataset selection, feeds, unified schema, and pathogen↔vector-group taxonomy? → A: This Speckit feature (`specs/003-virus-dataset-selection/spec.md`). Absorb every contract detail formerly in `specs/02-virus-dataset-selection.md`, then remove that standalone file.
- Q: Should Speckit features `008-causal-monthly-panel` or `009-causal-panel-eda` be edited as part of this consolidation? → A: No — leave them untouched.
- Q: Must this spec define feed endpoints, candidate comparison, column meanings, dedupe rules, full taxonomy table, tax-id corrections, deferred local-vs-imported work, and related file map (not only high-level FRs)? → A: Yes — full definition lives here so other docs only link.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Unified pathogen detections for VectorNet pairing (Priority: P1)

A data steward needs one reproducible table of virus detections that each carry an identifiable pathogen, a place covering at least Europe (country and preferably region or coordinates), and a detection or collection time, so later stages can join those detections to VectorNet vector activity on space and time.

**Why this priority**: Without a joinable pathogen–place–time extract, Europe-first modelling cannot attach pathogen outcomes to vector presence.

**Independent Test**: Rebuild or reload the unified virus detections extract; an auditor can confirm every retained row has usable place and/or time, a project pathogen name, and a VectorNet-aligned vector group, and that the six intended feeds are represented in provenance.

**Acceptance Scenarios**:

1. **Given** the multi-source extract has been run, **When** the unified detections table is loaded, **Then** each row identifies pathogen, vector group, and at least one of country / admin code / coordinates **or** collection date (after source-specific keep rules).
2. **Given** the extract completes, **When** provenance is inspected, **Then** a manifest (or equivalent) records fetch time, per-source and per-pathogen counts, content checksum, citations, and coordinate-provenance tallies.
3. **Given** VectorNet’s four vector groups (mosquito, tick, biting midge, sandfly), **When** taxonomy tagging is applied, **Then** every target pathogen is mapped to exactly one of those groups.

---

### User Story 2 - Dense enough geolocation for Europe / Med modelling (Priority: P2)

A modelling practitioner needs enough detections with usable coordinates or subnational place so Europe / Mediterranean modelling is not forced almost entirely onto coarse country-only joins.

**Why this priority**: Sequence warehouses alone leave many rows without exact coordinates; complementary feeds and sample backfill are what keep Tier-1 (fine-place) candidates viable.

**Independent Test**: From the unified table, count rows with exact GPS, sample-backfilled coordinates, and no coordinates; confirm sequence, curated sequence, outbreak-point, and admin-unit feeds all contribute, and that outbreak rows remain distinguishable from sequence rows by source.

**Acceptance Scenarios**:

1. **Given** assembled-sequence metadata alone would drop many modern genomic submissions or sparse locations, **When** the extract runs, **Then** it also includes raw-run / sample enrichment, curated sequence enrichment, point outbreak events, and EU/EEA West Nile admin-unit surveillance as complementary feeds—not as a wholesale replacement of the primary sequence warehouse.
2. **Given** a sequence or run row lacks coordinates but a linked sample record has them, **When** sample backfill runs, **Then** coordinates are filled and coordinate provenance records that backfill before keep and merge rules apply.
3. **Given** outbreak / surveillance rows and sequence-backed rows, **When** deduplication runs, **Then** outbreak rows are **not** collapsed into sequence-accession groups and remain separate detection rows.

---

### User Story 3 - Stable taxonomy and reload contract (Priority: P3)

A downstream notebook or pipeline needs a fixed pathogen vocabulary (26 targets with verified taxonomy identifiers), a stable unified column contract, and a single loader entry point so cleaning and panel stages do not re-derive feed-specific schemas.

**Why this priority**: Drift in pathogen names or column shapes breaks spatial-temporal matching and panel contracts owned elsewhere.

**Independent Test**: Load detections via the project virus loader; column set matches the published unified raw schema; pathogen count and names match the locked taxonomy map; dual tax-id sets (current + legacy) remain available for sequence vs curated recall.

**Acceptance Scenarios**:

1. **Given** the locked taxonomy map, **When** sequence/run queries and pathogen tagging run, **Then** the same 26 canonical pathogen names and vector-group assignments drive all feeds (outbreak rows use the same names even when no taxonomy id is present).
2. **Given** overlapping sequence-backed records across feeds, **When** INSDC-style merge runs, **Then** rows collapse by accession (else sample accession + pathogen), keeping the richest non-null place/time/host metadata and a deterministic primary source preference.
3. **Given** another notebook needs the raw extract, **When** it uses the shared loader, **Then** it receives the unified table without re-implementing per-feed parsers.

---

### Edge Cases

- Sequence rows missing both country and collection date on the flatfile (may still be rescued via sample backfill or complementary feeds).
- Accessions present in more than one sequence-backed feed (merge; prefer richest coordinates and place strings).
- Outbreak events with diagnosis denied (excluded for the veterinary outbreak feed).
- Pathogen detections with place but no time, or time but only coarse place (retained if keep filter is satisfied; later join tiers decide usability).
- Free-text “imported from …” place strings (treated as place text at extract time; local-vs-imported classification is out of scope for this feature).
- Taxa where early draft taxonomy ids were wrong or obsolete (live-verified current ids + legacy ids for curated recall).
- Sparse VectorNet `dynamicProperties` pathogen strings (not part of this extract; optional later validation only).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST produce a single unified virus detections table at `data/01_raw/virus/virus_detections.tsv`, with an explicit `source` on every row and companion `manifest.json` (fetch time, per-source and per-pathogen counts, SHA-256, citations, `coord_source_counts`).
- **FR-002**: The extract MUST combine the six feeds defined in [Feed definitions (implemented)](#feed-definitions-implemented), including endpoints and query parameters listed there.
- **FR-003**: Access MUST remain free and reproducible via programmatic download (no required logged-in browser export for the implemented feeds).
- **FR-004**: Every retained row MUST carry canonical `pathogen_name` and `vector_group` from the project taxonomy (`mosquito` \| `tick` \| `biting_midge` \| `sandfly`).
- **FR-005**: The locked taxonomy MUST cover **26** pathogens with live-verified taxonomy identifiers for sequence queries, plus legacy identifiers where needed for curated lineage recall ([Target virus taxonomy](#target-virus-taxonomy)); outbreak rows MUST use the same pathogen vocabulary even without a taxonomy id.
- **FR-006**: The unified raw schema MUST be exactly the columns in [Canonical columns (`VIRUS_RAW_COLUMNS`)](#canonical-columns-virus_raw_columns).
- **FR-007**: Coordinate provenance at extract time MUST be one of `exact_gps`, `sample_backfill`, or `none`. Centroid promotion and H3 assignment MUST NOT occur in this extract (owned by [`specs/004`](../004-spatial-temporal-matching/spec.md) / [`specs/006`](../006-interim-resolve-normalize/spec.md)).
- **FR-008**: For sequence-backed sources, dedupe MUST follow [Deduplication rules](#deduplication-rules-implemented) (accession, else sample accession + pathogen; richest metadata; source priority).
- **FR-009**: Outbreak / surveillance sources MUST NOT collapse into sequence-accession groups; they MUST key by native event id when published, else by `(source, pathogen_name, nuts_id | lat/lon, collection_date)`.
- **FR-010**: Sample coordinate/date backfill MUST run before the keep filter; the keep filter MUST retain rows with usable place and/or time after source-specific parsing.
- **FR-011**: Stable `record_id` values MUST be `{source}:{native_id}` within the unified extract.
- **FR-012**: Downstream stages MUST load the unified table via `vector_guard.data.load_virus_detections()` without re-parsing individual feeds. Shared schema/dedupe helpers live in `vector_guard.virus_extract` (`VIRUS_RAW_COLUMNS`, normalize / dedupe).
- **FR-013**: This feature MUST NOT implement spatial-temporal joins, clinical diagnosis, exact introduction-date prediction, or systematic local-vs-imported acquisition classification (deferred; see [Candidates for future additions](#candidates-for-future-additions)).
- **FR-014**: This document is the **sole** living canonical owner for virus feed choice, taxonomy, unified raw schema, and dedupe rules. Other project docs MUST link here and MUST NOT restate the contract tables. Speckit features `008-causal-monthly-panel` and `009-causal-panel-eda` are out of scope for edits driven by this consolidation.
- **FR-015**: Extract rebuild MUST follow the steps in [Extract implementation](#extract-implementation) (wipe raw virus dir preserving `.gitkeep`, fetch six feeds, normalize, dedupe, write TSV + manifest, smoke-check loader).

### Key Entities

- **Virus detection row**: One observation of a pathogen at a place and/or time, with source provenance, optional sequence/sample/study accessions, optional coordinates, and host text.
- **Feed / source**: One of the six programmatic inputs contributing rows to the unified table (`ena_sequence`, `ena_read_run`, `bvbrc`, `pathoplexus`, `empres_i`, `ecdc_atlas`).
- **Pathogen↔vector-group target**: One of 26 locked pathogens with taxonomy id sets and a VectorNet vector group (`VIRUS_VECTOR_TAXON_MAP` in code).
- **Coordinate provenance**: Whether lat/lon came from the native record, sample backfill, or is absent at extract time.
- **Provenance manifest**: Rebuild metadata (counts, checksum, citations, coordinate tallies) accompanying the unified table.
- **Paired vector source (dependency)**: VectorNet vector dataset (decision in [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md)); join design is out of scope here.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A rebuild of the extract yields one unified detections table plus a provenance manifest that an auditor can use to verify per-source and per-pathogen row counts.
- **SC-002**: 100% of retained rows use one of the 26 locked pathogen names and one of the four VectorNet vector groups.
- **SC-003**: All six intended feeds appear in source provenance when upstream services respond successfully; sequence-backed overlaps merge without inventing coordinates.
- **SC-004**: Outbreak and admin-surveillance detections remain countable separately from sequence-backed detections after dedupe.
- **SC-005**: A second consumer can load the same unified table via the shared project loader and obtain the published column contract without feed-specific parsing.
- **SC-006**: Reviewers can confirm Europe-first coverage intent (Europe-strong sequences plus Europe/Med outbreak and NUTS3 densification) from published counts without requiring a US-only clinical network as a required feed.
- **SC-007**: No separate `specs/02-virus-dataset-selection.md` decision file remains; pointers outside Speckit features `001` and `002` resolve to this document for virus feeds / taxonomy / raw schema.

## Assumptions

- The multi-source extract is already implemented; this specification documents that behavior. Code changes are out of scope unless a later command explicitly authorizes them.
- VectorNet remains the paired vector dataset; spatial-temporal matching, cleaning (including `host` → `host_group`), and panel construction are owned by specs [`004`](../004-spatial-temporal-matching/spec.md), [`006`](../006-interim-resolve-normalize/spec.md), [`001-panel-pipeline`](../001-panel-pipeline/spec.md), and [`008`](../008-causal-monthly-panel/spec.md).
- Upstream public APIs remain account-free for the implemented feeds; transient upstream outages are operational issues, not schema changes.
- “Presence in feeds” is not proof of pathogen absence elsewhere; labels built later remain presence-only.
- Local-vs-imported acquisition typing and VectorNet embedded pathogen strings are deferred and out of scope for the v1 extract.
- NCBI Virus / Datasets, VectorByte, and ArboNET are not required extract paths for this feature.

---

## Decision

Use a **multi-source programmatic virus detection strategy** written into a single unified table under `data/01_raw/virus/`. The feeds combine INSDC sequence metadata (via ENA Portal + curated portals) with European / Mediterranean outbreak and surveillance tables so that pathogen + place + time coverage is dense enough for VectorNet joins.

| Field | Value |
|-------|-------|
| Primary sequence warehouse | [ENA Portal API](https://www.ebi.ac.uk/ena/portal/api/) (INSDC: ENA + GenBank + DDBJ) |
| ENA search endpoint | `https://www.ebi.ac.uk/ena/portal/api/search` |
| ENA result types | `result=sequence`, `result=read_run`, and `result=sample` (coordinate / date backfill) |
| Curated sequence enrichment | [BV-BRC Genome REST API](https://www.bv-brc.org/api/genome/); [Pathoplexus LAPIS](https://pathoplexus.org/) |
| Outbreak / admin surveillance | FAO EMPRES-i BigQuery CSV; ECDC WNV weekly/monthly NUTS3 reports |
| Format | Unified TSV metadata extract (`virus_detections.tsv`) |
| Local path | `data/01_raw/virus/` (not committed; re-fetched on demand) |
| Extract notebook | [`notebooks/01_sources/03_extract_viruses.ipynb`](../../notebooks/01_sources/03_extract_viruses.ipynb) |
| Loader / helpers | [`src/vector_guard/data.py`](../../src/vector_guard/data.py) — `load_virus_detections()`, `VIRUS_VECTOR_TAXON_MAP`; [`src/vector_guard/virus_extract.py`](../../src/vector_guard/virus_extract.py) — `VIRUS_RAW_COLUMNS`, normalize / dedupe |
| Inspect notebook | [`notebooks/01_sources/04_inspect_viruses.ipynb`](../../notebooks/01_sources/04_inspect_viruses.ipynb) |

**Why multi-source (not replace ENA):** ENA `result=sequence` alone yields many rows but sparse exact coordinates and drops sequences that lack both `country` and `collection_date` on the sequence flatfile. Read runs, BioSamples, curated INSDC portals, and outbreak feeds densify **geolocation** and add non-sequenced Europe detections without abandoning a free, reproducible download path.

## Requirements that drove the choice

Virus records must be joinable later to VectorNet on space and time (join design is specified in [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md)):

1. **Pathogen** identifiable by taxon (NCBI taxonomy ID and/or scientific name).
2. **Geographic location** covering at least **Europe**, optionally worldwide, with country and preferably region and/or coordinates.
3. **Detection / collection time** (`collection_date` or equivalent).
4. **Free access** with a **reproducible programmatic download** (prefer no logged-in user or manual browser export).
5. Alignment with VectorNet’s four vector groups (mosquito, tick, biting midge, sandfly), not a single US-only clinical network.
6. Preference for **lab-backed detections** (sequence / isolate metadata), with official outbreak / admin surveillance allowed as a complementary geolocalized feed when sequences are sparse.
7. Enough **Tier 1 (H3)** candidates after cleaning that Europe/Med modelling is not forced almost entirely to country Tier 2 (see coordinate and subnational rules in specs [`004`](../004-spatial-temporal-matching/spec.md) / [`006`](../006-interim-resolve-normalize/spec.md)).

## Candidate comparison

| Candidate | Geography | Access | Geo + time fields | Role in Vector Guard |
|-----------|-----------|--------|-------------------|----------------------|
| **ENA / INSDC `sequence` + `read_run` + `sample`** | Europe + worldwide | Free HTTP API, no account | `country`, `location` / lat–lon, BioSample checklist coords, `collection_date`, `host`, `tax_id` | **Core INSDC warehouse** (assembled seq + runs + sample backfill) |
| **BV-BRC Genome API** | Europe + worldwide | Free REST API | Curated / text-mined lat–lon, geographic location, collection year | **INSDC enrichment** for missing coords / place strings |
| **Pathoplexus (LAPIS)** | Europe + worldwide | Free LAPIS CSV/JSON API | Country, division (admin1), location, date, host for listed arboviruses | **Curated arbovirus feed**; merge by INSDC accession where present |
| **FAO EMPRES-i** | Global (strong Europe/Med vet coverage) | Programmatic BigQuery CSV API | Point lat–lon + observation / reporting dates for zoonotic & veterinary arboviruses | **Outbreak point detections** (non-sequence Tier 1 densifier) |
| **ECDC seasonal WNV NUTS3 reports** | EU/EEA (NUTS / GAUL) | Free HTML-embedded base64 CSV downloads | Aggregate cases by NUTS3/GAUL and period | **Admin-unit Europe labels** aligned with VectorNet `higherGeographyID` |
| NCBI Virus / Datasets | Europe + worldwide | Free; CLI or Datasets REST API | Country / region / date / host | Overlaps INSDC; **not** a required extract path (ENA + BV-BRC cover the need) |
| VectorByte (`VecDyn` / `VecTraits`) | Global, uneven | Free / open ecosystem | Vector traits and dynamics | Auxiliary ecology features only |
| ArboNET (US CDC) | Primarily United States | Public maps / reports | Human, animal, mosquito arbovirus surveillance | Discarded for Europe-first VectorNet pairing |

### Feed definitions (implemented)

#### 1. ENA Portal — `result=sequence` (assembled INSDC)

- **What:** EMBL-EBI European Nucleotide Archive Portal search over assembled sequence records (ENA + GenBank + DDBJ).
- **Endpoint:** `https://www.ebi.ac.uk/ena/portal/api/search` (`result=sequence`, `tax_tree(<tax_id>)`).
- **Role:** Baseline pathogen + country + date table for all taxa in [Target virus taxonomy](#target-virus-taxonomy).
- **License / terms:** [EMBL-EBI Terms of Use](https://www.ebi.ac.uk/about/terms-of-use/) (public open data; no account required).
- **Status:** Implemented (`source=ena_sequence`).

#### 2. ENA Portal — `result=read_run` + `result=sample`

- **What:** Raw sequencing runs (SRA/ENA) and BioSample metadata for the same `tax_tree(...)` targets.
- **Endpoint:** same Portal search URL (`result=read_run`; batched `POST` `includeAccessions` for `result=sample`).
- **Role:** Capture modern genomic-surveillance submissions that never land as assembled `sequence` records; use BioSample checklist fields to supply `lat`/`lon` and `collection_date`, and **backfill** missing coordinates onto sequence / run rows via `sample_accession` (`coord_source=sample_backfill`).
- **Status:** Implemented (`source=ena_read_run` + sample backfill onto both ENA sources).

#### 3. BV-BRC Genome REST API

- **What:** [BV-BRC](https://www.bv-brc.org/) curated viral genome metadata.
- **Endpoint:** `https://www.bv-brc.org/api/genome/` (`Accept: text/tsv`, `in(taxon_lineage_ids,(...))`, `limit(25000, offset)`).
- **Role:** Enrichment of lat/lon and place strings via curated / text-mined fields; merge by normalized INSDC accession (and sample accession when present).
- **Status:** Implemented (`source=bvbrc`).

#### 4. Pathoplexus (LAPIS)

- **What:** Open pathogen sequence sharing platform with per-organism LAPIS TSV APIs.
- **Endpoint:** `https://lapis.pathoplexus.org/{slug}/sample/details?dataFormat=tsv` for `west-nile`, `dengue`, `chikungunya`, `zika`, `cchf`, `yellow-fever`.
- **Role:** Curated arbovirus metadata with standardized country / admin1 / location / date; merge by INSDC accession when available.
- **Status:** Implemented (`source=pathoplexus`) for the listed organisms.

#### 5. FAO EMPRES-i+ BigQuery CSV

- **What:** Point-level veterinary and zoonotic outbreak events.
- **Endpoint:** `https://api.data.apps.fao.org/api/v2/bigquery` with FAO `animal-major-disease-parameterized-query.sql` (no authentication).
- **Diseases queried:** West Nile Fever, Bluetongue, Rift Valley fever, Schmallenberg, African horse sickness, Japanese Encephalitis (`2000-01-01` → current date); exclude `diagnosis_status == "Denied"`.
- **Role:** Geolocalized **non-sequence** detections that densify Tier 1 GPS.
- **Status:** Implemented (`source=empres_i`).

#### 6. ECDC seasonal WNV NUTS3 reports

- **What:** EU/EEA West Nile virus seasonal surveillance at NUTS3 / GAUL with onset dates and human / equid / bird case flags.
- **Endpoints:** `https://wnv-weekly.ecdc.europa.eu/` and `https://wnv-monthly.ecdc.europa.eu/` (embedded `data:text/csv;base64,...` tables). Note: `atlas.ecdc.europa.eu` has no public API and is **not** used.
- **Role:** Admin-unit Europe labels aligned with VectorNet `higherGeographyID` (`nuts_id`).
- **Status:** Implemented (`source=ecdc_atlas`; West Nile virus only for this feed).

### Discarded or non-required as extract paths

#### NCBI Virus / GenBank (Datasets API)

- **Why not a required feed:** Same underlying INSDC sequences as ENA for many records; more CLI / multi-step friction than ENA Portal + BV-BRC enrichment. May remain a conceptual cross-check only.

#### VectorByte (`VecDyn` / `VecTraits`)

- **Why not a virus detection feed:** Trait and population dynamics ecosystem, not a systematic pathogen + place + time occurrence table. Auxiliary ecology features only (same conclusion as in the vector dataset spec).

#### ArboNET (US CDC)

- **Why discarded:** Geography is primarily the United States; poor overlap with European VectorNet space.

## Selection rationale (summary)

1. **Access:** Prefer free, account-free, reproducible HTTP/API or checksummed bulk extracts.
2. **Coverage:** Europe-strong + worldwide sequences, plus Europe/Med outbreak and NUTS3 densification.
3. **Schema:** One unified `data/01_raw/virus/virus_detections.tsv` shape with an explicit `source` column.
4. **Taxon breadth:** One `VIRUS_VECTOR_TAXON_MAP` drives sequence/run queries and pathogen tagging across feeds.
5. **Geo density:** Multi-source + sample backfill + curated coords address the sparse ENA `location` field without inventing street-level precision at extract time (centroid promotion is specified in specs [`004`](../004-spatial-temporal-matching/spec.md) / [`006`](../006-interim-resolve-normalize/spec.md)).
6. **Do not replace ENA wholesale:** Secondary portals overlap INSDC; outbreak feeds complement rather than substitute sequence detections.

## Unified raw schema and deduplication

Output of the extract: `data/01_raw/virus/virus_detections.tsv` plus `manifest.json` (fetch time, per-source and per-pathogen counts, SHA-256, citations, `coord_source_counts`).

### Canonical columns (`VIRUS_RAW_COLUMNS`)

| Column | Meaning |
|--------|---------|
| `record_id` | Stable unique id within the unified extract (`{source}:{native_id}`) |
| `source` | One of `ena_sequence`, `ena_read_run`, `bvbrc`, `pathoplexus`, `empres_i`, `ecdc_atlas` |
| `accession` | INSDC sequence / genome accession when applicable; empty for pure outbreak rows |
| `sample_accession` | BioSample / sample accession when known |
| `study_accession` | Study / project accession when known |
| `pathogen_name` | Canonical name from [Target virus taxonomy](#target-virus-taxonomy) |
| `vector_group` | `mosquito` \| `tick` \| `biting_midge` \| `sandfly` |
| `query_tax_id` | Tax ID used in the query (when applicable) |
| `scientific_name` | Source scientific / organism name |
| `tax_id` | NCBI tax ID when available |
| `country` | Country token or ENA-style `Country: region, locality` string |
| `subnational_region` | Parsed admin1/admin2 / division / locality string when available |
| `nuts_id` | NUTS or GAUL-style code when available (ECDC / aligned feeds) |
| `lat` | Decimal latitude when known at extract time |
| `lon` | Decimal longitude when known at extract time |
| `coord_source` | `exact_gps` \| `sample_backfill` \| `none` (centroid promotion happens in cleaning, not here) |
| `collection_date` | Collection / observation / reporting date string as published |
| `host` | Host organism when available (free text; interim cleaning adds closed `host_group` — alias table [`specs/005`](../005-reference-external-data/spec.md); classify ladder [`specs/006`](../006-interim-resolve-normalize/spec.md)) |
| `isolation_source` | Isolation / specimen source when available (kept on raw extract; used as classify fallback in `09_clean_viruses`, then dropped from interim) |

### Deduplication rules (implemented)

**INSDC-backed sources** (`ena_sequence`, `ena_read_run`, `bvbrc`, `pathoplexus`):

1. Normalize accession strings (trim; consistent case) and group by `accession` when present.
2. Else group by `sample_accession` when present (especially for runs / samples without a sequence accession), keyed with pathogen when multi-virus.
3. Within a group, **merge to the richest non-null metadata**: prefer non-null `lat`/`lon`, then `subnational_region`, then `collection_date`, then `host` / `isolation_source`. Prefer `coord_source=exact_gps` over `sample_backfill` over `none`.
4. Retain a deterministic primary `source` for the merged row (prefer `ena_sequence` when a sequence accession exists; else `ena_read_run`; else `bvbrc` / `pathoplexus` in that order unless another source alone provides coordinates).

**Outbreak / surveillance sources** (`empres_i`, `ecdc_atlas`):

1. Do **not** collapse into INSDC accession groups.
2. Key by native outbreak / event id when published; else by `(source, pathogen_name, nuts_id | lat/lon, collection_date)`.
3. Keep them as separate detection rows so sequence bias and clinical/outbreak reporting remain distinguishable via `source`.

**Keep filter (all sources):** retain rows with usable place and/or time after source-specific parsing (non-empty `country` / `nuts_id` / `(lat,lon)` **or** `collection_date`), with ENA sample backfill applied **before** the keep filter, then apply the merge rules above.

## Target virus taxonomy

Each target taxon is mapped to a VectorNet vector group so features can relate mosquito / tick / midge / sandfly presence to the matching pathogens. NCBI Taxonomy IDs were **live-verified** against ENA Portal `tax_tree(...)` counts (2026-11). Prefer ICTV binomial species nodes in `tax_ids` (supersets of legacy common-name IDs); keep `legacy_tax_ids` for BV-BRC lineage recall.

Authoritative code: [`src/vector_guard/data.py`](../../src/vector_guard/data.py) `VIRUS_VECTOR_TAXON_MAP` (**26** pathogens).

### Implemented taxonomy (verified tax IDs)

| Pathogen (canonical name) | `tax_ids` (ENA / ICTV) | `legacy_tax_ids` | Vector group |
|---------------------------|------------------------|------------------|--------------|
| West Nile virus | `3048448` | `11082` | mosquito |
| Usutu virus | `3048443` | `64286` | mosquito |
| Dengue virus | `3052464` | `12637` | mosquito |
| Chikungunya virus | `3426298` | `37124` | mosquito |
| Zika virus | `3048459` | `64320` | mosquito |
| Sindbis virus | `3426318` | `11034` | mosquito |
| Rift Valley fever virus | `3052676` | `11588` | mosquito |
| Batai orthobunyavirus | `3052371` | `80942` | mosquito |
| Tahyna / California encephalitis orthobunyavirus | `3052445`, `35305`, `178787` | `45270` | mosquito |
| Inkoo orthobunyavirus | `45269` | — | mosquito |
| Japanese encephalitis virus | `3048158` | `11072` | mosquito |
| Yellow fever virus | `3046277` | `11089` | mosquito |
| Tick-borne encephalitis virus | `3052465` | `11084` | tick |
| Crimean-Congo hemorrhagic fever virus | `3052518` | — | tick |
| Louping ill virus | `3048184` | `11086` | tick |
| Omsk hemorrhagic fever virus | `3048233` | `12542` | tick |
| Thogoto / Bourbon thogotovirus | `11569`, `2956523` | `1618189` | tick |
| Jingmen tick virus | `1172985` | — | tick |
| Alongshan virus | `2269360` | — | tick |
| Bluetongue virus | `3431240` | `40051` | biting_midge |
| Schmallenberg virus | `3052437` | `1133363` | biting_midge |
| Epizootic hemorrhagic disease virus | `40054` | — | biting_midge |
| African horse sickness virus | `40050` | — | biting_midge |
| Akabane orthobunyavirus | `1933178` | `70566` | biting_midge |
| Sandfly fever Naples phlebovirus / Toscana virus | `3052686`, `3052666`, `1933189` | `11590`, `206160` | sandfly |
| Phlebovirus (Mediterranean sandfly fever complex) | `3052681`, `3052661`, `3052675`, `904668` | `28292` | sandfly |

### Tax ID corrections vs early indicative IDs

Early draft IDs pointed at wrong or obsolete taxa; the live-verified replacements are:

| Pathogen | Indicative (wrong / obsolete) | Verified |
|----------|-------------------------------|----------|
| Thogoto / Bourbon | `11320` (Influenza A, ~1.69M seq) | `11569`, `2956523` (+ legacy Bourbon `1618189`) |
| Batai | `11574` (Germiston) | `3052371` (+ legacy `80942`) |
| Tahyna | `11577` (La Crosse) | `3052445` (+ California complex) |
| Omsk | `11083` (Powassan) | `3048233` (+ legacy `12542`) |
| EHDV | `40050` (African horse sickness) | `40054` (EHDV); AHSV kept as `40050` |
| Akabane | `11572` (genus-level) | `1933178` (+ legacy `70566`) |
| Mediterranean phlebovirus broaden | `11584` (genus; includes mosquito-borne RVFV) | species-level Sicilian / Massilia / Punique / Granada IDs |

Keep tagging outbreak rows (`empres_i`, `ecdc_atlas`) with the same `pathogen_name` / `vector_group` vocabulary even when no NCBI tax ID is present on the source row.

### Extract implementation

[`notebooks/01_sources/03_extract_viruses.ipynb`](../../notebooks/01_sources/03_extract_viruses.ipynb):

1. Wipe `data/01_raw/virus/` (preserve `.gitkeep`).
2. Fetch all six feeds; normalize into `VIRUS_RAW_COLUMNS`.
3. Apply INSDC + outbreak dedupe; assign stable `record_id`.
4. Write `virus_detections.tsv` + `manifest.json` (per-source / per-pathogen counts, citations, `coord_source_counts`).
5. Smoke-check via `load_virus_detections`.

Load in other notebooks:

```python
from vector_guard.data import load_virus_detections

df = load_virus_detections()
```

Cleaning, ISO-2, subnational centroid → H3, virus `host` → `host_group`, monthlies, and causal monthly panel remain owned by specs [`004`](../004-spatial-temporal-matching/spec.md), [`006`](../006-interim-resolve-normalize/spec.md), [`007`](../007-processed-monthlies/spec.md), [`008`](../008-causal-monthly-panel/spec.md), and ladder/DAG [`001-panel-pipeline`](../001-panel-pipeline/spec.md) (`06b_reference_host_groups`, `09_clean_viruses`, `09d_aggregate_virus_monthly`, `12_merge_causal_monthly_panel`).

**Interim host classification:** raw `host` and `isolation_source` stay in `VIRUS_RAW_COLUMNS` unchanged. Alias table `host_groups.csv` is owned by [`specs/005`](../005-reference-external-data/spec.md); classify ladder / interim write is locked in [`specs/006`](../006-interim-resolve-normalize/spec.md). Notebook `09` writes closed `host_group` on `viruses_normalized.parquet` (alias table from `06b` + global vector genus rules + `isolation_source` fallback when `host` is unresolved) and drops `isolation_source` from interim. The causal panel consumes `host_group` via `virus_monthly`.

### Auxiliary signal from VectorNet

VectorNet’s `dynamicProperties` column sometimes embeds pathogen strings (e.g. `{"pathogen": "West Nile virus"}`). Those sparse rows are **not** part of the multi-source virus extract; they may be used later as an optional validation / enrichment signal during EDA or matching.

## Candidates for future additions

### Local (autochthonous) vs imported acquisition

- **What:** Structured distinction between detections that imply a **local transmission cycle** (infection acquired in place via competent vectors) and **imported / travel-related** cases (infection acquired elsewhere; illness observed after travel).
- **Why it matters:** Imported cases at a location do not mean the vector–virus cycle is established there. Treating them as positive labels can inflate suitability / outbreak-risk targets.
- **What exists today:** No `acquisition_type` (or equivalent) in `VIRUS_RAW_COLUMNS`. A few ENA free-text place strings mention import (e.g. `imported from Brazil` under Portugal); cleaning currently treats those as unmatched region names, not epidemiology labels. ECDC WNV rows are case counts by unit/host, not classified as local vs travel.
- **Possible later approaches (incomplete coverage expected):** parse ENA “imported from …” free text into e.g. `acquisition_type` + optional origin; prefer surveillance feeds that publish autochthonous vs imported classification; optional host-based heuristics. Do not expect full coverage from INSDC sequence metadata alone.
- **Status:** Deferred — tracked as **Later** in [`ROADMAP.md`](../../ROADMAP.md) § Data foundation. Not required for the current multi-source extract.

## Out of scope for this decision

- Spatial-temporal join implementation and subnational centroid promotion (design in [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) and [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md))
- Clinical diagnosis or exact introduction-date prediction
- Systematic local-vs-imported case classification in the v1 extract (deferred; see [Candidates for future additions](#candidates-for-future-additions))
- Edits to Speckit features [`008-causal-monthly-panel`](../008-causal-monthly-panel/) or [`009-causal-panel-eda`](../009-causal-panel-eda/) as part of consolidating this SSoT

## Related project files

| Path | Role |
|------|------|
| [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md) | Paired vector source (VectorNet) |
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Join design (H3 + country; subnational Tier 1 path) |
| [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) | Committed `data/external/` reference tables (incl. pathogen mirror CSV, host aliases) |
| [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) | Storage ladder / notebook DAG / pipeline orchestration |
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Virus clean/resolve (incl. `host` → `host_group` ladder) |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Framed causal monthly modelling panel |
| [`README.md`](../../README.md) | Published virus data table and refresh steps |
| [`ROADMAP.md`](../../ROADMAP.md) | Build status for multi-source extract / taxonomy |
| [`notebooks/01_sources/03_extract_viruses.ipynb`](../../notebooks/01_sources/03_extract_viruses.ipynb) | Multi-source virus extract |
| [`notebooks/01_sources/04_inspect_viruses.ipynb`](../../notebooks/01_sources/04_inspect_viruses.ipynb) | Virus source inspect (per-source, coord_source, NUTS3) |
| [`notebooks/01_sources/06b_reference_host_groups.ipynb`](../../notebooks/01_sources/06b_reference_host_groups.ipynb) | Host alias → `host_groups.csv` |
| [`src/vector_guard/data.py`](../../src/vector_guard/data.py) | `VIRUS_VECTOR_TAXON_MAP`, `load_virus_detections()` |
| [`src/vector_guard/virus_extract.py`](../../src/vector_guard/virus_extract.py) | Unified schema + dedupe helpers |
