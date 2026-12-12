#!/usr/bin/env python3
"""Status line of a running plan (docs/dev/planning.md - The status line).

Usage (Cwd anywhere):
  python3 status.py <plan> <unit> "<activity>"
  python3 status.py selftest

Reads the `## Steps` section of `__dev__/plans/<plan>-*.md`. Each unit is a line
`- [ ] U<n> ...` (open) or `- [x] U<n> ...` (closed). Prints
`[NNNN U<n>] units <closed>/<all> | <activity>`.
Exit: 0 on success, 2 when the plan file, its steps or the named unit is missing.
"""

# ---- Imports ----

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

UNIT_LINE = re.compile(r"^- \[([ x])\] (U\d+[a-z]?)\b", re.M)


# ---- Public API ----


def make_status(root, plan, unit, activity):
    """Returns the status line, or raises ValueError with the reason."""

    # Read the steps of the plan
    steps = read_steps(root, plan)

    # Refuse a unit that the steps do not name
    units = UNIT_LINE.findall(steps)
    if unit not in [code for _, code in units]:
        raise ValueError(f"unit {unit} is not a line of the ## Steps of plan {plan}")

    # Count the closed units and build the line
    closed = sum(1 for mark, _ in units if mark == "x")
    return f"[{plan} {unit}] units {closed}/{len(units)} | {activity}"


def run_selftest():
    """Proves the count on a planted plan, and the refusal of a unit that is not in its steps."""

    # Build a throwaway workspace with one plan of three units, one closed
    root = tempfile.mkdtemp(prefix="status-selftest-")
    os.makedirs(os.path.join(root, "__dev__", "plans"))
    with open(os.path.join(root, "__dev__", "plans", "0007-probe.md"), "w", encoding="utf-8") as handle:
        handle.write("# Plan 0007\n\n## Steps\n\n- [x] U1 Rules - a\n- [ ] U2 Tools - b\n- [ ] U3n Notes - c\n\n"
                     "## Completion Checklist\n\n- [ ] U9 not a step\n")
    failures = []

    # Expect the exact line for an open unit
    try:
        line = make_status(root, "0007", "U2", "x")
        if line != "[0007 U2] units 1/3 | x":
            failures.append("wrong line " + line)
    except ValueError as error:
        failures.append(str(error))

    # Expect a refusal for a unit that is only in another section
    try:
        make_status(root, "0007", "U9", "x")
        failures.append("U9 accepted")
    except ValueError:
        pass

    # Expect the command line form to print the same line
    script = os.path.abspath(__file__)
    copy = os.path.join(root, "codebase-superloom", ".devin", "planning")
    os.makedirs(copy)
    shutil.copy(script, copy)
    result = subprocess.run([sys.executable, os.path.join(copy, os.path.basename(script)), "0007", "U3n", "a b"],
                            capture_output=True, text=True)
    if result.stdout.strip() != "[0007 U3n] units 1/3 | a b":
        failures.append("command printed " + repr(result.stdout.strip()))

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
    raise SystemExit("status: no folder above this script holds __dev__/")


def read_steps(root, plan):
    # The text of the ## Steps section of the one plan file with this number
    files = glob.glob(os.path.join(root, "__dev__", "plans", plan + "-*.md"))
    if len(files) != 1:
        raise ValueError(f"{len(files)} plan files for {plan} in __dev__/plans/ (one wanted)")
    text = open(files[0], encoding="utf-8").read()
    match = re.search(r"^## Steps[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if match is None:
        raise ValueError(f"plan {plan} has no ## Steps section")
    return match.group(1)


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Print the usage for a short argument list
    if len(argv) < 2:
        print(__doc__)
        return 2

    # Print the line, or the reason it cannot be made
    try:
        print(make_status(find_root(), argv[0], argv[1], " ".join(argv[2:]) or "Execution"))
    except ValueError as error:
        print("status: " + str(error))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
