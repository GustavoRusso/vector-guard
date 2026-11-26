# Vector Guard roadmap

Feature and deliverable plan. Items are ordered for a practical build sequence. Decisions live in [`specs/`](specs/); this file tracks **status** only. Layout and deliverable → path map: [`README.md`](README.md).

| Status | Meaning |
|--------|---------|
| Done | Implemented |
| Next | Immediate priority |
| Planned | Scheduled after Next |
| Later | Optional / stretch |

---

## 1. Problem description and documentation

**Deliverable area:** Problem description (complete when README has enough context on the problem and how the solution is used).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| README problem statement and intended use | Done | Full ML frame in [`README.md`](README.md) § Problem statement: ops users, ad-hoc place–time query, causal dual targets (`pathogen_within_2y_*`), PR-AUC primary, establishment-duration + prevalence baselines |
| Run instructions for setup, train, predict, Docker | Planned | Fill README stub as components land |
| Link data download / inclusion instructions in README | Done | [`README.md`](README.md); rebuild runbook [`notebooks/01_sources/README.md`](notebooks/01_sources/README.md) |

---

## 2. Data foundation

**Deliverable area:** Reproducibility (data committed or clearly downloadable); feeds EDA and training.

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| Select and document vector detection source(s) | Done | [`specs/002`](specs/002-vector-dataset-selection/spec.md) — VectorNet primary + SPVECTORSURV secondary |
| Select and document virus detection source(s) | Done | [`specs/003`](specs/003-virus-dataset-selection/spec.md) |
| Document spatial join (H3 + subnational centroids) | Done | [`specs/004`](specs/004-spatial-temporal-matching/spec.md) |
| Document reference data + panel pipeline | Done | Ladder / DAG → [`specs/001-panel-pipeline`](specs/001-panel-pipeline/spec.md); monthlies → [`specs/007`](specs/007-processed-monthlies/spec.md); reference CSVs → [`specs/005`](specs/005-reference-external-data/spec.md); interim resolve → [`specs/006`](specs/006-interim-resolve-normalize/spec.md) |
| Build vector dataset (geo + time) | Done | Notebooks `01` / `01b` → raw; `08` unions + tags `source` → interim; see [`specs/002`](specs/002-vector-dataset-selection/spec.md) / [`specs/006`](specs/006-interim-resolve-normalize/spec.md) |
| Upgrade virus raw extract (multi-source + taxonomy) | Done | Notebook `03`; see [`specs/003`](specs/003-virus-dataset-selection/spec.md) |
| Build virus dataset (geo + time, clean) | Done | Notebook `09` → interim; see [`specs/006`](specs/006-interim-resolve-normalize/spec.md) |
| Build reference data (countries, subnational centroids, vector taxon groups) | Done | Notebooks `05`–`06`; see [`specs/005`](specs/005-reference-external-data/spec.md) |
| Pathogen mirror reference | Done | Notebook `06` → `pathogen_vector_group.csv` — [`specs/005`](specs/005-reference-external-data/spec.md) |
| Choose H3 resolution (density check) | Done | Notebook `07`; `H3_RESOLUTION=4` — [`specs/004`](specs/004-spatial-temporal-matching/spec.md) |
| Species composition side table + late priority pivot | Retired | Removed; framed handoff is causal monthly only — [`specs/001-panel-pipeline`](specs/001-panel-pipeline/spec.md) / [`specs/008`](specs/008-causal-monthly-panel/spec.md) |
| Causal monthly modelling panel (framed handoff) | Done | Notebook `12` → `causal_monthly_panel.parquet` + manifest; library `vector_guard.causal_panel`; decision [`specs/008`](specs/008-causal-monthly-panel/spec.md) |
| Framed host-class labels on causal panel | Done | Specs `004` / `04` / [`001`](specs/008-causal-monthly-panel/spec.md); labels are `pathogen_within_2y_*`; species side table retired |
| Commit data or publish reproducible download steps | Done | Rebuild: [`notebooks/01_sources/README.md`](notebooks/01_sources/README.md) |
| Distinguish local vs imported virus detections | Later | Label quality: filter/down-weight travel-related cases so they do not imply an established local cycle; see [`specs/003`](specs/003-virus-dataset-selection/spec.md) § Candidates for future additions |

---

## 3. Exploratory data analysis

**Deliverable area:** EDA (complete when: ranges, missing values, target analysis, feature importance).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| Initial vector / virus source inspect notebooks | Done | Construction QA in `01_sources` (`02`, `04`); not the EDA deliverable |
| Data cleaning and preparation in `notebooks/03_features/` | Next | Retarget to causal panel + declared `pathogen_within_2y_*` target |
| Distribution and range analysis of features | Done | [`notebooks/02_eda/01_causal_panel_eda.ipynb`](notebooks/02_eda/01_causal_panel_eda.ipynb); decisions [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md) |
| Target variable analysis (risk / suitability label) | Done | Dual host-class balances (never OR-pooled) in primary EDA notebook; see [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md) |
| Feature importance analysis | Next | Association (non-causal) in EDA notebook; model-based importance under `03_features` / `04_modeling` |
| Spatial / temporal exploratory plots | Done | Year/month + pathogen/vector_group + H3 Folium choropleths in primary EDA notebook; [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md) |

---

## 4. Model training and selection

**Deliverable area:** Model training (complete when: multiple models **and** hyperparameter tuning). Location: [`notebooks/04_modeling/`](notebooks/04_modeling/).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| Baseline linear model (e.g. logistic regression) | Planned | Under `04_modeling` |
| Tree-based model(s) (e.g. Random Forest, XGBoost) | Planned | Under `04_modeling`; at least one linear + one tree-based |
| Hyperparameter tuning for candidate models | Planned | Under `04_modeling` |
| Model comparison metrics documented in notebook | Planned | Under `04_modeling`; e.g. ROC-AUC, PR-AUC, calibration |
| Persist final model artifact | Planned | |

---

## 5. Training script export

**Deliverable area:** Exporting notebook to script.

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| `train.py` — train final model end-to-end | Planned | |
| `train.py` — save model (and preprocessing) to disk | Planned | |

---

## 6. Prediction service

**Deliverable area:** Model deployment (web service with Flask, FastAPI, BentoML, or similar).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| `predict.py` — load model and preprocessing | Planned | |
| HTTP API endpoint for risk score prediction | Planned | |
| Example request documented in README | Planned | |

---

## 7. Environment and dependencies

**Deliverable area:** Dependency and environment management (complete when: dependency file + virtual env + README install/activate steps).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| Locked dependency file (`pyproject.toml` + `uv.lock`) | Done | Files present; keep authoritative |
| Documented virtual environment create / activate / install | Planned | README How to run stub |
| Pin versions for reproducible installs | Done | Via `uv.lock` |

---

## 8. Containerization

**Deliverable area:** Containerization (complete when: Dockerfile **and** README build/run instructions).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| `Dockerfile` for the prediction service | Planned | |
| README: build image and run container | Planned | |
| Smoke-test containerized API | Planned | |

---

## 9. Cloud / cluster deployment (stretch)

**Deliverable area:** Cloud deployment (complete when: deploy code + live URL or demo video/screenshot).

| Feature / deliverable | Status | Notes |
|-----------------------|--------|-------|
| Deployment scripts or IaC for cloud / k8s | Later | |
| README deploy steps with concrete commands | Later | |
| Public test URL **or** video/screenshot of the live service | Later | |

---

## Suggested build order

```mermaid
flowchart TD
  data[Data sources and datasets]
  eda[EDA and feature importance]
  models[Multi-model train and tune]
  trainScript[train.py export]
  api[predict.py web service]
  env[Env and dependency docs]
  docker[Dockerfile and run docs]
  cloud[Cloud deploy stretch]
  data --> eda --> models --> trainScript --> api
  trainScript --> env
  api --> docker --> cloud
```

Data foundation is **Done** (causal monthly panel + monthlies). Causal-panel EDA is **Done** ([`notebooks/02_eda/01_causal_panel_eda.ipynb`](notebooks/02_eda/01_causal_panel_eda.ipynb); [`specs/decision-01-eda-findings.md`](specs/decision-01-eda-findings.md)). Next: features under `03_features/` and models under `04_modeling/` → `train.py` → API → env docs / Docker → optional cloud.

---

## Out of scope for this roadmap

- Clinical diagnosis or medical decision support
- Exact virus introduction *timing* (stochastic; not the modeling target)
