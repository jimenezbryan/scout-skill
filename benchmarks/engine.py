"""One fresh, subscription-authenticated CLI turn. No retries or raw log files.

Use with Codex CLI 0.179 and Claude Code 2.1.357 or compatible versions.
Only the prompt crosses stdin. Callers must keep the returned text private.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


CODEX = ("gpt-6.2-sol", "gpt-6.3-astra", "gpt-6-luna")
CLAUDE = ("claude-opus-5-6", "claude-fable-5-2", "claude-sonnet-5-6")
_CLAUDE = ["claude", "--safe-mode", "--restricted", "--strict-mcp-config"]
_OFF = (
    "shell_tool", "unified_exec", "apps", "plugins", "hooks", "memories",
    "computer_use", "browser_use", "image_generation", "multi_agent",
    "multi_agent_v2", "code_mode", "skill_mcp_dependency_install",
)


class EngineError(Exception):
    """Only fixed, safe diagnostics may be passed as messages."""

    def __init__(self, kind, message, retry_at=None):
        super().__init__(message)
        self.kind = kind
        self.retry_at = retry_at


def _retry_at(message):
    """Parse host reset data. Never infer a quota duration from a plan name."""
    stamp = re.search(r'(?i)reset(?:s)?_?at["\s:=]+(\d{10}|\d{13})\b', message)
    if stamp:
        number = int(stamp[1])
        return number / 1000 if number >= 10**12 else float(number)
    delay = re.search(
        r'(?i)(?:retry[-_ ]after(?:_seconds)?|resets?_in_seconds|try again in)["\s:=]+'
        r'(\d+(?:\.\d+)?)\s*(minutes?|mins?|hours?|seconds?|[hms])?', message)
    if delay:
        units = (delay[2] or "s")[0].lower()
        return time.time() + float(delay[1]) * {"s": 1, "m": 60, "h": 3600}[units]
    iso = re.search(r'\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)', message)
    if iso:
        try:
            return datetime.fromisoformat(iso[0].replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
    clock = re.search(
        r'(?i)(?:resets?|try again)(?: at)?\s+(\d{1,2})(?::(\d\d))?\s*'
        r'(am|pm)\b(?:\s*\(([A-Za-z_+-]+(?:/[A-Za-z_+-]+)*)\))?', message)
    if clock and 1 <= int(clock[1]) <= 12 and int(clock[2] or 0) < 60:
        try:
            now = datetime.now(ZoneInfo(clock[4]) if clock[4] else None)
        except ZoneInfoNotFoundError:
            return None
        hour = int(clock[1]) % 12 + (12 if clock[3].lower() == "pm" else 0)
        reset = now.replace(hour=hour, minute=int(clock[2] or 0), second=0, microsecond=0)
        return (reset + timedelta(days=reset <= now)).timestamp()
    return None


def _failure(message):
    # CLI errors may contain the whole prompt, paths, tokens or account IDs.
    lower = message.lower()
    if re.search(r'quota|(?:rate|usage|weekly|subscription|session|spending|plan)[ _-]?limit|'
                 r'hit your limit|out of credits|\b429\b|resets? (?:at )?\d', lower):
        raise EngineError("quota", "Subscription allowance exhausted", _retry_at(message))
    if re.search(r'not (?:logged|signed) in|unauthorized|authentication|\b401\b|oauth|api key|login required', lower):
        raise EngineError("auth", "Subscription sign-in required")
    if re.search(r'model.{0,120}(?:unavailable|not (?:available|found|supported)|does not exist|denied)|'
                 r'(?:unknown|unsupported|invalid|access to|no such) model|model_not_found|\b403\b', lower):
        raise EngineError("unavailable", "Requested model unavailable")
    if re.search(r'unknown (?:option|feature)|unexpected argument|unrecognized option|invalid config', lower):
        raise EngineError("invalid", "Unsupported CLI configuration")
    raise EngineError("transient", "CLI request failed")


def _run(args, env, cwd, timeout, prompt=""):
    try:
        return subprocess.run(args, input=prompt, capture_output=True, cwd=cwd, env=env,
                              encoding="utf-8", timeout=timeout, check=False)
    except FileNotFoundError:
        raise EngineError("unavailable", "Required CLI missing") from None
    except subprocess.TimeoutExpired:
        raise EngineError("transient", "CLI timed out") from None
    except (OSError, UnicodeError):
        raise EngineError("invalid", "CLI execution failed") from None


def _command(host, model, env, cwd, timeout):
    if host == "claude":
        # --bare would disable subscription authentication as well as plugins.
        auth = _run(_CLAUDE + ["auth", "status", "--json"], env, cwd, timeout)
        info = json.loads(auth.stdout) if auth.returncode == 0 else {}
        if not (info.get("loggedIn") is True and info.get("authMethod") == "claude.ai"
                and info.get("apiProvider") == "firstParty" and info.get("subscriptionType")
                and not info.get("apiKeySource")):
            raise EngineError("auth", "Claude subscription sign-in required")
        return _CLAUDE + [
            "--print", "--output-format", "json", "--model", model,
            "--disable-slash-commands", "--tools", "", "--permission-prompts", "none",
            "--no-chrome", "--no-session-persistence",
        ]

    # Expose only the active credential file to an otherwise empty Codex home.
    # Do not inherit any user or project instructions, MCP servers or skills.
    credentials = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
    if not credentials.is_file():
        raise EngineError("auth", "Codex ChatGPT file sign-in required")
    home = cwd.parent / "home"
    home.mkdir(mode=0o700)
    (home / "auth.json").symlink_to(credentials.resolve())
    env.update(HOME=str(home), CODEX_HOME=str(home))
    auth = _run(["codex", "login", "status"], env, cwd, timeout)
    if auth.returncode or "Logged in using ChatGPT" not in auth.stdout + auth.stderr:
        raise EngineError("auth", "Codex ChatGPT sign-in required")
    args = [
        "codex", "--no-daemon", "-a", "never", "exec", "--sandbox", "read-only",
        "--ignore-user-config", "--ignore-rules", "--no-subagents", "--ephemeral",
        "--skip-git-repo-check", "--json", "--model", model,
        "-c", 'forced_login_method="chatgpt"', "-c", 'web_search="disabled"',
    ]
    for feature in _OFF:
        args.extend(["--disable", feature])
    return args + ["-"]


def _codex(output):
    answer = None
    usage = None
    models = set()
    for line in output.splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        kind = event.get("type")
        if event.get("model"):
            models.add(event["model"])
        if kind in ("turn.failed", "error"):
            _failure(line)
        if kind == "turn.completed":
            usage = event.get("usage") or {}
        elif kind in ("item.started", "item.completed", "item.updated"):
            item = event["item"]
            if item["type"] not in ("agent_message", "reasoning"):
                raise EngineError("invalid", "Unexpected Codex tool activity")
            if kind == "item.completed" and item["type"] == "agent_message":
                answer = item["text"]
                if item.get("model"):
                    models.add(item["model"])
    if usage is None:
        raise EngineError("invalid", "Incomplete Codex turn")
    return answer, usage, models


def _claude(output):
    result = json.loads(output)
    if result.get("is_error") or result.get("subtype") != "success":
        _failure(output)
    usage = result.get("usage") or {}
    if (result.get("permission_denials") or result.get("num_turns", 1) != 1
            or any((usage.get("server_tool_use") or {}).values())):
        raise EngineError("invalid", "Unexpected Claude tool activity")
    models = set(result.get("modelUsage") or {})
    if result.get("model"):
        models.add(result["model"])
    if not models:
        raise EngineError("invalid", "Claude did not identify the model")
    return result["result"], usage, models


def _count(usage, key):
    value = usage.get(key)
    return value if type(value) is int and value >= 0 else None


def call(model: str, prompt: str, *, timeout=300) -> dict:
    """Run one turn. Input includes cache reads/writes, output includes reasoning.

    Codex JSONL versions that do not echo a model ID are marked 'requested'.
    No result with a conflicting reported model is ever accepted.
    """
    if model not in CODEX + CLAUDE:
        raise EngineError("unavailable", "Unknown benchmark model")
    if not isinstance(prompt, str) or not prompt.strip() or timeout <= 0:
        raise EngineError("invalid", "Missing prompt or invalid timeout")
    host = "codex" if model in CODEX else "claude"
    env = {key: os.environ[key] for key in (
        "PATH", "HOME", "LANG", "TMPDIR", "USER", "LOGNAME", "SHELL", "__CF_USER_TEXT_ENCODING"
    ) if key in os.environ}
    try:
        with tempfile.TemporaryDirectory(prefix="scout-turn-") as directory:
            cwd = Path(directory) / "work"
            cwd.mkdir(mode=0o700)
            args = _command(host, model, env, cwd, min(timeout, 20))
            start = time.monotonic()
            result = _run(args, env, cwd, timeout, prompt)
            elapsed = time.monotonic() - start
        if result.returncode:
            _failure(result.stderr + "\n" + result.stdout)
        parser = _codex if host == "codex" else _claude
        answer, usage, models = parser(result.stdout)
        if models and models != {model}:
            raise EngineError("unavailable", "Host used a different model")
        if not isinstance(answer, str) or not answer.strip():
            raise EngineError("invalid", "Missing model response")
        inputs = _count(usage, "input_tokens")
        cached = _count(usage, "cached_input_tokens" if host == "codex" else "cache_read_input_tokens")
        created = _count(usage, "cache_creation_input_tokens")
        # Anthropic returns uncached input separately. Codex already includes cache hits.
        if host == "claude" and inputs is not None:
            inputs += (cached or 0) + (created or 0)
        return {
            "text": answer, "host": host, "model": model,
            "model_source": "reported" if models else "requested",
            "input_tokens": inputs, "cached_tokens": cached, "cache_creation_tokens": created,
            "output_tokens": _count(usage, "output_tokens"),
            "reasoning_tokens": _count(usage, "reasoning_output_tokens"), "seconds": elapsed,
        }
    except (ValueError, TypeError, KeyError, AttributeError, OSError, RecursionError):
        raise EngineError("invalid", "Invalid CLI response or local configuration") from None
