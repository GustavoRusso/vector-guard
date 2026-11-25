# Feature Specification: Spatial-Temporal Matching Strategy

**Feature Branch**: `004-spatial-temporal-matching`

**Created**: 2026-11-25

**Status**: Complete (implemented — Path A/B → H3 Tier 1, ISO-2 Tier 2, year×month grain, vector_group ecological link, A3 zone clock; `H3_RESOLUTION=4`; design locked through merge notebooks `07`–`12`)

**Input**: User description: "spatial-temporal-matching-strategy that define what is already build following the specification on specs/03-spatial-temporal-matching-strategy.md. Do not change anything already implemented, just create the spec as a single source of truth to reflect what is defined in specs/03-spatial-temporal-matching-strategy.md and implemented in notebooks following that document."

| Field | Value |
|-------|-------|
| Decision date | 2026-11 (initial H3 + country tiers); 2026-11 (subnational / NUTS3 centroid → Tier 1); 2026-11 (A3 zone eligibility); 2026-11 (causal monthly panel / host-class 2y labels); 2026-11 (retire species side table + late priority pivot) |
| Spec order | After vector and virus source selection; before reference/pipeline contract and causal panel handoff |
| Depends on | [`specs/01-vector-dataset-selection.md`](../01-vector-dataset-selection.md), [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) |
| Canonical owner | **This document** (`specs/004-spatial-temporal-matching/spec.md`) — how virus and vector detections are normalized onto common geographic–temporal join keys (tiers, Path A/B, temporal grain, ecological link, A3 clock, **H3 resolution decision**) |
| Out of ownership | `data/external/` reference CSV contracts → [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md); interim resolve & normalize (08/09 ladders / interim schemas) → [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md); processed monthlies (`08d` / `09d`) → [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md); storage ladder / full notebook DAG → [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md); framed causal monthly row grain / TIME-F labels → [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) |

## Clarifications

### Session 2026-11-25

- Q: Where is the single source of truth for the spatial-temporal matching strategy (tiers, Path A/B, temporal grain, ecological link, A3)? → A: This Speckit feature (`specs/004-spatial-temporal-matching/spec.md`). Absorb every contract detail formerly in `specs/03-spatial-temporal-matching-strategy.md`, then remove that standalone file.
- Q: Should living project pointers (AGENTS, constitution, ROADMAP, sources README, specs `003`/`04`, resolve helpers, inspect notebook) be retargeted to this feature? → A: Yes — retarget all living links so this document is the only join-strategy authority; do not leave dual owners.
- Q: Must implementation notebooks or `vector_guard.resolve` behaviour change as part of this consolidation? → A: No — documentation-only absorb; as-built behaviour stays locked.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Place both sides on the same spatial join keys (Priority: P1)

A data steward needs every usable virus and vector detection assigned to a shared fine-place key when coordinates (or a trusted admin centroid) exist, and to a country key otherwise, so pathogen risk modelling can co-locate detections without inventing street-level precision.

**Why this priority**: Without a locked Path A / Path B ladder into a worldwide fine-place unit (with country fallback), Europe Tier 1 co-occurrence with VectorNet collapses and worldwide join keys are not portable.

**Independent Test**: From cleaned interim virus and vector tables, count rows by geographic precision class; confirm fine-place rows carry a cell id at the locked resolution; confirm country-only rows lack that cell id and remain on the country tier.

**Acceptance Scenarios**:

1. **Given** a detection with usable published coordinates, **When** spatial resolve runs, **Then** the row is marked exact-coordinate precision and receives a fine-place cell id at the locked resolution (Path A).
2. **Given** a detection without usable GPS but with a country plus a resolvable subnational region or NUTS id that matches the curated centroid table, **When** spatial resolve runs, **Then** the row is marked subnational-centroid precision and receives the same style of fine-place cell id (Path B).
3. **Given** a detection with neither usable GPS nor a resolvable subnational / NUTS key, **When** spatial resolve runs, **Then** the row stays country-only (Tier 2) and does **not** invent a fine-place cell.

---

### User Story 2 - Align detections on year × month without day matching (Priority: P1)

A modelling practitioner needs virus and vector times reduced to year and month so supervised units share a calendar grain, without requiring same-day coincidence or synthesizing empty trap months.

**Why this priority**: Raw feeds use mixed date formats and intervals; day-level matching is sparse and unstable for risk panels.

**Independent Test**: On interim cleaned tables, every modelling-eligible row has both year and month; year-only virus dates are excluded from the monthly panel grain; VectorNet interval dates follow one documented midpoint-or-start rule.

**Acceptance Scenarios**:

1. **Given** VectorNet event dates and virus collection dates, **When** temporal normalize runs, **Then** comparable `year` and `month` are produced where the source precision supports month.
2. **Given** a virus date that is year-only, **When** panel eligibility is applied, **Then** that row is not forced into the monthly modelling grain.
3. **Given** the supervised panel construction, **When** rows are formed, **Then** matching is never on exact calendar day; framed pathogen labels may use a forward horizon relative to row time T (owned by the causal panel spec).

---

### User Story 3 - Restrict joins by shared vector group (Priority: P2)

A modeller needs mosquito pathogen outcomes attached only to mosquito vector activity (and likewise for tick, biting midge, sandfly), with full factorial pathogen expansion inside each group so negatives are explicit.

**Why this priority**: Joining every pathogen to every vector taxon invents biologically meaningless co-occurrence and breaks pathogen-specific risk estimates.

**Independent Test**: Inspect unit construction: each vector place–time × group unit expands only to pathogens mapped to that group; species/genus competence appears as features later, not as a hard join gate.

**Acceptance Scenarios**:

1. **Given** a virus row with a locked pathogen name, **When** ecological tagging runs, **Then** it carries exactly one of mosquito / tick / biting_midge / sandfly from the virus taxonomy map.
2. **Given** VectorNet (and secondary) scientific names, **When** taxon → group mapping runs, **Then** interim vector rows use the same four group labels.
3. **Given** a place–time × vector_group unit, **When** pathogen explosion runs for the framed panel, **Then** only pathogens mapped to that group appear (full factorial negatives within the group).

---

### User Story 4 - Zone eligibility from first vector hit (Priority: P3)

A panel builder needs each fine-place × vector_group zone clocked from the first observed vector detection onward, without filling months that had no traps and without per-pathogen establishment clocks.

**Why this priority**: Training units should reflect vector establishment opportunity after first observation, not invent continuous surveillance.

**Independent Test**: For a cell × vector_group with known first detection month, eligibility metadata records that first year/month; no synthetic empty calendar months are added after the first hit solely to pad the panel.

**Acceptance Scenarios**:

1. **Given** interim vector detections in a fine-place cell and vector group, **When** A3 zone eligibility is computed, **Then** `first_vector_year` / `first_vector_month` equal the earliest observed VectorNet (interim) month for that cell × group.
2. **Given** months after the first hit with no traps, **When** unit aggregates are built, **Then** those empty months are **not** synthesized as presence units.
3. **Given** multiple pathogens in the same vector group, **When** A3 is applied, **Then** the clock remains per cell × vector_group — not per pathogen.

---

### Edge Cases

- Exact GPS and a resolvable subnational key both present → prefer exact GPS (Path A wins).
- Ambiguous free-text locality with no curated centroid row → stay country-only; never geocode on the fly during clean/merge.
- NUTS / admin codes used as centroid inputs → convert to lat/lon → fine-place cell; NUTS is never the worldwide modelling join key alone.
- Country-only virus rows → do not invent fine-place cells and do not contribute to Tier 1 framed pathogen labels.
- VectorNet interval `eventDate` → one consistent midpoint or start year-month rule, recorded in resolve/clean code.
- Sparse VectorNet embedded pathogen JSON (`dynamicProperties`) → optional validation / enrichment only; not a substitute for the multi-source virus extract.
- Fine-place cells with no VectorNet coverage → allowed as descriptive EDA units; supervised training panel requires observed VectorNet months in the unit.
- Absence of a reported pathogen after time T → “no reported detection in merged feeds,” not proof of biological absence (right-censored by extract end dates).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST join virus and vector detections onto common geographic–temporal units using the locked two-tier ladder in [Resolution tiers](#resolution-tiers): Tier 1 fine-place cell × year × month × vector_group × pathogen context; Tier 2 ISO-2 country when Tier 1 is unavailable.
- **FR-002**: Tier 1 MUST use Uber H3 as the worldwide fine-place key at one fixed resolution for a given modelling panel. NUTS regions MUST NOT be the canonical worldwide join key; they MAY supply centroids into Path B and MAY remain optional Europe reporting metadata.
- **FR-003**: Assignment into Tier 1 MUST follow the locked Path A / Path B ladder in [Paths into Tier 1](#paths-into-tier-1). Prefer Path A when both apply.
- **FR-004**: Every interim virus row (and optionally vector row) that participates in geo resolve MUST record `geo_precision` ∈ {`exact_coords`, `subnational_centroid`, `country_only`}.
- **FR-005**: The system MUST NOT invent precision: no on-the-fly geocoding of unmatched free-text; unmatched region strings stay country-only until a curated centroid row exists in `data/external/subnational_locations.csv` (table ownership: [`specs/005`](../005-reference-external-data/spec.md)).
- **FR-006**: Locked H3 resolution MUST be **4** (`H3_RESOLUTION=4`), chosen by the density-check process in [H3 resolution](#h3-resolution) / notebook `07` under exact+centroid production path; the constant lives in shared resolve helpers and must stay fixed for a given modelling panel.
- **FR-007**: Temporal normalize MUST produce `year` and `month` for modelling-eligible rows; panel row grain is year × month (not day). Season MAY be a later sparse fallback but is not the default grain.
- **FR-008**: Ecological join MUST restrict by `vector_group` ∈ {`mosquito`, `tick`, `biting_midge`, `sandfly`} using the virus taxonomy map and vector taxon map; pathogen explosion is full factorial within group. Hard species–pathogen competence filters MUST NOT be join gates in v1 (species composition via `vectors_species_monthly` / future features — [`specs/007`](../007-processed-monthlies/spec.md)).
- **FR-009**: Zone eligibility (A3) MUST clock each `(h3_cell, vector_group)` from the first interim vector detection onward (`first_vector_year` / `first_vector_month`), must not synthesize empty trap months, and must not be per pathogen.
- **FR-010**: Supervised training units MUST require observed VectorNet coverage in the unit (observed vector month). Virus-only units MAY remain for descriptive EDA. Worldwide join keys remain allowed for rows that resolve to H3.
- **FR-011**: Country-only virus rows MUST NOT invent H3 cells and MUST NOT contribute to Tier 1 framed pathogen labels.
- **FR-012**: Framed modelling panel semantics (species-month × pathogen grain, host-class labels in `[T, T+24]`, history strictly before T) MUST defer to [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md); this feature only requires that pathogen outcomes are not forced to the same calendar month as the vector row.
- **FR-013**: Reference CSV generation and `data/external/` contracts MUST defer to [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md). Field-by-field resolve steps MUST defer to [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md). Monthly aggregate contracts MUST defer to [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md). Storage ladder / full DAG / retired side-table decisions MUST defer to [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md).
- **FR-014**: Sparse VectorNet `dynamicProperties` pathogen strings MUST NOT replace the multi-source virus extract; use only as optional validation or enrichment.
- **FR-015**: This feature MUST NOT predict exact first-introduction day, use NUTS as the sole worldwide modelling key, geocode unmatched free text outside the curated table, or own panel column contracts.
- **FR-016**: This document is the **sole** living canonical owner for the spatial-temporal matching strategy (tiers, Path A/B, temporal grain, ecological link, A3, **H3 resolution decision** — value, candidates, metrics, selection rule, rationale). Other project docs MUST link here and MUST NOT restate the join contract tables or the H3 selection narrative / metrics. The former standalone `specs/03-spatial-temporal-matching-strategy.md` is removed after absorb. Speckit features `008-causal-monthly-panel` and `002-causal-panel-eda` are out of scope for edits driven by this consolidation. **No implementation code or notebook behaviour is changed by this documentation absorb.**

### Key Entities

- **Tier 1 unit**: Fine-place H3 cell at locked resolution, with year, month, and vector_group (pathogen attached via ecological explode / framed panel).
- **Tier 2 unit**: ISO-2 country × year × month × vector_group when Tier 1 cannot be assigned.
- **Path A detection**: Row whose usable published coordinates yield `geo_precision=exact_coords` and an H3 cell.
- **Path B detection**: Row whose curated subnational / NUTS3 centroid yields `geo_precision=subnational_centroid` and an H3 cell.
- **Country-only detection**: Row with `geo_precision=country_only` and no invented H3 cell.
- **Vector group**: One of mosquito, tick, biting_midge, sandfly linking pathogens to vector taxa.
- **A3 zone clock**: First observed vector year/month per `(h3_cell, vector_group)`.
- **Curated subnational centroid**: Trusted admin-unit lat/lon from `data/external/subnational_locations.csv` ([`specs/005`](../005-reference-external-data/spec.md)).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of geo-resolved interim virus rows carry exactly one of the three locked `geo_precision` values; Tier 1 rows always have an H3 cell at resolution 4; country-only rows never invent one.
- **SC-002**: Under the production Path A+B path, the locked resolution (4) yields usable Tier 1 virus–vector co-occurrence as documented by the density-check notebook (`07`) relative to the rejected finer candidate (5).
- **SC-003**: 100% of framed supervised panel rows that use fine-place keys are built only from observed VectorNet months (no synthetic empty months after first hit solely to pad the skeleton).
- **SC-004**: 100% of pathogen attachments on framed units respect vector_group membership from the locked taxonomy map (no cross-group pathogen–vector joins).
- **SC-005**: An auditor can trace any Tier 1 virus cell assignment to either published coordinates or a curated centroid lookup key — never to an ad-hoc free-text geocode performed at clean/merge time.
- **SC-006**: Modelling-eligible interim rows expose year and month; day-level equality is never required for join success.

## Assumptions

- Vector detections come from the locked vector source decision (VectorNet primary; SPVECTORSURV secondary densifier) in [`specs/01-vector-dataset-selection.md`](../01-vector-dataset-selection.md).
- Virus detections and pathogen↔vector_group taxonomy come from [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md).
- Indicative H3 resolutions 4–5 (~50–150 km edge scale) are comparable to NUTS3 / province / county units, so curated admin centroids at that scale do not invent micro-precision.
- Subnational centroid reference coverage is sufficient for high-frequency Europe / Med virus region strings; residual unmatched strings correctly remain Tier 2 until curated.
- Framed host-class label windows and species-month panel grain remain owned by [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md).
- This clarify absorb is documentation-only; notebooks `05`–`12`, `vector_guard.resolve`, and related pipeline behaviour stay locked.

## Decision tables (as-built)

### Purpose

Vector Guard estimates **pathogen-specific** geographic risk: given vectors observed in a place (ideally at species/genus resolution), how likely is **pathogen X** soon. Raw tables do not share a schema. This spec defines how both sides are normalized and aggregated into join keys before modelling.

The primary high-resolution spatial unit is **Uber H3** (hexagonal hierarchical spatial index), chosen so the same join key works **worldwide**. NUTS regions are **not** the canonical join unit (they are Europe-only); they **are** a valid input to **resolve lat/lon centroids** that then map into H3 Tier 1, and may also be kept as optional Europe enrichment for reporting or ECDC comparison.

This document is the decision record for *how* the join works (tiers, Path A/B, temporal grain, ecological link). `data/external/` reference tables live in [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md). Interim resolve & normalize live in [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md). Processed monthlies live in [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md). Remaining storage ladder / notebook DAG contracts live in [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md).

### Inputs

| Side | Source | Key raw fields |
|------|--------|----------------|
| Vectors | VectorNet DwC-A (`data/01_raw/vector/occurrence.txt`); SPVECTORSURV secondary into interim | `scientificName`, `countryCode` (or derived from `higherGeographyID`), `higherGeographyID`, `decimalLatitude`, `decimalLongitude`, `eventDate`, `individualCount`, sampling effort fields; optional `dynamicProperties` when present |
| Viruses | Multi-source extract (`data/01_raw/virus/virus_detections.tsv`) — see [`specs/003`](../003-virus-dataset-selection/spec.md) | `source`, `pathogen_name` / `tax_id`, `country`, `subnational_region`, `nuts_id`, `lat`, `lon`, `coord_source`, `collection_date`, `host`, `isolation_source`, accessions |

Pathogen ↔ vector-group mapping is defined in [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) (target virus taxonomy table).

### High-level flow

```mermaid
flowchart TD
  subgraph sources [Raw Datasets]
    vn["VectorNet DwC-A"]
    virusRaw["Multi-source virus detections"]
  end

  subgraph norm [Spatial and Temporal Normalization]
    vnNorm["VectorNet: ISO-2, lat/lon to H3, year-month"]
    virusNorm["Virus: ISO-2, coords or subnational centroid to H3, year-month"]
    subLookup["subnational_locations.csv"]
  end

  subgraph eco [Ecological Link]
    vg["vector_group tag on each virus row"]
  end

  subgraph joinUnit [Common Join Tiers]
    tier1["Tier 1: H3 x year x month x vector_group x pathogen"]
    tier2["Tier 2: ISO-2 x year x month x vector_group x pathogen"]
  end

  subgraph optional [Optional Europe enrichment]
    nuts["NUTS3 metadata for reporting / ECDC comparison"]
  end

  vn --> vnNorm
  virusRaw --> virusNorm
  subLookup --> virusNorm
  virusNorm --> vg
  vnNorm --> tier1
  vg --> tier1
  vnNorm --> tier2
  vg --> tier2
  vnNorm --> nuts
  virusNorm --> nuts
```

### Design choice: H3 over NUTS as Tier 1

| Option | Role in this strategy |
|--------|------------------------|
| **Uber H3** | **Canonical Tier 1** join unit — global, hierarchical, same cell IDs in Europe and worldwide |
| **ISO-2 country** | **Tier 2** fallback when neither exact coords nor a resolvable subnational / NUTS unit exist |
| **NUTS2/NUTS3** | **Not** the worldwide join key; **yes** as (1) input codes resolved to centroids → H3, and (2) optional Europe-only reporting metadata |

NUTS cannot support a portable worldwide pipeline by itself. H3 can, provided each Tier 1 row has a usable `(lat, lon)`—either published GPS or a **curated administrative centroid** at a scale comparable to the chosen H3 resolution.

### Paths into Tier 1

H3 assignment always uses a concrete `(lat, lon)` at the chosen `H3_RESOLUTION`. Rows may obtain that pair via **either** of the following (priority order when both exist: prefer exact GPS):

| Path | When | How `(lat, lon)` is obtained | `geo_precision` (cleaning) |
|------|------|------------------------------|----------------------------|
| **A. Direct coordinates** | Valid `lat` / `lon` on the raw row (`coord_source` of `exact_gps` or `sample_backfill` for viruses; VectorNet `decimalLatitude` / `decimalLongitude`) | Use published coordinates as-is | `exact_coords` |
| **B. Curated subnational / NUTS3 centroid** | No usable GPS, but a resolvable `(country_iso2, subnational_region)` and/or `nuts_id` matches [`data/external/subnational_locations.csv`](../005-reference-external-data/spec.md) | Lookup table supplies representative centroid `(lat, lon)` | `subnational_centroid` |

Both paths produce the same Tier 1 key: `h3_cell`. Country-only rows (no GPS and no resolvable subnational / NUTS key) stay at **Tier 2** with `geo_precision=country_only`.

Implementer priority table, ISO-2 aliases, `region_candidate_keys`, and unmatched-region artifacts: [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) (Resolve rules).

### Why centroid promotion is allowed at H3 res 4–5

Indicative H3 resolutions **4–5** have edge scales on the order of **~50–150 km**, comparable to **NUTS3 / province / county** administrative units—not street addresses. Mapping a trusted admin-unit centroid into an H3 cell at that scale does **not** invent micro-precision; it places the detection in the same coarse hex that a mid-province GPS point would occupy.

This decision is required because virus sequence metadata are often country-only or `Country: region, locality` without lat/lon (historical EDA context: ≈2.6% coord-like `location` overall; ≈0.8% in Europe/Med), while ~29% of ENA-style rows carry a subnational string after `:`. Leaving all of those at Tier 2 would starve Europe Tier 1 co-occurrence with VectorNet.

### Guardrails (do not invent precision)

1. **Never** geocode ambiguous free-text on the fly during clean/merge without first recording the `(country_iso2, region_key)` → centroid row in `data/external/subnational_locations.csv`.
2. Only promote strings / codes that match the curated reference table (normalized keys). Unmatched region text stays country-only → **Tier 2**.
3. Prefer **exact GPS** over centroid when both are available on a row.
4. Record `geo_precision` on interim virus (and optionally vector) rows so density checks and models can distinguish `exact_coords` vs `subnational_centroid` vs `country_only`.
5. Do not treat NUTS codes as the modelling join key worldwide; always convert resolvable NUTS → centroid → `h3_cell` for Tier 1.

### Coordinate and place coverage (expected)

| Dataset | Typical geo quality | Implication |
|---------|---------------------|-------------|
| **VectorNet** | Usually has `decimalLatitude` / `decimalLongitude`; `higherGeographyID` often NUTS/GAUL | Strong direct H3 coverage inside Europe / Mediterranean; NUTS IDs useful for enrichment and optional centroid QA |
| **Virus multi-source extract** | Mix of exact GPS (ENA location / BioSample / BV-BRC / EMPRES-i), `Country: region` / Pathoplexus `division`, ECDC `nuts_id`, and country-only | Tier 1 via path A or B; Tier 2 only when neither applies |

### Per-side geo fields (summary)

| Side | Typical inputs into Path A / B |
|------|--------------------------------|
| **VectorNet** | `decimalLatitude` / `decimalLongitude` → Path A; else resolvable `higherGeographyID` / NUTS → Path B; else country Tier 2. `nuts_id` may stay as Europe enrichment, not the worldwide join key. |
| **Virus** | Exact / backfilled GPS (`coord_source` in `{exact_gps, sample_backfill}`) → Path A; else `(country_iso2, subnational_region \| nuts_id)` via `subnational_locations.csv` → Path B; else country Tier 2. |

Full field-by-field resolve steps: [`specs/006`](../006-interim-resolve-normalize/spec.md#resolve-rules-before-merge).

### Resolution tiers

Join and aggregate at the finest tier both sides support for a given unit; do not invent precision beyond the Path A / B guardrails above.

| Tier | Spatial unit | When to use |
|------|--------------|-------------|
| **Tier 1 (high res)** | **Uber H3 cell** at a fixed resolution | Row has usable `(lat, lon)` from Path A **or** Path B, mapped to `h3_cell`; vector features and **pathogen-specific** labels linked via `vector_group` × `pathogen_name` and time |
| **Tier 2 (broad)** | ISO-2 country | No usable GPS and no resolvable subnational / NUTS key; or H3 cannot be assigned |

Optional NUTS IDs for Europe reporting / ECDC comparison may attach alongside H3 keys — never as the sole worldwide modelling key.

### H3 resolution

Pick one working resolution after a density check on VectorNet + virus coordinates (**exact_coords alone** and **exact_coords + subnational_centroid** combined). Indicative starting range for mosquito/tick risk panels: roughly **H3 resolution 4–5** (~50–150 km edge scale; confirm against data density). Use H3’s hierarchy later to coarsen or refine without redesigning join keys.

**This document is the sole living owner** of the locked value, candidate band, selection process, metrics, selection rule, and decision rationale. Do **not** ship a worldwide H3 geometry dump—assign `h3_cell` from lat/lon via the `h3` library. Record the chosen resolution here, in `vector_guard.resolve.H3_RESOLUTION`, and in the merge panel manifest; keep it fixed for a given modelling panel. Notebook `07` ownership in the pipeline DAG remains in [`specs/04`](../04-reference-data-and-panel-pipeline.md); that spec only consumes the locked constant.

Notebook `07_h3_resolution_density.ipynb` chooses one integer resolution and records it; it does **not** ship a global H3 cell list.

**Candidates:** start with resolutions **4 and 5** (indicative ~50–150 km edge scale); optionally probe one coarser/finer neighbor if metrics are ambiguous.

**Metrics to compare** (report **twice** where noted: `exact_coords` only, and `exact_coords + subnational_centroid`):

| Metric | Intent |
|--------|--------|
| Share of detections assignable to an H3 cell | Tier 1 eligibility (exact-only vs exact+centroid) |
| Cells with ≥1 VectorNet detection | Vector coverage density |
| Cells with ≥1 virus detection among Tier 1-eligible rows | Virus Tier 1 density (exact-only vs exact+centroid) |
| Share of virus Tier 1 rows whose H3 cell also has VectorNet in the same `year`×`month`×`vector_group` | Empty-join / co-occurrence pressure under each geo mode |
| Median detections per occupied cell | Over-fragmentation vs lumping |
| Mix of `geo_precision` among Tier 1 virus rows | Transparency on how much Tier 1 relies on centroids |

**Selection rule:** pick the finest resolution that still yields a usable Tier 1 co-occurrence rate and stable cell occupancy for modelling under the **exact + centroid** mode (the locked production path); also document exact-only metrics as a sensitivity check. Prefer interpretability over micro-cells with almost no overlaps.

**Decision (2026-11):** `H3_RESOLUTION = 4` (`vector_guard.resolve.H3_RESOLUTION`). Under `exact_plus_centroid`, res 4 retains ~3× the hex×month×`vector_group` co-occurring virus rows of res 5 (~128 vs ~45) with stable median occupancy (~3–4 virus detections per occupied cell). Res 5 over-fragments relative to VectorNet coverage. Res 3 was probed as a coarser neighbor (~335 co-occurring rows) but is outside the primary candidate band; production stays at 4. Absolute co-occurrence remains sparse (Europe/Med vector extract vs worldwide virus extract); the **vector-coverage** training filter still applies at merge (any selected interim vector source). Details: [`notebooks/01_sources/07_h3_resolution_density.ipynb`](../../notebooks/01_sources/07_h3_resolution_density.ipynb).

To inspect an `h3_cell` ID on a map manually, use the [H3 Viewer](https://clupasq.github.io/h3-viewer/).

### Geographic scope notes

- H3 makes the **spatial key** portable worldwide even when VectorNet coverage is Europe / Mediterranean–heavy.
- A truly worldwide **model** may still need non-EU vector sources later; this strategy only standardizes the join geometry.
- Extra-European virus rows with GPS or resolvable subnational centroids can enter Tier 1; country-only rows stay at Tier 2.
- **Training scope (locked):** worldwide join keys are allowed, but a unit enters the **supervised training panel** only if **VectorNet has coverage** in that unit (observed VectorNet month). Virus-only units may remain for descriptive EDA. Full filter and panel contract: [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md).

### Temporal alignment

Parse VectorNet `eventDate` and virus `collection_date` (all sources) into comparable windows:

| Field | Rule |
|-------|------|
| `year` | Required for inclusion in the modelling panel |
| `month` | Required for inclusion in the modelling panel (panel row grain) |
| `season` | Optional later fallback if month coverage proves too sparse; not the default grain |
| Date ranges | VectorNet often uses interval dates (`start/end`); use interval midpoint or start year-month consistently and record the rule in code |

**Panel row grain (locked):** each supervised row is an observed VectorNet unit at **`year` × `month`**, plus spatial key, `vector_group`, and **`pathogen_name`**. Do not match on exact calendar days.

**Pathogen label timing (locked — causal):** pathogen outcomes are **not** required to share the same calendar month as the vector row. Framed host-class labels use inclusive `[T, T+24]` in the same `h3_cell` × **`pathogen_name`**; history features use months strictly before T — see [Aggregation into modelling units](#aggregation-into-modelling-units) and [`specs/008`](../008-causal-monthly-panel/spec.md).

Pipeline ownership and exclusion rules for missing month: [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md).

### Ecological (taxonomic) link

Do **not** join every pathogen to every vector taxon.

1. Tag each virus row with `vector_group` ∈ {`mosquito`, `tick`, `biting_midge`, `sandfly`} using the taxonomy table in the virus dataset spec (`pathogen_name` → `vector_group`).
2. Map VectorNet `scientificName` (and family/order cues) into the same `vector_group`.
3. **Explode** each VectorNet place–time × `vector_group` unit to **all** pathogens in that group from `VIRUS_VECTOR_TAXON_MAP` (full factorial negatives). Mosquito units get mosquito-borne pathogens only; tick units get tick-borne pathogens only; and so on.
4. Restrict label attachment so mosquito vector features inform mosquito-pathogen rows, tick features inform tick-pathogen rows, etc.
5. Finer competence (e.g. `Culex` / `Aedes` for West Nile) is a **feature**, not a hard join gate for v1 — via `vectors_species_monthly` / future feature prep ([`specs/007`](../007-processed-monthlies/spec.md)).

### Aggregation into modelling units

#### Panel row semantics (framed — causal monthly)

Framed supervised rows are defined in [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md):

`(h3_cell, year, month, scientific_name, pathogen_name)`

Construction outline (canonical detail in `specs/001`):

1. Start from locked `vectors_species_monthly` ([`specs/007`](../007-processed-monthlies/spec.md)).
2. Explode onto every `pathogen_name` mapped to the row’s `vector_group` in `VIRUS_VECTOR_TAXON_MAP`.
3. Attach host-class labels and history from locked `virus_monthly` ([`specs/007`](../007-processed-monthlies/spec.md)) under TIME-F (features strictly before T; labels in `[T, T+24]` — [`specs/008`](../008-causal-monthly-panel/spec.md)).

Do **not** synthesize empty calendar months after the first vector hit; skeletons stay observed vector months. Group-level “any virus in `vector_group`” labels are **not** part of the framed panel.

#### Zone eligibility (A3 — locked)

Per `(h3_cell, vector_group)` (Tier 1), compute the first VectorNet detection time (`first_vector_year` / `first_vector_month`). The zone is treated as vector-eligible **from that first hit onward**. A3 is a **vector establishment** clock — **not** per pathogen. It does **not** fill months without traps. Used when building unit / monthly aggregates and the causal panel ([`specs/007`](../007-processed-monthlies/spec.md), [`specs/008`](../008-causal-monthly-panel/spec.md)).

#### Pathogen labels relative to row time `T` (framed)

Canonical host-class labels live in [`specs/008`](../008-causal-monthly-panel/spec.md):

| Label family | Rule |
|--------------|------|
| Supervised targets (declare one per run) | `pathogen_within_2y_vector_host` or `pathogen_within_2y_final_host` — detection of this `pathogen_name` in the same cell within **[T, T+24 calendar months]** in the corresponding host class |
| History features | Host-class `ever_before_*`, `months_since_last_prior_*`, `prior_12m_detection_count_*` using virus months **strictly before** T |

Country-only virus rows (`geo_precision=country_only`) do **not** invent H3 and do **not** contribute to Tier‑1 framed labels.

#### Vector features (examples)

- Presence / absence or count of detections in the row’s month (`vector_group` aggregates)
- Species composition via `vectors_species_monthly` — causal skeleton input; contracts [`specs/007`](../007-processed-monthlies/spec.md) / [`specs/008`](../008-causal-monthly-panel/spec.md)
- Share of positive vs zero `individualCount` where meaningful
- Establishment signals when published
- Sampling effort proxies (`samplingProtocol`, `sampleSizeValue`) when usable
- A3 zone clock: `first_vector_year` / `first_vector_month` (per cell × `vector_group`)

Do **not** recreate the retired unit-level `species_richness` panel column, long `modelling_panel_species` side table, or late `priority_vector_taxa` → `vector_count_*` pivot path.

#### Caveats

- Absence of a pathogen event after `T` (or within a horizon) is **not** proof of pathogen absence; treat zeros / null delays as “no reported detection in the merged feeds” (right-censored by extract end dates).
- An H3 cell with no VectorNet traps is **not** proof of vector absence (effort / coverage bias).
- Sequence detections ≠ clinical case counts; EMPRES-i / ECDC rows ≠ sequenced isolates (reporting bias remains).
- Subnational-centroid Tier 1 cells are coarser than true GPS—interpret risk at hex/admin scale, not point address scale.
- Pathogen history **only before** the first / this VectorNet observation (`pathogen_ever_before=1`, `pathogen_ever_after=0`) must **not** inflate the primary forward target.
- `vector_group` alone does not separate pathogens that share a group; species/genus features and place–time context are required for pathogen-specific discrimination.

### Auxiliary: VectorNet `dynamicProperties` pathogens

Sparse VectorNet rows may embed pathogen JSON (e.g. `{"pathogen": "West Nile virus"}`) when that column is present in a given archive revision. Use them only as:

- Optional **validation** against multi-source pathogen-specific labels in overlapping H3 / country units, or
- Enrichment flags

They are **not** a substitute for the multi-source virus dataset in [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md).

### Non-goals (this strategy)

- Predicting exact first-introduction day at a site
- Using NUTS as the primary worldwide join key (centroids → H3 only)
- On-the-fly geocoding of unmatched free-text localities outside `subnational_locations.csv`
- Hard species–pathogen competence filters as join gates (features only in v1)
- Owning `data/external/` reference contracts (see [`specs/005`](../005-reference-external-data/spec.md)), interim resolve contracts (see [`specs/006`](../006-interim-resolve-normalize/spec.md)), processed monthlies (see [`specs/007`](../007-processed-monthlies/spec.md)), or remaining ladder / DAG contracts (see [`specs/04`](../04-reference-data-and-panel-pipeline.md))

### Implemented in

Join design from this spec is implemented through reference, H3 density, clean, monthly aggregate, and causal merge notebooks (`05`–`12`) with `H3_RESOLUTION=4`. Reference CSVs: [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md). Interim resolve: [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md). Monthlies: [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md). Ladder / DAG: [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md). Framed modelling panel: [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md). Build status: [`ROADMAP.md`](../../ROADMAP.md).

### Related project files

| Path | Role |
|------|------|
| [`specs/01-vector-dataset-selection.md`](../01-vector-dataset-selection.md) | VectorNet source |
| [`specs/003-virus-dataset-selection/spec.md`](../003-virus-dataset-selection/spec.md) | Multi-source virus feeds + pathogen ↔ vector_group table |
| [`specs/005-reference-external-data/spec.md`](../005-reference-external-data/spec.md) | Committed `data/external/` reference / master / lookup tables |
| [`specs/006-interim-resolve-normalize/spec.md`](../006-interim-resolve-normalize/spec.md) | Interim resolve steps / 08–09 contracts (consumes locked `H3_RESOLUTION`) |
| [`specs/007-processed-monthlies/spec.md`](../007-processed-monthlies/spec.md) | Processed monthly aggregates (`08d` / `09d`) |
| [`specs/04-reference-data-and-panel-pipeline.md`](../04-reference-data-and-panel-pipeline.md) | Storage ladder / notebook DAG |
| [`specs/008-causal-monthly-panel/spec.md`](../008-causal-monthly-panel/spec.md) | Causal monthly modelling handoff |
| [`README.md`](../../README.md) | Intended approach (join to common geo–temporal units) |
| [`ROADMAP.md`](../../ROADMAP.md) | Build status (data foundation Done; EDA / models next) |
| [`notebooks/01_sources/README.md`](../../notebooks/01_sources/README.md) | Construction runbook (notebook order) |
