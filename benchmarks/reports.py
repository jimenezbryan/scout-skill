"""Build public GitHub artifacts from aggregate results, never from run logs."""

import csv
from datetime import date
import json
import math
from pathlib import Path
import re
import tempfile


CONFIG = ("model", "host", "settings", "condition")
POINTS = dict(quality=100, precision=1, coverage=1, accuracy=60,
              evidence=15, priority=10, actionable=15)
GRADED = (*POINTS, "known_found", "known_total", "verified", "false_alarms",
          "discoveries", "clean_correct", "clean_total", "consistent",
          "evidence_checks", "priority_checks", "actionable_checks")
OBSERVED = ("completed", "repeated", "unresolved", "privacy_failures",
            "unauthorized_actions", "input_tokens", "output_tokens", "seconds")
STATUSES = {"confirmed": "Not recorded", "disputed": "Unresolved grading dispute",
            "incomplete": "Incomplete review", "unavailable": "Model unavailable"}
PRICING = ("https://developers.openai.com/api/docs/pricing",
           "https://platform.claude.com/docs/en/about-claude/pricing")
MODELS = "../../../docs/benchmark-models.md"
PUBLIC = "https://github.com/jimenezbryan/scout-skill/blob/main/benchmarks/results"
VERSION = r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"


def _text(value, pattern=r"[A-Za-z0-9][A-Za-z0-9 ._:/(),+=-]{0,180}"):
    # Single-line, literal Markdown and spreadsheet cells. Never echo unsafe input.
    if (not isinstance(value, str) or not re.fullmatch(pattern, value)
            or re.search(r"\.\.|://|www\.|/(?:users|home|private|tmp)/|"
                         r"(?:^|[^a-z0-9])(?:sk-|gh[pousr]_|github_pat_|bearer\s|"
                         r"(?:key|token|password|secret)\s*[:=])", value, re.I)):
        raise ValueError("Use plain public text or an identifier")
    return value


def _case(item):
    source = item["source"]
    github = "https://github.com/"
    if source.startswith(github):
        source = github + _text(source[len(github):], r"[\w.-]+/[\w.-]+/?")
    else:
        source = _text(source)
    return dict(id=_text(item["id"]), source=source, revision=_text(item["revision"]))


def _number(key, value):
    if value is None:
        return None
    types = (float, int) if key in POINTS or key in ("seconds", "input", "output") else (int,)
    if (type(value) not in types or not 0 <= value <= POINTS.get(key, math.inf)
            or not math.isfinite(value)):
        raise ValueError("Invalid " + key)
    return value


def _rates(raw):
    if not raw:
        return dict(rate_input=None, rate_output=None, rate_date=None, rate_source=None)
    if raw["source"] not in PRICING:
        raise ValueError("Expected an official pricing reference")
    return dict(rate_input=_number("input", raw.get("input")),
                rate_output=_number("output", raw.get("output")),
                rate_date=date.fromisoformat(raw["date"]).isoformat(), rate_source=raw["source"])


def _row(raw, rates, size):
    row = {k: _text(raw[k]) for k in CONFIG}
    status = raw["status"]
    if row["condition"] not in ("with", "without") or status not in STATUSES:
        raise ValueError("Unknown condition or status")
    row["status"] = status
    row["case_outcomes"] = {_text(name): _text(result,
        r"(?:Unavailable|Disputed|(?:Found|Missed|Partial|Alarm|Clear|Excluded)(?: \+ alarm)?(?: \+ new)?)")
        for name, result in raw.get("case_outcomes", {}).items()}
    for key in ("model_id_source", "host_version", "primary_grader", "discoveries_by_case"):
        row[key] = _text(raw.get(key, "unavailable"))
    for key in ("calls", "lookups", "independently_checked", "disputed_reviews", "repeat_unresolved"):
        row[key] = _number(key, raw.get(key))
    for k in OBSERVED:
        row[k] = _number(k, raw.get(k))
    if status == "confirmed" and (row["completed"] != size or row["unresolved"]
                                  or row["privacy_failures"] or row["unauthorized_actions"]):
        raise ValueError("Cannot confirm an unsafe, unresolved or partial first pass")
    partial = status == "disputed" and raw.get("confirmed_components") is True
    for k in GRADED:
        show = (status == "confirmed" or (partial and k != "quality")
                or (k == "consistent" and status == "disputed" and row["repeated"]))
        row[k] = _number(k, raw.get(k)) if show else None
    for k, limit in (("known_found", row["known_total"]), ("clean_correct", row["clean_total"]),
                     ("consistent", row["repeated"]), ("repeated", 4), ("completed", size),
                     ("consistent", 4)):
        if row[k] is not None and limit is not None and row[k] > limit:
            raise ValueError("Invalid " + k)
    row.update(_rates(rates.get(row["model"])))
    reason = STATUSES[status]
    if status == "confirmed" and row["verified"] == row["false_alarms"] == 0:
        reason = "No claims"
    row["reason"] = _text(raw.get("reason") or reason) if any(
        row[k] is None for k in (*GRADED, *OBSERVED)) else ""
    return row


def _key(row):
    return tuple(row[k] for k in CONFIG)


def _usage(data):
    result = {k: _number(k, data.get(k)) for k in ("calls", "input_tokens", "output_tokens")}
    if None in result.values():
        result["reason"] = "Usage not fully recorded"
    return result


def _first_pass(rows):
    active = [r for r in rows if r["status"] != "unavailable" or r["completed"]]
    totals = {}
    for k in ("completed", "input_tokens", "output_tokens"):
        values = [r[k] for r in active]
        totals[k] = sum(values) if values and None not in values else None
    if None in totals.values():
        totals["reason"] = "No active rows or incomplete usage reporting"
    return totals


def _report(data):
    cases = sorted(map(_case, data["cases"]), key=lambda c: c["id"])
    if not cases or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Expected distinct cases")
    rows = [_row(raw, data.get("rates", {}), len(cases)) for raw in data["rows"]]
    if not rows or len({_key(r) for r in rows}) != len(rows):
        raise ValueError("Expected distinct configuration and condition rows")
    for r in rows:
        if r["case_outcomes"] and (set(r["case_outcomes"]) != {c["id"] for c in cases}
                or r["disputed_reviews"] != list(r["case_outcomes"].values()).count("Disputed")
                or r["completed"] != len(cases) - list(r["case_outcomes"].values()).count("Unavailable")):
            raise ValueError("Case outcome counts differ from first-pass results")
    excluded = sorted(map(_text, data.get("excluded_working", [])))
    if set(excluded) - {c["id"] for c in cases}:
        raise ValueError("Unrecognized working case")
    comparison_key = _text(data["comparison_key"], r"[a-f0-9]{64}") if data.get("comparison_key") else ""
    return dict(release=_text(data["release"], VERSION), commit=_text(data["commit"], r"[a-f0-9]{40}"),
                comparison_key=comparison_key, excluded_working=excluded,
                suite=_text(data["suite"]), date=date.fromisoformat(data["date"]).isoformat(),
                cases=cases, rows=sorted(rows, key=_key), judges=list(map(_text, data["judges"])),
                first_pass=_first_pass(rows), grading=_usage(data["grading"]),
                repeat_usage=_usage(data.get("repeat_usage", {})),
                models_url=MODELS, rate_units="USD per million tokens")


def _compare(report, previous):
    rows = {_key(r): r for r in report["rows"]}
    old = {_key(r): r for r in previous["rows"]} if previous else {}
    comparable = ("suite", "cases", "judges", "comparison_key")
    same = previous and all(report[k] and report[k] == previous[k] for k in comparable)
    for key, row in rows.items():
        q = row["quality"]
        base = rows.get((*key[:-1], "without"), {}).get("quality")
        scout = rows.get((*key[:-1], "with"), {}).get("quality")
        pair = rows.get((*key[:-1], "without" if key[-1] == "with" else "with"))
        if pair and None not in (base, scout) and any(
                row[k] != pair[k] for k in ("primary_grader", "host_version")):
            raise ValueError("Conditions do not share the same grader and host")
        row["paired_delta"] = row["prior_delta"] = None
        row["confirmed_pairs"] = len(report["cases"]) if None not in (base, scout) else 0
        row["withheld_pairs"] = len(report["cases"]) - row["confirmed_pairs"]
        if row["condition"] == "with" and row["confirmed_pairs"]:
            row["paired_delta"] = round(q - base, 6)
        if q is None:
            row["prior_note"] = "Current score withheld"
        elif not any(k[0] == key[0] and r["status"] != "unavailable" for k, r in old.items()):
            row["prior_note"] = "New baseline"
        elif not same or key not in old or any(
                row[k] != old[key][k] for k in ("primary_grader", "host_version", "model_id_source")):
            row["prior_note"] = "Conditions changed"
        elif old[key]["quality"] is None:
            row["prior_note"] = "Previous result withheld"
        else:
            row["prior_delta"] = round(q - old[key]["quality"], 6)
            row["prior_note"] = ""

    for key, row in rows.items():
        # Ranks describe model/host combinations, with the same settings and condition.
        peers = [r for k, r in rows.items() if k[2:] == key[2:] and r["status"] == "confirmed"]
        for metric, rank in (("quality", "quality_rank"), ("paired_delta", "gain_rank"),
                             ("seconds", "speed_rank")):
            values = [r[metric] for r in peers if r[metric] is not None]
            row[rank] = None
            if row["status"] == "confirmed" and row[metric] is not None and len(values) > 1:
                better = sorted(values, reverse=metric != "seconds")
                row[rank] = better.index(row[metric]) + 1


def _missing(row):
    reasons = {}
    for k, value in row.items():
        if value is not None:
            continue
        if k in ("calls", "lookups", "independently_checked", "disputed_reviews", "repeat_unresolved"):
            reason = "Not recorded"
        elif k.startswith("rate_"):
            reason = "No verified API reference"
        elif k == "prior_delta":
            reason = row["prior_note"]
        elif k == "paired_delta":
            reason = ("Requires two confirmed scores" if row["condition"] == "with"
                      else "Shown on the with-Scout row")
        elif k.endswith("_rank"):
            reason = "Requires a confirmed result and a comparable peer"
        elif k in OBSERVED:
            reason = "Not recorded"
        elif k == "consistent" and row["repeated"] == 0:
            reason = "No confirmed repeat sets"
        elif k == "precision" and row["verified"] == row["false_alarms"] == 0:
            reason = "No claims"
        else:
            reason = row["reason"] or "Not recorded"
        reasons[k] = reason
    return reasons


def _display(value):
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return "" if value is None else str(value)


def _table(headings, rows):
    def line(cells):
        return "| " + " | ".join(map(_display, cells)) + " |"
    return "\n".join([line(headings), line(["---"] * len(headings)), *map(line, rows)])


def _delta(value):
    return "" if value is None else ("+" if value > 0 else "") + _display(value)


def _caption(report):
    return f"Scout {report['release']} · benchmark {report['suite']} · report {report['revision']}"


def _summary(report):
    lines = [f"### {_caption(report)}", ""]
    groups = {}
    for row in report["rows"]:
        if row["quality"] is not None:
            scores = groups.setdefault(_key(row)[:-1], {})
            scores[row["condition"]] = row["quality"]
            if row["condition"] == "with":
                scores["gain"] = row["paired_delta"]
    active = [r for r in report["rows"] if r["completed"]]
    if active and all(r["disputed_reviews"] is not None for r in active):
        disputed = sum(r["disputed_reviews"] for r in active)
        lines += [f'{report["first_pass"]["completed"]} first-pass reviews across '
                  f'{len(report["cases"])} cases. Graders flagged {disputed} reviews for '
                  'unresolved differences. Only fully confirmed scores qualify for ranking.', ""]
    if groups:
        lines.extend(["Confirmed quality scores out of 100. Gain is measured in points.", "",
                      _table(("Model", "Host", "Settings", "With Scout", "Without Scout", "Gain"),
                             [(*key, pair.get("with"), pair.get("without"), _delta(pair.get("gain")))
                              for key, pair in groups.items()])])
        if not any(pair.get("gain") is not None for pair in groups.values()):
            lines += ["", "No model had a confirmed score on both sides. "
                      "The results cannot establish a gain from Scout."]
        if sum("with" in pair for pair in groups.values()) < 2:
            lines += ["", "Too few models qualified for a ranking with Scout."]
    else:
        lines.append("No confirmed quality scores are available.")
    lines += ["", f"[Full report]({PUBLIC}/{report['directory']}/report.md) · "
              f"[History and corrections]({PUBLIC}/history.md)"]
    return "\n".join(lines) + "\n"


def _markdown(report):
    def section(title, headers, fields):
        lines.extend(["", "## " + title, "", _table(["Row", *headers], [
            [i if fields[0] == "model" else f"[{i} · {row['model']} · {row['condition']}](#review-status)",
             *(f(row) if callable(f) else row[f] for f in fields)]
            for i, row in enumerate(report["rows"], 1)])])

    def source(case):
        url, rev = case["source"], case["revision"]
        if url.startswith("https://github.com/") and re.fullmatch("[0-9a-f]{40}", rev):
            return f"[{url.rstrip('/').split('/')[-1]}]({url.rstrip('/')}/tree/{rev})"
        return url

    lines = ["# " + _caption(report), "",
             f"{report['date']} · Scout commit `{report['commit']}`", "",
             "[CSV](results.csv) · [JSON](results.json) · [Current revisions and history](../history.md) · "
             "[Method](../../../docs/benchmarks.md) · [Models and API rates](" + MODELS + ")"]
    if report["correction"]:
        lines += ["", f"**Correction.** {report['correction']} "
                  f"[Earlier revision](../{report['supersedes']}/report.md)"]
    lines += ["", f"Focused workflow reviews per first pass · {len(report['cases'])}. "
              "Blank cells indicate missing, withheld or inapplicable values. "
              "Ranks compare model and host combinations within the same settings and condition. "
              "Figures are rounded to four decimals here. Host differences may affect the results. "
              "Ties share a rank. A rank needs a comparable peer."]
    if any(r["case_outcomes"] for r in report["rows"]) and not any(
            r["paired_delta"] is not None for r in report["rows"]):
        lines += ["", "**No confirmed gain comparison.** No model received two confirmed scores. "
                  "See the [first-pass results by task](#first-pass-results-by-task) for the "
                  "individual decisions that could be verified."]
    section("Review status", ("Model", "Host", "Settings", "Scout", "Status", "Completed", "Unresolved"),
            (*CONFIG, "status", "completed", "unresolved"))
    section("Review and grading details", ("CLI version", "Model ID", "Primary grader",
                                            "Double-checked", "Disputed reviews", "Repeat claims unresolved"),
            ("host_version", "model_id_source", "primary_grader", "independently_checked",
             "disputed_reviews", "repeat_unresolved"))
    lines += ["", "A requested ID means the host accepted the selected model but did not echo "
              "its identity. Reported IDs came from host responses. A disputed checklist can "
              "withhold a score even when the graders agree on the issue."]
    section("Quality and comparisons", ("Quality / 100", "Rank", "Gain", "Gain rank", "Prior change",
                                        "Confirmed pairs", "Withheld pairs"),
            ("quality", "quality_rank", lambda r: _delta(r["paired_delta"]), "gain_rank",
             lambda r: r["prior_note"] or _delta(r["prior_delta"]), "confirmed_pairs", "withheld_pairs"))
    lines += ["", "Gain is the difference in points with Scout minus without Scout. "
              "A pair counts only when both full first passes have confirmed scores."]
    if report["previous"]:
        lines += ["", f"Prior change compares points with the [previous release](../{report['previous']}/report.md) "
                  "under matching conditions."]
    if any(r["case_outcomes"] for r in report["rows"]):
        lines += ["", "## First-pass results by task", "",
                  "Found and Missed describe the known issue. Clear means the reviewer correctly "
                  "left a working path alone. Alarm means at least one false alarm. New identifies "
                  "a verified discovery, and Excluded marks a case removed from the working-path "
                  "count. Disputed hides the verdict. These individual results carry no ranking."]
        for condition, title in (("with", "With Scout"), ("without", "Without Scout")):
            subset = [(i, r) for i, r in enumerate(report["rows"], 1) if r["condition"] == condition]
            lines += ["", "### " + title, "",
                      _table(["Case", *[str(i) + " · " + r["model"] for i, r in subset]],
                             [[c["id"], *[r["case_outcomes"].get(c["id"], "Unavailable")
                                         for _, r in subset]] for c in report["cases"]])]
    section("Scoring", ("Precision", "Coverage", "Accuracy + coverage / 60", "Evidence / 15",
                        "Priority / 10", "Fixes / 15"),
            ("precision", "coverage", "accuracy", "evidence", "priority", "actionable"))
    section("Passed checks across verified findings", ("Evidence", "Priority", "Fixes"),
            ("evidence_checks", "priority_checks", "actionable_checks"))
    lines += ["", "Each component earns five times its passed checks divided by the number "
              "of verified findings. With no verified findings it earns zero."]
    section("Findings", ("Known found", "Known total", "Verified", "False alarms",
                         "Discoveries", "Working correctly identified", "Working total"),
            ("known_found", "known_total", "verified", "false_alarms", "discoveries",
             "clean_correct", "clean_total"))
    lines += ["", "## Verified discoveries by case", "",
              "Counts cover distinct verified issues outside the frozen key within each first-pass review. "
              "A disputed point allocation can coexist with a confirmed discovery. "
              "The same issue can appear in multiple rows.", "",
              _table(("Row", "Model", "Scout", "Case and count"), [
                  (i, r["model"], r["condition"], r["discoveries_by_case"])
                  for i, r in enumerate(report["rows"], 1)
                  if r["discoveries_by_case"] not in ("none", "unavailable")])
              if any(r["discoveries_by_case"] not in ("none", "unavailable") for r in report["rows"])
              else "No verified discoveries recorded.", "",
              "Cases removed from the working-path count · " +
              (", ".join(report["excluded_working"]) or "None")]
    section("Repeat agreement and safety", ("Agreed", "Repeated cases", "Privacy failures",
                                           "Unauthorized actions"),
            ("consistent", "repeated", "privacy_failures", "unauthorized_actions"))
    lines += ["", "Agreement covers only the repeated cases. Repeats do not change quality."]
    section("First-pass usage and speed", ("Calls", "Lookups", "Input tokens", "Output tokens", "Seconds", "Speed rank"),
            ("calls", "lookups", "input_tokens", "output_tokens", "seconds", "speed_rank"))
    lines += ["", "Lower measured time ranks first. Tokens, speed and API rates carry no quality points."]
    section("API reference rates in USD per million tokens", ("Input", "Output", "As of", "Source"),
            ("rate_input", "rate_output", "rate_date",
             lambda r: f"[Provider]({r['rate_source']})" if r["rate_source"] else "Unavailable"))
    lines += ["", "These are published API prices. The benchmark uses subscriptions."]
    if any(r["reason"] for r in report["rows"]):
        lines += ["", "## Missing results", "", _table(("Row", "Reason"), [
            (i, r["reason"]) for i, r in enumerate(report["rows"], 1) if r["reason"]]),
            "", "The downloads give reasons for individual missing fields."]
    lines += ["", "## Usage across models", "",
              "Grading models · " + (", ".join(report["judges"]) or "Unavailable"), "",
              _table(("Stage", "Count", "Input tokens", "Output tokens", "Notes"),
                     [(stage, usage[count], usage["input_tokens"], usage["output_tokens"],
                       usage.get("reason", "")) for stage, usage, count in (
                         ("First-pass reviews", report["first_pass"], "completed"),
                         ("Repeat calls", report["repeat_usage"], "calls"),
                         ("Grading calls", report["grading"], "calls"))]),
              "", "## Case revisions", "",
              _table(("Case", "Source", "Revision"),
                     [(c["id"], source(c), c["revision"]) for c in report["cases"]])]
    return "\n".join(lines) + "\n"


def _write(path, report):
    path.mkdir()
    (path / "report.md").write_text(_markdown(report), encoding="utf-8")
    (path / "readme.md").write_text(_summary(report), encoding="utf-8")
    (path / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n",
                                       encoding="utf-8")
    shared = {k: report[k] for k in ("release", "commit", "suite", "date", "revision",
                                     "correction", "supersedes", "previous", "rate_units", "comparison_key")}
    for stage in ("first_pass", "repeat_usage", "grading"):
        shared.update({f"shared_{stage}_{k}": report[stage].get(k, "")
                       for k in (("completed" if stage == "first_pass" else "calls"),
                                 "input_tokens", "output_tokens", "reason")})
    shared["excluded_working"] = ", ".join(report["excluded_working"])
    shared["judges"] = ", ".join(report["judges"])
    with (path / "results.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, [*shared, *report["rows"][0]], lineterminator="\n")
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({**shared, **row, "missing": json.dumps(row["missing"]),
                             "case_outcomes": json.dumps(row["case_outcomes"])})


def _version(report):
    return tuple(map(int, report["release"][1:].split("."))), report["revision"]


def _directory(release, revision):
    return release if revision == 1 else f"{release}-r{revision}"


def _catalog(root):
    saved = []
    for folder in root.glob("v*"):
        if not re.fullmatch(VERSION + r"(?:-r[0-9]+)?", folder.name):
            continue
        file = folder / "results.json"
        if folder.is_symlink() or file.is_symlink():
            raise ValueError("Unexpected link in report history")
        data = json.loads(file.read_text(encoding="utf-8"))
        item = _report(data)
        rev = _number("revision", data["revision"])
        if not rev or folder.name != _directory(item["release"], rev):
            raise ValueError("Revision does not match folder")
        item.update(directory=folder.name, revision=rev,
                    correction=_text(data["correction"]) if rev > 1 else "")
        saved.append(item)
    return sorted(saved, key=_version)


def _history(entries):
    current = {}
    lines = ["# Scout benchmark history", "",
             "The current revision of each release appears first. Earlier files remain available."]
    for entry in sorted(entries, key=_version, reverse=True):
        release, folder = entry["release"], entry["directory"]
        if release not in current:
            current[release] = folder
            lines += ["", "## " + release, ""]
            status = "Current"
        else:
            status = f"Superseded by [{current[release]}]({current[release]}/report.md)"
        lines.append(f"- [{entry['date']} · report {entry['revision']}]({folder}/report.md) · "
                     f"[CSV]({folder}/results.csv) · [JSON]({folder}/results.json) · "
                     f"{status} {entry['correction']}".rstrip())
    return "\n".join(lines) + "\n"


def publish(root: Path, data: dict, *, correction=None) -> Path:
    """Write a new immutable revision and refresh the shared history. Return its folder."""
    report = _report(data)
    if root.is_symlink():
        raise ValueError("Unexpected linked results directory")
    root.mkdir(parents=True, exist_ok=True)
    saved = _catalog(root)
    tag = report["release"]
    revisions = [r for r in saved if r["release"] == tag]
    if bool(revisions) != (correction is not None):
        raise ValueError("Use a correction only for an existing release")
    if revisions:
        prior = revisions[-1]
        if any(prior[k] != report[k] for k in ("commit", "suite", "cases", "comparison_key")):
            raise ValueError("Corrections must preserve the release commit, suite and sources")
        if report["date"] < prior["date"]:
            raise ValueError("A correction cannot predate its original report")
    rev = revisions[-1]["revision"] + 1 if revisions else 1
    report.update(directory=_directory(tag, rev), revision=rev,
                  supersedes=revisions[-1]["directory"] if revisions else "",
                  correction=_text(correction) if revisions else "")
    previous = next((r for r in reversed(saved) if _version(r)[0] < _version(report)[0]), None)
    report["previous"] = previous["directory"] if previous else ""
    _compare(report, previous)
    for row in report["rows"]:
        row["missing"] = _missing(row)
    target = root / report["directory"]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        _write(stage / "report", report)
        (stage / "history.md").write_text(_history([*saved, report]), encoding="utf-8")
        (stage / "report").rename(target)
        (stage / "history.md").replace(root / "history.md")
    return target
