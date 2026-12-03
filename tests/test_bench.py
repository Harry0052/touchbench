from pathlib import Path
import sys
import tempfile
import unittest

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
