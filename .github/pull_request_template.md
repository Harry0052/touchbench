## What changed

<!-- One short paragraph. If a measured number moved, say the old value, the new value, and that it came from python src/bench.py. -->

## Checks

- [ ] `python -m unittest discover -s tests -v`
- [ ] `node tests/browser-module.test.mjs`
- [ ] Any new figure in the README, the page, or `docs/validation.md` is produced by the benchmark on the hash-checked UCI files
- [ ] No secrets, credentials, or raw `data/*.data` files
- [ ] Demo asset URLs stay relative so the page works at `/touchbench/`
