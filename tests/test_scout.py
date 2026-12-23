import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
SCRIPT = BASE / "skills/scout/scripts/scout.py"
sys.path.insert(0, str(SCRIPT.parent))
import scout  # noqa: E402


class Reviews(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.root = BASE / "examples/borrow-desk"
        self.doc = scout.read_json(BASE / "examples/borrow-desk.json")
        self.item = self.doc["findings"][0]

    def run_cli(self, *args, expected=0):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                                cwd=self.home, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_end_to_end(self):
        source = BASE / "examples/borrow-desk.json"
        out = self.home / "review"
        self.run_cli("check", source, "--repo", self.root)
        self.run_cli("render", source, "--repo", self.root, "--out", out)
        self.assertEqual(scout.read_json(out / "Findings.json"), self.doc)
        self.assertEqual(len(list(out.iterdir())), 5)
        self.assertIn("LOAN-001", (out / "Implementation-Plan.md").read_text())
        self.assertIn("Validate before implementation", (out / "Implementation-Plan.md").read_text())
        self.assertIn("member.html:5", (out / "Report.html").read_text())
        self.run_cli("render", source, "--repo", self.root, "--out", out, expected=2)

    def test_no_in_tree_output(self):
        out = self.root / "unsafe"
        self.run_cli("render", BASE / "examples/borrow-desk.json", "--repo", self.root,
                     "--out", out, expected=2)
        self.assertFalse(out.exists())

    def test_zero_findings(self):
        doc = scout.read_json(BASE / "examples/command-line.json")
        scout.validate(doc, BASE / "examples/command-line")
        self.assertNotIn("<article ", scout.render(doc)["Report.html"])

    def test_invalid_confidence(self):
        for key, value in (("confidence", "observed"), ("confidence", "hypothesis"),
                           ("value", True), ("value", 6), ("evidence", []), ("title", "")):
            changed = copy.deepcopy(self.doc)
            changed["findings"][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                scout.validate(changed, self.root)

    def test_duplicate_id(self):
        self.doc["findings"].append(self.item)
        with self.assertRaises(ValueError):
            scout.validate(self.doc)

    def test_html_is_text(self):
        payload = '</p><script>alert("x")</script>'
        self.item["title"] = self.doc["project"] = self.item["evidence"][0]["note"] = payload
        result = scout.render(scout.validate(self.doc, self.root))
        self.assertNotIn(payload, result["Report.html"])
        self.assertNotIn("<script>", result["Implementation-Plan.md"])
        self.assertIn("&lt;script&gt;", result["Report.html"])

    def test_path_and_line_checks(self):
        for path, line in [("../README.md", 1), ("missing", 1), ("/etc/passwd", 1),
                           ("loan.html", 0), ("loan.html", True), ("loan.html", 999),
                           (".env", 1), ("a/.git/config", 1), ("a\\file", 1), ("./file", 1)]:
            self.item["evidence"][0].update(path=path, line=line)
            with self.subTest(path=path, line=line), self.assertRaises(ValueError):
                scout.validate(self.doc, self.root)

    def test_link_escape(self):
        target = self.home / "linked"
        try:
            target.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            scout.read_source(self.home, "linked/loan.html", "working-tree")

    def test_missing_is_not_resolved(self):
        old = copy.deepcopy(self.doc)
        self.doc["findings"].pop()
        output = scout.render(self.doc, old)["Changes.md"]
        self.assertIn("recheck before closing", output)

    def test_cross_project_comparison(self):
        self.run_cli("render", BASE / "examples/borrow-desk.json", "--repo", self.root,
                     "--previous", BASE / "examples/command-line.json",
                     "--out", self.home / "report", expected=2)

    def test_git_revision_and_delta(self):
        def git(*args):
            env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=demo@example.org", *args],
                           env=env, check=True, cwd=self.home, capture_output=True)
        git("init", "-q")
        for name in ["member.html", "loan.html"]:
            (self.home / name).write_bytes((self.root / name).read_bytes())
        (self.home / ".env").write_text("EXAMPLE_ONLY=true")
        git("add", ".")
        git("commit", "-qm", "sample")
        self.doc["revision"] = scout.commit(self.home, "HEAD")
        scout.validate(self.doc, self.home)
        (self.home / "loan.html").write_text("new version\n")
        with self.assertRaises(ValueError):
            scout.validate(self.doc, self.home)
        git("commit", "-qam", "change")
        report = json.loads(self.run_cli("inventory", "--repo", self.home, "--base", "HEAD~1",
                                         "--limit", "1").stdout)
        self.assertTrue(report["truncated"])
        self.assertEqual(report["included"], 2)
        self.assertNotIn(".env", str(report))
        self.assertEqual(report["changes"], [{"status": "M", "path": "loan.html"}])
        with self.assertRaises(ValueError):
            scout.validate(self.doc, self.home)


if __name__ == "__main__":
    unittest.main()
