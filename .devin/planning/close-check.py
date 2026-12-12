#!/usr/bin/env python3
"""Close check of a unit: the last command of the unit, after its last commit and push.

Usage (Cwd anywhere):
  python3 close-check.py <plan> [--owner-action]
  python3 close-check.py selftest

Proves the state that is actually pushed (docs/dev/planning.md - Units). It edits nothing.
- Each repository that the `Touches` line of the plan header names (`codebase-...`) is clean,
  has an upstream, and has no commit that is not pushed.
- `now-check.py <plan>` passes.
- `__dev__/execution/<plan>/escalations.md` has no line `**Status:** OPEN`. With `--owner-action`
  (a unit that ends with OWNER ACTION and states the entries) an open entry is counted, not failed.
- `__dev__/execution/<plan>/tools/close-extra.sh` exits 0 when it exists.
Prints REPO / NOW / ESCALATIONS / EXTRA lines, then `CLOSE-CHECK: PASS <plan> <repo>=<sha> ...`
or `CLOSE-CHECK: FAIL <reasons>`. Exit 0 or 1.
"""

# ---- Imports ----

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

TOUCHES = re.compile(r"^> \*\*Touches:\*\*(.*)$", re.M)
REPO = re.compile(r"\bcodebase-[A-Za-z0-9-]+")
OPEN = re.compile(r"^\*\*Status:\*\* OPEN\b", re.M)


# ---- Public API ----


def check_close(root, plan, owner_action):
    """Prints each check line and returns (reasons, shas)."""

    # Read the repositories that the plan touches
    reasons, shas = [], []
    repos = read_touches(root, plan)
    if repos is None:
        return [f"plan {plan}: no single plan file with a Touches line"], shas

    # Check each repository: clean, with an upstream, nothing unpushed
    for repo in repos:
        path = os.path.join(root, repo)
        branch = git(path, "rev-parse", "--abbrev-ref", "HEAD")
        sha = git(path, "rev-parse", "--short", "HEAD")
        dirty = len([line for line in git(path, "status", "--porcelain").split("\n") if line])
        ahead = git(path, "rev-list", "--count", "@{u}..HEAD") or "no-upstream"
        print(f"REPO  {repo} {branch} {sha} dirty={dirty} unpushed={ahead}")
        if dirty or ahead != "0":
            reasons.append("repo:" + repo)
        shas.append(f"{repo}={sha}")

    # Check the shape of now.md with its own script
    now = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "now-check.py"), plan],
                         capture_output=True, text=True)
    print("NOW   " + now.stdout.strip())
    if now.returncode != 0:
        reasons.append("now")

    # Check that no escalation is open
    path = os.path.join(root, "__dev__", "execution", plan, "escalations.md")
    opened = len(OPEN.findall(open(path, encoding="utf-8").read())) if os.path.isfile(path) else 0
    print(f"ESCALATIONS open={opened}" + (" (OWNER ACTION)" if owner_action and opened else ""))
    if opened and not owner_action:
        reasons.append("escalations")

    # Run the extra check of the plan when it has one
    extra = os.path.join(root, "__dev__", "execution", plan, "tools", "close-extra.sh")
    if os.path.isfile(extra):
        code = subprocess.run(["bash", extra], cwd=root).returncode
        print(f"EXTRA exit {code}")
        if code != 0:
            reasons.append("extra")
    return reasons, shas


def run_selftest():
    """Proves a pass on a clean planted workspace, then a failure for each planted violation."""

    # Build a throwaway workspace: a plan, a good now.md, a repository with a pushed upstream
    root = tempfile.mkdtemp(prefix="close-check-selftest-")
    planning = os.path.join(root, "codebase-a", ".devin", "planning")
    remote = os.path.join(root, "remote.git")
    execution = os.path.join(root, "__dev__", "execution", "0007")
    os.makedirs(planning)
    os.makedirs(os.path.join(root, "__dev__", "plans"))
    os.makedirs(execution)
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ("close-check.py", "now-check.py"):
        shutil.copy(os.path.join(here, name), planning)
    write(os.path.join(root, "__dev__", "plans", "0007-probe.md"),
          "# Plan 0007\n\n> **Touches:** `codebase-a` (docs), `__dev__/`\n\n## Steps\n\n- [x] U1 A - a\n- [ ] U2 B - b\n")
    write(os.path.join(execution, "now.md"), "**Unit to do: U2 B.**\n\n## Start\n\n## State\n\n## Open\n\nNo entry.\n")
    write(os.path.join(execution, "escalations.md"), "# Escalations\n\n    **Status:** OPEN | RESOLVED <date>\n\n## Entries\n\nNone.\n")
    repo = os.path.join(root, "codebase-a")
    subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
    for command in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "a"],
                    ["remote", "add", "origin", remote], ["push", "-q", "-u", "origin", "main"]):
        subprocess.run(["git", "-C", repo] + command, check=True, capture_output=True)
    script = [sys.executable, os.path.join(planning, "close-check.py"), "0007"]
    failures = []

    # Expect a pass on the clean workspace
    expect(failures, "clean", script, "CLOSE-CHECK: PASS 0007 codebase-a=")

    # Plant a file that is not committed
    write(os.path.join(repo, "stray.txt"), "x\n")
    expect(failures, "dirty", script, "CLOSE-CHECK: FAIL repo:codebase-a")
    os.remove(os.path.join(repo, "stray.txt"))

    # Plant a commit that is not pushed
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "b"], check=True)
    expect(failures, "unpushed", script, "CLOSE-CHECK: FAIL repo:codebase-a")
    subprocess.run(["git", "-C", repo, "push", "-q"], check=True, capture_output=True)

    # Plant an open escalation, then state it with --owner-action
    write(os.path.join(execution, "escalations.md"), "## 2026-12-12 U2 x\n**Status:** OPEN\n")
    expect(failures, "open escalation", script, "CLOSE-CHECK: FAIL escalations")
    expect(failures, "owner action", script + ["--owner-action"], "CLOSE-CHECK: PASS 0007")
    write(os.path.join(execution, "escalations.md"), "## Entries\n\nNone.\n")

    # Plant a now.md that names a closed unit
    write(os.path.join(execution, "now.md"), "**Unit to do: U1 A.**\n\n## Start\n\n## State\n\n## Open\n")
    expect(failures, "now", script, "CLOSE-CHECK: FAIL now")
    write(os.path.join(execution, "now.md"), "**Unit to do: U2 B.**\n\n## Start\n\n## State\n\n## Open\n")

    # Plant an extra check that fails
    os.makedirs(os.path.join(execution, "tools"))
    write(os.path.join(execution, "tools", "close-extra.sh"), "exit 3\n")
    expect(failures, "extra", script, "CLOSE-CHECK: FAIL extra")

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
    raise SystemExit("close-check: no folder above this script holds __dev__/")


def read_touches(root, plan):
    # The codebase-* names of the Touches line of the one plan file with this number, or None
    files = glob.glob(os.path.join(root, "__dev__", "plans", plan + "-*.md"))
    if len(files) != 1:
        return None
    match = TOUCHES.search(open(files[0], encoding="utf-8").read())
    if match is None:
        return None
    return list(dict.fromkeys(REPO.findall(match.group(1))))


def git(path, *args):
    # The trimmed output of one git command, or "" when it fails
    result = subprocess.run(["git", "-C", path] + list(args), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return result.stdout.strip() if result.returncode == 0 else ""


def write(path, text):
    # Write a planted file of the self-test
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def expect(failures, name, command, start):
    # Run the copied script and compare its last line with the expected start
    result = subprocess.run(command, capture_output=True, text=True)
    last = result.stdout.strip().split("\n")[-1]
    if not last.startswith(start):
        failures.append(f"{name}: {last}")


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Print the usage without a plan
    if not argv:
        print(__doc__)
        return 2

    # Run the checks and print the verdict
    plan = argv[0]
    reasons, shas = check_close(find_root(), plan, "--owner-action" in argv)
    print(f"CLOSE-CHECK: PASS {plan} " + " ".join(shas) if not reasons else "CLOSE-CHECK: FAIL " + " ".join(reasons))
    return 0 if not reasons else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
