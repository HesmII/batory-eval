"""Keep the walkthrough and example files consistent with the CLI."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, report=None):
    return subprocess.run(
        [sys.executable, "-B", *args], cwd=ROOT, input=report, capture_output=True,
        encoding="utf-8", check=True, timeout=10,
    ).stdout


class DocumentationTests(unittest.TestCase):
    def test_quick_start_output(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        expected = readme.split("```text\n", 1)[1].split("```", 1)[0]
        actual = run("batory_replay.py", "examples/cycle.json")
        actual += run("verify.py", "examples/cycle.json", "examples/expected.json")
        self.assertEqual(actual, expected)

    def test_gain_example(self):
        path = "examples/gain.json"
        guide = (ROOT / "docs/format.md").read_text(encoding="utf-8")
        example = guide.split("```json\n", 1)[1].split("```", 1)[0]
        self.assertEqual(json.loads(example), json.loads((ROOT / path).read_bytes()))
        raw = run("batory_replay.py", path, "--json")
        result = json.loads(raw)
        self.assertEqual(result["endpoint"], "v2")
        self.assertEqual((result["accepted"], result["returns"]), (1, 0))
        self.assertEqual(result["holdout"],
                         dict(tasks=1, baseline_hits=0, final_hits=1, gain=1))
        self.assertIn("MATCH", run("verify.py", path, "-", report=raw))

    def test_document_links(self):
        for doc in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
            for href in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if "://" in href:
                    continue
                path, _, anchor = href.partition("#")
                target = (doc.parent / path).resolve() if path else doc
                with self.subTest(doc=doc.name, href=href):
                    self.assertTrue(target.is_relative_to(ROOT) and target.is_file())
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])


if __name__ == "__main__":
    unittest.main()
