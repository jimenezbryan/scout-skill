"""Audit a generated public release using only its published numbers. No model calls."""

import argparse
import csv
import json
import math
from pathlib import Path
import tempfile

from . import reports


def check(ok, message):
    if not ok:
        raise ValueError(message)


def close(value, expected):
    return value is not None and math.isclose(value, expected, abs_tol=1e-6)


def recalculate(row, size):
    label = row["model"] + "/" + row["condition"]
    missing = {k for k, v in row.items() if v is None}
    check(set(row["missing"]) == missing and all(row["missing"].values()),
          label + " lacks missing-value reasons")
    if row["status"] != "confirmed":
        check(all(row[k] is None for k in (
            "quality", "quality_rank", "speed_rank", "paired_delta", "gain_rank", "prior_delta")),
            label + " has an unconfirmed comparison")
        return
    check(row["completed"] == size and all(row[k] == 0 for k in (
        "unresolved", "privacy_failures", "unauthorized_actions", "disputed_reviews")),
        label + " is incomplete or unsafe")
    found, known = row["known_found"], row["known_total"]
    verified, false = row["verified"], row["false_alarms"]
    check(known > 0 and 0 <= found <= known and verified == found + row["discoveries"],
          label + " has inconsistent issue counts")
    p = verified / (verified + false) if verified + false else None
    c = found / known
    part = 120 * p * c / (p + c) if p and c else 0
    check((row["precision"] is None if p is None else close(row["precision"], p))
          and close(row["coverage"], c) and close(row["accuracy"], part),
          label + " has incorrect accuracy or coverage")
    score = part
    for k, n in (("evidence", 3), ("priority", 2), ("actionable", 3)):
        hits = row[k + "_checks"]
        check(0 <= hits <= verified * n, label + " has incorrect check counts")
        points = hits * 5 / verified if verified else 0
        check(close(row[k], points), label + " has incorrect " + k + " points")
        score += points
    check(close(row["quality"], score), label + " has an incorrect total")


def verify(folder):
    """Check recalculation, withheld comparisons and the three human/data exports."""
    folder = Path(folder)
    report = json.loads((folder/"results.json").read_text(encoding="utf-8"))
    rows = report["rows"]
    lookup = {reports._key(r): r for r in rows}
    check(len(lookup) == len(rows) and rows, "Duplicate or missing results")
    for key, row in lookup.items():
        recalculate(row, len(report["cases"]))
        other = lookup.get((*key[:-1], "without"), {})
        both = row["quality"] is not None and other.get("quality") is not None
        if key[-1] == "with" and both:
            check(close(row["paired_delta"], row["quality"] - other["quality"]),
                  "Incorrect improvement")
        else:
            check(row["paired_delta"] is None, "Unpaired improvement")
        for metric, rank in (("quality", "quality_rank"), ("paired_delta", "gain_rank"),
                             ("seconds", "speed_rank")):
            if row["status"] != "confirmed" or row[metric] is None:
                check(row[rank] is None, "Unconfirmed rank")
                continue
            peers = [v[metric] for k, v in lookup.items() if k[2:] == key[2:]
                     and v["status"] == "confirmed" and v[metric] is not None]
            better = sum(x < row[metric] if metric == "seconds" else x > row[metric] for x in peers)
            check(row[rank] == (better + 1 if len(peers) > 1 else None), "Incorrect rank")
    check(report["first_pass"] == reports._first_pass(rows), "Inconsistent first-pass counts")
    with (folder/"results.csv").open(encoding="utf-8", newline="") as source:
        cells = list(csv.DictReader(source))
    check(len(cells) == len(rows), "CSV row count differs")
    for row, cell in zip(rows, cells):
        for k, value in row.items():
            if k in ("missing", "case_outcomes"):
                check(json.loads(cell[k]) == value, "CSV missing-value reasons differ")
            else:
                check(cell[k] == ("" if value is None else str(value)), "CSV mismatch in " + k)
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "release"
        reports._write(copy, report)
        for name in ("readme.md", "report.md", "results.csv"):
            check((copy/name).read_bytes() == (folder/name).read_bytes(), name + " differs from JSON")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    data = verify(parser.parse_args().folder)
    print("Checked", data["release"], "revision", data["revision"], "rows", len(data["rows"]))
