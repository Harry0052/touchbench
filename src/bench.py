"""One-axis measured bench traces plus explicit, nonphysical record stress edits."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import argparse
import csv
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from dataio import EVIDENCE, load

PLACES = 10

def quantize(value, places=PLACES):
    """Round measured floats so the published card is stable across CPUs."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (float, np.floating)):
        return round(float(value), places)
    if isinstance(value, dict):
        return {key: quantize(item, places) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [quantize(item, places) for item in value]
    return value

KINDS = ("clean", "bias", "drift", "missing-2", "missing-6", "capped")
TRAIN, TUNE, HOLDOUT = "lp1", "lp5", "lp4"
SEED = 809
POSITIONS = np.arange(15, dtype=float)

def edit(kind, source, scale, rail, seed):
    trace = np.asarray(source, dtype=float).copy()
    if kind == "bias":
        trace += 0.5 * scale
    elif kind == "drift":
        trace += np.linspace(0, scale, 15)
    elif kind in ("missing-2", "missing-6"):
        absent = np.random.default_rng(seed).permutation(15)[:int(kind.split("-")[1])]
        trace[absent] = np.nan
    elif kind == "capped":
        trace = np.clip(trace, -rail, rail)
    elif kind != "clean":
        raise ValueError("Unknown record edit")
    return trace

def quality_reason(trace, rail):
    if int(np.count_nonzero(~np.isfinite(trace))) >= 3:
        return "missing samples"
    if np.count_nonzero(trace == rail) >= 3 or np.count_nonzero(trace == -rail) >= 3:
        return "cap plateau"
    return ""

def features(row, fallback):
    observed = np.isfinite(row)
    if not np.all(observed):
        row = np.interp(POSITIONS, POSITIONS[observed], row[observed]) if np.any(observed) else np.full(15, fallback)
    centered = row - np.mean(row)
    return (np.mean(row), np.std(row), np.ptp(row), np.mean(np.abs(np.diff(row))),
            np.dot(centered, POSITIONS - 7) / 280.0)

def matrix(records, scale, rail, fallback):
    blocks, feats, output = {}, [], []
    for kind in KINDS:
        block = []
        for j, (case, label, trace) in enumerate(records):
            values = edit(kind, trace, scale, rail, SEED + j)
            block.append((case, label, values, quality_reason(values, rail)))
            feats.append(features(values, fallback))
        blocks[kind] = block
        output.extend(block)
    return blocks, np.asarray(feats), output

def classify(records, estimator, scale, rail, fallback):
    blocks, feats, _ = matrix(records, scale, rail, fallback)
    probabilities = estimator.predict_proba(feats)[:, 1]
    bins = {}
    cursor = 0
    for kind in KINDS:
        group = []
        for case, label, _, reason in blocks[kind]:
            score = float(probabilities[cursor])
            group.append({"case": case, "label": label, "failure": label != "normal",
                          "score": score, "forced": score >= 0.5, "quality": reason})
            cursor += 1
        bins[kind] = group
    return bins

def selection(item, threshold):
    return item["quality"] or ("score near decision boundary" if abs(item["score"] - 0.5) < threshold else "")

def aggregate(rows, margin):
    errors = [row["forced"] != row["failure"] for row in rows]
    evidence = [selection(row, margin) for row in rows]
    decided = sum(not item for item in evidence)
    gated_errors = sum(err and not reason for err, reason in zip(errors, evidence))
    return {"n": len(rows), "forcedErrors": sum(errors), "decided": decided,
            "gatedErrors": gated_errors, "coverage": decided / len(rows),
            "forcedError": sum(errors) / len(rows), "gatedError": gated_errors / decided if decided else None,
            "reasons": {r: evidence.count(r) for r in sorted(set(evidence)) if r}}

def choose_margin(tuning):
    rows = [row for kind in KINDS for row in tuning[kind]]
    candidates = [float(s) for s in np.linspace(0, 0.20, 21)]
    ledger = [(m, aggregate(rows, m)) for m in candidates]
    feasible = [(m, r) for m, r in ledger if r["coverage"] >= 0.75]
    if not feasible:
        return 0.0, ledger[0][1]
    return min(feasible, key=lambda pair: (pair[1]["gatedError"], -pair[1]["coverage"], pair[0]))

def wilson(success, size):
    if not size:
        return None
    z, p = 1.959963984540054, success / size
    scale = 1 + z * z / size
    center = (p + z * z / (2 * size)) / scale
    radius = z * math.sqrt(p * (1 - p) / size + z * z / (4 * size * size)) / scale
    return [max(0.0, center - radius), min(1.0, center + radius)]

def clustered_bootstrap(groups, margin, rngseed=SEED + 91):
    """Each resample keeps all edited copies of a recorded case together."""
    n = len(groups["clean"])
    forced = np.array([[row["forced"] != row["failure"] for row in groups[k]] for k in KINDS])
    keep = np.array([[not selection(row, margin) for row in groups[k]] for k in KINDS])
    rng = np.random.default_rng(rngseed)
    indices = rng.integers(n, size=(2000, n))
    f_err = forced[:, indices].mean(axis=(0, 2))
    g_mask = keep[:, indices]
    coverage = g_mask.mean(axis=(0, 2))
    counts = g_mask.sum(axis=(0, 2))
    retained = counts > 0
    if not np.any(retained):
        return {"forced": np.quantile(f_err, [0.025, 0.975]).tolist(),
                "coverage": np.quantile(coverage, [0.025, 0.975]).tolist(), "gated": None, "difference": None}
    g_err = (forced[:, indices] & g_mask).sum(axis=(0, 2))[retained] / counts[retained]
    return {"forced": np.quantile(f_err, [0.025, 0.975]).tolist(),
            "coverage": np.quantile(coverage, [0.025, 0.975]).tolist(),
            "gated": np.quantile(g_err, [0.025, 0.975]).tolist(),
            "difference": np.quantile(g_err - f_err[retained], [0.025, 0.975]).tolist()}

def fit(records):
    baseline = np.asarray([x for _, _, x in records], dtype=float)
    q25, q75 = np.quantile(baseline, [0.25, 0.75])
    scale, rail, fallback = float(q75 - q25), max(1, int(np.quantile(np.abs(baseline), 0.97))), float(np.median(baseline))
    model = make_pipeline(StandardScaler(), LogisticRegression(random_state=SEED, max_iter=500))
    model.fit([features(x, fallback) for x in baseline], [label != "normal" for _, label, _ in records])
    return model, scale, rail, fallback

def report(records, out, timing=False):
    model, scale, rail, fallback = fit(records[TRAIN])
    tuned = classify(records[TUNE], model, scale, rail, fallback)
    margin, tune_score = choose_margin(tuned)
    holdout = classify(records[HOLDOUT], model, scale, rail, fallback)
    combined = aggregate([r for k in KINDS for r in holdout[k]], margin)
    combined["intervals"] = clustered_bootstrap(holdout, margin)
    output = {}
    for kind, rows in holdout.items():
        stats = aggregate(rows, margin)
        stats["scoreMin"] = float(min(row["score"] for row in rows))
        stats["scoreMax"] = float(max(row["score"] for row in rows))
        stats["intervals"] = {
            "forced": wilson(stats["forcedErrors"], stats["n"]),
            "gated": wilson(stats["gatedErrors"], stats["decided"]),
            "coverage": wilson(stats["decided"], stats["n"]),
        }
        output[kind] = stats
    clean = holdout["clean"]
    truth, probability = [r["failure"] for r in clean], [r["score"] for r in clean]
    all_rows = [row for kind in KINDS for row in holdout[kind]]
    combined["scoreMin"] = float(min(row["score"] for row in all_rows))
    combined["scoreMax"] = float(max(row["score"] for row in all_rows))
    result = {"seed": SEED, "split": {role: {"file": key, "cases": len(records[key])}
                for role, key in (("train", TRAIN), ("tune", TUNE), ("holdout", HOLDOUT))},
              "source": "https://doi.org/10.24432/C5M89N", "edits": output, "combined": combined,
              "settings": {"iqr": scale, "cap": rail, "margin": margin, "sourceFileSha256": {k:v[1] for k,v in EVIDENCE.items()}},
              "tuningCoverage": tune_score["coverage"],
              "cleanScores": {"failureLabels": sum(truth), "forcedFailureCalls": sum(row["forced"] for row in clean), "alwaysFailureError": 1 - sum(truth) / len(truth), "auc": float(roc_auc_score(truth, probability)), "averagePrecision": float(average_precision_score(truth, probability)), "brier": float(brier_score_loss(truth, probability))},
              "cleanCases": [{"case": row["case"], "label": row["label"], "failure": row["failure"], "score": row["score"]} for row in clean]}
    out.mkdir(parents=True, exist_ok=True)
    result = quantize(result)
    (out / "report.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with (out / "scorecard.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(("condition", "cases", "forced_errors", "decided", "gated_errors", "coverage", "forced_error", "gated_error"))
        for kind, val in [("all", combined), *output.items()]:
            writer.writerow((kind, *(val[key] for key in ("n", "forcedErrors", "decided", "gatedErrors", "coverage", "forcedError", "gatedError"))))
    if timing:
        _, feats, _ = matrix(records[HOLDOUT], scale, rail, fallback)
        for mode in ("individual", "batch"):
            elapsed = []
            for _ in range(5):
                start = perf_counter()
                if mode == "individual":
                    values = np.array([model.predict_proba([row])[0, 1] for row in feats])
                    initial = values
                else:
                    values = model.predict_proba(feats)[:, 1]
                    assert np.allclose(initial, values, rtol=0, atol=1e-12)
                elapsed.append((perf_counter() - start) * 1000)
            print(f"{mode} median: {np.median(elapsed):.3f} ms; {len(feats)} rows")
    return result

if __name__ == "__main__":
    inputs = argparse.ArgumentParser()
    inputs.add_argument("--data", type=Path, default=Path("data"))
    inputs.add_argument("--out", type=Path, default=Path("web"))
    inputs.add_argument("--timing", action="store_true")
    args = inputs.parse_args()
    result = report(load(args.data), args.out, timing=args.timing)
    print(json.dumps(result["combined"], indent=2))
