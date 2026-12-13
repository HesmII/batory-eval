"""Regression checks for the corrected E1 pilot."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "studies/e1"))
from reproduce import predict, RAW_F2, reproduce


class E1Tests(unittest.TestCase):
    def test_strict_stop(self):
        with self.assertRaisesRegex(ValueError, "underflow at 17"):
            predict(RAW_F2, "000000")

    def test_corrected_selection(self):
        results = reproduce()
        f, c = results["F"], results["C"]
        self.assertEqual(f["candidates"], [13, 12, 5, 17, 15, 22])
        self.assertEqual(c["candidates"], [13, 12, 16, 16, 17, 22])
        self.assertEqual((f["accepted"], c["accepted"]), ([3], [3, 5]))
        self.assertEqual((f["selected"], c["selected"]), (17, 22))
        self.assertEqual((f["local"][-1], c["local"][-1]), ((6, 6), (5, 6)))
        for result in results.values():
            self.assertEqual(result["last_full"], 64)
            self.assertEqual((result["regressions"], result["returns"]), (0, 0))
