#!/usr/bin/env python3
"""The shape of now.md of a running plan (docs/dev/planning.md - The Execution Folder of a Plan).

Usage (Cwd anywhere):
  python3 now-check.py <plan>
  python3 now-check.py selftest

Checks `__dev__/execution/<plan>/now.md`: 5 KB at most; one `## Start`, one `## State`, one `## Open`
and no other `## ` heading; a line `**Unit to do: U<n> ...` that names an open line of the `## Steps`
of the plan file (or `**Unit to do: none` when each step is closed); each `- ` entry of `## Open`
ends with `Owner: U<n>.`. It reads and never edits.
Prints `NOW-CHECK: PASS <bytes> bytes, unit <U>` or `NOW-CHECK: FAIL <reasons>`. Exit 0 or 1.
"""

# ---- Imports ----

import glob
import os
import re
import shutil
import sys
import tempfile

LIMIT = 5120
HEADING = re.compile(r"^## (Start|State|Open)( \(.*\))?$")
UNIT = re.compile(r"^\*\*Unit to do: (U\d+[a-z]?|none)\b", re.M)
OWNER = re.compile(r"Owner: U\d+[a-z]?\.$")


# ---- Public API ----


def check_now(root, plan):
    """Returns (reasons, size, unit). An empty reason list is a pass."""

    # Read the state file and the plan
    reasons = []
    path = os.path.join(root, "__dev__", "execution", plan, "now.md")
    if not os.path.isfile(path):
        return [f"no __dev__/execution/{plan}/now.md"], 0, "?"
    raw = open(path, "rb").read()
    text = raw.decode("utf-8")
    steps = read_steps(root, plan)

    # Check the size
    if len(raw) > LIMIT:
        reasons.append(f"size {len(raw)} over {LIMIT}")

    # Check the three headings, each one time, and no other
    heads = [line for line in text.split("\n") if line.startswith("## ")]
    for want in ("Start", "State", "Open"):
        count = sum(1 for h in heads if HEADING.match(h) and HEADING.match(h).group(1) == want)
        if count != 1:
            reasons.append(f'{count} headings "## {want}" (one wanted)')
    for head in heads:
        if not HEADING.match(head):
            reasons.append("heading not of now.md: " + head[:40])

    # Check that the named unit is open in the steps
    match = UNIT.search(text)
    unit = match.group(1) if match else "?"
    if match is None:
        reasons.append('no "**Unit to do:" line')
    elif steps is None:
        reasons.append(f"plan {plan} has no single plan file with a ## Steps section")
    elif unit == "none" and re.search(r"^- \[ \] U\d", steps, re.M):
        reasons.append("unit none, but a step is open")
    elif unit != "none" and not re.search(r"^- \[ \] " + unit + r"\b", steps, re.M):
        reasons.append(f"{unit} is not an open line of the ## Steps of the plan")

    # Check that each open entry names its owner
    for entry in list_open_entries(text):
        if not OWNER.search(entry):
            reasons.append("Open entry without its owner: " + entry[:50])
    return reasons, len(raw), unit


def run_selftest():
    """Proves a pass on a planted good file, then a failure for each planted violation."""

    # Build a throwaway workspace with a plan and a good now.md
    root = tempfile.mkdtemp(prefix="now-check-selftest-")
    os.makedirs(os.path.join(root, "__dev__", "plans"))
    os.makedirs(os.path.join(root, "__dev__", "execution", "0007"))
    with open(os.path.join(root, "__dev__", "plans", "0007-probe.md"), "w", encoding="utf-8") as handle:
        handle.write("# Plan 0007\n\n## Steps\n\n- [x] U1 Rules - a\n- [ ] U2 Tools - b\n")
    good = ("# now\n\n**Unit to do: U2 Tools.** Run R2.\n\n## Start\n\n- a\n\n## State\n\n- b\n\n"
            "## Open (each entry names the unit that closes it)\n\n- The gate waits. Owner: U2.\n")
    plants = {
        "good": good,
        "size": good + "x" * LIMIT,
        "two states": good.replace("## Open", "## State\n\n## Open"),
        "other heading": good + "\n## Carry\n",
        "closed unit": good.replace("U2 Tools", "U1 Rules"),
        "no owner": good + "- An entry with no owner.\n",
    }
    failures = []

    # Judge each planted file
    for name, text in plants.items():
        with open(os.path.join(root, "__dev__", "execution", "0007", "now.md"), "w", encoding="utf-8") as handle:
            handle.write(text)
        reasons, _, _ = check_now(root, "0007")
        if (name == "good") == bool(reasons):
            failures.append(f"{name}: {reasons or 'passed'}")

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
    raise SystemExit("now-check: no folder above this script holds __dev__/")


def read_steps(root, plan):
    # The ## Steps text of the one plan file with this number, or None
    files = glob.glob(os.path.join(root, "__dev__", "plans", plan + "-*.md"))
    if len(files) != 1:
        return None
    text = open(files[0], encoding="utf-8").read()
    match = re.search(r"^## Steps[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else None


def list_open_entries(text):
    # Each "- " entry of the ## Open section, its continuation lines joined
    match = re.search(r"^## Open[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if match is None:
        return []
    entries = re.split(r"\n(?=- )", "\n" + match.group(1))
    return [" ".join(e.split()) for e in entries if e.strip().startswith("- ")]


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Print the usage without a plan
    if not argv:
        print(__doc__)
        return 2

    # Check the file and print the verdict
    reasons, size, unit = check_now(find_root(), argv[0])
    print(f"NOW-CHECK: PASS {size} bytes, unit {unit}" if not reasons else "NOW-CHECK: FAIL " + "; ".join(reasons))
    return 0 if not reasons else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
