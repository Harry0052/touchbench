# Changelog

All notable changes to this repository are recorded here. The benchmark figures are defined by `web/report.json`, which must match `python src/bench.py`.

## Unreleased

### Added

- Static GitHub Pages demo. The first screen shows the LP4 holdout: ROC AUC 0.961, and a 0.5 threshold that calls all 117 traces failures. Scores are read from `report.json`.
- `cleanCases` plus per-condition score ranges in the report, so the page can plot the measured scores without a second source of numbers.
- `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md`, `SECURITY.md`, issue and pull request templates, Dependabot, pre-commit, and a Pages workflow.
- Validation and data-source notes rewritten to the reproduced counts: 369 records, 5,535 Fz samples, and the LP4 error table.

## 0.1.0 — 2026-12-03

### Added

- Offline Python benchmark on UCI Robot Execution Failures LP1, LP5, and LP4.
- Hash-checked loader, abstention gate, checked-in report and scorecard, and the first static card.
