# Foundation choices

- [NumPy](https://github.com/numpy/numpy) (BSD-3-Clause), tested at 2.3.5: array transforms, quantiles, interpolation and deterministic bootstrap. No replacement array utilities.
- [scikit-learn](https://github.com/scikit-learn/scikit-learn) (BSD-3-Clause), tested at 1.8.0: logistic regression, preprocessing and scoring. Its active releases and well-established regression interface support a light, explainable baseline.
- Python unittest (standard library): offline test suite without an additional install.
- The GitHub Pages demo is the static files in `web/`. The page only fetches the checked-in `report.json`. It adds no framework, CDN font, analytics script, or paid service.
- [TACTO](https://github.com/facebookresearch/tacto) (MIT, archived) and [PyTouch](https://github.com/facebookresearch/pytouch) (MIT, archived) target optical tactile sensing; neither yields a validated error model for UCI's recorded scalar force input. We do not ship synthetic traces. PyTorch's deep learning runtime, MLflow's infrastructure and video-based tactile datasets are unnecessary for the fixed CSV/JSON CPU experiment.
