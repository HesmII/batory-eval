"""Cross-check both the CLI aggregates and the offline report."""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studies.reproduce import rebuild, decide


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = rebuild()

    def test_snapshot_and_report(self):
        saved = json.loads((ROOT / "studies/results.json").read_bytes())
        page = (ROOT / "report.html").read_text(encoding="utf-8")
        match = re.search(r'<script type="application/json" id="measurements">(.+?)</script>', page)
        self.assertIsNotNone(match)
        self.assertEqual(self.data, saved)
        self.assertEqual(json.loads(match.group(1)), saved)
        self.assertIn("default-src 'none'", page)
        self.assertNotRegex(page, r'(?i)\bsrc\s*=|\bfetch\(|\.innerHTML\s*=')

    def test_ceiling(self):
        e2 = self.data["E2"]["groups"]["all-all"]
        self.assertEqual(e2["strict"]["distinct"], 2)
        self.assertEqual(e2["strict"]["ties"], 0)
        self.assertEqual(e2["sign"]["path"][-1], 830)

    def test_tradeoff(self):
        batch = self.data["E2.1"]
        self.assertEqual(batch["events"]["F"], {"any": 11, "repeated": 1})
        self.assertEqual(batch["events"]["C"], {"any": 12, "repeated": 3})
        pooled = batch["groups"]["all-all"]
        self.assertEqual(pooled["strict"]["path"][0], 12586)
        for key, missed, reg in (("strict", 64, 31), ("tie", 31, 52)):
            r = pooled[key]
            self.assertEqual((r["missed"], r["regressions"]), (missed, reg))
            self.assertEqual((r["cost"], r["path"][-1]), (5400, 22840))

    def test_each_split_sums_to_pooled(self):
        groups = self.data["E2.1"]["groups"]
        for key, row in groups["all-all"].items():
            for field in ("size", "regressions", "missed", "cost", "ties"):
                total = sum(groups[f"{arm}-{seed}"][key][field]
                            for arm in "FC" for seed in (211, 307, 419))
                self.assertEqual(total, row[field])

    def test_reserve_and_threshold(self):
        self.assertEqual(decide("adaptive", {0}, {1}, set(), {2}), (True, True))
        self.assertEqual(decide("adaptive", set(), {1}, {2}, set()), (True, False))
        for wins, accept in ((0, False), (3, False), (4, True)):
            self.assertEqual(decide("sign", set(), set(range(wins)), set(), set()), (accept, True))
