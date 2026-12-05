# TouchBench

**Live demo:** [harry0052.github.io/touchbench](https://harry0052.github.io/touchbench/)

ChatGPT Sites mirror: [touchbench-force-replay.harrymalhi.chatgpt.site](https://touchbench-force-replay.harrymalhi.chatgpt.site/)

[![Benchmark replay](https://github.com/Harry0052/touchbench/actions/workflows/ci.yml/badge.svg)](https://github.com/Harry0052/touchbench/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Language:** Python 3.12. The public demo is static HTML, CSS, and JavaScript and has no build step.

**Holdout finding:** on UCI LP4 (117 recorded approach-to-release traces), logistic regression reaches **ROC AUC 0.961** and the 0.5 threshold still **calls all 117 traces failures**, including all 24 labelled normal. That is the same 24 errors as always predicting failure. The lowest score under any of the six record edits is 0.509, still above 0.5. Source: Luis Lopes and Luis Camarinha-Matos, [Robot Execution Failures](https://doi.org/10.24432/C5M89N), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reproduce with `python src/bench.py`.

![TouchBench holdout: ROC AUC 0.961, and every clean LP4 score sits above the 0.5 threshold](docs/demo.png)

An offline benchmark for deciding when a classifier should withhold an answer on a recorded benchtop force trace. It uses the Fz channel of UCI Robot Execution Failures and predicts the dataset's recorded **normal versus failure** label, not slip. No hardware or GPU is needed.

## Architecture

```mermaid
flowchart TD
  UCI["UCI ML Repository<br/>lp1.data, lp5.data, lp4.data<br/>CC BY 4.0"] --> Fetch["scripts/fetch_data.py"]
  Fetch --> Check["src/dataio.py<br/>SHA-256 and schema check"]
  Check --> Bench["src/bench.py<br/>Fz features, logistic regression,<br/>record edits, abstention gate"]
  Bench --> Card["web/report.json<br/>web/scorecard.csv"]
  Card --> Page["web/index.html<br/>static page"]
  Page --> Pages["GitHub Pages<br/>/touchbench/"]
```

LP1 fits the model and the training scale. LP5 selects the abstention margin. LP4 is the untouched holdout. The page reads the checked-in report; it does not retrain in the browser.

## Reproduce

Use Python 3.12. In a virtual environment:

```sh
python -m pip install -r requirements.txt
python scripts/fetch_data.py
python src/bench.py --timing
python -m unittest discover -s tests -v
node tests/browser-module.test.mjs
python -m http.server 8000 --directory web
```

Open http://localhost:8000. The checked-in card can be viewed without running the Python analysis. Serve it over HTTP so `report.json` loads. For the GitHub Pages path, serve a parent directory and open `/touchbench/`; every asset path in `web/` is relative. The Python CLI defaults to `data` and `web`; override with `--data` and `--out`. Timing compares per-row and vectorized prediction after features are computed, and confirms score parity. It is not hardware or sensing latency.

## What the result means

The LP4 holdout has 117 measured cases, evaluated once clean and under five numerical edits (702 evaluations). The forced model errs on 144/702 results (20.5%), all of them the normal traces: every score stays at or above 0.509, so the 0.5 rule never predicts normal. The quality gate retains 551/702 (78.5%) and errs on 105 of those (19.1%). It abstains on all 117 six-omitted-sample records. Capping makes retained-case error worse, 24/102 (23.5%). Clean ranking is high (ROC AUC 0.961, average precision 0.991) and still does not rescue the operating threshold. Retained-error and all-rows error summarise different sets. These are offline stress checks, not models of physical sensor failures, safety evidence, or claims about other robots. No live acquisition, actuator, or control code is included.

Details, counts, and the limits of the bootstrap intervals are in [validation](docs/validation.md). File hashes, the licence, and row counts are in [data sources](docs/data-sources.md). Library choices are in [foundation](docs/foundation.md).

## Repository

| Path | Role |
| --- | --- |
| `src/bench.py` | Features, logistic regression, record edits, gate, report |
| `src/dataio.py` | Hash-checked loader for the three UCI files |
| `scripts/fetch_data.py` | Download those files into `data/` |
| `web/` | Static demo published to GitHub Pages |
| `tests/` | Python reproduction tests and the browser-module check |
| `docs/` | Data rights, validation, and foundation notes |

Code is MIT. The UCI source and derived results use CC BY 4.0 with attribution. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CHANGELOG.md](CHANGELOG.md).
