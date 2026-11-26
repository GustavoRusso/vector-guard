# Feature Specification: Interim Resolve & Normalize

**Feature Branch**: `006-interim-resolve-normalize`

**Created**: 2026-11-25

**Status**: Complete (implemented — notebooks `08_clean_vectors` / `09_clean_viruses` + `vector_guard.resolve` / virus date parsers; contracts absorbed from interim-resolve sections of flat `specs/04-reference-data-and-panel-pipeline.md`)

**Input**: User description: "Documentation-only extract for a Speckit-only layout: create a Speckit feature whose spec.md is the single source of truth for interim resolve & normalize — how virus and vector detections are cleaned onto join keys and written to interim normalized tables — as already implemented and documented in specs/04-reference-data-and-panel-pipeline.md. Do not change implementation. Absorb the interim-resolve contract from specs/04 into this new feature spec. Do not leave dual owners for the absorbed sections."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (resolve ladders + interim vectors); 2026-11 (Path B lookup parity + virus spelling aliases); 2026-11 (virus ENA / ISO-week date parsing); 2026-11 (virus `host` → `host_group`); 2026-11 (SPVECTORSURV secondary vector source → interim `source`) |
| Spec order | After spatial-temporal matching strategy and `data/external/` reference contracts; before processed monthlies / causal panel |
| Depends on | [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) (join principles + `H3_RESOLUTION`), [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) (`data/external/` lookups), [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) |
| Canonical owner | **This document** (`specs/006-interim-resolve-normalize/spec.md`) — how virus and vector detections are cleaned onto join keys and written to interim normalized tables (resolve ladders, Path B / date locks, host_group classify, notebooks `08` / `09` contracts) |
| Out of ownership | Join strategy / Path A/B / tiers / A3 / temporal grain **principles** / H3 resolution decision → [`specs/004`](../004-spatial-temporal-matching/spec.md); committed `data/external/` columns / generation / commit policy → [`specs/005`](../005-reference-external-data/spec.md); vector / virus **raw extract** source selection → [`specs/002`](../002-vector-dataset-selection/spec.md), [`specs/003`](../003-virus-dataset-selection/spec.md); **processed** monthlies (`08d` / `09d`) → [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md); full `01`–`12` DAG / storage ladder → [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md); framed causal monthly grain / TIME-F / host-class labels → [`specs/008`](../008-causal-monthly-panel/spec.md); EDA / features / modeling stages |

## Clarifications

### Session 2026-11-25

- Q: Where is the single source of truth for interim resolve & normalize (08/09 contracts + resolve ladders + host_group classify + Path B/date locks)? → A: This Speckit feature. Absorb every interim-resolve contract detail listed under In scope from former flat `specs/04`; living pointers treat this document as owner.
- Q: Must notebooks, code, or data files change? → A: No — documentation-only absorb; as-built behaviour stays locked.
- Q: Should `specs/04` be thinned in this specify pass? → A: Not required at specify time. **Done (2026-11-25 follow-up):** absorbed interim sections pointer-thinned (no dual definition). **Done (2026-11-25):** monthlies extracted to [`specs/007`](../007-processed-monthlies/spec.md). **Done (2026-11-26):** residual ladder / DAG extracted to [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md); flat `04` deleted.
- Q: Who owns H3 resolution selection vs assignment? → A: Selection / locked constant → [`specs/004`](../004-spatial-temporal-matching/spec.md); notebook `07` is a consumer/prerequisite of that decision only. This feature owns assigning `h3_cell` from resolved `(lat, lon)` at the locked `H3_RESOLUTION` during clean.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Place detections on joinable country / place / time keys (Priority: P1)

A data steward needs every usable virus and vector detection cleaned onto `country_iso2`, optional `(lat, lon)` → `h3_cell`, and `year` × `month` so downstream monthlies and panels share stable join keys without inventing ISO codes, centroids, or bare-year months.

**Why this priority**: Without a locked implementer resolve ladder, Path A/B principles in [`specs/004`](../004-spatial-temporal-matching/spec.md) cannot be applied consistently across VectorNet, SPVECTORSURV, and multi-source viruses.

**Independent Test**: Rebuild interim tables from raw + `data/external/` lookups; count rows by `geo_precision` and missing `year`/`month`; confirm unmatched virus regions land on a rebuildable unmatched list rather than invented centroids.

**Acceptance Scenarios**:

1. **Given** a vector row with published `countryCode` (or derivable `higherGeographyID`) and a virus country token, **When** country resolve runs against `countries.csv`, **Then** both sides receive a validated `country_iso2` when curated, and unmapped values are flagged / excluded from modelling keys (no invented ISO codes).
2. **Given** exact GPS, or a resolvable subnational / NUTS key, or neither, **When** the coordinate ladder runs, **Then** `geo_precision` is `exact_coords` / `subnational_centroid` / `country_only` respectively; valid lat/lon yield `h3_cell` (Tier 1) and missing coords leave `h3_cell` null (Tier 2).
3. **Given** vector `eventDate` intervals and virus collection / outbreak dates in accepted forms, **When** time resolve runs, **Then** modelling keys get `year` × `month`; bare years and unparseable dates stay panel-excluded (may remain for descriptive EDA).

---

### User Story 2 - Write multi-source vector interim with closed provenance (Priority: P1)

A modeller needs a single interim vector table that unions VectorNet and SPVECTORSURV after the same resolve path, tags closed `source`, and maps taxa to `vector_group` so monthly aggregates consume one normalized grain.

**Why this priority**: Cross-source dedup or drifting `source` values break effort accounting and license clarity.

**Independent Test**: Load `data/02_interim/vectors_normalized.parquet`; confirm closed `source` ∈ {`vectornet`, `spvectorsurv`}, required resolve columns present, and row counts equal the concatenated per-source cleans (no cross-source drop).

**Acceptance Scenarios**:

1. **Given** both raw vector extracts and reference lookups, **When** notebook `08` runs, **Then** it writes `vectors_normalized.parquet` with the locked column contract and closed `source` vocabulary.
2. **Given** overlapping soft keys across sources, **When** the union is built, **Then** no cross-source dedup drop occurs; soft-overlap QA may report collisions only.
3. **Given** SPVECTORSURV rows under CC BY-NC 4.0, **When** interim is published, **Then** the combined table is treated as multi-license per [`specs/002`](../002-vector-dataset-selection/spec.md).

---

### User Story 3 - Classify virus hosts and persist unmatched lists (Priority: P1)

A curator needs free-text virus `host` (with `isolation_source` fallback when unresolved) classified into a closed `host_group`, with rebuildable unmatched region/host lists feeding `data/external/` curation — without inventing centroids in clean or storing `isolation_source` on interim rows.

**Why this priority**: Host-class labels feed causal monthly construction; invented centroids and unresolved hosts without a curation handoff stall Path B and `06b`.

**Independent Test**: Load `viruses_normalized.parquet` plus `virus_unmatched_regions.csv` / `virus_unmatched_hosts.csv`; confirm `host_group` vocabulary, `isolation_source` absent from interim, and unmatched lists are rebuildable.

**Acceptance Scenarios**:

1. **Given** multi-segment or placeholder `host` strings, **When** `classify_host_group` runs, **Then** the locked segment ladder + multi-segment priority tie-break produces one `host_group`; `isolation_source` fallback applies only when `host` resolves to `unknown`.
2. **Given** unmatched subnational region strings after Path B, **When** notebook `09` finishes, **Then** regions are listed in `virus_unmatched_regions.csv` (with `in_vectornet_scope`) for [`specs/005`](../005-reference-external-data/spec.md) / notebook `05` curation — never invent centroids inside `09`.
3. **Given** non-empty hosts still `unknown` after classify, **When** notebook `09` finishes, **Then** they are listed in `virus_unmatched_hosts.csv` for `06b` / [`specs/005`](../005-reference-external-data/spec.md) curation.

---

### Edge Cases

- Unmapped country strings → flag; exclude from modelling keys; do not invent ISO-2.
- Exact GPS invalid / `coord_source` none → continue to Path B; still no match → `country_only`, `h3_cell` null.
- Free-text region that only matches via trailing admin-token candidates / stripped suffixes → use the same `region_candidate_keys` / `strip_admin_suffix` logic as notebook `05` (Path B parity).
- Virus bare year (`YYYY`) or unparseable date → no invented month; panel-excluded.
- Unmapped vector taxa → empty / null `vector_group` kept for QA; consumers that require a group drop those rows from panel keys.
- Multi-host `|` / `;` strings resolving to different groups → single primary by locked biological priority.
- Clinical / animal host passaged in cells → do **not** override a resolved vertebrate `host` with lab `isolation_source`.
- Generic specimen types alone in `isolation_source` (`blood`, `serum`, …) → stay `unknown`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: This document MUST be the sole living canonical owner for interim resolve & normalize (notebooks `08` / `09` contracts, resolve ladders, Path B / virus-date locks, ecology tagging on interim rows, host_group classify). Other docs MUST link here and MUST NOT restate those contracts (former flat `specs/04` interim sections absorbed here). **No implementation code, notebook behaviour, or data file contents are changed by this documentation absorb.**
- **FR-002**: Country resolve MUST follow [Country → `country_iso2`](#country--country_iso2) for vectors and viruses, validating against `countries.csv` and never inventing ISO codes for unmapped values.
- **FR-003**: Coordinate resolve MUST follow the locked priority ladder in [Coordinates → `(lat, lon)` → `h3_cell`](#coordinates--lat-lon--h3_cell-priority-locked), producing `geo_precision` ∈ {`exact_coords`, `subnational_centroid`, `country_only`} and Tier 1 (`h3_cell` at `H3_RESOLUTION`) vs Tier 2 (`h3_cell` null) outcomes. Join principles remain in [`specs/004`](../004-spatial-temporal-matching/spec.md).
- **FR-004**: Path B lookup MUST keep parity with notebook `05`: runtime `lookup_subnational_centroid` uses the same trailing-first `region_candidate_keys` / `strip_admin_suffix` logic (comma / `-` / `;` segments). Alias CSV ownership and unmatched-region curation handoff remain in [`specs/005`](../005-reference-external-data/spec.md). Centroids MUST NEVER be invented inside `09_clean_viruses`.
- **FR-005**: Time resolve MUST follow [Time → `year`, `month`](#time--year-month). Virus accepted forms and exclusions MUST match the locked virus date-format rules. Grain principle links to [`specs/004`](../004-spatial-temporal-matching/spec.md); season fallback for bare years remains deferred.
- **FR-006**: Ecology tagging on interim rows MUST map vectors via `vector_taxon_groups.csv` and take virus `pathogen_name` / `vector_group` from the taxonomy map / extract tags. This feature MUST NOT redefine pathogen explosion or framed merge semantics (those stay with [`specs/008`](../008-causal-monthly-panel/spec.md)); monthly aggregate contracts stay with [`specs/007`](../007-processed-monthlies/spec.md).
- **FR-007**: Notebook `08` MUST write `data/02_interim/vectors_normalized.parquet` per [Vectors interim contract](#vectors-interim-contract-vectors_normalizedparquet), including closed `source` ∈ {`vectornet`, `spvectorsurv`}, union-without-cross-source-dedup, and multi-license note pointing to [`specs/002`](../002-vector-dataset-selection/spec.md).
- **FR-008**: Host → `host_group` classify (virus interim only) MUST follow [Host → `host_group`](#host--host_group-virus-interim-only): segment pre-clean, priority ladder, multi-segment tie-break, `isolation_source` fallback, interim contract (keep `host`, write `host_group`, drop `isolation_source`), and unmatched hosts → `virus_unmatched_hosts.csv`. Curated `host_groups.csv` artifact ownership remains in [`specs/005`](../005-reference-external-data/spec.md).
- **FR-009**: Notebook `09` MUST write `data/02_interim/viruses_normalized.parquet` (including `host_group`) plus rebuildable `virus_unmatched_regions.csv` and `virus_unmatched_hosts.csv` per [Viruses interim outputs](#viruses-interim-outputs). Schema documentation MUST reflect as-built behaviour without inventing columns beyond what is stated here / written by `09`.
- **FR-010**: Producer notebooks in scope MUST be `08_clean_vectors` and `09_clean_viruses` (plus resolve helpers they call). Notebook `07` MUST be treated only as an H3-decision prerequisite / consumer of [`specs/004`](../004-spatial-temporal-matching/spec.md) — this feature does not own H3 selection.
- **FR-011**: Processed monthlies (`vectors_species_monthly` / `virus_monthly`) MUST remain out of ownership — paths/names + link to [`specs/007`](../007-processed-monthlies/spec.md); do not redefine monthly grain / inclusion / full columns. Framed causal panel and the full `01`–`12` notebook DAG MUST remain out of ownership (link only → [`specs/008`](../008-causal-monthly-panel/spec.md) / [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md)).

### Key Entities

- **Interim vector row**: One resolved vector occurrence in `vectors_normalized.parquet` after country / coords / time / taxon tagging, with closed `source`.
- **Interim virus row**: One resolved virus detection in `viruses_normalized.parquet` after country / coords / time / ecology tags / `host_group` classify (`isolation_source` not retained).
- **Geo precision class**: `exact_coords` | `subnational_centroid` | `country_only` — outcome of the coordinate ladder.
- **Unmatched region list**: Rebuildable `virus_unmatched_regions.csv` guiding `05` / [`specs/005`](../005-reference-external-data/spec.md) centroid / alias curation.
- **Unmatched host list**: Rebuildable `virus_unmatched_hosts.csv` guiding `06b` / [`specs/005`](../005-reference-external-data/spec.md) host alias curation.
- **Host group**: Closed classify-time vocabulary on interim viruses (values summarized with link to [`specs/005`](../005-reference-external-data/spec.md) for curated CSV targets).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An auditor can name exactly one canonical document for interim resolve & normalize (this spec); living pointers (`AGENTS.md` and sources runbook) attribute that topic here rather than to `specs/04`.
- **SC-002**: 100% of in-scope resolve ladders (country, coordinates/`geo_precision`, time, ecology tagging on interim, host_group classify) and Path B / virus-date locks from former `specs/04` interim-resolve sections are recorded here without behaviour change.
- **SC-003**: Rebuilding notebooks `08` and `09` from raw + `data/external/` reproduces interim artifacts whose contracts match this document (vectors column contract; viruses grain + stated fields + unmatched lists).
- **SC-004**: Zero invented centroids in virus clean; unmatched regions and hosts always have a rebuildable curation handoff path into [`specs/005`](../005-reference-external-data/spec.md) artifacts.
- **SC-005**: Principles (tiers, Path A/B, grain, H3 selection) remain solely in [`specs/004`](../004-spatial-temporal-matching/spec.md); external CSV generation remains solely in [`specs/005`](../005-reference-external-data/spec.md); processed monthlies remain in [`specs/007`](../007-processed-monthlies/spec.md); full DAG / ladder remain in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md); causal panel remains in [`specs/008`](../008-causal-monthly-panel/spec.md).

## Assumptions

- As-built notebooks `08` / `09` and helpers in `vector_guard.resolve` / `vector_guard.virus_extract` remain the implementation; this spec absorbs their locked contracts only.
- `H3_RESOLUTION` stays locked in [`specs/004`](../004-spatial-temporal-matching/spec.md) / `vector_guard.resolve.H3_RESOLUTION`; clean notebooks consume it.
- `data/external/` lookup CSVs already exist per [`specs/005`](../005-reference-external-data/spec.md) before clean runs.
- Absorbed interim sections of former flat `specs/04` are pointer-thinned to this document (2026-11-25); monthlies later moved to [`specs/007`](../007-processed-monthlies/spec.md); residual ladder / DAG moved to [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) (2026-11-26); flat `04` deleted.

---

## Resolve rules (before merge)

Apply these when building interim normalized tables. **Join principles** (Path A / B, Tier 1 vs 2, guardrails, temporal grain, ecological link) are defined in [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md). This section is the implementer contract only.

### Country → `country_iso2`

| Side | Rule |
|------|------|
| Vectors (VectorNet + SPVECTORSURV) | Prefer published `countryCode` when present; else derive ISO-2 from the first two characters of `higherGeographyID` (as in `02_inspect_vectors`). Validate against `countries.csv`. |
| Virus (all sources) | Parse the country token before `:` in `country` when ENA-style (e.g. `Italy: Tuscany` → `Italy`). Map via `name` / `name_aliases` → `iso2`. Apply the same alias table to BV-BRC / Pathoplexus / EMPRES-i / ECDC country fields. |
| Unmapped | Flag; exclude from modelling keys until resolved (do not invent ISO codes). |

### Coordinates → `(lat, lon)` → `h3_cell` (priority locked)

Implements Path A → Path B → Tier 2 from [`specs/004`](../004-spatial-temporal-matching/spec.md). Resolve virus (and, if needed, vector) coordinates in this order before assigning H3:

| Priority | Rule | Resulting `geo_precision` |
|----------|------|---------------------------|
| 1 | Use source exact GPS when `lat`/`lon` valid (`coord_source` in `{exact_gps, sample_backfill}` for viruses; vector DwC-A decimal coords) | `exact_coords` |
| 2 | Prefer any richer exact coords already merged across INSDC sources in the raw extract (accession / sample backfill) — still treated as exact | `exact_coords` |
| 3 | Match `(country_iso2, normalized subnational_region)` or `nuts_id` to `data/external/subnational_locations.csv` via `region_candidate_keys` (trailing-first admin tokens after `,` / `-` / `;`, plus `strip_admin_suffix`); use table `lat`/`lon` | `subnational_centroid` |
| 4 | No match → leave coords null | `country_only` |

Then:

| Rule | Detail |
|------|--------|
| Valid resolved lat/lon | Assign `h3_cell` at `H3_RESOLUTION` → **Tier 1** |
| Missing / invalid coords after the ladder | Leave `h3_cell` null → **Tier 2** (`country_iso2`) |
| Unmatched region strings | Persist to `data/02_interim/virus_unmatched_regions.csv` for notebook `05` curation; do not geocode inside `09_clean_viruses` (guardrails in [`specs/004`](../004-spatial-temporal-matching/spec.md)) |

### Path B lookup parity (locked)

Runtime `lookup_subnational_centroid` in [`src/vector_guard/resolve.py`](../../src/vector_guard/resolve.py) uses the same trailing-first `region_candidate_keys` / `strip_admin_suffix` logic as notebook `05` (comma / `-` / `;` segments). Alias rows / `REGION_ALIASES` curation into `subnational_locations.csv` and the unmatched-region handoff are owned by [`specs/005`](../005-reference-external-data/spec.md) — never invent centroids in `09_clean_viruses`.

### Time → `year`, `month`

Temporal grain principle (`year` × `month` locked): [`specs/004`](../004-spatial-temporal-matching/spec.md#temporal-alignment).

| Rule | Detail |
|------|--------|
| Grain | Modelling keys use `year` **×** `month`. |
| Required | Rows without a usable `year` and `month` are excluded from the modelling panel. |
| Vector intervals (all sources) | `eventDate` often has start/end; use a **documented, consistent** rule (prefer interval midpoint’s year-month, or start year-month if midpoint is undefined) and record it in `08_clean_vectors`. |
| Virus (all sources) | Parse `collection_date` (or outbreak observation / reporting date) via `parse_year_month_virus` → `parse_collection_sort_key`. |
| Virus accepted forms | ISO `YYYY-MM` / `YYYY-MM-DD`; ENA / GenBank `dd-Mon-yyyy` and `Mon-yyyy`; ISO week `YYYY-Www` mapped to the Monday of that week’s calendar month. |
| Virus excluded | Year-only (`YYYY`), empty / unparseable, and other strings without a recoverable calendar month — drop from the panel (may remain in descriptive EDA). Do **not** invent a month for bare years. |

### Virus date formats (locked)

`parse_collection_sort_key` / `parse_year_month_virus` in [`src/vector_guard/virus_extract.py`](../../src/vector_guard/virus_extract.py) and [`src/vector_guard/resolve.py`](../../src/vector_guard/resolve.py) accept ISO `YYYY-MM(-DD)`, ENA `dd-Mon-yyyy` / `Mon-yyyy`, and ISO week `YYYY-Www` (Monday of that week → calendar month). Bare years lack month and stay panel-excluded (grain remains `year × month`; season fallback deferred).

### Ecology tagging on interim rows

Ecological join principle (same `vector_group` only): [`specs/004`](../004-spatial-temporal-matching/spec.md#ecological-taxonomic-link). **This feature owns interim tagging only** — not pathogen explosion or framed merge.

| Side | Rule |
|------|------|
| Viruses | From `VIRUS_VECTOR_TAXON_MAP` / extract tags (`pathogen_name`, `vector_group`). |
| Vectors | Join / map `scientificName` via `vector_taxon_groups.csv` (normalize authored / parenthetical names when needed so SPVECTORSURV strings hit the same keys as VectorNet). |

Pathogen explosion and framed merge remain in [`specs/008`](../008-causal-monthly-panel/spec.md); monthly aggregate contracts remain in [`specs/007`](../007-processed-monthlies/spec.md).

---

## Vectors interim contract (`vectors_normalized.parquet`)

Written by notebook `08` from **both** raw vector extracts. Row grain = one occurrence after resolve.

| Column | Meaning |
|--------|---------|
| `record_id` | Publisher `id` / `occurrenceID` (namespaces differ by source; not unique across sources alone) |
| `source` | Closed provenance: `vectornet` \| `spvectorsurv` |
| `scientific_name` | Resolved / published taxon string used for mapping |
| `vector_group` | From `vector_taxon_groups.csv` (empty / null when unmapped — kept for QA; merge drops from panel keys) |
| `country_iso2`, `lat`, `lon`, `geo_precision`, `h3_cell` | Resolve ladder as above |
| `year`, `month` | Midpoint rule from `eventDate` |
| `nuts_id` | From `higherGeographyID` when present |
| `individual_count`, `sampling_protocol`, `sample_size_value` | Effort fields passthrough |

**Union rules:** concatenate VectorNet + SPVECTORSURV after the same resolve path; **no** cross-source dedup drop. Soft-overlap QA may report `(rounded lat/lon, scientific_name, year, month)` collisions. SPVECTORSURV rows remain CC BY-NC 4.0; combined interim is multi-license ([`specs/002`](../002-vector-dataset-selection/spec.md)).

---

## Host → `host_group` (virus interim only)

Detection-level metadata on `viruses_normalized.parquet`. Distinguishes arthropod vector hosts from vertebrate / lab / unknown sample hosts. **Not** a join key to VectorNet `scientific_name`. Causal panel (`12` / [`specs/008`](../008-causal-monthly-panel/spec.md)) consumes it via `virus_monthly`. Implemented in `vector_guard.resolve.classify_host_group` and applied by `09_clean_viruses`.

**Vocabulary:** closed classify-time set `{mosquito, tick, biting_midge, sandfly, human, livestock, bird, wildlife_mammal, lab, unknown}`. Curated CSV targets and meanings for non-`unknown` values: [`specs/005`](../005-reference-external-data/spec.md) § `host_groups.csv` (this feature does not own CSV generation).

**Segment pre-clean on** `host`**:**

1. Split on multi-host delimiters (`|` and `;`).
2. Strip trailing outbreak case-count suffixes (e.g. ECDC `human:22` → `human`, `equid_outbreaks:1` → `equid_outbreaks`).
3. Treat empty strings and placeholders (`missing`, `unknown`, `na`, `n/a`, `none`, `not applicable`, `not collected`) as blank.

**Per-segment ladder (first match wins):**

| Priority | Rule | Result |
|----------|------|--------|
| 1 | Exact `norm_key()` match in `data/external/host_groups.csv` | Curated `host_group` |
| 2 | Lab / culture markers in `host` (`vero`, `c6/36`, `bhk`, `cell line`, `cell culture`, `cells`, `cdna clone`, `vaccine`) — **before** taxon prefix matching | `lab` |
| 3 | Arthropod taxon: binomial / first-token genus via `vector_taxon_groups.csv` **plus** global non-EU genera / higher taxa (`Haemaphysalis`, `Amblyomma`, `Ochlerotatus`, `Culicidae`, `Ixodoidea`, …) and unambiguous English vector terms | `mosquito` / `tick` / `biting_midge` / `sandfly` |
| 4 | Vertebrate cues in order: human → avian (before generic `Wild -`) → domestic mammal (`Domestic -`, livestock common names, companion mammals) → remaining wild mammal | `human` / `bird` / `livestock` / `wildlife_mammal` |

**Multi-segment tie-break:** when `|` / `;` segments resolve to different groups, pick one primary value by biological priority:

`mosquito` / `tick` / `biting_midge` / `sandfly` > `bird` > `wildlife_mammal` > `livestock` > `human` > `lab` > `unknown`

`isolation_source` **fallback** — only when `host` resolves to `unknown`. Do **not** override a resolved `host` (clinical / animal hosts passaged in cells stay vertebrate). When falling back:

1. Lab markers first (`cell culture`, `vero`, `c6/36`, `ap 61`, `cultured virus stock`, `vaccine`, …) → `lab`.
2. Vector pool / abbreviated binomial cues (`mosquito pool`, `I. persulcatus`, …) → arthropod group.
3. Explicit host-named clinical / veterinary specimens (`patient`, `human serum`, `bovine`, …) → `human` / `livestock`. Generic specimen types alone (`blood`, `serum`, `plasma`, `brain`, `tissue`, `urine`) stay `unknown`.

**Interim contract:** keep free-text `host`; write `host_group`; drop `isolation_source` after classification. Persist non-empty hosts still mapped to `unknown` to `data/02_interim/virus_unmatched_hosts.csv` for `06b` follow-up curation.

---

## Viruses interim outputs

Written by notebook `09` from raw `virus_detections.tsv` + reference lookups + locked `H3_RESOLUTION`.

| Artifact | Role |
|----------|------|
| `data/02_interim/viruses_normalized.parquet` | Per-detection interim rows after resolve + `host_group` |
| `data/02_interim/virus_unmatched_regions.csv` | Rebuildable unmatched region strings (`in_vectornet_scope` flag) for notebook `05` / [`specs/005`](../005-reference-external-data/spec.md) |
| `data/02_interim/virus_unmatched_hosts.csv` | Rebuildable unmatched hosts for notebook `06b` / [`specs/005`](../005-reference-external-data/spec.md) |

**Grain:** one virus detection row after resolve (same spirit as vectors: detection-level, not monthly aggregate).

**Fields stated by the former `specs/04` interim-resolve prose / locked decisions:** resolve keys `country_iso2`, `lat`, `lon`, `geo_precision`, `h3_cell`, `year`, `month`; ecology tags `pathogen_name`, `vector_group`; `host` kept; `host_group` written; `isolation_source` dropped after classify.

**As-built write set** (notebook `09_clean_viruses`; not previously tabulated in `specs/04`): `record_id`, `source`, `pathogen_name`, `vector_group`, `country_iso2`, `subnational_region`, `nuts_id`, `lat`, `lon`, `coord_source`, `geo_precision`, `h3_cell`, `year`, `month`, `accession`, `host`, `host_group`. Do not invent additional interim columns beyond this as-built set without an explicit decision update. Helpers: `vector_guard.resolve` (coords / country / host classify / loaders) and virus date parsers as cited above.

---

## Produces / consumes (08 / 09 only)

| Step | Notebook | Writes | Reads |
|------|----------|--------|-------|
| Clean vectors | `notebooks/01_sources/08_clean_vectors.ipynb` | `data/02_interim/vectors_normalized.parquet` (incl. `source`) | VectorNet + SPVECTORSURV raw + `countries` + optional `subnational_locations` + `vector_taxon_groups` + `H3_RESOLUTION` |
| Clean viruses | `notebooks/01_sources/09_clean_viruses.ipynb` | `data/02_interim/viruses_normalized.parquet` (incl. `host_group`); `virus_unmatched_regions.csv`; `virus_unmatched_hosts.csv` | raw + `countries` + `subnational_locations` + `host_groups.csv` + `vector_taxon_groups` + `H3_RESOLUTION` |

**Prerequisite (not owned here):** notebook `07_h3_resolution_density.ipynb` records the H3 decision in [`specs/004`](../004-spatial-temporal-matching/spec.md) + `vector_guard.resolve.H3_RESOLUTION`; clean notebooks consume the locked constant only.

Full end-to-end `01`–`12` DAG remains in [`specs/001-panel-pipeline`](../001-panel-pipeline/spec.md) / [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md). Monthly aggregate contracts: [`specs/007`](../007-processed-monthlies/spec.md).

## Non-goals

- Changing `H3_RESOLUTION` or owning notebook `07` selection narrative
- Generating or redefining `data/external/` CSV contracts ([`specs/005`](../005-reference-external-data/spec.md))
- Owning processed monthlies (`08d` / `09d` / [`specs/007`](../007-processed-monthlies/spec.md)) or causal monthly panel (`12` / [`specs/008`](../008-causal-monthly-panel/spec.md))
- Calling live geocoders or inventing centroids for unmatched free-text
- Redefining pathogen explosion / framed merge / TIME-F host-class label semantics
- Adding normalized `host_vector_taxon` / persisting `isolation_source` on interim viruses (deferred, as in former pipeline non-goals)
- EDA / features / modeling stage contracts

## Related documents

| Path | Role relative to this feature |
|------|-------------------------------|
| [`specs/004-spatial-temporal-matching/spec.md`](../004-spatial-temporal-matching/spec.md) | Join principles + locked `H3_RESOLUTION` consumed by resolve |
| [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) | `data/external/` lookups + unmatched-region/host curation CSV ownership |
| [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md) | Processed monthly aggregates from interim outputs of this feature |
| [`specs/001-panel-pipeline/spec.md`](../001-panel-pipeline/spec.md) | Storage ladder / full notebook DAG / pipeline orchestration |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Framed causal monthly handoff consuming monthlies derived from interim |
| [`specs/002-vector-dataset-selection/spec.md`](../002-vector-dataset-selection/spec.md) | Vector raw extracts + multi-license note |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Virus raw extract + pathogen ↔ `vector_group` authority |
| [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) | Runbook order including `08` / `09` |
