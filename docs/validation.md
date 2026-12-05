# Validation

Numbers below come from `python src/bench.py` on the SHA-256-checked UCI files. `tests/test_bench.py` requires `web/report.json` and `web/scorecard.csv` to match a fresh run byte for byte. The JSON writer rounds each measured float to 10 decimal places before saving. Two GitHub runners otherwise disagree in the last bits of the same logistic-regression scores. That rounding does not change the integer counts or the six-decimal figures in this file. There is no simulated trace in this benchmark, so there is no simulation-error metric. The five edits are arithmetic changes to real LP4 records, used as pipeline stress checks.

## Holdout headline (LP4, 117 cases, clean)

| Quantity | Measured value |
| --- | --- |
| ROC AUC | 0.961 (0.960573) |
| Average precision | 0.991 (0.991012) |
| Brier score | 0.131 (0.130837) |
| Traces the 0.5 threshold calls failure | 117 / 117 |
| True failure labels | 93 |
| True normal labels | 24 |
| Forced errors | 24 / 117 (20.5%), all of them the normal traces |
| Always-failure error | 24 / 117 (20.5%) |
| Normal score range | 0.605054 to 0.641879 |
| Failure score range | 0.605834 to 1.000000 |
| Failures scoring below the highest normal | 11 of 93 |

The model ranks the clean holdout well and still never predicts normal. Every clean score is at least 0.605054, so a cut at 0.5 agrees with a rule that always says failure.

## Six conditions, same 117 cases (702 evaluations)

The forced model calls every trace a failure in every condition. Each condition's lowest score is above 0.5, and each condition's 24 errors are the 24 normal traces.

| Condition | Forced errors | Retained | Gated errors | Coverage | Gated error | Lowest score |
| --- | --- | --- | --- | --- | --- | --- |
| Clean | 24 / 117 | 117 | 24 | 100% | 20.5% | 0.605054 |
| Bias, +0.5 training IQR | 24 / 117 | 98 | 9 | 83.8% | 9.2% | 0.509256 |
| Drift, ramp of one training IQR | 24 / 117 | 117 | 24 | 100% | 20.5% | 0.581025 |
| Two omitted samples | 24 / 117 | 117 | 24 | 100% | 20.5% | 0.599895 |
| Six omitted samples | 24 / 117 | 0 | none (all withheld) | 0% | undefined | 0.584245 |
| Capped at the training rail | 24 / 117 | 102 | 24 | 87.2% | 23.5% | 0.605054 |
| **All six** | **144 / 702** | **551** | **105** | **78.5%** | **19.1%** | **0.509256** |

Training IQR of Fz on LP1 is 177.25, so the bias edit adds 88.625 and the drift edit adds a ramp from 0 to 177.25. The cap rail is 1233, from `max(1, int(97th percentile of absolute training Fz))`. The abstention margin is 0.03, chosen on LP5. LP5 coverage at that margin is 0.759146, which clears the 0.75 rule. Seed is 809.

Capping withholds 15 traces for a cap plateau and raises error on the 102 retained traces to 24/102 (23.5%), which is worse than forcing every row. The bias edit is the only condition where scores fall inside the margin of 0.5: 19 traces are withheld for a near-boundary score, and 9 of the 98 retained traces are wrong (9.2%). Six omitted samples trip the missing-sample rule on all 117 traces, so gated error is undefined there. The clean score gate never fires, because no clean score is within 0.03 of 0.5.

## Intervals

Per-condition intervals are Wilson intervals and treat that condition's 117 rows as binomial draws. The combined interval is a cluster bootstrap: 2,000 resamples, generator seed 900 (809 + 91), each resample drawing whole LP4 cases so the six edits of one recording stay together.

On the pooled 702 evaluations the 2.5–97.5 percentiles are:

- Forced error: 0.136752 to 0.282051 (13.7% to 28.2%)
- Coverage: 0.772080 to 0.797721 (77.2% to 79.8%)
- Gated error, on resamples that still retain a row: 0.124101 to 0.259598 (12.4% to 26.0%)
- Gated minus forced, same resamples: −0.022806 to −0.006313 (−2.3 to −0.6 percentage points)

That difference interval sits below zero and is small. It compares a retained subset with the full set. It is not evidence that the gate fixed the same decisions, and the capped condition moves retained error the other way.

## Split and what was not tuned on LP4

LP1 (88) fits the logistic regression and supplies the IQR, the cap, and the feature fallback median. LP5 (164) picks the smallest margin in `{0.00, 0.01, …, 0.20}` that minimises retained error among candidates with coverage of at least 75%, breaking ties toward higher coverage and then a smaller margin. If none qualify, the run would keep margin 0 and would not claim a feasible tuning result. This run does qualify. No LP4 label or score is used to fit, scale, or choose the margin.

Features are the Fz mean, standard deviation, peak to peak, mean absolute first difference, and a centred slope. Missing samples inside a trace are linearly interpolated before the features, unless every sample is missing, in which case the training median is used. The classifier is `StandardScaler` plus `LogisticRegression(random_state=809, max_iter=500)` from scikit-learn 1.8.0.

## Out of scope

These checks do not establish performance on other tasks, other robots, or a repeated physical trial. They do not measure slip, contact onset, or a real degraded sensor. A transfer or safety claim would need external ground truth this repository does not have. Timing printed by `--timing` is predict-call parity on features that are already computed. It is not sensing latency.
