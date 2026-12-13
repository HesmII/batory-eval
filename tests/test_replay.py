"""Only local fixture checks, no downloads or writes."""
from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from batory_replay import replay
from trace_format import load_trace, parse_json, read_json, validate
from verify import canonical, check, recount

TRACE = ROOT / "examples/cycle.json"
EXPECTED = ROOT / "examples/expected.json"


def cli(script, *args, data=None):
    return subprocess.run([sys.executable, "-B", "-E", "-s", str(ROOT / script), *args],
                          input=data, capture_output=True, timeout=10)


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.trace, self.digest = load_trace(TRACE)
        self.expected, _ = read_json(EXPECTED)

    def test_exact_example(self):
        self.assertEqual(canonical(replay(self.trace, self.digest)), canonical(self.expected))
        self.assertEqual(check(self.trace, self.digest, self.expected), [])

    def test_tie_does_not_count_as_return(self):
        self.trace["scores"]["beta"]["a2"] = 0
        result = replay(self.trace, "fixture")
        self.assertEqual((result["accepted"], result["returns"]), (0, 0))

    def test_loss_then_same_candidate(self):
        first, second = self.trace["rounds"]
        first["panel"], second["panel"] = second["panel"], first["panel"]
        second["candidate"] = "beta"
        result = replay(self.trace, "fixture")
        self.assertEqual([x["accepted"] for x in result["steps"]], [False, True])
        self.assertEqual(result["returns"], 0)
        self.assertEqual(result["holdout"]["gain"], -1)

    def test_holdout_cannot_change_selection(self):
        self.trace["rounds"][1]["candidate"] = "beta"
        before = replay(self.trace, "fixture")
        self.trace["scores"]["beta"].update(h2=1, h3=1, h4=1)
        after = replay(self.trace, "fixture")
        self.assertEqual(before["steps"], after["steps"])
        self.assertEqual((before["holdout"]["gain"], after["holdout"]["gain"]), (-1, 2))

    def test_return_to_nonbaseline(self):
        trace = {"schema": 1, "baseline": "a", "holdout": ["h"],
                 "rounds": [{"candidate": name, "panel": [task]}
                            for name, task in zip("bcb", "xyz")],
                 "scores": {"a": dict(x=0, y=0, z=0, h=0),
                            "b": dict(x=1, y=0, z=1, h=1),
                            "c": dict(x=1, y=1, z=0, h=1)}}
        validate(trace)
        report = replay(trace, "fixture")
        self.assertEqual((report["endpoint"], report["returns"]), ("b", 1))
        self.assertEqual(report, recount(trace, "fixture"))

    def test_all_two_state_binary_tables(self):
        # 64 matrices times three legal orders. An unused second state must fail.
        for bits in product((0, 1), repeat=6):
            scores = {s: dict(zip("xyh", bits[i:i+3])) for s, i in (("a", 0), ("b", 3))}
            for first, last in product("ab", repeat=2):
                trace = dict(schema=1, baseline="a", scores=scores, holdout=["h"],
                             rounds=[dict(panel=["x"], candidate=first),
                                     dict(panel=["y"], candidate=last)])
                if first == last == "a":
                    with self.assertRaisesRegex(ValueError, "exactly"):
                        validate(trace)
                    continue
                validate(trace)
                self.assertEqual(replay(trace, "fixture"), recount(trace, "fixture"))

    def test_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            parse_json(b'{"scores":{"a":1,"a":0}}')

    def test_overlapping_tasks(self):
        for task in ("a1", "b1", "h1"):
            self.trace["rounds"][0]["panel"] = ["a1", task]
            with self.assertRaisesRegex(ValueError, "overlapping"):
                validate(self.trace)

    def test_unknown_state_or_missing_task(self):
        self.trace["rounds"][0]["candidate"] = "unknown"
        with self.assertRaises(ValueError):
            validate(self.trace)
        self.trace["rounds"][0]["candidate"] = "beta"
        del self.trace["scores"]["beta"]["a1"]
        with self.assertRaises(ValueError):
            validate(self.trace)

    def test_strict_schema(self):
        for field, value in (("schema", True), ("schema", 2), ("rounds", []),
                             ("extra", 1), ("holdout", []), ("baseline", "../a")):
            with self.assertRaises(ValueError):
                validate({**self.trace, field: value})
        for score in (-1, 2, False, 1.0, "0", None):
            self.trace["scores"]["alpha"]["a1"] = score
            with self.assertRaises(ValueError):
                validate(self.trace)

    def test_report_tampering(self):
        for field, value in (("endpoint", "beta"), ("returns", True),
                             ("input_sha256", "0" * 64), ("steps", []),
                             ("holdout", {}), ("extra", "text")):
            altered = {**self.expected, field: value}
            self.assertEqual(check(self.trace, self.digest, altered), [field])
        changed_digest = parse_json(TRACE.read_bytes() + b" ")[1]
        self.assertEqual(check(self.trace, changed_digest, self.expected), ["input_sha256"])

    def test_cli_pipeline(self):
        result = cli("batory_replay.py", TRACE, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        checked = cli("verify.py", TRACE, "-", data=result.stdout)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn(b"MATCH", checked.stdout)
        self.assertEqual(cli("verify.py", TRACE, "-", data=b"{}").returncode, 1)
        self.assertEqual(cli("verify.py", TRACE, "-", data=b"{").returncode, 2)


if __name__ == "__main__":
    unittest.main()
