"""Test the checked-in benchmark files offline, including in shallow CI clones."""

from pathlib import Path
import re
import unittest

from benchmarks.verify import verify


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks" / "results"


class PublishedRelease(unittest.TestCase):
    def test_first_report_and_links(self):
        folder = RESULTS / "v1.0.0"
        report = verify(folder)
        self.assertEqual(report["commit"], "acaa9056c2208e470c4755451bcb9486a265375a")
        self.assertEqual(report["suite"], "1.0.0")
        self.assertEqual(len(report["cases"]), 12)
        self.assertEqual(len(report["rows"]), 12)
        self.assertEqual(report["first_pass"]["completed"], 144)
        self.assertEqual({r["condition"] for r in report["rows"]}, {"with", "without"})
        self.assertEqual(len({r["model"] for r in report["rows"]}), 6)
        self.assertIn("v1.0.0/report.md", (RESULTS/"history.md").read_text())
        for doc in (*folder.glob("*.md"), RESULTS/"history.md"):
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "#")):
                    self.assertTrue((doc.parent/link.split("#")[0]).resolve().is_file(), link)

    def test_report_contains_only_public_fields(self):
        folder = RESULTS / "v1.0.0"
        for path in folder.iterdir():
            body = path.read_text(encoding="utf-8")
            self.assertNotRegex(body, r"(?i)(?:/users/|/private/|/home/|@|github_pat_|ghp_|"
                                      r"sk-[A-Za-z0-9]{16}|bearer |\.scout-benchmark/)")
            self.assertNotRegex(body, r'"(?:review_calls|grading_calls|findings|extra|summary|'
                                      r'claims|known_id|account|prompt|auth|errors)"\s*:')
