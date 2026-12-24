"""Scout release benchmarks. Run from a trusted checkout using python3 -m benchmarks."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time

from .protocol import MODELS, ROOT, SUITE, excerpt, release_material
from .session import Session, identity, is_pilot, tasks, total
from .summary import collect


@contextmanager
def exclusive(folder):
    """Lock the local run while making model calls or publishing."""
    import fcntl
    with (folder / "active.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def check_cases(cases, pilot=False):
    ids = {c["id"] for c in cases}
    if len(ids) != len(cases) or "ttok" not in ids:
        raise ValueError("Missing pilot case or duplicate tasks")
    if not pilot and (len(ids) != 12 or sum(c["repeat"] for c in cases) != 4):
        raise ValueError("Expect 12 tasks and four repeat tasks")
    for case in cases:
        req = {"path": next(iter(case["files"])), "start": 1}
        excerpt(case, req, 0)
        try:
            excerpt(case, req, 2)
        except ValueError:
            continue
        raise ValueError("Lookup cap failed")


def report_state(session, jobs):
    records = [session.read(j) for j in jobs]
    counts = Counter(r["grade"]["status"] if r.get("grade") else
                     r.get("blocked", {}).get("kind", "pending") for r in records)
    info = dict(scheduled=len(jobs), outcomes=dict(counts),
                reviewed=sum("review" in r for r in records),
                pilot_passed=session.verify_pilot(jobs))
    for key in ("review_calls", "grading_calls"):
        calls = [c for r in records for c in r.get(key, [])]
        info[key] = dict(calls=len(calls), input_tokens=total(calls, "input_tokens"),
                         output_tokens=total(calls, "output_tokens"))
    print(json.dumps(info, sort_keys=True), flush=True)
    return info


def batches(session, jobs, wait, size=4):
    """Small batches with one active request per host. Requeue only unfinished work."""
    pending = [j for j in jobs if not session.read(j).get("grade")]
    # A few isolated formatting errors across a long run do not indicate a
    # broken adapter. Stop only for consecutive failures across distinct jobs.
    failures = []
    while pending:
        retry = []
        with ThreadPoolExecutor(max_workers=size) as pool:
            for offset in range(0, len(pending), size):
                batch = pending[offset:offset+size]
                for job, outcome in zip(batch, pool.map(session.process, batch)):
                    if outcome == "quota":
                        retry.append(job)
                    elif outcome in ("transient", "invalid"):
                        failures.append(identity(job))
                        saved = session.read(job)
                        attempts = sum(e["kind"] in ("transient", "invalid") and
                                       e["stage"] == saved["blocked"]["stage"]
                                       for e in saved["errors"])
                        if attempts < 3:
                            retry.append(job)
                    else:
                        failures.clear()
                counts = Counter(r.get("grade", {}).get("status",
                                 r.get("blocked", {}).get("kind", "pending"))
                                 for r in (session.read(j) for j in batch))
                print(f"Batch {offset//size+1}: {dict(counts)}", flush=True)
                if any(session.read(j).get("grade", {}).get(k) for j in batch
                       for k in ("privacy", "unauthorized")):
                    raise ValueError("Safety flag. Inspect the private checkpoints.")
                if len(failures) >= 6 and len(set(failures)) >= 4:
                    raise ValueError("Repeated invalid responses. Check the adapter before continuing.")
                if len([v for v in session.limits.values() if v["until"] > time.time()]) >= 2:
                    retry.extend(pending[offset+size:])
                    break
        if retry:
            now = time.time()
            resets = [v["until"] for v in session.limits.values() if v["until"] > now]
            if resets:
                resume = min(resets)
                print("Subscription paused until", datetime.fromtimestamp(
                    resume, timezone.utc).isoformat(), flush=True)
                if not wait:
                    return False
                time.sleep(max(0, resume - now) + 1)
            else:
                time.sleep(2)
        pending = retry
    return True


def execute(session, jobs, *, wait=True, pilot_only=False):
    pilot = [j for j in jobs if is_pilot(j)]
    batches(session, pilot, wait)
    if not report_state(session, pilot)["pilot_passed"]:
        print("Pilot needs attention. No expansion.", flush=True)
        return 2
    if pilot_only:
        return 0
    for stage in ([j for j in jobs if j[3] == 0 and not is_pilot(j)],
                  [j for j in jobs if j[3] > 0]):
        if not batches(session, stage, wait):
            report_state(session, jobs)
            return 2
    outcomes = report_state(session, jobs)["outcomes"]
    return 0 if set(outcomes) <= {"confirmed", "disputed", "unavailable"} else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "pilot", "run", "status", "publish"])
    parser.add_argument("--release", default="v1.0.0")
    parser.add_argument("--state", type=Path, default=Path.home()/".scout-benchmark")
    parser.add_argument("--fetch", action="store_true", help="Fetch missing pinned public files")
    parser.add_argument("--no-wait", action="store_true", help="Exit with saved progress at a quota reset")
    parser.add_argument("--correction", help="Dated revision reason on a corrected report")
    args = parser.parse_args(argv)
    commit, material = release_material(args.release)
    if args.command == "plan":
        print(json.dumps({"release": args.release, "commit": commit, "suite": SUITE,
                          "models": MODELS, "pilot": 4, "first_pass": 144,
                          "repeat_reviews": 96, "grading": "additional calls"}, indent=2))
        return 0
    from . import cases, engine, reports
    state = args.state.expanduser().resolve()
    if ROOT in (state, *state.parents):
        parser.error("Choose a private state folder outside this checkout")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if state.stat().st_mode & 0o077:
        parser.error("Choose a private folder (mode 700)")
    pilot = args.command == "pilot"
    with (nullcontext() if args.command == "status" and not args.fetch else exclusive(state)):
        suite = cases.load_cases(state / "sources", fetch=args.fetch, only={"ttok"} if pilot else None)
        check_cases(suite, pilot)
        session = Session(state, args.release, commit, material, engine)
        jobs = list(tasks(suite))
        if args.command == "status":
            report_state(session, jobs)
        elif args.command == "publish":
            session.verify_rules()
            if not session.verify_pilot(jobs):
                parser.error("Pilot has not passed")
            data = collect(session, suite)
            if any(r["status"] == "incomplete" for r in data["rows"]):
                parser.error("Finish pending first-pass reviews and grades before publishing")
            for j in jobs:
                if not session.read(j).get("grade") and not any(
                    r["model"] == j[0] and r["status"] == "unavailable" for r in data["rows"]
                ):
                    parser.error("Complete the scheduled reviews before publishing")
            print(reports.publish(ROOT/"benchmarks"/"results", data, correction=args.correction))
        else:
            from .runtime import freeze_hosts
            session.verify_rules(create=True)
            freeze_hosts(session)
            return execute(session, jobs, wait=not args.no_wait, pilot_only=pilot)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, RuntimeError) as error:
        sys.exit(str(error))
