# Vector Guard

Predict **pathogen-specific** geographic risk from observed vector activity (ideally at species/genus resolution): given vectors here, how likely is pathogen X soon?

## Problem statement

Vector-borne diseases (for example dengue, West Nile fever, Zika, or chikungunya) spread when competent vectors—such as mosquitoes or ticks—are present and environmental and ecological conditions allow transmission. The same vector group can transmit several pathogens, so prioritization needs **which** pathogen is at risk—not only whether any virus in that ecological group might appear.

Existing tools often fall into two categories:

1. **Suitability / outbreak risk** — Can this place support transmission of a given pathogen *if* introduction occurs? This is relatively tractable with entomological, environmental, and epidemiological signals.
2. **Exact introduction timing** — *When* will a pathogen first arrive at a given location? That is highly stochastic: it depends on rare human mobility events (for example an infected traveler) and is much harder to predict reliably.

**Vector Guard** focuses on the first problem: pathogen-specific forward risk from observed vector activity, scored for human prioritization—not automated clinical or operational action.

### How the solution will be used

**Users:** public-health / epidemiological surveillance operations teams.

**Decision improved:** where to intensify trapping, testing, or outreach for a **named pathogen**, relative to current judgment and simple establishment heuristics.

**Prediction timing:** ad-hoc place–time queries. At query time `(h3_cell, year, month, scientific_name, pathogen_name)`, the model may use only information allowed under the causal feature time rule (TIME-F in [`specs/008-causal-monthly-panel/spec.md`](specs/008-causal-monthly-panel/spec.md)): vector effort at that place-month and virus-derived features from months **strictly before** the query month.

**Output role:** estimated **binary forward-risk probability**; places (or query rows) are **ranked by score** for human review. The model does not prescribe an automated action.

### ML task

| Element | Definition |
|---------|------------|
| Task type | Supervised **binary classification** with scored ranking |
| Modelling panel | Causal monthly panel only ([`causal_monthly_panel.parquet`](data/03_processed/); contract [`specs/008`](specs/008-causal-monthly-panel/spec.md)) |
| Unit of observation | One row per `(h3_cell, year, month, scientific_name, pathogen_name)` |
| Features `X` | Causal features available at the query place-month (vector effort at T; host-class virus history before T). Grain and columns: [`specs/008`](specs/008-causal-monthly-panel/spec.md) |
| Targets `y` (separate runs; never OR-pooled) | `pathogen_within_2y_final_host` and `pathogen_within_2y_vector_host` — pathogen reported in-cell within **24 calendar months** in the corresponding host class |
| Horizon | Inclusive `[T, T+24 calendar months]` per [`specs/008`](specs/008-causal-monthly-panel/spec.md) |

### Success criteria and constraints

| Element | Choice |
|---------|--------|
| Primary metric | **PR-AUC** (class imbalance; false alarms costlier than misses) |
| Supporting metrics | ROC-AUC; precision@K and recall@K (K = review capacity). Prefer precision@K for ops reporting |
| Domain baseline | Score = years since first in-cell detection of the row’s `scientific_name` (from monthly vectors, causal time rule). Higher = more established. Same continuous score for both targets; optional 10y / 20y cutpoints are diagnostics only |
| Trivial baseline | Constant score = training positive rate for that pathogen × chosen host-class label |
| Acceptance | Beat the domain baseline on PR-AUC for each declared target; choose operating thresholds to favor precision over recall |
| Error cost | False alarms (wasted surveillance effort) are worse operationally than misses |
| Must not be used for | Clinical diagnosis; exact introduction timing; automated action without human review |

Additional limits (label quality, presence ≠ absence): [Known limitations](#known-limitations--next-steps).

### Project layout

Organize the repository as a **generic ML project**:

1. **Root surface** — this README, training script, prediction service, container, dependency file.
2. **Upstream dataset construction** — when inputs are not a single ready table, build the modelling dataset under `notebooks/01_sources/` into `data/03_processed/`.
3. **Staged data** — `data/01_raw/` → `data/02_interim/` → `data/03_processed/`, plus `data/external/` for lookups.
4. **Staged notebooks** — `01_sources` (dataset construction), `02_eda` (EDA), `03_features` (prep / feature handoff), `04_modeling` (train / tune / compare).

```text
vector-guard/
├── README.md
├── train.py
├── predict.py
├── Dockerfile
├── pyproject.toml
├── data/
│   ├── 01_raw/
│   ├── 02_interim/
│   ├── 03_processed/
│   └── external/
├── notebooks/
│   ├── 01_sources/
│   ├── 02_eda/
│   ├── 03_features/
│   └── 04_modeling/
├── src/vector_guard/
├── specs/
└── deploy/
```

### Deliverable areas → location

| Deliverable area | Where |
|------------------|-------|
| Problem description | This README § [Problem statement](#problem-statement) |
| EDA | [`notebooks/02_eda/01_causal_panel_eda.ipynb`](notebooks/02_eda/01_causal_panel_eda.ipynb) (how-to + analyses); decisions [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md) |
| Feature prep / modelling handoff | [`notebooks/03_features/`](notebooks/03_features/) — runbook [`notebooks/03_features/README.md`](notebooks/03_features/README.md) |
| Model training | [`notebooks/04_modeling/`](notebooks/04_modeling/) — runbook [`notebooks/04_modeling/README.md`](notebooks/04_modeling/README.md) |
| Exporting notebook to script | [`train.py`](train.py) |
| Reproducibility | [`data/`](data/) + [Dataset description](#dataset-description); rebuild via [`notebooks/01_sources/README.md`](notebooks/01_sources/README.md) |
| Model deployment | [`predict.py`](predict.py) |
| Dependency and environment management | [`pyproject.toml`](pyproject.toml) + [`uv.lock`](uv.lock) + [How to run](#how-to-run-locally-and-via-docker) |
| Containerization | [`Dockerfile`](Dockerfile) + [How to run](#how-to-run-locally-and-via-docker) |
| Cloud deployment | [`deploy/`](deploy/) + [How to run](#how-to-run-locally-and-via-docker) (optional) |

Dataset construction under `notebooks/01_sources/` maps to **Reproducibility** / Data. It is **not** the EDA deliverable area.

## Dataset description

The **framed modelling handoff** is the causal monthly panel:

| Item | Path |
|------|------|
| Causal monthly (primary) | [`data/03_processed/causal_monthly_panel.parquet`](data/03_processed/) (+ `causal_monthly_panel_manifest.json`) |
| Vectors species-monthly | [`data/03_processed/vectors_species_monthly.parquet`](data/03_processed/) |
| Virus monthly | [`data/03_processed/virus_monthly.parquet`](data/03_processed/) |

Contract: [`specs/008-causal-monthly-panel/spec.md`](specs/008-causal-monthly-panel/spec.md). Pathogen ↔ `vector_group` taxonomy: [`specs/003-virus-dataset-selection/spec.md`](specs/003-virus-dataset-selection/spec.md) § [Target virus taxonomy](specs/003-virus-dataset-selection/spec.md#target-virus-taxonomy) (code: `VIRUS_VECTOR_TAXON_MAP`; mirror CSV owned by [`specs/005`](specs/005-reference-external-data/spec.md)). Vector sources: [`specs/002-vector-dataset-selection/spec.md`](specs/002-vector-dataset-selection/spec.md). Upstream monthly aggregates: [`specs/007-processed-monthlies/spec.md`](specs/007-processed-monthlies/spec.md).

Load the causal panel (same pattern as notebooks under [`02_eda`](notebooks/02_eda/) / [`03_features`](notebooks/03_features/) / [`04_modeling`](notebooks/04_modeling/)):

```python
from pathlib import Path
import pandas as pd
from vector_guard.data import default_processed_dir, find_repo_root

REPO_ROOT = find_repo_root(Path.cwd())
PROCESSED = default_processed_dir(REPO_ROOT)
causal = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
```

To regenerate the causal panel or read how it was designed, see [`notebooks/01_sources/README.md`](notebooks/01_sources/README.md) (links to specs `01`–`05`).

## Architecture

Placeholder sketch — refine later as the API and feature pipeline solidify.

```mermaid
flowchart LR
  vectorData[Vector detections geo time]
  virusData[Virus detections geo time]
  features[Spatial temporal features]
  model[ML risk model]
  api[Prediction service]
  vectorData --> features
  virusData --> features
  features --> model
  model --> api
```

```text
data/03_processed/causal_monthly_panel.parquet
  → notebooks/02_eda → notebooks/03_features → notebooks/04_modeling
  → train.py → predict.py → Docker
```

## EDA summary

Primary EDA: [`notebooks/02_eda/01_causal_panel_eda.ipynb`](notebooks/02_eda/01_causal_panel_eda.ipynb) (how-to + analyses on the causal monthly panel). Ratified findings and open questions: [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md). No stage README under `02_eda`. Feature prep and modelling handoff live under [`notebooks/03_features/`](notebooks/03_features/). Source-inspect notebooks under `notebooks/01_sources/` are construction QA only.

Highlights: no EDA row holdout (permanent split before modelling); rare dual host-class positives; preserve never-prior nulls; H3 spatial coverage — details in `specs/decision-01-eda-findings.md`.

## Modeling approach & metrics

Train multiple models (linear and tree-based) on the causal panel, tune hyperparameters, and select the best performer under [`notebooks/04_modeling/`](notebooks/04_modeling/); export the final fit via [`train.py`](train.py). Declare exactly one host-class target per run (`pathogen_within_2y_final_host` or `pathogen_within_2y_vector_host`).

Primary selection metric: **PR-AUC** (see [Success criteria and constraints](#success-criteria-and-constraints)); supporting ROC-AUC and precision@K / recall@K. Compare against the domain establishment-duration baseline and the trivial prevalence baseline.

*Coming soon* — chosen models, recorded scores, and comparison results.

## How to run locally and via Docker

*Coming soon* — install dependencies (`pyproject.toml` / `uv.lock`), run stage notebooks and `train.py`, and build/run the Docker image for the prediction service.

Until then: rebuild the panel via [`notebooks/01_sources/README.md`](notebooks/01_sources/README.md), then continue with [`notebooks/02_eda/01_causal_panel_eda.ipynb`](notebooks/02_eda/01_causal_panel_eda.ipynb) → [`03_features`](notebooks/03_features/README.md) → [`04_modeling`](notebooks/04_modeling/README.md).

## API usage example

[`predict.py`](predict.py) will serve predictions from the saved model.

*Coming soon* — example request/response once the API shape is fixed. Sketch:

```bash
# Placeholder — endpoint and payload TBD
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"h3_cell": "...", "year": 2023, "month": 7, "scientific_name": "...", "pathogen_name": "West Nile virus"}'
```

## Known limitations / next steps

- Not a clinical diagnostic; does not replace expert epidemiological judgment.
- Exact first-introduction timing is out of scope.
- Virus detections are not classified as local vs imported; travel-related cases may appear as place-time positives (deferred label-quality work in [`ROADMAP.md`](ROADMAP.md) / [`specs/003`](specs/003-virus-dataset-selection/spec.md)).
- Pathogen zeros mean no report of **that** pathogen in the merged feeds for that unit-window, not proof of absence.

See [`ROADMAP.md`](ROADMAP.md) for planned features and build order.
