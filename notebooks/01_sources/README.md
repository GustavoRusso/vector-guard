# Dataset construction (`01_sources`)

Rebuild the **causal monthly** modelling panel used by staged analysis notebooks (`02_eda` → `03_features` → `04_modeling`) and [`train.py`](../../train.py), plus supporting monthly aggregates.

**Primary modelling output:** [`data/03_processed/causal_monthly_panel.parquet`](../../data/03_processed/) (+ `causal_monthly_panel_manifest.json`) — notebook `12`, contract [`specs/008`](../../specs/008-causal-monthly-panel/spec.md).

**Also produced here:** monthly aggregates from `08d` / `09d` (`vectors_species_monthly.parquet`, `virus_monthly.parquet`) — contract [`specs/007`](../../specs/007-processed-monthlies/spec.md).

This folder supports **Reproducibility** / Data. It is **not** the EDA deliverable area — EDA, feature prep, and model training use the causal panel under `notebooks/02_eda/`, `03_features/`, and `04_modeling/`.

Design decisions live in [`specs/`](../../specs/). Do not invent join rules, schemas, or pipeline contracts here; update the relevant spec when a decision changes.

## Specs (authority)

| Spec | Topic |
|------|-------|
| [`specs/002`](../../specs/002-vector-dataset-selection/spec.md) | Vector sources (VectorNet primary + SPVECTORSURV secondary) |
| [`specs/003`](../../specs/003-virus-dataset-selection/spec.md) | Multi-source virus extract |
| [`specs/004`](../../specs/004-spatial-temporal-matching/spec.md) | Spatial–temporal join (incl. H3 resolution) |
| [`specs/005`](../../specs/005-reference-external-data/spec.md) | Committed `data/external/` reference / master / lookup tables |
| [`specs/006`](../../specs/006-interim-resolve-normalize/spec.md) | Interim resolve & normalize (notebooks `08` / `09`) |
| [`specs/007`](../../specs/007-processed-monthlies/spec.md) | Processed monthly aggregates (notebooks `08d` / `09d`) |
| [`specs/001-panel-pipeline`](../../specs/001-panel-pipeline/spec.md) | Storage ladder / notebook DAG / pipeline orchestration |
| [`specs/008`](../../specs/008-causal-monthly-panel/spec.md) | Causal monthly modelling handoff (grain, TIME-F, host-class labels) |
| [`README.md`](../../README.md) | Repo layout / deliverable → path map |

## Notebook sequence

Run in order when rebuilding from scratch (or re-run from the step that changed):

| Notebook | Role | Typical outputs |
|----------|------|-----------------|
| [`01_extract_vectors.ipynb`](01_extract_vectors.ipynb) | Fetch VectorNet DwC-A | `data/01_raw/vector/` + `manifest.json` |
| [`01b_extract_spvectorsurv.ipynb`](01b_extract_spvectorsurv.ipynb) | Fetch SPVECTORSURV DwC-A (Spain densifier) | `data/01_raw/vector_spvectorsurv/` + `manifest.json` |
| [`02_inspect_vectors.ipynb`](02_inspect_vectors.ipynb) | Vector construction QA | — |
| [`03_extract_viruses.ipynb`](03_extract_viruses.ipynb) | Multi-source virus extract | `data/01_raw/virus/virus_detections.tsv` + `manifest.json` |
| [`04_inspect_viruses.ipynb`](04_inspect_viruses.ipynb) | Virus construction QA | — |
| [`05_reference_countries.ipynb`](05_reference_countries.ipynb) | Countries + subnational centroids | `data/external/countries.csv`, `subnational_locations.csv` |
| [`06_reference_vector_groups.ipynb`](06_reference_vector_groups.ipynb) | Taxon → `vector_group` (both vector sources); pathogen mirror | `vector_taxon_groups.csv`, `pathogen_vector_group.csv` |
| [`06b_reference_host_groups.ipynb`](06b_reference_host_groups.ipynb) | Host → `host_group` aliases | `data/external/host_groups.csv` |
| [`07_h3_resolution_density.ipynb`](07_h3_resolution_density.ipynb) | H3 resolution density check | Decision recorded in [`specs/004`](../../specs/004-spatial-temporal-matching/spec.md) (`H3_RESOLUTION=4`) |
| [`08_clean_vectors.ipynb`](08_clean_vectors.ipynb) | Normalize + union vectors (`source` tag) | `data/02_interim/vectors_normalized.parquet` |
| [`08b-vector_h3_coverage.ipynb`](08b-vector_h3_coverage.ipynb) | Vector H3 / spatial coverage exploration |
| [`08c-vectors-source-visualization.ipynb`](08c-vectors-source-visualization.ipynb) | Interim vector source / effort visualization |
| [`08d_aggregate_vectors_species_monthly.ipynb`](08d_aggregate_vectors_species_monthly.ipynb) | H3 × month × species effort aggregate | `data/03_processed/vectors_species_monthly.parquet` |
| [`09_clean_viruses.ipynb`](09_clean_viruses.ipynb) | Normalize viruses (incl. `host_group`) | `viruses_normalized.parquet`; `virus_unmatched_regions.csv`; `virus_unmatched_hosts.csv` |
| [`09b-virus_h3_coverage.ipynb`](virus_h3_coverage.ipynb) | Virus H3 / spatial coverage exploration |
| [`09c-viruses-source-visualization.ipynb`](09c-viruses-source-visualization.ipynb) | Interim virus source visualization |
| [`09d_aggregate_virus_monthly.ipynb`](09d_aggregate_virus_monthly.ipynb) | H3 × month × pathogen × host aggregate | `data/03_processed/virus_monthly.parquet` |
| [`11-modelling_panel_visualization.ipynb`](11-modelling_panel_visualization.ipynb) | Preview processed monthlies | `vectors_species_monthly` / `virus_monthly` heads |
| [`12_merge_causal_monthly_panel.ipynb`](12_merge_causal_monthly_panel.ipynb) | Causal monthly modelling handoff (species-month × pathogen; host-class 2y labels) | `causal_monthly_panel.parquet` + `causal_monthly_panel_manifest.json` — see [`specs/008`](../../specs/008-causal-monthly-panel/spec.md) |

## Refresh raw extracts

Raw extracts under `data/01_raw/` are not committed. Source URLs, licenses, and schema: [`specs/002`](../../specs/002-vector-dataset-selection/spec.md) (vectors), [`specs/003`](../../specs/003-virus-dataset-selection/spec.md) (viruses).

```bash
# Wipes and replaces data/01_raw/vector/
jupyter notebook notebooks/01_sources/01_extract_vectors.ipynb

# Wipes and replaces data/01_raw/vector_spvectorsurv/ only (VectorNet untouched)
jupyter notebook notebooks/01_sources/01b_extract_spvectorsurv.ipynb

# Wipes and replaces data/01_raw/virus/
jupyter notebook notebooks/01_sources/03_extract_viruses.ipynb
```

Run all cells in each notebook. Loaders:

```python
from vector_guard.data import (
    load_all_vector_detections,
    load_spvectorsurv_detections,
    load_vector_detections,
    load_virus_detections,
)

vectornet = load_vector_detections()
spvectorsurv = load_spvectorsurv_detections()
vectors = load_all_vector_detections()  # both, with source
viruses = load_virus_detections()
```

## Rebuild the modelling handoff end-to-end

1. Refresh raw extracts (`01`, `01b`, `03`) if sources changed.
2. Refresh reference tables (`05`, `06`, `06b`) if country/region aliases, taxon maps, or host → `host_group` aliases changed.
3. Re-run clean steps (`08`, `09`), then monthly aggregates (`08d`, `09d`), and causal merge (`12`).
4. Confirm `data/03_processed/causal_monthly_panel.parquet` exists, then open [`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb) (decisions: [`specs/decision-01-eda-findings.md`](../../specs/decision-01-eda-findings.md); then [`03_features`](../03_features/), [`04_modeling`](../04_modeling/)).

How to load the causal panel: root [`README.md`](../../README.md) Dataset section; EDA how-to in [`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb); stage runbooks under `03_features` / `04_modeling`.
