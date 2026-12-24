"""Exercise the public review boundary offline, including the two-lookup cap."""

import json
import unittest
from unittest.mock import Mock, patch

from benchmarks import grading, protocol


CLEAN = {"summary": "Undo restores the draft. Persistence was not tested.", "findings": []}
FINDING = {"problem": "Undo loses the title", "evidence": "ui:2 clears the title",
           "priority": "Now, small change to prevent lost work", "fix": "Restore the title",
           "acceptance": "Undo leaves the saved title visible"}


def lookup(start):
    return json.dumps({"lookup": {"path": "actions.py", "start": start}})


class Protocol(unittest.TestCase):
    def setUp(self):
        self.case = {
            "id": "hidden-id", "task": "Does undo work?", "context": "ui:1 Undo",
            "files": {"actions.py": "\n".join(f"source-{i:03}" for i in range(1, 122)),
                      "tests.py": "unrequested-test"},
            "known": [{"id": "hidden-answer", "description": "hidden-description"}],
            "rubric": "hidden-rubric", "metadata": "internal-only",
        }

    def test_fingerprints_cover_evidence_and_settings(self):
        case = self.case
        self.assertEqual(protocol.fingerprint(case),
                         protocol.fingerprint(dict(reversed(list(case.items())))))
        original = protocol.fingerprint([case, "settings"])
        for changed in ([{**case, "context": "changed"}, "settings"],
                        [{**case, "known": []}, "settings"], [case, "different"]):
            self.assertNotEqual(original, protocol.fingerprint(changed))

    @patch("benchmarks.protocol.subprocess.check_output")
    def test_release_reads_tagged_files_by_commit(self, git):
        commit = "a"*40
        git.side_effect = [commit + "\n", "tagged skill", "tagged evidence"]
        for bad in ("HEAD", "main", "v1.0", "v1.0.0^", "--help"):
            with self.assertRaises(ValueError):
                protocol.release_material(bad)
        git.assert_not_called()
        self.assertEqual(protocol.release_material("v1.0.0"),
                         (commit, "tagged skill\ntagged evidence"))
        calls = [call.args[0][3:] for call in git.call_args_list]
        self.assertEqual(calls, [
            ["rev-parse", "--verify", "refs/tags/v1.0.0^{commit}"],
            ["show", commit + ":skills/scout/SKILL.md"],
            ["show", commit + ":skills/scout/references/evidence.md"],
        ])

    def test_other_provider_first_and_no_self_grading(self):
        self.assertEqual(len(protocol.MODELS), 6)
        for model in protocol.MODELS:
            judges = protocol.judge_order(model)
            self.assertCountEqual(judges, [m for m in protocol.MODELS if m != model])
            self.assertEqual(len({model, *judges[:2]}), 3)
            self.assertNotEqual(protocol.host(model), protocol.host(judges[0]))
        with self.assertRaises(ValueError):
            protocol.host("unlisted-model")

    def test_only_the_method_differs_between_conditions(self):
        plain = protocol.review_prompt(self.case, [], "")
        with_method = protocol.review_prompt(self.case, [], "TEST METHOD")
        self.assertEqual(plain, with_method.replace(
            "Use the following review method in quick mode.\nTEST METHOD\n", ""))
        self.assertNotIn("TEST METHOD", plain)
        for prompt in (plain, with_method):
            self.assertEqual(json.loads(prompt.splitlines()[-1]), {
                "task": self.case["task"], "initial": self.case["context"],
                "available": {"actions.py": 121, "tests.py": 1}, "extra": [],
            })
            for secret in ("hidden-", "source-", "internal-only", "unrequested-test"):
                self.assertNotIn(secret, prompt)

    def test_clean_review_and_empty_finding_list_are_valid(self):
        ask = Mock(return_value=json.dumps(CLEAN))
        answer, extra = protocol.run_review({**self.case, "known": []}, "", ask)
        self.assertEqual(answer, CLEAN)
        self.assertEqual(extra, [])
        self.assertEqual(ask.call_count, 1)
        self.assertEqual(protocol.read_evidence(self.case, extra), self.case["context"])

    def test_maximum_exploration_and_anonymous_judge_input(self):
        ask = Mock(side_effect=[lookup(1), lookup(61), json.dumps(CLEAN)])
        answer, extra = protocol.run_review(self.case, "PRIVATE METHOD", ask)
        self.assertEqual(ask.call_count, 3)
        prompts = [call.args[0] for call in ask.call_args_list]
        self.assertEqual(len(extra), 2)
        for index, excerpt in enumerate(extra):
            first = index * 60 + 1
            self.assertEqual(excerpt.splitlines(), ["actions.py"] +
                             [f"{i}: source-{i:03}" for i in range(first, first + 60)])
        for index, prompt in enumerate(prompts):
            self.assertEqual(json.loads(prompt.splitlines()[-1])["extra"], extra[:index])
            for secret in ("hidden-", "unrequested-test", "source-121"):
                self.assertNotIn(secret, prompt)
        evidence = protocol.read_evidence(self.case, extra)
        self.assertEqual(evidence, "\n\n".join([self.case["context"], *extra]))
        judge = grading.make_prompt(self.case, answer, evidence)
        for included in ("hidden-answer", "hidden-rubric", "source-120"):
            self.assertIn(included, judge)
        for omitted in ("PRIVATE METHOD", "source-121", "unrequested-test", "internal-only"):
            self.assertNotIn(omitted, judge)

    def test_third_lookup_is_refused_and_budget_resets_between_reviews(self):
        ask = Mock(side_effect=[lookup(1), lookup(61), lookup(121)])
        with self.assertRaisesRegex(ValueError, "budget exhausted"):
            protocol.run_review(self.case, "", ask)
        self.assertEqual(ask.call_count, 3)
        retry = Mock(side_effect=[lookup(121), json.dumps(CLEAN)])
        answer, extra = protocol.run_review(self.case, "", retry)
        self.assertEqual(extra, ["actions.py\n121: source-121"])
        self.assertEqual(answer, CLEAN)
        self.assertEqual(retry.call_count, 2)

    def test_invalid_lookup_cannot_read_files(self):
        with patch("builtins.open", side_effect=AssertionError("unexpected disk access")):
            for request in (
                None, [], {"path": "../actions.py", "start": 1},
                {"path": "/tmp/actions.py", "start": 1}, {"path": "actions.py"},
                {"path": [], "start": 1}, {"path": "actions.py", "start": 1, "end": 120},
                *({"path": "actions.py", "start": n} for n in (True, 1.0, "1", 0, -1, 122)),
            ):
                with self.subTest(request=request), self.assertRaises(ValueError):
                    protocol.excerpt(self.case, request, 0)
            with self.assertRaises(ValueError):
                protocol.excerpt(self.case, {"path": "actions.py", "start": 1}, 2)

    def test_malformed_or_ambiguous_reviews_cannot_be_clean(self):
        for response in (None, "", " "*16001, '{"summary":"a","summary":"b","findings":[]}',
                         '{"findings":[{"problem":1,"problem":2}]}'):
            with self.subTest(response=str(response)[:60]), self.assertRaises(ValueError):
                protocol.unpack(response)
        self.assertEqual(protocol.unpack("```json\n" + json.dumps(CLEAN) + "\n```"), CLEAN)
        for invalid in ([], {}, {"summary": " "}, {**CLEAN, "summary": ""},
                        {**CLEAN, "model": "hidden"}, {**CLEAN, "lookup": {}},
                        {**CLEAN, "findings": None}, {**CLEAN, "findings": [FINDING]*6},
                        {**CLEAN, "findings": [{"problem": "only this"}]},
                        {**CLEAN, "findings": [{**FINDING, "evidence": 1}]},
                        {**CLEAN, "findings": [{**FINDING, "fix": " "}]},
                        {**CLEAN, "findings": [{**FINDING, "extra": "outside schema"}]}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                protocol.validate_review(invalid)
        valid = {**CLEAN, "findings": [FINDING]}
        self.assertEqual(protocol.validate_review(valid), valid)


if __name__ == "__main__":
    unittest.main()
