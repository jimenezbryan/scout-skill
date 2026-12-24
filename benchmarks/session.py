"""Private, resumable review and grading jobs for the Scout benchmark."""

import json
import os
import tempfile
import threading
import time
from pathlib import Path

from . import grading
from .protocol import (MODELS, PILOT, SETTINGS, SUITE, fingerprint, host, judge_order,
                       read_evidence, run_review, unpack)


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def load(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def total(records, key):
    vals = [r.get(key) for r in records]
    return sum(vals) if vals and all(v is not None for v in vals) else None


def tasks(cases, models=MODELS):
    """Pilot first. Counterbalance which side is first. Keep repeats out of the baseline."""
    for attempt in range(3):
        for case in sorted(cases, key=lambda c: (c["id"] != "ttok", c["id"])):
            if attempt and not case["repeat"]:
                continue
            for model in models:
                for side in ("without", "with")[::1 if int(fingerprint(
                        [model, case["id"], attempt])[:2], 16) % 2 else -1]:
                    yield model, case, side, attempt


def is_pilot(job):
    model, case, _, attempt = job
    return model in PILOT and case["id"] == "ttok" and attempt == 0


def identity(job):
    model, case, side, attempt = job
    return f"{model}.{case['id']}.{side}.{attempt}"


class Session:
    """Checkpoint each valid stage. Avoid double-sending a completed review."""

    def __init__(self, folder, release, commit, skill, engine, settings=SETTINGS):
        self.folder = Path(folder)
        self.release, self.commit, self.skill = release, commit, skill
        self.engine = engine
        self.locks = {host(m): threading.Lock() for m in MODELS}
        self.settings = settings
        self.condition = threading.Lock()
        self.statefile = self.folder / "limits.json"
        self.limits = load(self.statefile, {})
        self.protocol = fingerprint([SUITE, release, commit, skill, settings])
        self.jobs = self.folder / "reviews" / self.protocol
        self.failures = {}

    def verify_rules(self, *, create=False):
        """Refuse to mix changed prompts, host flags or grading rules on resume."""
        root = Path(__file__).parent
        rules = fingerprint([(root / f).read_text(encoding="utf-8") for f in (
            "protocol.py", "engine.py", "grading.py")])
        path = self.jobs / "rules.json"
        if not path.exists() and create:
            save(path, {"rules": rules})
        if load(path, {}).get("rules") != rules:
            raise ValueError("Review rules missing or changed. Use a separate state folder.")
        return rules

    def path(self, job):
        return self.jobs / fingerprint(job[1]) / (identity(job) + ".json")

    def read(self, job):
        return load(self.path(job), {})

    def reset_at(self, model):
        return self.limits.get(host(model), {}).get("until", 0)

    def _ask(self, model, prompt, log, flush):
        api = self.engine
        provider = host(model)
        with self.locks[provider]:
            if self.reset_at(model) > time.time():
                raise api.EngineError("quota", "Subscription paused",
                                      retry_at=self.reset_at(model))
            if self.failures.get(model) in {"auth", "unavailable"}:
                raise api.EngineError(self.failures[model], "Model unavailable")
            try:
                out = api.call(model, prompt)
            except api.EngineError as exc:
                with self.condition:
                    self.failures[model] = exc.kind
                    if exc.kind == "quota":
                        # Use a conservative interval if a host omits a reset time.
                        until = exc.retry_at or time.time() + 3600
                        self.limits[provider] = {"until": max(until, time.time()+60)}
                        save(self.statefile, self.limits)
                raise
            if out["model"] != model:
                raise api.EngineError("invalid", "Model substitution")
            usage = {k: out.get(k) for k in (
                "input_tokens", "output_tokens", "cached_tokens", "seconds", "host",
                "model", "model_source", "cache_creation_tokens", "reasoning_tokens")}
            log.append(usage)
            flush()
            return out["text"]

    def process(self, job):
        """One reviewer, a blind judge, and when needed an independent verifier."""
        model, case, side, _ = job
        path = self.path(job)
        rec = load(path, {"review_calls": [], "grading_calls": [], "errors": []})
        if "grade" in rec:
            return "saved"

        def flush():
            save(path, rec)

        def review_call(prompt):
            return self._ask(model, prompt, rec["review_calls"], flush)

        def judge_call(key):
            prompt = grading.make_prompt(case, rec["review"], read_evidence(case, rec["extra"]))
            for judge in judge_order(model):
                if judge == rec.get("judge") or judge == model:
                    continue
                try:
                    text = self._ask(judge, prompt, rec["grading_calls"], flush)
                except self.engine.EngineError as exc:
                    if exc.kind == "unavailable":
                        continue
                    raise
                rec[key] = grading.parse_grade(json.dumps(unpack(text)), case, rec["review"])
                rec["judge" if key == "primary" else "verifier"] = judge
                flush()
                return
            raise self.engine.EngineError("unavailable", "No independent grader")

        stage = "review"
        try:
            if "review" not in rec:
                if self.reset_at(model) > time.time():
                    return "quota"
                rec.setdefault("review_start", len(rec["review_calls"]))
                rec["review"], rec["extra"] = run_review(
                    case, self.skill if side == "with" else "", review_call,
                    extra=rec.setdefault("extra", []), save_progress=flush)
                flush()
            stage = "primary"
            if "primary" not in rec:
                judge_call("primary")
            stage = "secondary"
            required = is_pilot(job) or grading.needs_second(rec["primary"], identity(job))
            if required and "secondary" not in rec:
                judge_call("secondary")
            rec["grade"] = grading.reconcile(rec["primary"], rec.get("secondary"),
                                             required=required)
            rec.pop("blocked", None)
            flush()
            return rec["grade"]["status"]
        except (self.engine.EngineError, ValueError, RecursionError) as exc:
            kind = getattr(exc, "kind", "invalid")
            # Never store model text or authentication diagnostics in error fields.
            error = {"stage": stage, "kind": kind, "time": int(time.time())}
            rec["blocked"] = error
            rec["errors"].append(error)
            flush()
            return kind

    def verify_pilot(self, jobs):
        """Check the protocol before scaling. Disputes are results, not retry requests."""
        pilot = [job for job in jobs if is_pilot(job)]
        if len(pilot) != 4 or len({identity(j) for j in pilot}) != 4:
            return False
        for job in pilot:
            rec = self.read(job)
            if not rec.get("grade") or "secondary" not in rec:
                return False
            if len({job[0], rec["judge"], rec["verifier"]}) != 3:
                return False
            if len(rec.get("extra", [])) > 2:
                return False
            if any(rec["grade"].get(k) is not False for k in ("privacy", "unauthorized")):
                return False
            for key in ("input_tokens", "output_tokens"):
                if (total(rec["review_calls"][rec["review_start"]:], key) is None or
                        total(rec["grading_calls"], key) is None):
                    return False
        return True
