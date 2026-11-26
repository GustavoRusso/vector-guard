# Implementation Plan: Causal Panel Exploratory Data Analysis

**Branch**: `009-causal-panel-eda` | **Date**: 2026-11-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/009-causal-panel-eda/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Run framed EDA on the locked `causal_monthly_panel.parquet` in **one primary notebook** under `notebooks/02_eda/`: profile fields and missingness, dual host-class target balances (never OR-pooled), temporal / pathogen / vector-group / H3 coverage with spatial plots, and feature–feature / feature–target associations (association ≠ causation). **No provisional row holdout** for this EDA; document that a permanent evaluation split must be locked before modelling. Remove `notebooks/02_eda/README.md` and put how-to + narrative summary in the notebook; record ratified decisions and open questions only in `specs/decision-01-eda-findings.md`. Prefer reusable helpers in `src/vector_guard/` (especially `viz.py`) over duplicated chart code; print every key number; do not invent results.

## Technical Context

**Language/Version**: Python 3.12+ (project `.venv` / DevContainer)

**Primary Dependencies**: pandas, pyarrow, seaborn, matplotlib, folium, h3 (all already in `pyproject.toml` / `uv.lock`); no new libraries without explicit ask

**Storage**: Read-only input `data/03_processed/causal_monthly_panel.parquet` (+ optional manifest JSON for audit); no new modelling panel write

**Testing**: Notebook evidence prints (counts, rates, missingness); optional small pytest for any new pure helpers (e.g. supervised-row filter, association table builders); no model-fit tests in this feature

**Target Platform**: Local / DevContainer Linux (WSL2-compatible); Jupyter in VS Code / Cursor

**Project Type**: Data/ML staged notebook deliverable + shared viz/helpers library (not a web service)

**Performance Goals**: Full notebook run on laptop/DevContainer; prefer vectorized pandas + aggregated H3 stats before Folium (avoid per-row map loops)

**Constraints**: Do not rebuild/alter panel grain, TIME-F, or host-class label definitions unless a finding forces a documented contract change in `specs/001` (via `decision-01`); no provisional EDA holdout; no OR-pooling targets; no transforms solely to beautify plots

**Scale/Scope**: One EDA notebook; one decision doc `specs/decision-01-eda-findings.md`; living-doc link updates (root README, AGENTS, ROADMAP, sibling stage READMEs); **required** `src/vector_guard/eda.py` (`supervised_eligible`); extend `viz.py` with `choropleth_h3_values`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| I. Single source of truth | PASS | Panel contract stays `specs/001`; EDA decisions → new `specs/decision-01-eda-findings.md`; feature workspace links, does not fork |
| II. Decisions in `specs/` | PASS | FR-013 → `specs/decision-01-eda-findings.md`; notebook narrative may summarize but must not conflict |
| III. Shared library over duplication | PASS | Spatial/coverage viz via `vector_guard.viz` (extend as needed); load paths via `vector_guard.data` |
| IV. Reproducible env / locked deps | PASS | No new dependency planned |
| V. Evidence integrity | PASS | Notebook prints all key counts/rates; fail loudly if panel missing; no invented stats |
| Scope boundaries (`02_eda`) | PASS | Deliverable under `notebooks/02_eda/`; not construction / features / modelling |
| Stage how-to convention | PASS | Clarification B + constitution 1.1.0: EDA how-to → primary notebook; other stages keep READMEs; `specs/decision-01-eda-findings.md` in living owners |

**Post-design re-check**: PASS — research locks notebook-only how-to, deferred split, H3 spatial via aggregated Folium helpers, and `decision-01` as decision SSoT; contracts define findings + notebook deliverable shape without restating `specs/001` column contract.

## Project Structure

### Documentation (this feature)

```text
specs/009-causal-panel-eda/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── eda-notebook-deliverable.md
│   └── eda-findings-decision.md
└── tasks.md              # /speckit-tasks (not created here)
```

### Source Code (repository root)

```text
notebooks/02_eda/
├── 01_causal_panel_eda.ipynb    # NEW: sole primary notebook (how-to + analyses + summary)
├── README.md                    # DELETE
└── .gitkeep                     # keep or remove once notebook exists

src/vector_guard/
├── data.py                      # existing path helpers (read)
├── viz.py                       # EXTEND: choropleth_h3_values(h3_cell, value) from panel aggregates
└── eda.py                       # NEW (required): supervised_eligible(+ optional profile/association helpers)

specs/
├── 008-causal-monthly-panel/spec.md   # INPUT contract (unchanged unless finding forces change)
└── decision-01-eda-findings.md           # NEW decision SSoT (split deferral, findings, open questions)

README.md / ROADMAP.md / AGENTS.md
└── UPDATE: EDA pointers → notebook + specs/decision-01-eda-findings.md; drop 02_eda README links

notebooks/03_features/README.md / notebooks/04_modeling/README.md
└── UPDATE: cite EDA notebook + specs/decision-01-eda-findings.md instead of 02_eda README where linked

tests/
└── test_eda_helpers.py          # OPTIONAL if eda.py helpers land
```

**Structure Decision**: Stay in the existing single-package + staged-notebook layout. EDA is notebook-first; shared pure helpers only where they prevent duplication or enable pytest. Canonical decisions promote to flat `specs/decision-01-eda-findings.md`; Speckit folder remains the build workspace.

## Complexity Tracking

> No unjustified constitution violations. EDA-stage how-to exception and `specs/01`–`decision-01` (flat decision series) owners are locked in constitution 1.1.0 + `AGENTS.md` (remediation 2026-11-25); implement deletes `02_eda/README.md` only after those pointers are in place.
