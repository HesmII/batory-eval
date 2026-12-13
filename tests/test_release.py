"""Release checks for example parity, input limits and report diagnostics."""
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from trace_format import parse_json, read_stream


class ReleaseTests(unittest.TestCase):
    def test_examples_are_embedded_verbatim_as_data(self):
        html = (ROOT / "demo.html").read_text(encoding="utf-8")
        payload = re.search(r'<script type="application/json" id="traces">(.+?)</script>', html)
        self.assertIsNotNone(payload)
        examples = json.loads(payload.group(1))
        self.assertEqual(set(examples), {"cycle", "gain"})
        for name, trace in examples.items():
            source = ROOT / "examples" / (name + ".json")
            self.assertEqual(json.loads(source.read_bytes()), trace)

    def test_demo_is_self_contained(self):
        html = (ROOT / "demo.html").read_text(encoding="utf-8")
        self.assertIn("default-src 'none'", html)
        self.assertNotRegex(html, r'(?i)\b(src|href)\s*=|\bfetch\(|\.innerHTML\s*=')

    def test_read_limit_at_boundary(self):
        with patch("trace_format.MAX_BYTES", 4):
            self.assertEqual(read_stream(io.BytesIO(b"{}  "))[0], {})
            oversized = io.BytesIO(b"{}    ")
            with self.assertRaisesRegex(ValueError, "exceeds"):
                read_stream(oversized)
            self.assertEqual(oversized.tell(), 5)

    def test_nonfinite_numbers(self):
        for token in (b"NaN", b"Infinity", b"-Infinity"):
            with self.assertRaises(ValueError):
                parse_json(token)

    def test_report_keys_are_escaped_in_diagnostics(self):
        sample = json.dumps({"extra\nline": 1})
        result = subprocess.run(
            [sys.executable, "-B", "verify.py", "examples/cycle.json", "-"],
            input=sample, text=True, capture_output=True, cwd=ROOT, timeout=10,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(r"extra\nline", result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
