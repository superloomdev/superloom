#!/usr/bin/env python3
"""Workspace setup: the empty layout of __dev__/ and the workspace hook file (docs/dev/org-structure.md - Agent Folders).

Usage (Cwd anywhere):
  python3 setup-workspace.py
  python3 setup-workspace.py selftest

Creates what does not exist, and prints each path that it made:
- Each folder of the layout block of docs/dev/org-structure.md that has a fixed name.
- __dev__/secrets.json as `{}` with mode 600.
- .devin/hooks.v1.json at the workspace root: the generic hook (hook.py of this folder) for
  SessionStart, PostCompaction and Stop, then the groups of each codebase-*/.devin/hooks/hooks.json
  (the project hooks). A project hook file has the shape of hooks.v1.json. The token `{repo}` in
  its commands becomes the absolute path of that repository.
It never overwrites a file that it did not write. A hook file is written by this script when each
of its commands names a file below `<workspace>/codebase-*/.devin/`. Another hook file is kept,
with a KEPT line and exit 1. A changed hook file of this script is written again (UPDATED).
Exit: 0, or 1 when a file was kept.
"""

# ---- Imports ----

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BLOCK = re.compile(r"<!-- dev-layout:start -->\s*```[^\n]*\n(.*?)```\s*<!-- dev-layout:end -->", re.S)
EVENTS = ("SessionStart", "PostCompaction", "Stop")


# ---- Public API ----


def set_up(root, doc):
    """Makes what is missing. Returns (printed lines, exit code)."""

    # Make each folder of the layout that has a fixed name
    lines = []
    for folder in list_fixed_folders(doc):
        path = os.path.join(root, "__dev__", folder)
        if not os.path.isdir(path):
            os.makedirs(path)
            lines.append("MADE __dev__/" + folder)

    # Make an empty secrets file that only the owner can read
    secrets = os.path.join(root, "__dev__", "secrets.json")
    if not os.path.exists(secrets):
        descriptor = os.open(secrets, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write("{}\n")
        lines.append("MADE __dev__/secrets.json")

    # Build the hook file and compare it with the file on disk
    path = os.path.join(root, ".devin", "hooks.v1.json")
    text = json.dumps(build_hooks(root), indent=2) + "\n"
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write(path, text)
        lines.append("MADE .devin/hooks.v1.json")
        return lines, 0
    old = open(path, encoding="utf-8").read()
    if old == text:
        return lines, 0

    # Keep a hook file that another hand wrote
    if not is_ours(root, old):
        lines.append("KEPT .devin/hooks.v1.json (not written by this script; move it away, then run again)")
        return lines, 1

    # Write a changed hook file of this script again
    write(path, text)
    lines.append("UPDATED .devin/hooks.v1.json")
    return lines, 0


def run_selftest():
    """Proves the first setup, a silent second run, and that a file of another hand is kept."""

    # Build a throwaway workspace with this script, the real layout block and one project hook
    here = os.path.dirname(os.path.abspath(__file__))
    root = tempfile.mkdtemp(prefix="setup-selftest-")
    planning = os.path.join(root, "codebase-superloom", ".devin", "planning")
    docs = os.path.join(root, "codebase-superloom", "docs", "dev")
    project = os.path.join(root, "codebase-p", ".devin", "hooks")
    for folder in (planning, docs, project, os.path.join(root, "__dev__")):
        os.makedirs(folder)
    shutil.copy(os.path.abspath(__file__), planning)
    shutil.copy(os.path.join(here, "..", "..", "docs", "dev", "org-structure.md"), docs)
    write(os.path.join(project, "hooks.json"), json.dumps({"PreToolUse": [{"matcher": "exec", "hooks": [
        {"type": "command", "command": "python3 {repo}/.devin/hooks/guard.py", "timeout": 10}]}]}))
    script = [sys.executable, os.path.join(planning, os.path.basename(__file__))]
    hooks = os.path.join(root, ".devin", "hooks.v1.json")
    failures = []

    # Expect the first run to make the layout, the secrets file and the hook file
    first = subprocess.run(script, capture_output=True, text=True)
    made = first.stdout.split("\n")
    for want in ("MADE __dev__/plans/", "MADE __dev__/execution/", "MADE __dev__/_to-delete/",
                 "MADE __dev__/secrets.json", "MADE .devin/hooks.v1.json"):
        if want not in made:
            failures.append("first run did not print " + want)
    if oct(os.stat(os.path.join(root, "__dev__", "secrets.json")).st_mode & 0o777) != "0o600":
        failures.append("secrets.json mode is not 600")
    data = json.load(open(hooks, encoding="utf-8"))
    guard = data.get("PreToolUse", [{}])[0].get("hooks", [{}])[0].get("command", "")
    if sorted(data) != sorted(EVENTS + ("PreToolUse",)) or guard != f"python3 {root}/codebase-p/.devin/hooks/guard.py":
        failures.append("wrong hook file: " + json.dumps(data)[:80])

    # Expect a second run to make nothing and keep a planted secret
    write(os.path.join(root, "__dev__", "secrets.json"), '{"a": "b"}\n')
    second = subprocess.run(script, capture_output=True, text=True)
    if second.stdout.strip() or open(os.path.join(root, "__dev__", "secrets.json")).read() != '{"a": "b"}\n':
        failures.append("second run changed something: " + second.stdout.strip()[:60])

    # Plant a hook file of another hand and expect it to be kept
    foreign = '{"Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "python3 /x/old-hook.py Stop"}]}]}\n'
    write(hooks, foreign)
    third = subprocess.run(script, capture_output=True, text=True)
    if third.returncode != 1 or "KEPT" not in third.stdout or open(hooks).read() != foreign:
        failures.append("foreign hook file not kept")

    # Report and clean up
    shutil.rmtree(root)
    print("SELFTEST: PASS" if not failures else "SELFTEST: FAIL " + "; ".join(failures))
    return 0 if not failures else 1


# ---- Private helpers ----


def find_root():
    # The first folder above this script that holds __dev__/
    folder = os.path.dirname(os.path.abspath(__file__))
    while folder != os.path.dirname(folder):
        if os.path.isdir(os.path.join(folder, "__dev__")):
            return folder
        folder = os.path.dirname(folder)
    raise SystemExit("setup-workspace: no folder above this script holds __dev__/")


def list_fixed_folders(doc):
    # Each folder path of the layout block whose names are all fixed, parents first
    match = BLOCK.search(open(doc, encoding="utf-8").read())
    if match is None:
        raise SystemExit("setup-workspace: no dev-layout block in " + doc)
    folders, stack = [], []
    for raw in match.group(1).split("\n"):
        if not raw.strip():
            continue
        depth = (len(raw) - len(raw.lstrip(" "))) // 2
        if depth == 0:
            continue
        stack = stack[:depth - 1] + [raw.strip()]
        path = "".join(stack)
        if path.endswith("/") and not re.search(r"NNNN|<|\*", path):
            folders.append(path)
    return folders


def build_hooks(root):
    # The generic hook for its three events, then the groups of each project hook file
    hook = os.path.join(root, "codebase-superloom", ".devin", "planning", "hook.py")
    data = {event: [{"matcher": "", "hooks": [{"type": "command", "command": f"python3 {hook} {event}", "timeout": 10}]}]
            for event in EVENTS}
    for path in sorted(glob.glob(os.path.join(root, "codebase-*", ".devin", "hooks", "hooks.json"))):
        repo = os.path.dirname(os.path.dirname(os.path.dirname(path)))
        project = json.loads(open(path, encoding="utf-8").read().replace("{repo}", repo))
        for event, groups in project.items():
            data.setdefault(event, []).extend(groups)
    return data


def is_ours(root, text):
    # A hook file of this script: each command names a file below <workspace>/codebase-*/.devin/
    try:
        data = json.loads(text)
    except ValueError:
        return False
    commands = [h.get("command", "") for groups in data.values() for g in groups for h in g.get("hooks", [])]
    mine = re.compile(re.escape(root) + r"/codebase-[^/ ]+/\.devin/")
    return bool(commands) and all(mine.search(c) for c in commands)


def write(path, text):
    # Write one file
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Set up the workspace of this script
    doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "dev", "org-structure.md")
    lines, code = set_up(find_root(), doc)
    if lines:
        print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
