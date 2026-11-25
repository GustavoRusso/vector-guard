# Feature prep (`03_features`)

Panel cleaning / filters and the modelling feature matrix handoff (`X` / `y`) for training on the **causal monthly** panel.

**Inputs (planned):** [`causal_monthly_panel.parquet`](../../data/03_processed/) from [`../01_sources/README.md`](../01_sources/README.md) (notebook `12`; contract [`specs/05`](../../specs/05-causal-monthly-panel.md)). Optional closed set [`data/external/priority_vector_taxa.csv`](../../data/external/priority_vector_taxa.csv) + [`modelling_panel_species.parquet`](../../data/03_processed/) if a late unit-grain priority pivot is needed (`vector_guard.panel_features`).

**Targets (declare one per run; never OR-pool):**

- `pathogen_within_2y_final_host`, **or**
- `pathogen_within_2y_vector_host`

**Outputs / handoff:** cleaned analysis table and feature columns consumed by [`../04_modeling/`](../04_modeling/) and mirrored later in [`train.py`](../../train.py). Prefer shared helpers in `src/vector_guard/` over copy-pasted prep cells.

**Does not own:** descriptive EDA ([`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb); decisions [`specs/06-eda-findings.md`](../../specs/06-eda-findings.md)), model selection write-up (`04_modeling`), causal panel contract (`01_sources` / [`specs/05`](../../specs/05-causal-monthly-panel.md)).

Layout and deliverable map: [`README.md`](../../README.md).

## Notebook sequence

| Notebook | Role |
|----------|------|
| *(pending)* | Causal panel prep filters + feature matrix handoff |

Upstream EDA: [`../02_eda/01_causal_panel_eda.ipynb`](../02_eda/01_causal_panel_eda.ipynb); findings [`specs/06`](../../specs/06-eda-findings.md). Causal grain and labels: [`specs/05`](../../specs/05-causal-monthly-panel.md). See [`ROADMAP.md`](../../ROADMAP.md) § Exploratory data analysis for status.

## Load the panel

```python
from pathlib import Path
import pandas as pd
from vector_guard.data import default_processed_dir, find_repo_root

REPO_ROOT = find_repo_root(Path.cwd())
PROCESSED = default_processed_dir(REPO_ROOT)
panel = pd.read_parquet(PROCESSED / "causal_monthly_panel.parquet")
LABEL = "pathogen_within_2y_final_host"  # or pathogen_within_2y_vector_host
train = panel.loc[panel["follow_up_complete"] & panel[LABEL].notna()]
```

## Next stage

Hand off features to [`../04_modeling/README.md`](../04_modeling/README.md).
