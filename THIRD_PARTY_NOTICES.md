# Third-party notices

TouchBench is [MIT](LICENSE) licensed. The benchmark reads a public dataset and imports the Python packages below at runtime. Those packages are not copied into this repository.

## Data

Luis Lopes and Luis Camarinha-Matos (1999). Robot Execution Failures. UCI Machine Learning Repository. <https://doi.org/10.24432/C5M89N>

Licence: Creative Commons Attribution 4.0 International (CC BY 4.0). <https://creativecommons.org/licenses/by/4.0/>

Files used: `lp1.data`, `lp4.data`, and `lp5.data` from <https://archive.ics.uci.edu/ml/machine-learning-databases/robotfailure-mld/>.

`scripts/fetch_data.py` downloads them. They are not committed. Keep the UCI attribution with any redistribution of derived figures, including `web/report.json` and `web/scorecard.csv`. Counts and file hashes are in [docs/data-sources.md](docs/data-sources.md).

## Python packages

Direct pins are in `requirements.txt`.

### NumPy 2.3.5

Copyright of the NumPy developers. Licence: BSD-3-Clause. <https://github.com/numpy/numpy/blob/main/LICENSE.txt>

### scikit-learn 1.8.0

Copyright of the scikit-learn developers. Licence: BSD-3-Clause. <https://github.com/scikit-learn/scikit-learn/blob/main/COPYING>

scikit-learn 1.8.0 installs SciPy, joblib, and threadpoolctl, which are BSD-3-Clause software. joblib may install cloudpickle, also BSD-3-Clause. This repository does not pin those transitive versions.

## Demo

`web/` is hand-written HTML, CSS, and JavaScript. It does not vendor a front-end framework, icon font, or analytics script. System font stacks are used so the page does not fetch a typeface.

## Tooling

Continuous integration and GitHub Pages use GitHub-hosted Actions (`actions/checkout`, `actions/setup-python`, `actions/configure-pages`, `actions/upload-pages-artifact`, `actions/deploy-pages`). Those actions run on GitHub and are not shipped in the source tree. Pre-commit configuration points at `pre-commit/pre-commit-hooks` v6.0.0, which contributors install locally. It is not a runtime dependency.
