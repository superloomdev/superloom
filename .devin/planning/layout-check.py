#!/usr/bin/env python3
"""Layout check of __dev__/ (docs/dev/planning.md - The Workspace Layout).

Usage (Cwd anywhere):
  python3 layout-check.py
  python3 layout-check.py selftest

Reads the permitted layout from the block between `<!-- dev-layout:start -->` and
`<!-- dev-layout:end -->` of docs/dev/org-structure.md in the repository that holds this script.
The block is a fenced tree, two spaces for each level. In a name, `NNNN` is four digits,
`<...>` is any name and `*` is any text. Reads the exceptions from the `## Layout exceptions`
section of __dev__/TRACKER.md: the first code span of each line is a path below __dev__/.

Prints:
- NOT-PERMITTED <path>: an entry of __dev__/ or of __dev__/plans/ that the block and the exceptions do not permit.
- TO-DELETE <file>:<line>: <text>: a line that names a real path inside _to-delete/ (a digit follows
  `_to-delete/`, the dated folder). Read: the tracked files of each repository, the files of
  __dev__/plans/, and the Markdown files of the __dev__/ root. A file below an exception path is not read.
  secrets.json and the .env files are never read.
- NO-TRACKER when __dev__/TRACKER.md does not exist.
Then `LAYOUT: PASS` or `LAYOUT: FAIL`. Exit 0 or 1. It edits nothing.
"""

# ---- Imports ----

import os
import re
import shutil
import subprocess
import sys
import tempfile

BLOCK = re.compile(r"<!-- dev-layout:start -->\s*```[^\n]*\n(.*?)```\s*<!-- dev-layout:end -->", re.S)
HIT = re.compile(r"_to-delete/[0-9]")
IGNORED = {".DS_Store"}


# ---- Public API ----


def check_layout(root, doc):
    """Returns the printed lines, the verdict line last."""

    # Read the permitted tree and the exceptions
    lines = []
    tree = read_tree(doc)
    exceptions = read_exceptions(root)
    if exceptions is None:
        lines.append("NO-TRACKER __dev__/TRACKER.md")
        exceptions = []

    # Judge each entry of the root and of plans/
    dev = os.path.join(root, "__dev__")
    for folder, allowed in (("", tree.get("", [])), ("plans/", tree.get("plans/", []))):
        path = os.path.join(dev, folder)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            entry = folder + name + ("/" if os.path.isdir(os.path.join(path, name)) else "")
            if name in IGNORED or any(matches(p, name, entry.endswith("/")) for p in allowed):
                continue
            if any(covers(e, entry) for e in exceptions):
                continue
            lines.append("NOT-PERMITTED __dev__/" + entry)

    # Find each line that names a real path inside _to-delete/
    for file, number, text in list_hits(root, exceptions):
        lines.append(f"TO-DELETE {file}:{number}: {text.strip()[:120]}")

    # Give the verdict
    lines.append("LAYOUT: PASS" if not lines else "LAYOUT: FAIL")
    return lines


def run_selftest():
    """Proves a pass on the permitted layout, then a failure for each planted violation."""

    # Build a throwaway workspace from the real layout block
    here = os.path.dirname(os.path.abspath(__file__))
    doc = os.path.join(here, "..", "..", "docs", "dev", "org-structure.md")
    root = tempfile.mkdtemp(prefix="layout-check-selftest-")
    dev = os.path.join(root, "__dev__")
    tree = read_tree(doc)
    for folder, names in tree.items():
        for name in names:
            concrete = name.replace("NNNN", "0007").replace("*", "dev")
            concrete = re.sub(r"<[^>]*>", "probe", concrete)
            target = os.path.join(dev, folder, concrete)
            if concrete.endswith("/"):
                os.makedirs(target, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(target), exist_ok=True)
                write(target, "x\n")
    write(os.path.join(dev, "TRACKER.md"), "Last plan number: 0007\n\n## Layout exceptions\n\n")
    repo = os.path.join(root, "codebase-a")
    os.makedirs(repo)
    write(os.path.join(repo, "rules.md"), "Move it to `_to-delete/<today>/`. The folder `_to-delete/` is volatile.\n")
    subprocess.run(["git", "init", "-q", repo], check=True)
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
    failures = []

    # Expect a pass on the permitted layout, the folder name and the placeholder included
    expect(failures, "permitted", check_layout(root, doc), [], "LAYOUT: PASS")

    # Plant a stray file at the root, then permit it by an exception
    write(os.path.join(dev, "temp.md"), "x\n")
    expect(failures, "stray", check_layout(root, doc), ["NOT-PERMITTED __dev__/temp.md"], "LAYOUT: FAIL")
    write(os.path.join(dev, "TRACKER.md"), "Last plan number: 0007\n\n## Layout exceptions\n\n| `temp.md` | 0008 | probe |\n")
    expect(failures, "exception", check_layout(root, doc), [], "LAYOUT: PASS")

    # Plant a stray folder in plans/
    os.makedirs(os.path.join(dev, "plans", "old"))
    expect(failures, "plans", check_layout(root, doc), ["NOT-PERMITTED __dev__/plans/old/"], "LAYOUT: FAIL")
    os.rmdir(os.path.join(dev, "plans", "old"))

    # Build the planted path in two parts, so that this file does not name a path inside _to-delete/
    planted = "_to-delete" + "/2026-12-14"

    # Plant a real path inside _to-delete/ in a tracked file and in a plan
    write(os.path.join(repo, "rules.md"), f"See `{planted}/old/`.\n")
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
    write(os.path.join(dev, "plans", "0007-probe.md"), f"Moved to {planted}/x.\n")
    expect(failures, "to-delete", check_layout(root, doc),
           [f"TO-DELETE codebase-a/rules.md:1: See `{planted}/old/`.",
            f"TO-DELETE __dev__/plans/0007-probe.md:1: Moved to {planted}/x."], "LAYOUT: FAIL")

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
    raise SystemExit("layout-check: no folder above this script holds __dev__/")


def read_tree(doc):
    # The permitted names of each folder of the block, keyed by the folder path below __dev__/
    match = BLOCK.search(open(doc, encoding="utf-8").read())
    if match is None:
        raise SystemExit("layout-check: no dev-layout block in " + doc)
    tree, stack = {}, []
    for raw in match.group(1).split("\n"):
        if not raw.strip():
            continue
        depth = (len(raw) - len(raw.lstrip(" "))) // 2
        name = raw.strip()

        # The first line is __dev__/ itself
        if depth == 0:
            continue

        # Keep the folder path of this level and record the name under its parent
        stack = stack[:depth - 1]
        tree.setdefault("".join(stack), []).append(name)
        stack.append(name)
    return tree


def read_exceptions(root):
    # The first code span of each line of ## Layout exceptions, or None without a tracker
    path = os.path.join(root, "__dev__", "TRACKER.md")
    if not os.path.isfile(path):
        return None
    match = re.search(r"^## Layout exceptions[^\n]*\n(.*?)(?=^## |\Z)", open(path, encoding="utf-8").read(), re.M | re.S)
    spans = [re.search(r"`([^`]+)`", line) for line in (match.group(1).split("\n") if match else [])]
    return [s.group(1).removeprefix("__dev__/") for s in spans if s]


def matches(pattern, name, is_folder):
    # A name of the block matches an entry when the kinds agree and the pattern fits
    if pattern.endswith("/") != is_folder:
        return False
    text = re.escape(pattern.rstrip("/")).replace("NNNN", r"\d{4}").replace(r"\*", ".*")
    text = re.sub(r"<[^>]*>", "[^/]+", text.replace(r"\<", "<").replace(r"\>", ">"))
    return re.fullmatch(text, name) is not None


def covers(exception, entry):
    # An exception permits the entry it names, and each folder on its path
    exception = exception.rstrip("/")
    entry = entry.rstrip("/")
    return exception == entry or exception.startswith(entry + "/") or entry.startswith(exception + "/")


def list_hits(root, exceptions):
    # Each (file, line number, text) that names a real path inside _to-delete/
    hits = []

    # The tracked files of each repository
    for repo in sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d, ".git"))):
        result = subprocess.run(["git", "-C", os.path.join(root, repo), "grep", "-n", "-I", "-E", HIT.pattern],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        for line in filter(None, result.stdout.split("\n")):
            file, number, text = line.split(":", 2)
            hits.append((repo + "/" + file, number, text))

    # The plan files and the Markdown files of the root, minus each file below an exception
    dev = os.path.join(root, "__dev__")
    files = [os.path.join(dev, n) for n in sorted(os.listdir(dev)) if n.endswith(".md")]
    for folder, _, names in sorted(os.walk(os.path.join(dev, "plans"))):
        files += [os.path.join(folder, n) for n in sorted(names)]
    for path in files:
        relative = os.path.relpath(path, dev)
        if not os.path.isfile(path) or any(covers(e, relative) and len(e.rstrip("/")) <= len(relative) for e in exceptions):
            continue
        for number, text in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            if HIT.search(text):
                hits.append(("__dev__/" + relative, str(number), text))
    return hits


def write(path, text):
    # Write a planted file of the self-test
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def expect(failures, name, lines, findings, verdict):
    # Compare the printed lines with the exact findings and verdict
    if lines != findings + [verdict]:
        failures.append(f"{name}: {lines}")


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Run the check against the docs of this repository
    doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "dev", "org-structure.md")
    lines = check_layout(find_root(), doc)
    print("\n".join(lines))
    return 0 if lines[-1] == "LAYOUT: PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
