<!--
Sync Impact Report
- Version change: 1.1.7 → 1.1.8
- Modified principles:
  - I. Canonical Single Source of Truth — vector source selection owner is `specs/002-vector-dataset-selection/spec.md` (absorbed from flat `specs/01-vector-dataset-selection.md`, deleted)
- Added sections: none
- Removed sections: none
- Follow-up TODOs: none
- Rationale (2026-11-26): Documentation-only Speckit absorb of vector dataset selection into `002-vector-dataset-selection`; living pointers retargeted; flat `01` deleted; no behaviour change.
-->

# Vector Guard Constitution

## Core Principles

### I. Canonical Single Source of Truth

Each concept MUST be defined in exactly one canonical document (or section).
Other documents MAY link or use a one-line pointer; they MUST NOT restate the
contract, decision table, or grain definition.

- Canonical doc **defines**; non-canonical docs **link**.
- To change a concept, edit the canonical owner first; then fix links elsewhere.
- Living owners: `README.md` (problem / layout / run), `ROADMAP.md` (status),
  `specs/002-vector-dataset-selection/spec.md` (vectors),
  `specs/003-virus-dataset-selection/spec.md` (virus feeds / taxonomy / raw schema),
  `specs/004-spatial-temporal-matching/spec.md` (spatial-temporal join),
  `specs/005-reference-external-data/spec.md` (`data/external/` reference tables),
  `specs/006-interim-resolve-normalize/spec.md` (interim resolve & normalize),
  `specs/007-processed-monthlies/spec.md` (processed monthly aggregates),
  `specs/008-causal-monthly-panel/spec.md` (framed causal monthly modelling panel),
  `specs/001-panel-pipeline/spec.md` (storage ladder / notebook DAG / pipeline orchestration),
  `specs/decision-01-eda-findings.md` (EDA findings),
  stage how-to: `notebooks/*/README.md` for `01_sources` / `03_features` /
  `04_modeling`; **EDA exception** — how-to for `02_eda` lives in the primary
  notebook `notebooks/02_eda/01_causal_panel_eda.ipynb` (no stage README).

Rationale: Duplicate definitions drift and agents treat conflicting text as
equally authoritative.

### II. Decisions Live in specs/

Project decisions (dataset choice, geographic unit, taxonomy, join strategy,
panel contract) MUST be recorded in `specs/` — one document per topic or
project step. When a decision is made or changed, update `specs/`, not `ML-Lectures/`.

- Agents MAY read `ML-Lectures/` for background insight only.
- Agents MUST NOT create, edit, delete, rename, or move anything under `ML-Lectures/`.
- `ML-Lectures/` is never a living source of truth and MUST NOT be referenced from
  outside `ML-Lectures/` as decision authority.
- Repo layout and deliverable → path map live in `README.md`, not in `specs/`.

Rationale: Separates exploratory notes from ratified decisions agents and
humans rely on.

### III. Shared Library Over Notebook Duplication

Reusable logic MUST live in `src/vector_guard/` and be imported as
`from vector_guard...`. Notebooks MUST NOT copy shared prep, path resolution,
or visualization helpers across stage notebooks.

- Resolve paths from the repo root via `vector_guard.data.find_repo_root`.
- Put reusable viz helpers in `src/vector_guard/viz.py`.
- Show tables, plots, and maps inline in notebooks (`display`, seaborn, Folium).

Rationale: One implementation keeps panel contracts and charts consistent
across stages.

### IV. Reproducible Environment & Locked Dependencies

Development MUST use the DevContainer (`.devcontainer/`) with Python 3.12+
in the project virtualenv (`.venv`). Dependencies MUST be declared in
`pyproject.toml` and locked with `uv` (`uv.lock`).

- Do NOT invent ad-hoc `requirements.txt` or unpinned one-off installs for
  project code.
- Ask before adding a library.
- Prefer notebook work as notebook cells, each preceded by a markdown cell
  that states the step’s purpose.

Rationale: Unpinned installs and silent dependency drift break rebuilds of
the modelling panel and training path.

### V. Evidence Integrity (NON-NEGOTIABLE)

Analyses MUST print every key number. Results MUST NOT be invented, guessed,
or fabricated when computation fails or data are missing.

- Before each code block, state in 2–3 lines what will be done and why.
- If a rule is broken, redo only the affected code and keep everything else.
- Scope of the product: pathogen-specific geographic risk from observed vector
  activity — not clinical diagnosis and not exact first-introduction timing.

Rationale: Fabricated metrics corrupt modelling decisions and cannot be
audited.

## Documentation & Scope Boundaries

Stage ownership MUST match the deliverable map in `README.md`:

| Stage | Path | Role |
|-------|------|------|
| Sources | `notebooks/01_sources/` | Dataset construction only (not EDA) |
| EDA | `notebooks/02_eda/` | EDA on the modelling panel |
| Features | `notebooks/03_features/` | Panel prep, feature handoff |
| Modeling | `notebooks/04_modeling/` | Train / tune / compare |

- Modelling handoff artifacts live under `data/03_processed/` as documented in
  `README.md`, `specs/007-processed-monthlies/spec.md` (monthlies),
  `specs/008-causal-monthly-panel/spec.md` (causal panel), and
  `specs/001-panel-pipeline/spec.md` (ladder / DAG). Committed
  `data/external/` reference tables are owned by
  `specs/005-reference-external-data/spec.md`.
- Feature / deliverable status is tracked only in `ROADMAP.md`.
- This constitution supersedes informal practice when they conflict; it does
  not replace the content of canonical specs.

## Agent & Notebook Workflow

Agents working in this repository MUST:

1. Do **one** step per answer and wait for the user to say "next" before the
   next step (unless the user explicitly requests a larger batch).
2. List every file created or changed in each answer.
3. Prefer importing shared helpers over duplicating notebook cells.
4. Treat `AGENTS.md` as runtime agent guidance consistent with this
   constitution; if they conflict, amend this constitution and then align
   `AGENTS.md`.

## Governance

This constitution supersedes conflicting informal conventions for Vector Guard
development and agent behavior.

- **Amendments**: Propose a text change to `.specify/memory/constitution.md`,
  bump `CONSTITUTION_VERSION` (MAJOR for incompatible removals/redefinitions;
  MINOR for new principles or material expansions; PATCH for clarifications),
  set **Last Amended** to the amendment date, and record rationale in the
  Sync Impact Report comment until commit.
- **Ratification**: Original adoption date is **Ratified**; it MUST NOT change
  on later amendments.
- **Compliance**: PRs and agent sessions that touch docs, specs, notebooks, or
  `src/vector_guard/` MUST verify alignment with Core Principles I–V and the
  Documentation & Scope Boundaries table.
- **Complexity**: Extra libraries, parallel “sources of truth,” or duplicated
  helpers require explicit justification against Principles III and IV.
- **Runtime guidance**: Day-to-day agent operating rules live in `AGENTS.md`
  and stage runbooks (`notebooks/*/README.md` for non-EDA stages; EDA primary
  notebook for `02_eda`); they MUST remain consistent with this constitution.

**Version**: 1.1.8 | **Ratified**: 2026-11-17 | **Last Amended**: 2026-11-26
