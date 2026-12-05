from collections import Counter
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from bench import KINDS, edit, quality_reason, report
from dataio import load, verified


class BenchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recordings = load(ROOT / "data")

    def test_verified_split(self):
        self.assertEqual({k: len(v) for k, v in self.recordings.items()}, {"lp1": 88, "lp4": 117, "lp5": 164})
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verified((ROOT / "data" / "lp1.data").read_bytes() + b"\n", "lp1")

    def test_record_edits_preserve_original_and_are_seeded(self):
        source = np.array(self.recordings["lp4"][0][2])
        original = source.copy()
        np.testing.assert_equal(edit("missing-6", source, 1, 10, 47),
                                edit("missing-6", source, 1, 10, 47))
        np.testing.assert_equal(source, original)
        self.assertEqual(quality_reason(edit("missing-6", source, 1, 10, 47), 10), "missing samples")
        self.assertLessEqual(np.max(np.abs(edit("capped", source, 1, 10, 47))), 10)

    def test_full_run(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            actual = report(self.recordings, path)
            self.assertEqual(set(actual["edits"]), set(KINDS))
            self.assertEqual(actual["combined"]["n"], 117 * len(KINDS))
            self.assertEqual(actual["combined"]["decided"], sum(v["decided"] for v in actual["edits"].values()))
            self.assertEqual(actual["edits"]["missing-6"]["coverage"], 0)
            self.assertIsNone(actual["edits"]["missing-6"]["gatedError"])
            self.assertEqual(actual["split"]["holdout"]["file"], "lp4")
            self.assertGreaterEqual(actual["tuningCoverage"], .75)
            self.assertEqual((path / "report.json").read_bytes(), (ROOT / "web" / "report.json").read_bytes())
            self.assertEqual((path / "scorecard.csv").read_bytes(), (ROOT / "web" / "scorecard.csv").read_bytes())
            cases = actual["cleanCases"]
            normals = [case for case in cases if not case["failure"]]
            failures = [case for case in cases if case["failure"]]
            self.assertEqual(len(normals), 24)
            self.assertEqual(len(failures), 93)
            self.assertEqual(actual["cleanScores"]["forcedFailureCalls"], 117)
            self.assertTrue(all(case["score"] >= 0.5 for case in cases))
            self.assertTrue(all(actual["edits"][kind]["scoreMin"] > 0.5 for kind in KINDS))
            self.assertEqual(sum(case["score"] < max(item["score"] for item in normals) for case in failures), 11)

    def test_published_label_counts(self):
        expected = {
            "lp1": Counter(normal=21, collision=17, obstruction=34, fr_collision=16),
            "lp4": Counter(normal=24, collision=72, obstruction=21),
            "lp5": Counter(normal=44, collision_in_tool=26, collision_in_part=47, bottom_obstruction=21, bottom_collision=26),
        }
        for key, counts in expected.items():
            self.assertEqual(Counter(label for _, label, _ in self.recordings[key]), counts)

    def test_docs_and_pages_paths_match_the_report(self):
        report = json.loads((ROOT / "web" / "report.json").read_text(encoding="utf-8"))
        auc = f"{report['cleanScores']['auc']:.3f}"
        auc_long = f"{report['cleanScores']['auc']:.6f}"
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        validation = (ROOT / "docs" / "validation.md").read_text(encoding="utf-8")
        sources = (ROOT / "docs" / "data-sources.md").read_text(encoding="utf-8")
        script = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.assertIn(auc, html)
        self.assertIn(auc, readme)
        self.assertIn(auc_long, validation)
        self.assertIn(str(report["settings"]["cap"]), validation)
        self.assertIn(f"{report['settings']['iqr']}", validation)
        self.assertIn("369", sources)
        self.assertIn("5,535", sources)
        self.assertIn("CC BY 4.0", sources)
        self.assertIn('href="./style.css"', html)
        self.assertIn('src="./app.js"', html)
        self.assertNotRegex(html, r'(?:src|href)="/')
        self.assertIn("./report.json", script)
