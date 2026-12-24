"""Aggregate private checkpoints into the release writer's restricted schema."""

import ast
from datetime import datetime, timezone

from . import grading
from .protocol import MODELS, ROOT, SUITE, fingerprint, host
from .session import identity, load, tasks, total


def method_key():
    """Compare rules across releases independently of the candidate roster.

    Local recovery uses the stricter full file hashes. Versions, conditions and
    graders are checked separately for each historical comparison.
    """
    chunks = []
    for filename in ("engine.py", "protocol.py", "grading.py"):
        tree = ast.parse((ROOT / "benchmarks" / filename).read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body if not (
            isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id in {"CODEX", "CLAUDE", "MODELS", "PILOT"})]
        chunks.append(ast.dump(tree))
    return fingerprint(chunks)


def outcome(case, grade, excluded):
    """Case-level descriptive outcome. Never expose an unverified claim."""
    if not grade:
        return "Unavailable"
    if grade["status"] != "confirmed":
        return "Disputed"
    claims = grade["claims"]
    known = sum(c["known_id"] is not None for c in claims)
    if case["known"]:
        result = "Found" if known == len(case["known"]) else "Partial" if known else "Missed"
    else:
        result = "Excluded" if case["id"] in excluded else "Clear"
    if any(c["verdict"] == "false_alarm" for c in claims):
        result = "Alarm" if result in ("Clear", "Excluded") else result + " + alarm"
    if any(c["verdict"] == "verified" and c["known_id"] is None for c in claims):
        result += " + new"
    return result


def usage(records):
    return {"calls": len(records), "input_tokens": total(records, "input_tokens"),
            "output_tokens": total(records, "output_tokens")}


def collect(session, cases, models=MODELS):
    versions = load(session.jobs / "hosts.json", {})
    rules = method_key()
    entries = list(tasks(cases, models))
    saved = {identity(j): session.read(j) for j in entries}

    def record(j):
        return saved[identity(j)]

    def grade(j):
        return record(j).get("grade")

    clean_exclusions = grading.discovered_clean_ids(
        [(j[1], grade(j)) for j in entries])
    rows = []
    for model in models:
        for side in ("with", "without"):
            first = [j for j in entries if j[0] == model and j[2] == side and not j[3]]
            pairs = [(j[1], grade(j)) for j in first]
            row = grading.score(pairs, exclude_clean=clean_exclusions)
            row["case_outcomes"] = {c["id"]: outcome(c, g, clean_exclusions) for c, g in pairs}
            completed = sum("review" in record(j) for j in first)
            blocked = [record(j).get("blocked", {}).get("kind") for j in first]
            if not completed and any(k in ("unavailable", "auth") for k in blocked):
                row.update(status="unavailable", reason="Model unavailable")
            if row["status"] == "confirmed" and row["quality"] is None:
                row["status"] = "incomplete"
            calls = [r for j in first for r in record(j).get("review_calls", [])]
            sources = {call.get("model_source") or "unknown" for call in calls}
            primary = {record(j)["judge"] for j in first if "judge" in record(j)}
            if len(primary) > 1:
                raise ValueError("Primary grader changed within a condition")
            checked_claims = [c for _, g in pairs if g for c in g["claims"]
                              if c["verdict"] == "verified"]
            for key in ("evidence", "priority", "actionable"):
                row[key + "_checks"] = (sum(sum(c[key]) for c in checked_claims)
                                         if row[key] is not None else None)
            row.update(
                model_id_source=(next(iter(sources)) if len(sources) == 1 else
                                 "mixed" if sources else "unavailable"),
                host_version=versions.get(host(model), "unavailable"),
                primary_grader=next(iter(primary), "unavailable"),
                calls=len(calls), lookups=sum(len(record(j).get("extra", [])) for j in first),
                independently_checked=sum("secondary" in record(j) for j in first),
                disputed_reviews=sum(bool(g and g["status"] == "disputed") for _, g in pairs),
                repeat_unresolved=sum(grade(j)["unresolved"] for j in entries
                                      if j[0] == model and j[2] == side and j[3] and grade(j)),
                discoveries_by_case=", ".join(
                    case["id"] + " x" + str(n) for case, g in pairs if g
                    for n in [sum(c["verdict"] == "verified" and c["known_id"] is None
                                  for c in g["claims"])] if n
                ) or ("none" if len(first) == completed else "unavailable"),
            )
            # A partial speed total would give the fastest rank to missing calls.
            row.update(model=model, host=host(model), settings=session.settings,
                       condition=side, completed=completed,
                       input_tokens=total(calls, "input_tokens"),
                       output_tokens=total(calls, "output_tokens"),
                       seconds=total(calls, "seconds") if completed == len(first) else None)
            agreed = checked = 0
            for job in first:
                if not job[1]["repeat"]:
                    continue
                trio = [grade((*job[:3], i)) for i in range(3)]
                if any(not g or g["status"] != "confirmed" or g["privacy"] or
                       g["unauthorized"] for g in trio):
                    continue
                checked += 1
                agreed += len({grading.signature(g) for g in trio}) == 1
            row.update(repeated=checked, consistent=agreed if checked else None)
            rows.append(row)
    grading_calls = [c for r in saved.values() for c in r.get("grading_calls", [])]
    repeats = [c for j in entries if j[3] for c in record(j).get("review_calls", [])]
    cases_ordered = sorted(cases, key=lambda c: c["id"])
    return {
        "release": session.release, "commit": session.commit, "suite": SUITE,
        "date": datetime.now(timezone.utc).date().isoformat(),
        "comparison_key": fingerprint([cases_ordered, session.settings, SUITE, rules, versions]),
        "rows": rows, "rates": load(ROOT / "benchmarks" / "rates.json", {}),
        "cases": [{k: c[k] for k in ("id", "source", "revision")} for c in cases_ordered],
        "excluded_working": sorted(clean_exclusions),
        "judges": sorted({c["model"] for c in grading_calls}),
        "grading": usage(grading_calls), "repeat_usage": usage(repeats),
    }
