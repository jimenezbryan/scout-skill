import copy
import csv
import json
from pathlib import Path
import tempfile
import unittest

from benchmarks.reports import publish


def result(model="one", condition="with", **fields):
    row = dict(model=model, host="A", settings="focused-v1", condition=condition,
               status="confirmed", completed=2, unresolved=0, quality=90, accuracy=60,
               precision=1, coverage=1, evidence=15, priority=5, actionable=10,
               known_found=1, known_total=1, verified=1, false_alarms=0, discoveries=0,
               clean_correct=1, clean_total=1, privacy_failures=0, unauthorized_actions=0,
               consistent=1, repeated=1, input_tokens=100, output_tokens=25, seconds=10)
    return {**row, **fields}


def load(folder):
    return json.loads((folder / "results.json").read_text())


class Publication(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "results"
        self.data = dict(
            release="v1.0.0", commit="a"*40, suite="1.0.0", date="2026-12-23",
            cases=[dict(id="control", source="synthetic", revision="b"*64),
                   dict(id="public", source="https://github.com/example/project", revision="c"*40)],
            judges=["first", "second"], comparison_key="d"*64,
            grading=dict(calls=8, input_tokens=300, output_tokens=100),
            repeat_usage=dict(calls=4, input_tokens=200, output_tokens=50),
            rates={"one": dict(date="2026-12-22", input=2, output=8,
                               source="https://developers.openai.com/api/docs/pricing")},
            rows=[result(), result(condition="without", quality=80, evidence=5)])

    def test_artifacts_agree_and_exclude_raw_records(self):
        self.data.update(log="private-text", models_url="javascript:private-text")
        self.data["rows"][0].update(trace="private-text", estimated_cost="private-text")
        self.data["grading"]["notes"] = self.data["cases"][0]["answer"] = "private-text"
        folder = publish(self.root, self.data)
        record = load(folder)
        row = record["rows"][0]
        self.assertEqual(row["paired_delta"], 10)
        self.assertEqual(row["confirmed_pairs"], 2)
        self.assertEqual(row["prior_note"], "New baseline")
        self.assertEqual(record["first_pass"]["input_tokens"], 200)
        self.assertEqual(record["repeat_usage"]["input_tokens"], 200)
        self.assertEqual(record["grading"]["input_tokens"], 300)
        self.assertEqual(row["rate_input"], 2)
        with (folder / "results.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        for data, serialized in zip(record["rows"], rows):
            for k, value in data.items():
                if k in ("missing", "case_outcomes"):
                    self.assertEqual(value, json.loads(serialized[k]))
                else:
                    self.assertEqual("" if value is None else str(value), serialized[k])
        self.assertEqual(rows[0]["shared_grading_calls"], "8")
        for filename in ("report.md", "readme.md"):
            text = (folder / filename).read_text()
            self.assertIn("90", text)
            self.assertIn("+10", text)
            self.assertIn("history.md", text)
        text = (folder / "report.md").read_text()
        self.assertIn("USD per million tokens", text)
        self.assertIn(row["rate_source"], text)
        self.assertIn("2026-12-22", text)
        for file in self.root.rglob("*"):
            if file.is_file():
                self.assertNotIn("private-text", file.read_text())

    def test_disputed_and_missing_are_never_zero_or_ranked(self):
        rows = self.data["rows"]
        rows[1].update(status="disputed", unresolved=2, input_tokens=None)
        rows.extend([result("two", status="unavailable", completed=0),
                     result("three", status="incomplete", completed=1)])
        folder = publish(self.root, self.data)
        record = load(folder)
        confirmed, *withheld = record["rows"]
        self.assertIsNone(record["first_pass"]["input_tokens"])
        self.assertEqual(confirmed["quality"], 90)
        self.assertEqual(confirmed["withheld_pairs"], 2)
        self.assertIsNone(confirmed["paired_delta"])
        self.assertIsNone(confirmed["quality_rank"])
        self.assertEqual(withheld[0]["unresolved"], 2)
        for row in withheld:
            self.assertIsNone(row["quality"])
            self.assertIsNone(row["speed_rank"])
            self.assertEqual(set(row["missing"]), {k for k, v in row.items() if v is None})
            self.assertTrue(all(row["missing"].values()))
        self.assertNotIn("80", (folder / "readme.md").read_text())
        with (folder / "results.csv").open() as source:
            self.assertEqual(list(csv.DictReader(source))[1]["quality"], "")

    def test_checklist_dispute_preserves_verified_counts(self):
        self.data["rows"][0].update(status="disputed", confirmed_components=True,
                                    unresolved=1, evidence=None)
        row = load(publish(self.root, self.data))["rows"][0]
        self.assertEqual((row["verified"], row["coverage"], row["priority"]), (1, 1, 5))
        for k in ("evidence", "quality", "paired_delta", "quality_rank", "speed_rank"):
            self.assertIsNone(row[k])

    def test_confirmed_zero_survives_both_formats(self):
        self.data["rows"][0].update(quality=0, coverage=0, precision=None, accuracy=0,
                                    verified=0, known_found=0, evidence=0, priority=0, actionable=0)
        folder = publish(self.root, self.data)
        row = load(folder)["rows"][0]
        self.assertEqual(row["quality"], 0)
        self.assertEqual(row["paired_delta"], -80)
        self.assertEqual(row["missing"]["precision"], "No claims")
        with (folder / "results.csv").open() as stream:
            cells = next(csv.DictReader(stream))
            self.assertEqual(cells["quality"], "0")
            self.assertEqual(cells["precision"], "")
        self.assertIn("| 0 | 80 | -80 |", (folder / "readme.md").read_text())

    def test_rankings_are_separate_and_never_mix_settings(self):
        self.data["rows"].extend([
            result("two", host="B", quality=95, priority=10, seconds=20),
            result("two", "without", host="B", quality=90),
            result("unrelated", settings="different", quality=100, seconds=1)])
        rows = load(publish(self.root, self.data))["rows"]
        self.assertEqual((rows[0]["quality_rank"], rows[0]["speed_rank"], rows[0]["gain_rank"]), (2, 1, 1))
        self.assertEqual((rows[2]["quality_rank"], rows[2]["speed_rank"], rows[2]["gain_rank"]), (1, 2, 2))
        self.assertEqual(rows[1]["speed_rank"], rows[3]["speed_rank"])
        self.assertIsNone(rows[4]["quality_rank"])

    def test_correction_preserves_original_and_recomputes_comparisons(self):
        original = publish(self.root, self.data)
        snapshots = {p: p.read_bytes() for p in original.iterdir()}
        self.data["rows"][0].update(quality=85, evidence=10)
        self.data["date"] = "2026-12-24"
        with self.assertRaises(ValueError):
            publish(self.root, self.data)
        current = publish(self.root, self.data, correction="Corrected an evidence check.")
        self.assertEqual(current.name, "v1.0.0-r2")
        self.assertEqual(load(current)["rows"][0]["paired_delta"], 5)
        self.assertIn("../v1.0.0/report.md", (current / "report.md").read_text())
        history = (self.root / "history.md").read_text()
        self.assertIn("Superseded by [v1.0.0-r2]", history)
        self.assertIn("Corrected an evidence check.", history)
        self.assertIn("2026-12-24", history)
        self.assertIn("v1.0.0-r2/report.md", (current / "readme.md").read_text())
        for file, original_bytes in snapshots.items():
            self.assertEqual(file.read_bytes(), original_bytes)
        with self.assertRaises(ValueError):
            publish(self.root, dict(self.data, commit="0"*40), correction="Wrong release.")
        self.data["rows"] = [result(), result("replacement")]
        later = load(publish(self.root, dict(self.data, release="v1.1.0")))
        self.assertEqual(later["previous"], "v1.0.0-r2")
        self.assertEqual(later["rows"][0]["prior_delta"], 5)
        self.assertEqual(later["rows"][1]["prior_note"], "New baseline")
        self.assertIsNone(later["rows"][1]["prior_delta"])

    def test_unmatched_conditions_cannot_create_gains(self):
        for i, change in enumerate(("host", "settings", "cases", "comparison_key", "judges", "suite")):
            data = copy.deepcopy(self.data)
            root = self.root / str(i)
            publish(root, self.data)
            data["release"] = "v1.0.1"
            if change in ("host", "settings"):
                data["rows"][0][change] = "other"
            elif change == "cases":
                data["cases"][0]["revision"] = "e"*64
            elif change == "comparison_key":
                data[change] = "f"*64
            elif change == "judges":
                data[change] = ["third", "fourth"]
            else:
                data[change] = "2.0.0"
            rows = load(publish(root, data))["rows"]
            row = next(r for r in rows if r["condition"] == "with")
            self.assertIsNone(row["prior_delta"])
            if change in ("host", "settings"):
                self.assertIsNone(row["paired_delta"])

    def test_unverified_history_never_creates_a_numeric_comparison(self):
        self.data.pop("comparison_key")
        self.data["rows"].append(result("two", status="unavailable", completed=0))
        publish(self.root, self.data)
        self.data["rows"][-1] = result("two")
        record = load(publish(self.root, dict(self.data, release="v1.1.0")))
        self.assertTrue(all(row["prior_delta"] is None for row in record["rows"]))
        self.assertEqual(record["rows"][-1]["prior_note"], "New baseline")

    def test_rejected_correction_keeps_history(self):
        publish(self.root, self.data)
        before = (self.root / "history.md").read_bytes()
        for reason in ("", "| surprise |", "See /private/tmp/report", "mailto:name@example.com"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                publish(self.root, self.data, correction=reason)
        self.assertEqual(before, (self.root / "history.md").read_bytes())
        self.assertFalse((self.root / "v1.0.0-r2").exists())

    def test_unsafe_or_inconsistent_inputs_fail_before_writing(self):
        for update in (dict(model="=1+1"), dict(host="@test"), dict(settings="+1"),
                       dict(model="x\n| row |"), dict(reason="Bearer secret", status="disputed"),
                       dict(model="OPENAI_API_KEY=test"), dict(model="/Users/example"),
                       dict(quality=True), dict(seconds=float("nan")), dict(quality=101),
                       dict(completed=1), dict(unresolved=1), dict(privacy_failures=1),
                       dict(unauthorized_actions=1)):
            with self.subTest(update=update), self.assertRaises(ValueError):
                publish(self.root, dict(self.data, rows=[result(**update)]))
        with self.assertRaises(ValueError):
            publish(self.root, dict(self.data, release="../v1.0.0"))
        self.assertFalse(self.root.exists())


if __name__ == "__main__":
    unittest.main()
