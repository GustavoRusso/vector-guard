# Exploratory data analysis (`02_eda`)

Descriptive analysis on the **causal monthly** modelling panel: distributions, missingness, target balance, spatial/temporal coverage plots.

**Inputs (planned):** [`data/03_processed/causal_monthly_panel.parquet`](../../data/03_processed/) (rebuild via [`../01_sources/README.md`](../01_sources/README.md) notebook `12`; contract [`specs/05`](../../specs/05-causal-monthly-panel.md)).

Declare exactly one supervised target per analysis:

- `pathogen_within_2y_final_host`, **or**
- `pathogen_within_2y_vector_host`

(never OR-pool). Prefer rows with `follow_up_complete` and a non-null chosen label.

Optional: [`modelling_panel_species.parquet`](../../data/03_processed/) / helpers in `vector_guard.panel_features` remain available if a late unit-grain priority pivot is needed later.

**Does not own:** dataset construction (`01_sources`), locked late priority pivot / feature matrix (`03_features`), model train/tune (`04_modeling`). Source-inspect notebooks under `01_sources` (`02`, `04`) are construction QA only — not this deliverable.

Layout and deliverable map: [`README.md`](../../README.md).

## Notebook sequence

| Notebook | Role |
|----------|------|
| *(pending)* | Causal panel profile, target rates, missingness, effort-proxy outliers |

Add notebooks here for feature-range plots, deeper target analysis, and spatial/temporal plots as they land ([`ROADMAP.md`](../../ROADMAP.md) § Exploratory data analysis).

## Load the panel

```python
from pathlib import Path
import pandas as pd
from vector_guard.data import default_processed_dir, find_repo_root

REPO_ROOT = find_repo_root(Path.cwd())
PROCESSED = default_processed_dir(REPO_ROOT)
panel = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
LABEL = "pathogen_within_2y_final_host"  # or pathogen_within_2y_vector_host
```

Reuse helpers from `src/vector_guard/` (especially `viz.py`); do not copy chart or load boilerplate across notebooks.

## Next stage

After EDA findings are clear, continue with feature prep under [`../03_features/README.md`](../03_features/README.md).
