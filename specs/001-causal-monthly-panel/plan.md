# Implementation Plan: Causal Monthly Modelling Panel

**Branch**: `001-causal-monthly-panel` | **Date**: 2026-11-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-causal-monthly-panel/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Build a **parallel** modelling handoff from locked `vectors_species_monthly` + `virus_monthly` only: grain `(h3_cell, year, month, scientific_name, pathogen_name)`, full factorial pathogens per taxon `vector_group`, **causal features** (vectors at T; virus history strictly before T, host-class split), and host-class forward labels `pathogen_within_2y_{vector_host,final_host}` on `[T, T+24 calendar months]` with null labels when follow-up is incomplete. Do **not** modify the B2 panel (`specs/04` / notebook `10`). Implement merge logic in `src/vector_guard/`, drive it from a sources notebook, and record the locked contract as decision doc `specs/05-causal-monthly-panel.md`.

## Technical Context

**Language/Version**: Python 3.12+ (project `.venv` / DevContainer)

**Primary Dependencies**: pandas, pyarrow (existing); no new libraries without explicit ask

**Storage**: Parquet under `data/03_processed/` (+ JSON manifest); inputs already locked there

**Testing**: pytest for pure merge/label helpers; notebook cells print key counts for rebuild audit (constitution evidence rule)

**Target Platform**: Local / DevContainer Linux (WSL2-compatible)

**Project Type**: Data/ML pipeline library + Jupyter sources notebooks (not a web service)

**Performance Goals**: Full rebuild of causal panel on laptop/DevContainer in a single notebook run; prefer vectorized pandas joins over row loops

**Constraints**: Feature leakage ban (virus features &lt; T); host_group retained through virus agg; B2 artifacts byte-stable; uv-locked deps only

**Scale/Scope**: Species-month × full pathogen factorial; two host-class labels + six history columns; one new decision spec + one merge notebook + shared module

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| I. Single source of truth | PASS | Causal contract will live in new `specs/05-…`; feature `spec.md` / `data-model.md` link, do not fork B2 schema in `specs/04` |
| II. Decisions in `specs/` | PASS | FR-012 → write `specs/05-causal-monthly-panel.md`; update `ROADMAP.md` status only |
| III. Shared library over duplication | PASS | Core merge/label/history in `src/vector_guard/causal_panel.py` (or equivalent); notebook orchestrates only |
| IV. Reproducible env / locked deps | PASS | No new dependency planned |
| V. Evidence integrity | PASS | Notebook must print row counts, positive rates, null-censor counts; tests assert label math on fixtures |
| Scope boundaries (`01_sources`) | PASS | Construction notebook under `notebooks/01_sources/`; not EDA deliverable |
| `docs/` read-only | PASS | No writes under `docs/` |

**Post-design re-check**: PASS — contracts and data-model define one handoff schema; research rejects pooling hosts and touching B2 merge.

## Project Structure

### Documentation (this feature)

```text
specs/001-causal-monthly-panel/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── causal-panel-schema.md
└── tasks.md              # /speckit-tasks (not created here)
```

### Source Code (repository root)

```text
src/vector_guard/
├── causal_panel.py       # NEW: explode, history, labels, assemble, validate
├── data.py               # existing VIRUS_VECTOR_TAXON_MAP / loaders (read)
├── vectors_agg.py        # existing (input producer only)
└── virus_agg.py          # existing (input producer only)

notebooks/01_sources/
├── 12_merge_causal_monthly_panel.ipynb   # NEW: orchestrate + QA prints
└── README.md                               # UPDATE: link rebuild step

data/03_processed/
├── vectors_species_monthly.parquet         # INPUT (unchanged)
├── virus_monthly.parquet                   # INPUT (unchanged)
├── modelling_panel.parquet                 # B2 — DO NOT WRITE
├── causal_monthly_panel.parquet            # NEW OUTPUT
└── causal_monthly_panel_manifest.json      # NEW OUTPUT

specs/
└── 05-causal-monthly-panel.md              # NEW decision record (implement)

tests/
└── test_causal_panel.py                    # NEW unit tests on fixtures
```

**Structure Decision**: Stay in the existing single-package layout (`src/vector_guard` + staged notebooks). Add one library module and one sources notebook; publish a parallel parquet handoff; promote the locked contract to flat decision `specs/05` per constitution (Speckit feature folder remains the build workspace, not the long-term SSoT for the panel schema).

## Complexity Tracking

> No constitution violations requiring justification.
