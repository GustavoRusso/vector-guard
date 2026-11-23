# Model training (`04_modeling`)

Train, tune, and compare candidate models on the feature handoff from `03_features`. Document metrics and selection rationale here; export the final pipeline via [`train.py`](../../train.py).

**Inputs:** cleaned panel / feature matrix from [`../03_features/README.md`](../03_features/README.md) (panel + species table + locked late priority pivot).

**Outputs / handoff:** chosen model definition and metrics → [`train.py`](../../train.py) → [`predict.py`](../../predict.py).

**Does not own:** raw extract / merge (`01_sources`), descriptive EDA (`02_eda`), late pivot contract implementation (`03_features` / `src/vector_guard/`).

Layout and deliverable map: [`README.md`](../../README.md).

## Notebook sequence

| Notebook | Role |
|----------|------|
| *(pending)* | Baseline linear + tree-based models, hyperparameter tuning, comparison metrics |

See [`ROADMAP.md`](../../ROADMAP.md) § Model training and selection for status.

## Load pattern

Prefer loading the prepared feature matrix from the `03_features` handoff (or rebuilding it with the same helpers in `src/vector_guard/`). Panel load sketch:

```python
from pathlib import Path
import pandas as pd
from vector_guard.data import default_processed_dir, find_repo_root

REPO_ROOT = find_repo_root(Path.cwd())
PROCESSED = default_processed_dir(REPO_ROOT)
panel = pd.read_parquet(PROCESSED / "modelling_panel.parquet")
species = pd.read_parquet(PROCESSED / "modelling_panel_species.parquet")
```

## Causal panel consumer

Optional alternative to B2: load **only** [`causal_monthly_panel.parquet`](../../data/03_processed/) (contract: [`specs/05`](../../specs/05-causal-monthly-panel.md)). Do **not** silently union columns with `modelling_panel.parquet`.

Required identity / feature / label columns include the PK `(h3_cell, year, month, scientific_name, pathogen_name)`, vector effort at T, host-class history features, and exactly one declared supervised target:

- `pathogen_within_2y_vector_host`, **or**
- `pathogen_within_2y_final_host`

Drop rows where the chosen label is null (`follow_up_complete` false). Comparison runs MUST declare panel id + label horizon (24 calendar months vs B2 5y) and MUST NOT OR-pool the two host-class labels.

```python
causal = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
LABEL = "pathogen_within_2y_final_host"  # declare explicitly
train = causal.loc[causal["follow_up_complete"] & causal[LABEL].notna()]
```

## Next step

Once a model is selected, implement end-to-end training in [`train.py`](../../train.py).
