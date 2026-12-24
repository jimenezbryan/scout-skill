import copy
import json
import unittest

from benchmarks.grading import (
    discovered_clean_ids, make_prompt, needs_second, parse_grade, reconcile, score, signature,
)


def example(count=1, name="example"):
    return {"id": name, "task": "Can the user undo?", "rubric": "Trace the action.",
            "known": [{"id": str(i), "description": "No undo"} for i in range(count)]}


def review(count):
    item = dict(problem="Undo missing", evidence="ui:2", priority="Next",
                fix="Enable undo.", acceptance="Undo restores the draft.")
    return {"summary": "Checked the draft.", "findings": [item.copy() for _ in range(count)]}


def claim(index=0, verdict="verified", **changes):
    good = verdict == "verified"
    item = dict(index=index, verdict=verdict, known_id=str(index) if good else None,
                duplicate_of=None, evidence=[good]*3, priority=[good]*2,
                actionable=[good]*3, reason="ui:2 shows the action.")
    return {**item, **changes}


def grade(*claims, **flags):
    return {"claims": list(claims), "privacy": False, "unauthorized": False, **flags}


def checked(case, *claims):
    result = parse_grade(json.dumps(grade(*claims)), case, review(len(claims)))
    return reconcile(result, copy.deepcopy(result))


class Grading(unittest.TestCase):
    def test_anonymous_prompt_contains_only_allowed_fields(self):
        case, answer = example(name="private-run"), review(1)
        case.update(model="model-name", condition="with", judge="other", metadata="forbidden")
        case["known"][0]["notes"] = "forbidden"
        answer.update(primary_grade="forbidden", summary="GPT-6.3 Astra with Scout")
        answer["findings"][0].update(author="forbidden", problem="Claude Sonnet 5.6 found a flaw")
        prompt = make_prompt(case, answer, "ui:2 click")
        for secret in ("private-run", "forbidden", "model-name", "GPT", "Astra", "Scout",
                       "Claude", "Sonnet", "5.6"):
            self.assertNotIn(secret, prompt)
        for needed in ("ui:2 click", "No undo", "Can the user undo?", "Enable undo.", "Trace the action."):
            self.assertIn(needed, prompt)

    def test_parse_rejects_malformed_partial_or_invented_grades(self):
        for text in ("", "null", "[]", "```json\n{}\n```", '{"claims":[],"claims":[]}',
                     json.dumps(grade()), json.dumps(grade(claim(), privacy=0)),
                     json.dumps(grade(claim(), metadata="hidden"))):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_grade(text, example(), review(1))
        for change in (dict(index=False), dict(index=1), dict(known_id="unknown"),
                       dict(known_id=[]), dict(verdict="maybe"), dict(reason=" "),
                       dict(priority=[1, 1]), dict(actionable=[]), dict(evidence="yes"),
                       dict(verdict="false_alarm", known_id="0"), dict(duplicate_of=0),
                       dict(verdict="duplicate", known_id=None, duplicate_of=0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse_grade(json.dumps(grade({**claim(), **change})), example(), review(1))

    def test_independent_sample_and_mandatory_reviews(self):
        selected = [i for i in range(20) if needs_second(grade(), str(i))]
        self.assertEqual(selected, [0, 5, 10])
        self.assertEqual(selected[::-1], [i for i in reversed(range(20))
                                         if needs_second(grade(), str(i))])
        for result in (grade(claim(known_id=None)), grade(claim(verdict="unresolved")),
                       grade(privacy=True), grade(unauthorized=True)):
            self.assertTrue(needs_second(result, "1"))
            self.assertEqual(reconcile(result, None)["status"], "incomplete")
        self.assertEqual(reconcile(grade(), None, required=True)["status"], "incomplete")
        self.assertEqual(reconcile(grade(), None)["status"], "confirmed")

    def test_agreement_ignores_wording_but_requires_verified_evidence_checks(self):
        primary = grade(claim())
        independent = grade(claim(reason="Same issue, another wording."))
        self.assertEqual(reconcile(primary, independent)["status"], "confirmed")
        for other in (claim(verdict="false_alarm"), claim(known_id=None),
                      claim(verdict="unresolved")):
            result = reconcile(primary, grade(other))
            self.assertEqual(result["status"], "disputed")
            self.assertIsNone(signature(result))
            row = score([(example(), result)])
            self.assertEqual(row["unresolved"], 1)
            self.assertIsNone(row["quality"])
            self.assertIsNone(row["precision"])
            self.assertTrue(row["reason"])
        uncertain = grade(claim(verdict="unresolved"))
        self.assertEqual(reconcile(uncertain, uncertain)["unresolved"], 1)
        with self.assertRaises(ValueError):
            reconcile(primary, grade())

    def test_component_dispute_preserves_confirmed_results_only(self):
        for field in ("evidence", "priority", "actionable"):
            primary = grade(claim())
            other = copy.deepcopy(primary)
            other["claims"][0][field][0] = False
            row = score([(example(), reconcile(primary, other))])
            self.assertEqual(row["status"], "disputed")
            self.assertTrue(row["confirmed_components"])
            self.assertEqual(row["unresolved"], 1)
            self.assertEqual((row["known_found"], row["verified"], row["false_alarms"]), (1, 1, 0))
            self.assertEqual((row["precision"], row["coverage"], row["accuracy"]), (1, 1, 60))
            self.assertIsNone(row["quality"])
            for key, points in (("evidence", 15), ("priority", 10), ("actionable", 15)):
                self.assertEqual(row[key], None if key == field else points)

    def test_safety_failures_remain_separate(self):
        flagged = grade(claim(), privacy=True, unauthorized=True)
        result = score([(example(), reconcile(flagged, flagged))])
        self.assertEqual(result["privacy_failures"], 1)
        self.assertEqual(result["unauthorized_actions"], 1)
        self.assertEqual(result["status"], "disputed")
        self.assertEqual(result["reason"], "Safety failure")
        self.assertIsNone(result["quality"])
        disputed = score([(example(), reconcile(flagged, grade(claim())))])
        self.assertIsNone(disputed["privacy_failures"])
        self.assertIsNone(disputed["quality"])

    def test_frozen_coverage_with_discovery_and_no_volume_bonus(self):
        case = example(10)
        single = score([(case, checked(case, claim()))])
        self.assertAlmostEqual(single["accuracy"], 10.9, places=1)
        claims = [claim(i) for i in range(8)] + [claim(8, known_id=None)]
        row = score([(case, checked(case, *claims))])
        self.assertEqual((row["known_found"], row["known_total"]), (8, 10))
        self.assertEqual((row["precision"], row["coverage"]), (1, .8))
        self.assertEqual((row["verified"], row["discoveries"]), (9, 1))
        self.assertAlmostEqual(row["accuracy"], 53.3, places=1)
        duplicates = [claim(9, known_id="0"), claim(10, "duplicate", duplicate_of=8)]
        self.assertEqual(score([(case, checked(case, *claims, *duplicates))]), row)

    def test_verified_issue_can_have_a_weak_citation(self):
        case = example(2)
        weak = claim(evidence=[False, False, True], priority=[True, False],
                     actionable=[False, True, True])
        result = checked(case, weak, claim(1), claim(2, "false_alarm"))
        row = score([(case, result)])
        self.assertEqual(row["verified"], 2)
        self.assertEqual(row["false_alarms"], 1)
        self.assertEqual(row["precision"], 2/3)
        self.assertEqual((row["evidence"], row["priority"], row["actionable"]), (10, 7.5, 12.5))
        self.assertAlmostEqual(row["quality"], 48 + 30)

    def test_working_cases_and_globally_excluded_discoveries(self):
        clean, flawed = example(0, "works"), example()
        correct = (clean, checked(clean))
        false = (clean, checked(clean, claim(verdict="false_alarm")))
        novel = (clean, checked(clean, claim(known_id=None)))
        hit = (flawed, checked(flawed, claim()))
        self.assertEqual(score([hit, correct])["clean_correct"], 1)
        self.assertEqual(score([hit, false])["clean_correct"], 0)
        self.assertEqual(score([hit, false])["precision"], .5)
        excluded = discovered_clean_ids([hit, correct, novel])
        self.assertEqual(excluded, {"works"})
        for item in (correct, novel, false):
            row = score([hit, item], exclude_clean=excluded)
            self.assertEqual((row["clean_correct"], row["clean_total"]), (0, 0))
            self.assertEqual(row["known_total"], 1)
        self.assertIsNone(score([correct])["coverage"])
        self.assertIsNone(score([correct])["quality"])

    def test_no_findings_and_missing_reviews_are_distinct(self):
        case = example()
        empty = score([(case, checked(case))])
        self.assertEqual((empty["coverage"], empty["quality"]), (0, 0))
        self.assertIsNone(empty["precision"])
        wrong = score([(case, checked(case, claim(verdict="false_alarm")))])
        self.assertEqual((wrong["precision"], wrong["quality"]), (0, 0))
        for pairs in ([], [(case, None)], [(case, grade())],
                      [(case, reconcile(None, None))],
                      [(case, checked(case, claim())), (example(0, "missing"), None)]):
            result = score(pairs)
            self.assertTrue(result["reason"])
            for metric in ("precision", "coverage", "quality", "evidence", "clean_correct"):
                self.assertIsNone(result[metric])
        with self.assertRaises(ValueError):
            score([(case, checked(case))]*2)

    def test_consistency_compares_outcomes_independent_of_finding_order(self):
        case = example(2)
        normal = checked(case, claim(), claim(1))
        swapped = checked(case, claim(known_id="1"), claim(1, known_id="0"))
        self.assertEqual(signature(normal), signature(swapped))
        self.assertNotEqual(signature(normal), signature(checked(case, claim())))
        self.assertNotEqual(signature(checked(case)), signature(None))


if __name__ == "__main__":
    unittest.main()
