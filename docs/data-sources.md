# Data sources

The benchmark uses one public dataset. No other measurements, authored traces, or simulated contacts are mixed in.

## Source

Luis Lopes and Luis Camarinha-Matos (1999), [Robot Execution Failures](https://doi.org/10.24432/C5M89N), UCI Machine Learning Repository.

- **Licence:** [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0). Keep this attribution with any redistributed derivative, including figures from `web/report.json`.
- **Files:** `lp1.data`, `lp4.data`, and `lp5.data` from `https://archive.ics.uci.edu/ml/machine-learning-databases/robotfailure-mld/`.
- **Distribution:** the raw files are not committed. `python scripts/fetch_data.py` downloads them into `data/`, and `src/dataio.py` rejects a file whose SHA-256 or schema does not match the pin below. `data/*.data` is gitignored.

| File | Task in this benchmark | Role | Records | Fz samples | Force/torque integers | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| `lp1.data` | Approach to grasp | Train the model, IQR, and cap | 88 | 1,320 | 7,920 | `e146de5aeaffd864f0e57ce2fe0b58e98582c3e808e6c0e8deb9b25a54ef0cb5` |
| `lp5.data` | Motion with part | Choose the abstention margin | 164 | 2,460 | 14,760 | `0f327415504dccec9509a84f6fa7aea9ebc28e5fa85f2f00933c90565d51108d` |
| `lp4.data` | Approach to release | Untouched holdout | 117 | 1,755 | 10,530 | `f0c901ead751ff3104d7e1aeb23165efb88270b219c1954c43bfff2344a7bb3c` |
| **Total** |  |  | **369** | **5,535** | **33,210** |  |

A record is one labelled execution: a class name plus 15 time samples of six integer force/torque channels. The benchmark keeps channel 3 (Fz) in the published integer units and does not rescale it. 369 × 15 = 5,535 Fz values. The three files contain 369 × 15 × 6 = 33,210 force/torque integers. Label lines are extra and are not counted as measurements.

## Label counts

Counted from the hash-checked files. Anything other than `normal` is treated as failure.

| File | normal | Other labels |
| --- | --- | --- |
| LP1 | 21 | collision 17, fr_collision 16, obstruction 34 |
| LP5 | 44 | bottom_collision 26, bottom_obstruction 21, collision_in_part 47, collision_in_tool 26 |
| LP4 | 24 | collision 72, obstruction 21 |

`tests/test_bench.py` locks these counts.

## What this is not

The files contain no subject identities, images, or human contact. Derivatives in the report are documented numerical edits of these records (a constant offset, a ramp, omitted samples, a cap). They are not a second dataset and they are not a simulated sensor. No simulation accuracy is claimed. See [validation](validation.md).
