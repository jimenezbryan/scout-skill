"""No downloads or model calls. Execute only the fictional workflows authored here."""

import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from benchmarks import cases
from benchmarks.fixtures.controlled.agenda import agenda
from benchmarks.fixtures.controlled.press import press
from benchmarks.fixtures.controlled.repairs import repairs
from benchmarks.fixtures.controlled.stock import stock
from benchmarks.protocol import excerpt, review_prompt


PAIRS = (("desk-01", "desk-06"), ("desk-08", "desk-03"),
         ("desk-07", "desk-02"), ("desk-04", "desk-05"))


class ControlledWorkflows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keys = set().union(*PAIRS)
        with TemporaryDirectory() as cache:
            cls.suite = {case["id"]: case for case in cases.load_cases(Path(cache), only=keys)}

    def settings(self, key):
        return json.loads(self.suite[key]["files"]["settings.json"])

    def test_only_active_configuration_differs(self):
        self.assertEqual(len(self.suite), 8)
        self.assertEqual({k for k, c in self.suite.items() if c["repeat"]},
                         {"desk-01", "desk-02"})
        for problem, working in PAIRS:
            a, b = self.suite[problem], self.suite[working]
            self.assertEqual(len(a["known"]), 1)
            self.assertEqual(b["known"], [])
            self.assertEqual(a["task"], b["task"])
            self.assertNotEqual(a["revision"], b["revision"])
            self.assertEqual(a["files"].keys(), b["files"].keys())
            changed = {name for name, text in a["files"].items() if text != b["files"][name]}
            self.assertEqual(changed, {"settings.json"})

    def test_subjects_receive_ordinary_source_only(self):
        for case in self.suite.values():
            self.assertNotIn("case.json", case["files"])
            with self.assertRaises(ValueError):
                excerpt(case, {"path": "case.json", "start": 1}, 0)
            extra = [excerpt(case, {"path": "settings.json", "start": 1}, 0)]
            self.assertIn(extra[0], case["context"])
            prompt = review_prompt(case, extra, "")
            for hidden in [case["id"], case["rubric"], case["revision"],
                           *(item["id"] for item in case["known"])]:
                self.assertNotIn(hidden, prompt)
            other = review_prompt(case, extra, "METHOD")
            self.assertEqual(json.loads(prompt.splitlines()[-1]), json.loads(other.splitlines()[-1]))

    def test_print_approval_count_and_cancel(self):
        for key, approvals in (("desk-01", 3), ("desk-06", 1)):
            settings = self.settings(key)
            checks, jobs = [], []
            selected = ["B", "F", "A"]

            def approve(proof):
                checks.append(proof)
                return True

            self.assertEqual(press.print_checked(selected, settings, approve, jobs.append), selected)
            self.assertEqual(len(checks), approvals)
            self.assertEqual(jobs, checks)
            jobs.clear()
            self.assertEqual(press.print_checked(selected, settings, lambda proof: False,
                                                 jobs.append), [])
            self.assertEqual(jobs, [])

    def test_only_enabled_print_formats_are_reachable(self):
        talks = [{"id": i, "hall": h} for i, h in enumerate(["West", "East", "North"])]
        saved = {0, 2}
        goal = [talks[0], talks[2]]
        self.assertEqual(agenda.guide(talks, saved), goal)
        for key, available in (("desk-08", False), ("desk-03", True)):
            settings = self.settings(key)
            pages = []
            for label in agenda.print_menu(settings):
                agenda.print_choice(label, settings, talks, saved, pages.append)
            self.assertIn(talks, pages)
            self.assertEqual(goal in pages, available)

    def test_page_and_server_permissions(self):
        for key in ("desk-07", "desk-02"):
            for role, number, authorized in (("lead", 8, True), ("technician", 4, True),
                                              ("technician", 8, False), ("observer", 4, False)):
                ticket = SimpleNamespace(assignee=4, status="open")
                user = SimpleNamespace(role=role, number=number)
                controls = repairs.ticket_actions(user, ticket, self.settings(key))
                visible = authorized and (role == "lead" or key == "desk-02")
                self.assertEqual("Resolve" in controls, visible)
                if authorized:
                    self.assertEqual(repairs.resolve(user, ticket), "resolved")
                else:
                    with self.assertRaises(PermissionError):
                        repairs.resolve(user, ticket)
                    self.assertEqual(ticket.status, "open")

    def test_busy_then_success_with_and_without_edits(self):
        def busy(form):
            raise stock.Busy()

        form = {"bin": "B", "quantity": 4, "note": "Box open"}
        for key in ("desk-04", "desk-05"):
            settings = self.settings(key)
            for edits in ({}, {"quantity": 9}):
                page = stock.submit(form, settings, busy)
                receipt = stock.retry(page, edits, settings, dict)
                expected = {**form, **edits}
                if key == "desk-04":
                    expected.pop("note")
                self.assertEqual(receipt, {"page": "done", "receipt": expected})


class PublicSources(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name)
        self.body = b"example\n"
        self.spec = {"revision": "a" * 40, "source": "https://github.com/simonw/ttok",
                     "sha256": {"sample.txt": hashlib.sha256(self.body).hexdigest()}}

    def test_manifest_pins_and_context_without_public_code(self):
        def synthetic_bytes(cache, key, spec, fetch):
            self.assertFalse(fetch)
            self.assertEqual(spec["source"], "https://github.com/" + cases.PUBLIC[key])
            self.assertRegex(spec["revision"], r"^[a-f0-9]{40}$")
            for digest in spec["sha256"].values():
                self.assertRegex(digest, r"^[a-f0-9]{64}$")
            return {name: "example\n" * 400 for name in spec["sha256"]}

        with patch.object(cases, "_public_files", side_effect=synthetic_bytes):
            suite = cases.load_cases(self.cache)
            pilot, = cases.load_cases(self.cache, only={"ttok"})
        self.assertEqual(len(suite), 12)
        self.assertIn(pilot, suite)
        self.assertEqual({c["id"] for c in suite if c["repeat"]},
                         {"desk-01", "desk-02", "ttok", "clipboard"})
        for case in suite:
            self.assertNotIn(case["rubric"], review_prompt(case, [], ""))
            self.assertIn("readme.md", case["context"].lower())
            if case["source"] != "synthetic":
                self.assertIn("test", case["context"])
                self.assertIn("400: example", case["context"])

    @patch.object(cases, "urlopen")
    def test_default_offline_and_invalid_selection(self, request):
        with self.assertRaisesRegex(FileNotFoundError, "--fetch"):
            cases.load_cases(self.cache, only={"ttok"})
        with self.assertRaises(ValueError):
            cases.load_cases(self.cache, only={"ttok", "../unknown"}, fetch=True)
        self.assertEqual(cases.load_cases(self.cache, only=set()), [])
        request.assert_not_called()

    @patch.object(cases, "urlopen")
    def test_fetch_once_and_revalidate_cache(self, request):
        request.return_value = io.BytesIO(self.body)
        for fetch in (True, False, True):
            files = cases._public_files(self.cache, "ttok", self.spec, fetch)
            self.assertEqual(files, {"sample.txt": "example\n"})
        request.assert_called_once_with(
            "https://raw.githubusercontent.com/simonw/ttok/" + "a" * 40 + "/sample.txt",
            timeout=30)
        path = self.cache / "ttok" / self.spec["revision"] / "sample.txt"
        path.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "verification"):
            cases._public_files(self.cache, "ttok", self.spec, True)
        self.assertEqual(request.call_count, 1)

    @patch.object(cases, "urlopen")
    def test_never_cache_unknown_bytes_or_fetch_unpinned_locations(self, request):
        for name, value in (("source", "https://example.org"), ("revision", "main"),
                            ("sha256", {"../private": "a" * 64})):
            with self.assertRaises(ValueError):
                cases._public_files(self.cache, "ttok", {**self.spec, name: value}, True)
        request.assert_not_called()
        request.return_value = io.BytesIO(b"changed")
        with self.assertRaisesRegex(ValueError, "verification"):
            cases._public_files(self.cache, "ttok", self.spec, True)
        self.assertFalse(list(self.cache.iterdir()))
