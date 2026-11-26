# Model training (`04_modeling`)

Train, tune, and compare candidate models on the feature handoff from `03_features`. Document metrics and selection rationale here; export the final pipeline via [`train.py`](../../train.py).

**Framed default:** causal monthly panel with one declared host-class target (`pathogen_within_2y_final_host` or `pathogen_within_2y_vector_host`). Primary metric **PR-AUC** (see [`README.md`](../../README.md) § Problem statement).

**Inputs:** cleaned feature matrix from [`../03_features/README.md`](../03_features/README.md) built from the causal handoff ([`specs/008`](../../specs/008-causal-monthly-panel/spec.md)).

**Outputs / handoff:** chosen model definition and metrics → [`train.py`](../../train.py) → [`predict.py`](../../predict.py).

**Does not own:** raw extract / merge (`01_sources`), descriptive EDA ([`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb); decisions [`specs/decision-01-eda-findings.md`](../../specs/decision-01-eda-findings.md)), feature contract implementation (`03_features` / `src/vector_guard/`).

Layout and deliverable map: [`README.md`](../../README.md).

## Notebook sequence

| Notebook | Role |
|----------|------|
| *(pending)* | Baseline linear + tree-based models, hyperparameter tuning, comparison metrics |

EDA context: [`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb); split prerequisite in [`specs/decision-01-eda-findings.md`](../../specs/decision-01-eda-findings.md). See [`ROADMAP.md`](../../ROADMAP.md) § Model training and selection for status.

## Load pattern

Prefer loading the prepared feature matrix from the `03_features` handoff (or rebuilding it with the same helpers in `src/vector_guard/`). Causal panel load sketch:

```python
from pathlib import Path
import pandas as pd
from vector_guard.data import default_processed_dir, find_repo_root

REPO_ROOT = find_repo_root(Path.cwd())
PROCESSED = default_processed_dir(REPO_ROOT)
causal = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
```

## Causal panel consumer

Framed path: load **only** [`causal_monthly_panel.parquet`](../../data/03_processed/) (contract: [`specs/008`](../../specs/008-causal-monthly-panel/spec.md)).

Required identity / feature / label columns include the PK `(h3_cell, year, month, scientific_name, pathogen_name)`, vector effort at T, host-class history features, and exactly one declared supervised target:

- `pathogen_within_2y_vector_host`, **or**
- `pathogen_within_2y_final_host`

Drop rows where the chosen label is null (`follow_up_complete` false). Runs MUST declare the chosen label and MUST NOT OR-pool the two host-class labels. Compare against the establishment-duration and prevalence baselines in [`README.md`](../../README.md) § Success criteria and constraints (primary metric: PR-AUC).

```python
causal = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
LABEL = "pathogen_within_2y_final_host"  # declare explicitly
train = causal.loc[causal["follow_up_complete"] & causal[LABEL].notna()]
```

## Next step

Once a model is selected, implement end-to-end training in [`train.py`](../../train.py).
