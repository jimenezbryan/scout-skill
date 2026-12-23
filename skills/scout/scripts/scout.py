#!/usr/bin/env python3
"""Scout's optional local helper. Inspect names, check references and render reports."""
import argparse
import collections
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from report import render

LIMIT = 2 * 1024 * 1024
SKIP = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv",
        "__pycache__", "coverage", ".next", ".cache", ".ssh", ".aws", ".gnupg"}
PRIVATE = re.compile(r"^(\.env(?:\..*)?|\.npmrc|\.netrc|\.pypirc|id_rsa.*|id_ed25519.*|"
                     r".*(?:credentials|secrets?|private[-_]?key).*|.*\.(?:p12|pfx|pem|key|jks|kdbx))$", re.I)
ID = re.compile(r"[A-Z][A-Z0-9-]{1,39}-[0-9]{1,6}")
SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
PRIORITY = ("Now", "Next", "Later")
EFFORT = ("Small", "Medium", "Large")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def allowed(name):
    parts = name.split("/")
    return (not re.search(r"[\x00-\x1f\x7f\\:]", name)
            and all(p and p not in (".", "..") and p.lower() not in SKIP
                    and not PRIVATE.fullmatch(p) for p in parts))


def git(root, *args, data=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="",
               GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    result = subprocess.run(["git", "--no-pager", "--no-replace-objects",
                             "-c", "core.fsmonitor=false", "-C", str(root), *args],
                            capture_output=True, input=data, env=env, timeout=30)
    require(result.returncode == 0, "Git read failed. Check the checkout and revision.")
    return result.stdout


def commit(root, ref):
    return git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def inventory(root, base=None, limit=200):
    require(not git(root, "rev-parse", "--show-prefix").strip(), "Run inventory at the Git root.")
    head = commit(root, "HEAD")
    names = git(root, "ls-files", "--cached", "-z").decode().split("\0")[:-1]
    files = sorted({p for p in names if allowed(p)})
    extensions = collections.Counter(PurePosixPath(p).suffix.lower() or "(none)" for p in files)
    result = dict(head=head, tracked=len(names), included=len(files), paths=files[:limit],
                  truncated=len(files) > limit, extensions=dict(extensions.most_common(30)),
                  scope="Index paths only. Local edits and untracked files are not evaluated.")
    if base:
        start = commit(root, base)
        parts = git(root, "diff-tree", "-r", "--no-commit-id", "--no-renames",
                    "--no-ext-diff", "--no-textconv", "--name-status", "-z",
                    start, head).decode().split("\0")[:-1]
        changes = [{"status": state, "path": path}
                   for state, path in zip(parts[::2], parts[1::2]) if allowed(path)]
        result.update(base=start, changes=changes[:limit], changes_truncated=len(changes) > limit)
    return result


def read_source(root, path, revision):
    require(allowed(path), "Excluded or unsafe source path")
    target = root
    for part in path.split("/"):
        target = target / part
        require(not target.is_symlink(), "Source paths cannot contain symbolic links")
    require(root in target.resolve().parents and target.is_file(), "Missing or external source file")
    require(target.stat().st_size <= LIMIT, "Source file exceeds 2 MiB")
    data = target.read_bytes()
    require(b"\0" not in data, "Expected text evidence")
    if revision != "working-tree":
        expected = git(root, "rev-parse", "--verify", "--end-of-options",
                       revision + ":" + path).strip()
        actual = git(root, "hash-object", "--no-filters", "--stdin", data=data).strip()
        require(expected == actual, "Cited file differs from HEAD. Check edits and line endings.")
    return data.decode("utf-8").splitlines()


def read_json(path):
    require(path.is_file() and path.stat().st_size <= LIMIT, "Use a JSON file up to 2 MiB")
    return json.loads(path.read_text(encoding="utf-8"))


def fields(obj, keys):
    require(isinstance(obj, dict), "Expected an object")
    for k in keys.split():
        require(isinstance(obj.get(k), str) and obj[k].strip(), "Missing or empty text field " + k)


def validate(doc, root=None):
    fields(doc, "project revision scope limitations checks")
    require(type(doc.get("version")) is int and doc["version"] == 1, "Expected version 1")
    revision = doc["revision"]
    require(revision == "working-tree" or SHA.fullmatch(revision), "Use working-tree or a full Git SHA")
    if root and revision != "working-tree":
        require(commit(root, "HEAD") == revision, "Report revision does not match HEAD")
    require(isinstance(doc.get("findings"), list), "Expected findings list")
    features = doc.get("features")
    require(isinstance(features, list) and all(isinstance(f, str) and f.strip() for f in features),
            "Expected features list of short descriptions")
    seen, sizes = set(), {}
    for item in doc["findings"]:
        fields(item, "id title priority difficulty confidence problem impact fix acceptance")
        key = item["id"]
        require(ID.fullmatch(key) and key not in seen, "Invalid or duplicate finding ID")
        seen.add(key)
        require(item["priority"] in PRIORITY and item["difficulty"] in EFFORT, key + " invalid ranking")
        require(type(item.get("value")) is int and 1 <= item["value"] <= 5, key + " value must be 1–5")
        require(item["confidence"] in ("observed", "supported", "hypothesis"), key + " invalid confidence")
        if item["confidence"] == "hypothesis":
            require(item["priority"] != "Now", "Unconfirmed work cannot be Now")
        if item["confidence"] == "observed":
            fields(item, "observation")
        for k in ("model", "observation"):
            if k in item:
                fields(item, k)
        require(isinstance(item.get("evidence"), list) and item["evidence"], key + " needs evidence")
        for ev in item["evidence"]:
            fields(ev, "path note")
            name, line = ev["path"], ev.get("line")
            require(allowed(name), "Excluded or unsafe evidence path")
            require(type(line) is int and line > 0, "Line must be a positive integer")
            if root:
                if name not in sizes:
                    sizes[name] = len(read_source(root, name, revision))
                require(line <= sizes[name], key + " cites a line past end of file")
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ["inventory", "check", "render"]:
        p = commands.add_parser(action)
        p.add_argument("--repo", type=Path, required=True, help="Target project directory")
        if action == "inventory":
            p.add_argument("--base", help="Compare this local commit with HEAD")
            p.add_argument("--limit", type=int, default=200)
        else:
            p.add_argument("report", type=Path)
        if action == "render":
            p.add_argument("--out", type=Path, required=True, help="New report directory outside target")
            p.add_argument("--previous", type=Path, help="Previous version 1 JSON for the same project")
    args = parser.parse_args()
    root = args.repo.resolve(strict=True)
    require(root.is_dir(), "Expected a project directory")
    if args.action == "inventory":
        require(1 <= args.limit <= 100000, "Use a limit between 1 and 100000")
        print(json.dumps(inventory(root, args.base, args.limit), indent=2))
        return
    doc = validate(read_json(args.report), root)
    if args.action == "check":
        print("Validated format and local citations for", len(doc["findings"]), "findings.")
        return
    previous = validate(read_json(args.previous)) if args.previous else None
    require(not previous or previous["project"] == doc["project"], "Different projects cannot be compared")
    out = args.out.resolve()
    require(out != root and root not in out.parents, "Use a fresh directory outside the reviewed project")
    require(not args.out.is_symlink() and not out.exists(), "Output already exists. Choose a fresh directory.")
    files = render(doc, previous)
    out.mkdir(parents=True, exist_ok=False)
    for name, content in files.items():
        with (out / name).open("x", encoding="utf-8") as dest:
            dest.write(content)
    print("Wrote", len(files), "files to", out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print("Scout:", exc, file=sys.stderr)
        raise SystemExit(2)
