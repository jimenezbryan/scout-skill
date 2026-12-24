"""Record comparable CLI versions without retaining local identifiers."""

import re
import subprocess

from .session import load, save


def versions():
    result = {}
    for name, executable in (("Codex", "codex"), ("Claude", "claude")):
        try:
            proc = subprocess.run([executable, "--version"], capture_output=True,
                                  text=True, check=True, timeout=15)
            match = re.search(r"\b\d+\.\d+\.\d+\b", proc.stdout)
        except (OSError, subprocess.SubprocessError):
            match = None
        result[name] = match[0] if match else "unavailable"
    return result


def freeze_hosts(session):
    current = versions()
    path = session.jobs / "hosts.json"
    prior = load(path)
    if prior is None:
        save(path, current)
    elif current != prior:
        raise ValueError("CLI versions changed. Resume with matching CLIs or use new state.")
    return current
