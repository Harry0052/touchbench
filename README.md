# TouchBench

An offline Python benchmark for deciding when a classifier should withhold an answer on a recorded benchtop force trace. It uses the Fz channel of UCI Robot Execution Failures and predicts the dataset's recorded **normal versus failure** label, not slip. No hardware or GPU is needed.

## Reproduce

Use Python 3.12. In a virtual environment:
```sh
python -m pip install -r requirements.txt
python scripts/fetch_data.py
python src/bench.py --timing
python -m unittest discover -s tests -v
python -m http.server 8000 --directory web
```
Open http://localhost:8000. The checked-in card can be viewed without running Python analysis; serve it over HTTP so its JSON loads. The Python CLI defaults to `data` and `web`; override with `--data` and `--out`. Timing compares per-row and vectorized prediction after features are computed, and confirms score parity; it is not hardware or sensing latency.

## What the result means

The LP4 holdout has 117 measured cases, evaluated in six versions of each record. The forced model errs on 144/702 results (20.5%); the quality gate retains 551/702 (78.5%), errs on 105 of those (19.1%), and abstains on all six-omitted-sample records. Capping makes retained-case error worse, 23.5%. The forced model calls all 117 clean holdout cases failures: even high ROC AUC cannot rescue a poor operating threshold. Retained-error and all-rows error summarize different sets. These are offline stress checks, not models of physical sensor failures, safety evidence, or claims about other robots. No live acquisition, actuator, or control code is included.

See [data sources](docs/data-sources.md), [foundation](docs/foundation.md), and [validation](docs/validation.md). Code is MIT; UCI source and derived results use CC BY 4.0 with attribution.
