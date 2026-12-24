"""Load frozen workflow cases. Only task, context and listed files are reviewer inputs."""

import hashlib
import json
from pathlib import Path
import re
import tempfile
from urllib.request import urlopen


FIXTURES = Path(__file__).with_name("fixtures")
PUBLIC = {
    "ttok": "simonw/ttok",
    "clipboard": "zenorocha/clipboard.js",
    "slugify": "un33k/python-slugify",
    "p-timeout": "sindresorhus/p-timeout",
}
MAX_BYTES = 128 * 1024


def _public_files(cache, key, spec, fetch):
    """No checkout, dependency installation or execution. Verify cached bytes on every read."""
    repo = PUBLIC[key]
    rev = spec["revision"]
    if spec["source"] != f"https://github.com/{repo}" or not re.fullmatch("[a-f0-9]{40}", rev):
        raise ValueError(f"Invalid public source for {key}")
    files = {}
    for name, digest in spec["sha256"].items():
        if not re.fullmatch(r"[\w-]+(?:[./][\w-]+)*", name):
            raise ValueError(f"Invalid source file for {key}")
        path = cache / key / rev / name
        if not path.resolve().is_relative_to(cache.resolve()):
            raise ValueError(f"Source outside cache for {key}")
        missing = not path.exists()
        if missing:
            if not fetch:
                raise FileNotFoundError(f"Missing pinned {key}/{name}. Use --fetch to download.")
            url = f"https://raw.githubusercontent.com/{repo}/{rev}/{name}"
            with urlopen(url, timeout=30) as response:
                data = response.read(MAX_BYTES + 1)
        else:
            with path.open("rb") as source:
                data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Source verification failed for {key}/{name}")
        files[name] = data.decode("utf-8")
        if missing:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
                temp.write(data)
            Path(temp.name).replace(path)
    return files


def _controlled_cases():
    """Render the active configuration as evidence. Never expose the case manifest."""
    for path in sorted((FIXTURES / "controlled").glob("*/case.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        paths = (spec["main"], "checks.py", "README.md")
        shared = {name: (path.parent / name).read_text(encoding="utf-8") for name in paths}
        for key, variant in spec["cases"].items():
            settings = json.dumps(variant["settings"], sort_keys=True, indent=2) + "\n"
            files = {**shared, "settings.json": settings}
            snapshot = json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
            yield {
                "id": key, "source": "synthetic",
                "revision": hashlib.sha256(snapshot).hexdigest(),
                "task": spec["task"], "files": files, "context": _context(spec, files),
                "known": variant["known"], "rubric": variant["rubric"],
                "repeat": variant["repeat"],
            }


def _context(spec, files):
    whole = [spec["main"]]
    if "settings.json" in files:
        whole.append("settings.json")
    sections = []
    spans = [(name, 1, len(files[name].splitlines())) for name in whole]
    for name, first, last in [*spans, *spec["excerpts"]]:
        lines = files[name].splitlines()
        if not 1 <= first <= last <= len(lines):
            raise ValueError(f"Invalid excerpt for {name}")
        body = "\n".join(f"{n}: {lines[n - 1]}" for n in range(first, last + 1))
        sections.append(name + "\n" + body)
    return "\n\n".join(sections)


def load_cases(cache: Path, *, fetch=False, only=None):
    """Load a deterministic list. Only fetch explicitly requested, missing public files."""
    controlled = {c["id"]: c for c in _controlled_cases()}
    selected = set(PUBLIC) | controlled.keys() if only is None else set(only)
    if selected - PUBLIC.keys() - controlled.keys():
        raise ValueError("Unknown benchmark case")
    cases = []
    for key in sorted(selected):
        if key in controlled:
            cases.append(controlled[key])
            continue
        path = FIXTURES / "public" / f"{key}.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        files = _public_files(cache, key, spec, fetch)
        case = {k: spec[k] for k in ("source", "revision", "task", "known", "rubric", "repeat")}
        cases.append(dict(case, id=key, files=files, context=_context(spec, files)))
    return cases
