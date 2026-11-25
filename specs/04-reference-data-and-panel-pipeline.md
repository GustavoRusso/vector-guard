# Reference data and modelling-panel pipeline

Decision record for **processed** artifact contracts (monthlies, species side table), the **storage ladder**, and the **notebook DAG / merge** steps that feed the causal monthly panel. **Interim resolve & normalize** (08/09 ladders, interim schemas, host_group classify) are owned by [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md). **Committed `data/external/` reference / master / lookup tables** are owned by [`specs/005-reference-external-data/spec.md`](005-reference-external-data/spec.md) — this document only points and lists consumers.

| Field | Value |
|-------|-------|
| Status | **Long species side table** + monthly aggregates locked (`H3_RESOLUTION=4`, A3 clock); notebook `10` → `modelling_panel_species.parquet` (+ slim manifest); **framed modelling panel** = causal monthly ([`specs/05`](05-causal-monthly-panel.md), notebook `12`); **vectors species-monthly** (`08d`) and **virus monthly** (`09d`) locked; pathogen-long `modelling_panel.parquet` **retired**; interim resolve locked in [`specs/006`](006-interim-resolve-normalize/spec.md) |
| Decision date | 2026-11 (initial pipeline); 2026-11 (multi-source virus extract + subnational centroid reference); 2026-11 (`H3_RESOLUTION=4`); 2026-11 (A3 zone clock); 2026-11 (long species composition side table + late priority pivot); 2026-11 (vectors species-monthly H3 aggregate); 2026-11 (virus monthly H3 aggregate); 2026-11 (retire pathogen-long modelling_panel; framed handoff = causal); 2026-11 (interim resolve absorbed into [`specs/006`](006-interim-resolve-normalize/spec.md)) |
| Spec order | `04` (after spatial-temporal matching strategy; alongside interim resolve [`specs/006`](006-interim-resolve-normalize/spec.md)) |
| Depends on | [`specs/004-spatial-temporal-matching/spec.md`](004-spatial-temporal-matching/spec.md), [`specs/005-reference-external-data/spec.md`](005-reference-external-data/spec.md) (`data/external/`), [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md) (interim), [`specs/01-vector-dataset-selection.md`](01-vector-dataset-selection.md), [`specs/003-virus-dataset-selection/spec.md`](003-virus-dataset-selection/spec.md) |

## Locked pipeline decisions

| Decision                | Choice                                                                                                                                                                                                                                                                                                                                                                         |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Geographic keys         | Worldwide join keys allowed (H3 / ISO-2)                                                                                                                                                                                                                                                                                                                                       |
| Tier 1 paths            | Exact / backfilled GPS **or** curated subnational / NUTS3 centroids → `(lat, lon)` → `h3_cell` (see [`specs/004`](004-spatial-temporal-matching/spec.md))                                                                                                                                                                                                                                                                 |
| Training filter         | A unit enters the **training** panel only if **vector coverage** exists in that unit (observed interim vector month from any selected source); virus-only units may appear in descriptive EDA, not as supervised rows that imply vector context                                                                                                                                |
| Framed panel row semantics | **Causal monthly** — one row per `(h3_cell, year, month, scientific_name, pathogen_name)`; contract [`specs/05`](05-causal-monthly-panel.md)                                                                                                                                                                                                                                 |
| Pathogen explosion      | Full factorial on the causal skeleton: every observed species-month × **all** pathogens in `VIRUS_VECTOR_TAXON_MAP` for that `vector_group` (explicit negatives) — see [`specs/05`](05-causal-monthly-panel.md)                                                                                                                                                              |
| Zone eligibility        | **A3** — per `(h3_cell, vector_group)`, zone clock from **first** interim vector detection onward (`first_vector_year` / `first_vector_month`); **not** per pathogen; no synthetic empty months                                                                                                                                                                                |
| Vector raw extract      | Multi-source: VectorNet observations (primary) + SPVECTORSURV (secondary densifier) — contract in [`specs/01`](01-vector-dataset-selection.md); unioned in notebook `08` ([`specs/006`](006-interim-resolve-normalize/spec.md))                                                                                                                                              |
| Vector interim `source` | Closed vocabulary on interim vectors — canonical: [`specs/006`](006-interim-resolve-normalize/spec.md)                                                                                                                                                                                                                                                                         |
| Primary labels (framed) | `pathogen_within_2y_vector_host` and `pathogen_within_2y_final_host` (declare one per run; never OR-pool) — [`specs/05`](05-causal-monthly-panel.md)                                                                                                                                                                                                                          |
| Temporal grain          | Causal / species / monthly rows: `year` **×** `month`. Host-class labels use inclusive `[T, T+24]` (see [`specs/05`](05-causal-monthly-panel.md))                                                                                                                                                                                                                             |
| Vector species features | Panel: group aggregates + `species_richness` only (no merge-time `vector_count_*`). Full composition in long `modelling_panel_species.parquet` (unit × `scientific_name`). EDA/prep: unit-grain pivot of the **locked** closed set from `priority_vector_taxa.csv` → `vector_count_<feature_slug>` (0 if absent); frequency pivots of the full long table are exploratory only |
| Vectors species-monthly | Additive H3-only training aggregate from interim vectors: `(h3_cell, year, month, scientific_name, vector_group)` → `individual_count` / `observation_count` / `sampling_protocol_count`; notebook `08d` → `data/03_processed/vectors_species_monthly.parquet`. **Not** a replacement for `modelling_panel_species`                                                            |
| Virus monthly           | Additive H3-only analysis aggregate from interim viruses: `(h3_cell, country_iso2, year, month, pathogen_name, host_group, host)` → `detections_count`; notebook `09d` → `data/03_processed/virus_monthly.parquet`. **Not** consumed by merge notebook `10`                                                                                                                    |
| H3 resolution           | `4` — canonical: [`specs/004`](004-spatial-temporal-matching/spec.md) § [H3 resolution](004-spatial-temporal-matching/spec.md#h3-resolution); constant `vector_guard.resolve.H3_RESOLUTION`                                                                                                                                                                                     |
| Virus raw extract       | Multi-source unified `virus_detections.tsv` (ENA `sequence` + `read_run`/`sample`, BV-BRC, Pathoplexus, EMPRES-i, ECDC) — contract in [`specs/003`](003-virus-dataset-selection/spec.md)                                                                                                                                                                                              |
| Virus `host_group`      | Interim classify on `viruses_normalized.parquet` — canonical: [`specs/006`](006-interim-resolve-normalize/spec.md); notebook `10` does **not** consume it; causal panel (`12` / [`specs/05`](05-causal-monthly-panel.md)) does via `virus_monthly`                                                                                                                              |
| Pipeline scope          | Virus extract + reference + H3 + clean + species + causal merge (`03`–`12`); framed modelling panel at `data/03_processed/causal_monthly_panel.parquet`                                                                                                                                                                                                                        |

Join geometry, tier rules, and the **H3 resolution decision** remain defined in [`specs/004-spatial-temporal-matching/spec.md`](004-spatial-temporal-matching/spec.md). Interim resolve & normalize (08/09) are owned by [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md). This spec owns **processed monthlies, storage ladder, notebook DAG, and the merge / species-side-table contract**. Committed `data/external/` reference CSVs are owned by [`specs/005-reference-external-data/spec.md`](005-reference-external-data/spec.md).

## Data ladder

```text
data/
  01_raw/        # extracts only (gitignored); notebooks 01, 01b, 03
  external/      # committed master/lookup tables; notebooks 05, 06, 06b — see specs/005
  02_interim/    # normalized vector / virus row tables; notebooks 08, 09
  03_processed/  # causal monthly panel + species side table + manifests; vectors species-monthly; virus monthly; notebooks 08d, 09d, 10, 12
```

| Layer | Contents | Commit? |
|-------|----------|---------|
| `01_raw/` | VectorNet DwC-A (`vector/`); SPVECTORSURV DwC-A (`vector_spvectorsurv/`); multi-source `virus_detections.tsv` (+ per-extract `manifest.json`) | No (re-fetch documented in README) |
| `external/` | Countries, subnational centroids, vector taxon → group maps, host → `host_group` aliases, priority taxa, pathogen ↔ group mirror (small) — contract [`specs/005`](005-reference-external-data/spec.md) | Yes |
| `02_interim/` | Per-side normalized detections (+ rebuildable unmatched region / host lists); vectors carry `source` — contract [`specs/006`](006-interim-resolve-normalize/spec.md) | Usually no (rebuildable) |
| `03_processed/` | Causal monthly panel + long species composition table + manifests; vectors species-monthly; virus monthly | Prefer commit if small; else document rebuild |

## Reference data (`data/external/`) — pointer

**Canonical owner:** [`specs/005-reference-external-data/spec.md`](005-reference-external-data/spec.md) (what counts as reference data, commit policy, columns, generation notebooks `05` / `06` / `06b`, unmatched-region / unmatched-host curation handoffs).

This pipeline spec **consumes** those tables; it does **not** redefine their column or generation contracts.

| Artifact | Consumed here for |
|----------|-------------------|
| `countries.csv` | Interim country resolve ([`specs/006`](006-interim-resolve-normalize/spec.md)); VectorNet ISO-2 validation; QA / scope flags |
| `subnational_locations.csv` | Path B centroids at interim resolve ([`specs/006`](006-interim-resolve-normalize/spec.md)) |
| `vector_taxon_groups.csv` | Interim vector tagging / arthropod host heuristics ([`specs/006`](006-interim-resolve-normalize/spec.md)) |
| `pathogen_vector_group.csv` | Ecological filter / pathogen explosion (mirror of code map; authority remains [`specs/003`](003-virus-dataset-selection/spec.md) + `VIRUS_VECTOR_TAXON_MAP`) |
| `host_groups.csv` | Virus interim `host_group` classify ([`specs/006`](006-interim-resolve-normalize/spec.md)); not merge notebook `10` |
| `priority_vector_taxa.csv` | Late EDA/prep pivot only — **not** merge panel columns |

**Also owned here (not reference CSVs):** causal / species / monthly **output** contracts (see locked decisions and sections below). **H3 resolution** (value, selection process, metrics, rationale) is owned by [`specs/004`](004-spatial-temporal-matching/spec.md). Interim clean assigns `h3_cell` at that locked constant ([`specs/006`](006-interim-resolve-normalize/spec.md)).

### H3 resolution — pointer

Canonical decision: [`specs/004-spatial-temporal-matching/spec.md`](004-spatial-temporal-matching/spec.md) § [H3 resolution](004-spatial-temporal-matching/spec.md#h3-resolution) (`H3_RESOLUTION=4`). Notebook `07_h3_resolution_density.ipynb` runs the density check; no worldwide H3 dump. Interim resolve / DAG consumers use the locked constant ([`specs/006`](006-interim-resolve-normalize/spec.md)).

### Interim resolve & normalize — pointer

**Canonical owner:** [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md) (country / coords / time ladders, Path B parity, virus date formats, ecology tagging on interim rows, vectors / viruses interim contracts, host_group classify, notebooks `08` / `09`).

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
  species["10_merge_modelling_panel"]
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
  cleanV --> species
  cleanU --> aggVirus
  aggSpecies --> causal
  aggVirus --> causal
  causal --> edaNb
  edaNb --> featuresNb
  featuresNb --> modelingNb
```

| Step | Notebook | Writes | Reads |
|------|----------|--------|-------|
| Extract vectors (primary) | `notebooks/01_sources/01_extract_vectors.ipynb` | `data/01_raw/vector/` | VectorNet DwC-A URL — [`specs/01`](01-vector-dataset-selection.md) |
| Extract vectors (secondary) | `notebooks/01_sources/01b_extract_spvectorsurv.ipynb` | `data/01_raw/vector_spvectorsurv/` | SPVECTORSURV IPT DwC-A URL — [`specs/01`](01-vector-dataset-selection.md) |
| Extract viruses | `notebooks/01_sources/03_extract_viruses.ipynb` | `data/01_raw/virus/virus_detections.tsv` + `manifest.json` | Multi-source feeds — contract in [`specs/003`](003-virus-dataset-selection/spec.md) |
| Source inspect vectors | `notebooks/01_sources/02_inspect_vectors.ipynb` | Insights / cleaning rules only | raw VectorNet (+ SPVECTORSURV when present) |
| Source inspect viruses | `notebooks/01_sources/04_inspect_viruses.ipynb` | Insights / cleaning rules only | raw viruses |
| Country + subnational reference | `notebooks/01_sources/05_reference_countries.ipynb` | `data/external/countries.csv`, `data/external/subnational_locations.csv` | Contract [`specs/005`](005-reference-external-data/spec.md); unmatched list from `09` |
| Vector group map + pathogen mirror + priority taxa | `notebooks/01_sources/06_reference_vector_groups.ipynb` | `data/external/vector_taxon_groups.csv`; `pathogen_vector_group.csv`; `priority_vector_taxa.csv` | Contract [`specs/005`](005-reference-external-data/spec.md) |
| Host → `host_group` aliases | `notebooks/01_sources/06b_reference_host_groups.ipynb` | `data/external/host_groups.csv` | Contract [`specs/005`](005-reference-external-data/spec.md) |
| H3 density check | `07_h3_resolution_density.ipynb` | Decision recorded in [`specs/004`](004-spatial-temporal-matching/spec.md) + `vector_guard.resolve.H3_RESOLUTION`; no world H3 dump | lat/lon from both sides under exact-only and exact+centroid modes |
| Clean vectors | `notebooks/01_sources/08_clean_vectors.ipynb` | `data/02_interim/vectors_normalized.parquet` (incl. `source`) | Contract [`specs/006`](006-interim-resolve-normalize/spec.md) |
| Aggregate vectors species-monthly | `notebooks/01_sources/08d_aggregate_vectors_species_monthly.ipynb` | `data/03_processed/vectors_species_monthly.parquet` | `vectors_normalized.parquet` |
| Clean viruses | `notebooks/01_sources/09_clean_viruses.ipynb` | `viruses_normalized.parquet`; unmatched region/host lists | Contract [`specs/006`](006-interim-resolve-normalize/spec.md) |
| Aggregate virus monthly | `notebooks/01_sources/09d_aggregate_virus_monthly.ipynb` | `data/03_processed/virus_monthly.parquet` | `viruses_normalized.parquet` |
| **Species side table** | `notebooks/01_sources/10_merge_modelling_panel.ipynb` | `data/03_processed/modelling_panel_species.parquet` + `modelling_panel_manifest.json` | interim vectors only (**not** `priority_vector_taxa.csv`; **not** viruses / `host_group`) |
| **Causal monthly panel** | `notebooks/01_sources/12_merge_causal_monthly_panel.ipynb` | `data/03_processed/causal_monthly_panel.parquet` + `causal_monthly_panel_manifest.json` | `vectors_species_monthly` + `virus_monthly` + pathogen map — [`specs/05`](05-causal-monthly-panel.md) |
| EDA | `notebooks/02_eda/` | Descriptive analysis (coverage, missingness, target, plots) | causal monthly panel ([`specs/05`](05-causal-monthly-panel.md)); optional species side table |
| Feature prep | `notebooks/03_features/` | Causal panel prep + optional late species pivot + feature handoff | causal monthly panel; optional species side table + `priority_vector_taxa.csv` |
| Model training | `notebooks/04_modeling/` | Train / tune / compare (see ROADMAP); feeds `train.py` | feature handoff from `03_features` |

Source inspect notebooks (`02`, `04` under `notebooks/01_sources/`) diagnose quality and relevance; they do **not** own the final modelling table and are **not** the project EDA deliverable. Cleaning notebooks apply [`specs/006`](006-interim-resolve-normalize/spec.md); notebook `10` owns the species side-table contract; notebook `12` owns the causal panel ([`specs/05`](05-causal-monthly-panel.md)).

Virus raw extract schema, feeds, and taxonomy: [`specs/003-virus-dataset-selection/spec.md`](003-virus-dataset-selection/spec.md) (notebook `03` implements that contract).

## Processed aggregates (from interim)

Interim resolve contracts and 08/09 schemas: [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md). Ecological join principle: [`specs/004`](004-spatial-temporal-matching/spec.md#ecological-taxonomic-link). At merge / causal construction: aggregate interim vectors at `(spatial key, year, month, vector_group)`; explode to pathogens via `pathogen_vector_group.csv` / `VIRUS_VECTOR_TAXON_MAP`; attach labels within the same `vector_group` ([`specs/05`](05-causal-monthly-panel.md)). Species features at merge: `species_richness` + long `modelling_panel_species` (below); late EDA/prep pivot of `priority_vector_taxa.csv` → `vector_count_<feature_slug>`.

### Vectors species-monthly contract (`vectors_species_monthly.parquet`)

Written by notebook `08d` from `vectors_normalized.parquet` (VectorNet + SPVECTORSURV). Additive **vector-only** training / analysis table — **not** a replacement for `modelling_panel_species.parquet` and **not** pathogen-long.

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

### Virus monthly contract (`virus_monthly.parquet`)

Written by notebook `09d` from `viruses_normalized.parquet`. Additive **virus-side** analysis table — **not** consumed by merge notebook `10`.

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

## Merge step — species side table (+ framed panel pointer)

**Goal:** long species composition table for optional late pivot / composition analysis; framed supervised modelling uses the **causal monthly** panel ([`specs/05`](05-causal-monthly-panel.md)).

Join / label principles for framed modelling: [`specs/004`](004-spatial-temporal-matching/spec.md#aggregation-into-modelling-units) + [`specs/05`](05-causal-monthly-panel.md).

### Retired: pathogen-long `modelling_panel.parquet`

The pathogen-long supervised table formerly written by notebook `10` (`modelling_panel.parquet` with `pathogen_within_5y` / `pathogen_within_10y`) is **retired**. Do not recreate it. Framed consumers load `causal_monthly_panel.parquet` only.

### Species side table — `modelling_panel_species`

Authoritative schema for `data/03_processed/modelling_panel_species.parquet`, written by notebook `10` from interim vector unit aggregates (Tier 1 + Tier 2 with `spatial_tier`).

**Grain:** one row per observed vector **unit** × distinct `scientific_name` with `detection_count >= 1`. **No** `pathogen_name`. No zero-filled absent taxa. Column set below is complete (`SPECIES_LONG_COLS` in [`src/vector_guard/panel_features.py`](../src/vector_guard/panel_features.py)).

| Column | Meaning |
|--------|---------|
| `spatial_tier` | `h3` or `country` |
| `h3_cell` | Tier 1 key; null on Tier 2 |
| `country_iso2` | Tier 2 key / Tier 1 metadata |
| `year`, `month` | Vector unit window |
| `vector_group` | Ecological group |
| `scientific_name` | Exact interim vector name present in that unit |
| `detection_count` | Count of interim vector `record_id`s for that name in the unit |

**Unit skeleton:** aggregate observed interim vector months at `(spatial key, year, month, vector_group)` with A3 `first_vector_*` on the unit; do **not** synthesize empty months. Prefer Tier 1 when the vector side supports H3.

**Late pivot (optional, EDA / prep):** restrict this side table to selected unit keys → pivot the closed `priority_vector_taxa.csv` set to `vector_count_<feature_slug>` (absent → 0) → left-merge onto an analysis table when needed. Frequency pivots of the full long table are exploratory EDA only.

### Outputs

| Path | Role |
|------|------|
| `data/03_processed/causal_monthly_panel.parquet` | **Framed** modelling handoff — [`specs/05`](05-causal-monthly-panel.md) |
| `data/03_processed/modelling_panel_species.parquet` | Long species composition (unit × `scientific_name`); input to optional late pivot |
| `data/03_processed/vectors_species_monthly.parquet` | H3 × month × species vector effort aggregate (notebook `08d`; causal input) |
| `data/03_processed/virus_monthly.parquet` | H3 × month × pathogen × host detection aggregate (notebook `09d`; causal input) |
| Species manifest fields | `H3_RESOLUTION`; `eligibility=from_first_vector`; `tier1_key` / `tier2_key` (unit keys, no `pathogen_name`); **species side-table path + row count**; date range; training filter (**vector coverage**, any interim `source`); SHA-256 from VectorNet **and** SPVECTORSURV raw manifests when available |

Consumers: `notebooks/02_eda/` / `03_features/` / `04_modeling/` / `train.py` load the **causal** panel ([`specs/05`](05-causal-monthly-panel.md)) with a declared `pathogen_within_2y_*` target; species table remains available for optional composition / late pivot.

## Non-goals (remaining pipeline)

- Changing `H3_RESOLUTION` without re-running notebook `07` and rebuilding interim + species + causal panel
- Shipping full NUTS polygon dumps or calling live geocoders for unmatched free-text (interim guardrails: [`specs/006`](006-interim-resolve-normalize/spec.md))
- Committing `data/01_raw/` extracts
- Recreating the retired pathogen-long `modelling_panel.parquet`
- Hard species–pathogen competence matrix as a join filter (priority taxa are late-pivot features only)
- Putting wide `vector_count_*` on notebook `10` outputs, or using a frequency-open species column set as the modelling handoff
- Adding normalized `host_vector_taxon` / persisting `isolation_source` on interim viruses (deferred — [`specs/006`](006-interim-resolve-normalize/spec.md))
- Defining ML architecture beyond the causal panel + optional late-pivot species helpers above

## Status

Pipeline through the **long species side table** (notebook `10`), **monthly aggregates** (`08d` / `09d`), and **causal monthly panel** (notebook `12` / [`specs/05`](05-causal-monthly-panel.md)) is locked (`H3_RESOLUTION=4`). Interim resolve & normalize (08/09, including multi-source vector `source` and virus `host_group`) are locked in [`specs/006`](006-interim-resolve-normalize/spec.md); causal panel consumes `host_group` via `virus_monthly`. Framed consumers use a declared `pathogen_within_2y_*` target. Further EDA, models, and `train.py` are tracked in [`ROADMAP.md`](../ROADMAP.md).

## Related project files

| Path | Role |
|------|------|
| [`specs/004-spatial-temporal-matching/spec.md`](004-spatial-temporal-matching/spec.md) | Tier geometry, Path A/B into H3, **H3_RESOLUTION** decision, ecological link, framed panel principles |
| [`specs/005-reference-external-data/spec.md`](005-reference-external-data/spec.md) | Committed `data/external/` reference / master / lookup tables |
| [`specs/006-interim-resolve-normalize/spec.md`](006-interim-resolve-normalize/spec.md) | Interim resolve & normalize (08/09 contracts) |
| [`specs/05-causal-monthly-panel.md`](05-causal-monthly-panel.md) | Framed causal monthly modelling handoff |
| [`specs/01-vector-dataset-selection.md`](01-vector-dataset-selection.md) | Vector sources (VectorNet primary + SPVECTORSURV secondary) |
| [`specs/003-virus-dataset-selection/spec.md`](003-virus-dataset-selection/spec.md) | Multi-source virus feeds, unified schema, pathogen ↔ vector_group |
| [`README.md`](../README.md) | Data ladder and intended approach |
| [`ROADMAP.md`](../ROADMAP.md) | Build status (data foundation Done; EDA / models next) |
