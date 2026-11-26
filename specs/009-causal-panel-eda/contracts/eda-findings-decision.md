# Contract: EDA Findings Decision Document

**Feature**: `009-causal-panel-eda`  
**Canonical path**: `specs/decision-01-eda-findings.md`  
**Feature workspace**: `specs/009-causal-panel-eda/` (build aids only; must not fork decisions)

## Purpose

Single living decision record for EDA outcomes that bind feature prep and modelling: ratified consequences, unresolved data questions, and the evaluation-split prerequisite.

## Required content

| Section | Requirement |
|---------|-------------|
| Status / date | Decision status and date |
| Scope | Causal panel EDA; pointer to panel contract `specs/001` |
| Evaluation split | Explicit: **no row holdout** used for this EDA; **permanent split MUST be locked before modelling** train/evaluate |
| Ratified findings | Each material finding with consequence category (see allowed set below) and short rationale |
| Unresolved questions | Open items that must not be silently ignored |
| Deliverable pointer | Path to primary notebook `notebooks/02_eda/01_causal_panel_eda.ipynb` |

## Allowed consequence categories

- Correct an input error
- Preserve a meaningful missingness indicator
- Revise a feature definition
- Collect more data
- Adjust the evaluation split
- Investigate a potential bias
- Unresolved data question

## Non-goals

- Restating the full causal panel column contract (link `specs/001`)
- Embedding large tables of raw notebook output (summarize; point to notebook for plots)
- Serving as the stage how-to runbook (that lives in the notebook)

## Consistency rules

- If a finding changes panel grain, TIME-F, or host-class label definitions, update `specs/001` first, then note the change in `decision-01`
- Notebook summary MUST NOT contradict `decision-01`; when in doubt, edit `decision-01` and link from the notebook
- Living docs (root README, AGENTS.md) cite `decision-01` for EDA decisions and the primary notebook for how-to
