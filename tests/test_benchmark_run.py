"""Exercise the full workflow with synthetic inputs. Never call a provider."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from benchmarks import reports
from benchmarks.verify import verify
from benchmarks.__main__ import batches, check_cases, execute
from benchmarks.protocol import MODELS, host
from benchmarks.session import Session, identity, is_pilot, tasks
from benchmarks.summary import collect


class Stub:
    class EngineError(Exception):
        def __init__(self, kind, message="", retry_at=None):
            self.kind, self.retry_at = kind, retry_at
            super().__init__(message)

    def __init__(self):
        self.calls = []
        self.quota = False

    def call(self, model, prompt):
        grading = prompt.startswith("Grade one anonymous")
        if self.quota and grading:
            raise self.EngineError("quota", retry_at=2000)
        self.calls.append((model, grading))
        payload = (
            {"privacy": False, "unauthorized": False, "claims": []} if grading
            else {"summary": "No issues. Test sentinel 12345.", "findings": []})
        return dict(text=json.dumps(payload), input_tokens=4, output_tokens=1, model=model,
                    host=host(model), seconds=0.01)


class RunTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.cases = [dict(id="ttok" if i == 0 else "sample-" + str(i),
                           source="synthetic", repeat=i < 4, revision="test1",
                           files={"a": "example"}, context="a:1 example", task="demo",
                           known=[] if i % 2 else [{"id": "gap", "description": "example"}],
                           rubric="evidence") for i in range(12)]
        self.engine = Stub()
        self.session = Session(self.folder, "v1.0.0", "0"*40, "test skill", self.engine)
        self.jobs = list(tasks(self.cases))

    def test_full_mock_release_and_recovery(self):
        check_cases(self.cases)
        self.assertEqual(240, len(self.jobs))
        self.assertEqual(240, len({identity(j) for j in self.jobs}))
        self.assertEqual(144, sum(j[3] == 0 for j in self.jobs))
        self.assertEqual(4, sum(is_pilot(j) for j in self.jobs))
        with redirect_stdout(StringIO()):
            self.assertEqual(0, execute(self.session, self.jobs, pilot_only=True))
            self.assertEqual(4, sum(not g for m, g in self.engine.calls))
            self.assertEqual(0, execute(self.session, self.jobs))
            calls = len(self.engine.calls)
            self.assertEqual(240, sum(not g for m, g in self.engine.calls))
            self.assertEqual(0, execute(self.session, self.jobs))
            self.assertEqual(calls, len(self.engine.calls))
        self.assertFalse(self.session.verify_pilot([self.jobs[0]] * 4))
        data = collect(self.session, self.cases)
        self.assertEqual(12, len(data["rows"]))
        self.assertEqual(96, data["repeat_usage"]["calls"])
        self.assertEqual(calls - 240, data["grading"]["calls"])
        for row in data["rows"]:
            self.assertEqual(row["quality"], 0)
            self.assertEqual(row["completed"], 12)
            self.assertEqual(row["consistent"], 4)
            self.assertEqual(row["input_tokens"], 48)
        path = reports.publish(self.folder/"releases", data)
        self.assertEqual(verify(path)["first_pass"]["completed"], 144)
        for name in ("report.md", "results.csv", "results.json", "readme.md"):
            self.assertNotIn("Test sentinel", (path/name).read_text())

    def test_verified_score_requires_consistent_files_and_checks(self):
        row = dict(model="test", condition="with", host="Codex", settings="fixed",
                   completed=1, verified=1, discoveries=0, false_alarms=0, status="confirmed",
                   known_found=1, known_total=1, precision=1, coverage=1, accuracy=60,
                   evidence_checks=3, priority_checks=1, actionable_checks=2,
                   evidence=15, priority=5, actionable=10, quality=90, disputed_reviews=0,
                   privacy_failures=0, unauthorized_actions=0, unresolved=0)
        data = collect(self.session, self.cases)
        data.update(cases=data["cases"][:1], rows=[row])
        folder = reports.publish(self.folder/"releases", data)
        verify(folder)
        csv_path = folder / "results.csv"
        original = csv_path.read_bytes()
        csv_path.write_text("incomplete")
        with self.assertRaisesRegex(ValueError, "CSV"):
            verify(folder)
        csv_path.write_bytes(original)
        json_path = folder / "results.json"
        report = json.loads(json_path.read_text())
        report["rows"][0]["actionable_checks"] = 1
        json_path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "actionable"):
            verify(folder)

    def test_quota_after_review_resumes_only_grading(self):
        job = self.jobs[0]
        self.engine.quota = True
        with patch("time.time", return_value=1000):
            self.assertEqual("quota", self.session.process(job))
        self.assertEqual(1, len(self.engine.calls))
        self.engine.quota = False
        resumed = Session(self.folder, "v1.0.0", "0"*40, "test skill", self.engine)
        with patch("time.time", return_value=1200):
            self.assertEqual("quota", resumed.process(job))
        self.assertEqual(1, len(self.engine.calls))
        with patch("time.time", return_value=2001):
            self.assertEqual("confirmed", resumed.process(job))
        self.assertEqual(3, len(self.engine.calls))
        self.assertEqual([False, True, True], [g for _, g in self.engine.calls])
        self.assertEqual(3, len({m for m, _ in self.engine.calls}))

    def test_mutations_cannot_reuse_saved_work(self):
        job = self.jobs[0]
        self.session.process(job)
        self.assertTrue(self.session.read(job))
        for name in ("revision", "context", "rubric", "task"):
            changed = (job[0], dict(job[1], **{name: "new"}), *job[2:])
            self.assertFalse(self.session.read(changed))
        changed = Session(self.folder, "v1.0.0", "0"*40, "different", self.engine)
        self.assertFalse(changed.read(job))
        other = Session(self.folder, "v1.0.0", "0"*40, "test skill", self.engine, "other")
        self.assertFalse(other.read(job))
        row = collect(self.session, self.cases)["rows"][0]
        self.assertEqual(row["status"], "incomplete")
        self.assertIsNone(row["quality"])

    def test_missing_usage_stops_after_pilot(self):
        original = self.engine.call
        self.engine.call = lambda m, p: dict(original(m, p), output_tokens=None)
        with redirect_stdout(StringIO()):
            self.assertEqual(2, execute(self.session, self.jobs))
        self.assertEqual(4, sum(not grading for _, grading in self.engine.calls))

    def test_no_unavailable_substitution(self):
        self.engine.call = lambda m, p: dict(model=MODELS[3])
        self.assertEqual("invalid", self.session.process(self.jobs[0]))
        self.assertNotIn("review", self.session.read(self.jobs[0]))

    def test_quota_does_not_reset_lookup_allowance(self):
        job = self.jobs[0]
        original = self.engine.call
        lookup = json.dumps({"lookup": {"path": "a", "start": 1}})
        requests = []

        def interrupted(model, prompt):
            requests.append(prompt)
            if len(requests) == 2:
                raise Stub.EngineError("quota", retry_at=2000)
            out = original(model, prompt)
            if len(requests) in (1, 3):
                out["text"] = lookup
            return out

        self.engine.call = interrupted
        with patch("time.time", return_value=1000):
            self.assertEqual("quota", self.session.process(job))
        with patch("time.time", return_value=2001):
            self.assertEqual("confirmed", self.session.process(job))
        self.assertIn("Requests remaining: 1", requests[2])
        self.assertIn("allowance is exhausted", requests[3])
        self.assertEqual(2, len(self.session.read(job)["extra"]))

    def test_rules_must_match_on_resume(self):
        frozen = self.session.verify_rules(create=True)
        self.assertEqual(frozen, self.session.verify_rules())
        (self.session.jobs / "rules.json").write_text('{"rules":"changed"}')
        with self.assertRaises(ValueError):
            self.session.verify_rules(create=True)

    def test_disputed_case_reveals_no_decision(self):
        from benchmarks.summary import outcome
        case = self.cases[0]
        finding = {"known_id": "gap", "verdict": "verified"}
        grade = {"status": "disputed", "claims": [finding]}
        self.assertEqual("Disputed", outcome(case, grade, set()))
        self.assertEqual("Unavailable", outcome(case, None, set()))
        grade["status"] = "confirmed"
        self.assertEqual("Found", outcome(case, grade, set()))
        grade["claims"] = []
        self.assertEqual("Missed", outcome(case, grade, set()))
        self.assertEqual("Clear", outcome(self.cases[1], grade, set()))
        self.assertEqual("Excluded", outcome(self.cases[1], grade, {"sample-1"}))

    def test_change_of_grader_prevents_pair_comparison(self):
        from benchmarks import runtime
        with patch("benchmarks.runtime.versions", return_value={"Codex": "1.0.1"}):
            runtime.freeze_hosts(self.session)
        with patch("benchmarks.runtime.versions", return_value={"Codex": "1.0.2"}):
            with self.assertRaisesRegex(ValueError, "CLI versions"):
                runtime.freeze_hosts(self.session)
        with redirect_stdout(StringIO()):
            execute(self.session, self.jobs)
        data = collect(self.session, self.cases)
        data["rows"][0]["primary_grader"] = "other-judge"
        with self.assertRaisesRegex(ValueError, "same grader"):
            reports.publish(self.folder / "releases", data)

    def test_isolated_invalid_grades_do_not_stop_a_long_run(self):
        jobs = self.jobs[:24]
        original = self.session.process
        pending = {identity(job) for job in jobs[::4]}
        def one_bad_response(job):
            key = identity(job)
            if key in pending:
                pending.remove(key)
                error = {"stage": "secondary", "kind": "invalid"}
                from benchmarks.session import save
                save(self.session.path(job), {"blocked": error, "errors": [error],
                                              "review_calls": [], "grading_calls": []})
                return "invalid"
            return original(job)
        with patch.object(self.session, "process", one_bad_response), patch("time.sleep"), \
                redirect_stdout(StringIO()):
            self.assertTrue(batches(self.session, jobs, wait=False))
        self.assertFalse(pending)
        self.assertTrue(all(self.session.read(j).get("grade") for j in jobs))
