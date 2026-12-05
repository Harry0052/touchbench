# Contributing

Thanks for looking. TouchBench is a small, reproducible benchmark. Changes should keep the report, the tests, and the docs describing the same run.

## Setup

Python 3.12 and Node.js 18 or newer:

```sh
python -m pip install -r requirements.txt
python scripts/fetch_data.py
python -m unittest discover -s tests -v
node tests/browser-module.test.mjs
```

`scripts/fetch_data.py` downloads three public UCI files into `data/`. Those files are gitignored. The loader refuses a file whose SHA-256 does not match `src/dataio.py`.

Optional local hooks, after `pip install pre-commit`:

```sh
pre-commit install
pre-commit run --all-files
```

## Rules for results

- Do not invent measurements, row counts, or error rates. If a figure cannot be produced by `python src/bench.py` on the checked files, do not put it in the README, the page, or `docs/validation.md`.
- Do not add simulated contacts unless `docs/validation.md` shows real error against held-out recordings. The current edits are labelled numerical stress checks, not a sensor model.
- After changing the benchmark, run `python src/bench.py` so `web/report.json` and `web/scorecard.csv` match the code, then update `docs/validation.md` to the new figures. The unit test compares the files byte for byte and checks that the docs still quote the report.
- Do not commit `data/*.data`, secrets, or credentials. There is nothing here that needs a token.

## Demo

The page under `web/` is what GitHub Pages publishes. Asset URLs stay relative (`./app.js`, `./report.json`) so the site works at `/touchbench/`. The page reads the report. It does not recompute the model.

## Commits and pull requests

Use a conventional commit prefix (`feat`, `fix`, `docs`, `test`, `chore`, `refactor`). Say what changed in the benchmark result if a number moved. The pull request template asks for the test command and a note when a measured figure changes.

Issues can be a bug report or a change proposal. Security reports go through [SECURITY.md](SECURITY.md), not a public issue.
