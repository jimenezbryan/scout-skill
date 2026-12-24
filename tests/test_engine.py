"""Offline CLI transcript tests. No real login, model or service is used."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from benchmarks import engine


SOL = "gpt-6.2-sol"
SONNET = "claude-sonnet-5-6"
PRIVATE = "private subject secret"


def result(stdout="", stderr="", status=0):
    return SimpleNamespace(stdout=stdout, stderr=stderr, returncode=status)


CHATGPT = result(stderr="Logged in using ChatGPT\n")
CLAUDE_AI = result(json.dumps({
    "loggedIn": True, "authMethod": "claude.ai",
    "subscriptionType": "max", "apiProvider": "firstParty",
}))


def codex(*events, usage=None):
    transcript = [
        {"type": "thread.started"}, {"type": "turn.started"}, *events,
        {"type": "item.completed", "item": {"type": "agent_message", "text": "ok"}},
        {"type": "turn.completed", "usage": usage},
    ]
    return result("\n".join(map(json.dumps, transcript)))


def claude(**overrides):
    return result(json.dumps({
        "type": "result", "subtype": "success", "is_error": False,
        "modelUsage": {SONNET: {}}, "result": "ok", "num_turns": 1, **overrides,
    }))


class EngineTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.auth = Path(home.name) / "auth.json"
        self.auth.write_text("{}")
        settings = patch.dict(os.environ, {
            "CODEX_HOME": home.name, "ANTHROPIC_API_KEY": PRIVATE, "OPENAI_API_KEY": PRIVATE,
            "CODEX_API_KEY": PRIVATE, "ANTHROPIC_BASE_URL": PRIVATE,
            "CLAUDE_CODE_USE_BEDROCK": "1", "CLAUDE_CODE_OAUTH_TOKEN": PRIVATE,
        })
        settings.start()
        self.addCleanup(settings.stop)
        fake = patch.object(engine.subprocess, "run")
        self.cli = fake.start()
        self.addCleanup(fake.stop)

    def failure(self, model, kind, *responses):
        self.cli.side_effect = responses
        with self.assertRaises(engine.EngineError) as caught:
            engine.call(model, PRIVATE)
        error = caught.exception
        self.assertEqual(error.kind, kind)
        self.assertNotIn(PRIVATE, str(error))
        return error

    def test_codex_isolation_and_usage(self):
        def check(args, **options):
            if "login" in args:
                return CHATGPT
            self.assertTrue((Path(options["env"]["CODEX_HOME"]) / "auth.json").samefile(self.auth))
            self.assertEqual(list(options["cwd"].iterdir()), [])
            return codex({"type": "turn.started", "model": SOL}, usage={
                "input_tokens": 200, "cached_input_tokens": 80,
                "output_tokens": 31, "reasoning_output_tokens": 18,
            })
        self.cli.side_effect = check
        reply = engine.call(SOL, PRIVATE, timeout=45)
        self.assertEqual(reply["model_source"], "reported")
        self.assertEqual(reply["input_tokens"], 200)
        self.assertEqual(reply["cached_tokens"], 80)
        self.assertEqual(reply["output_tokens"], 31)
        self.assertEqual(reply["reasoning_tokens"], 18)
        self.assertGreaterEqual(reply["seconds"], 0)
        self.assertEqual(reply["host"], "codex")
        self.assertEqual(reply["text"], "ok")
        args, options = self.cli.call_args.args[0], self.cli.call_args.kwargs
        self.assertEqual(options["input"], PRIVATE)
        self.assertEqual(options["timeout"], 45)
        self.assertFalse(options["cwd"].exists())
        self.assertTrue(self.auth.is_file())
        self.assertNotIn(PRIVATE, args)
        self.assertNotIn(PRIVATE, options["env"].values())
        for option in ("--ignore-user-config", "--ephemeral", "--no-subagents", "read-only",
                       'web_search="disabled"', 'forced_login_method="chatgpt"', SOL):
            self.assertIn(option, args)
        for name in ("shell_tool", "unified_exec", "plugins", "memories", "apps", "hooks"):
            self.assertEqual(args[args.index(name) - 1], "--disable")

    def test_claude_isolation_and_usage(self):
        self.cli.side_effect = [CLAUDE_AI, claude(usage={
            "input_tokens": 50, "cache_read_input_tokens": 100,
            "cache_creation_input_tokens": 20, "output_tokens": 12,
        })]
        reply = engine.call(SONNET, PRIVATE)
        self.assertEqual(reply["input_tokens"], 170)
        self.assertEqual(reply["cached_tokens"], 100)
        self.assertEqual(reply["cache_creation_tokens"], 20)
        self.assertEqual(reply["output_tokens"], 12)
        self.assertEqual(reply["host"], "claude")
        self.assertEqual(reply["model"], SONNET)
        self.assertIsNone(reply["reasoning_tokens"])
        args, options = self.cli.call_args.args[0], self.cli.call_args.kwargs
        self.assertEqual(options["input"], PRIVATE)
        self.assertNotIn(PRIVATE, options["env"].values())
        self.assertNotIn("CLAUDE_CODE_USE_BEDROCK", options["env"])
        self.assertNotIn("--bare", args)
        self.assertNotIn("--fallback-model", args)
        self.assertEqual(args[args.index("--tools") + 1], "")
        for flag in ("--restricted", "--strict-mcp-config", "--safe-mode",
                     "--disable-slash-commands", "--no-session-persistence"):
            self.assertIn(flag, args)

    def test_unknown_usage_and_no_codex_model_echo(self):
        self.cli.side_effect = [CHATGPT, codex(), CHATGPT, codex(usage={"output_tokens": 0})]
        first = engine.call(SOL, PRIVATE)
        self.assertIsNone(first["input_tokens"])
        self.assertIsNone(first["output_tokens"])
        self.assertEqual(first["model_source"], "requested")
        self.assertEqual(engine.call(SOL, PRIVATE)["output_tokens"], 0)
        self.assertNotEqual(self.cli.call_args_list[1].kwargs["cwd"], self.cli.call_args.kwargs["cwd"])

    def test_auth_rejects_key_and_non_subscription(self):
        self.failure(SOL, "auth", result(stderr="Logged in using an API key " + PRIVATE))
        self.failure(SONNET, "auth", result('{"loggedIn":true,"authMethod":"api_key"}'))
        self.failure(SONNET, "auth", result(status=1))
        self.assertEqual(self.cli.call_count, 3)

    def test_model_allowlist_and_silent_fallback(self):
        self.failure("other-model", "unavailable")
        self.cli.assert_not_called()
        self.failure(SOL, "unavailable", CHATGPT, codex({"type": "turn.started", "model": "other"}))
        self.failure(SONNET, "unavailable", CLAUDE_AI, claude(modelUsage={"other": {}}))
        self.failure(SONNET, "invalid", CLAUDE_AI, claude(modelUsage={}))

    def test_tool_use_and_truncated_or_malformed_output(self):
        self.failure(SOL, "invalid", CHATGPT, codex(
            {"type": "item.started", "item": {"type": "mcp_tool_call"}}))
        self.failure(SONNET, "invalid", CLAUDE_AI, claude(num_turns=2))
        self.failure(SONNET, "invalid", CLAUDE_AI, claude(
            usage={"server_tool_use": {"web_search_requests": 1}}))
        self.failure(SOL, "invalid", CHATGPT, result('{"type":"thread.started"}'))
        self.failure(SONNET, "invalid", CLAUDE_AI, result(PRIVATE))
        self.failure(SONNET, "invalid", CLAUDE_AI, claude(result=""))

    def test_quota_signals_with_and_without_reset(self):
        quota = self.failure(SOL, "quota", CHATGPT, result(
            stderr=PRIVATE + ' usage_limit_reached "resets_at": 1924992000', status=1))
        self.assertEqual(quota.retry_at, 1924992000)
        with patch.object(engine.time, "time", return_value=200):
            quota = self.failure(SONNET, "quota", CLAUDE_AI, claude(
                is_error=True, result=PRIVATE + " Rate limit. Retry-After: 60"))
            self.assertEqual(quota.retry_at, 260)
        quota = self.failure(SOL, "quota", CHATGPT, result(
            '{"type":"turn.failed","error":{"message":"Rate limited"}}'))
        self.assertIsNone(quota.retry_at)
        quota = self.failure(SONNET, "quota", CLAUDE_AI, claude(
            is_error=True, result="You've hit your limit · resets 4am (America/Puerto_Rico)"))
        self.assertIsNotNone(quota.retry_at)

    def test_faults_are_sanitized_and_never_retried(self):
        self.failure(SOL, "unavailable", CHATGPT, result(stderr="Model not found " + PRIVATE, status=1))
        self.failure(SOL, "transient", CHATGPT, subprocess.TimeoutExpired(PRIVATE, 2))
        self.failure(SONNET, "unavailable", FileNotFoundError(PRIVATE))
        self.assertEqual(self.cli.call_count, 5)


if __name__ == "__main__":
    unittest.main()
