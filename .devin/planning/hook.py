#!/usr/bin/env python3
"""SUPERLOOM HOOK: the generic hook of the planning system (docs/ai/agent-configuration.md - Hooks and Command Guards).

Usage: the workspace hook file runs `python3 hook.py <Event>` with the event data on stdin.
  python3 hook.py selftest

Active only when __dev__/execution/ holds a folder with a now.md (a running plan). Otherwise silent.
- SessionStart, PostCompaction: adds the read order of the planning system and the roles to the context.
- Stop: blocks the first end of a turn one time with the stop test. A second end in a row
  (stop_hook_active) passes, so it cannot loop. This is a routine check, not an error.
Each message starts with the words SUPERLOOM HOOK. The hook has no command guard: a command
guard is a rule of one project, and its hook lives in the repository of that project.
"""

# ---- Imports ----

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

LABEL = "SUPERLOOM HOOK"
TOOLS = "codebase-superloom/.devin/planning"


# ---- Public API ----


def make_context(plans):
    """The session-start message for the running plans."""

    # Name each running plan and the unit that its now.md names
    running = ", ".join(f"{plan} (unit to do: {unit})" for plan, unit in plans)

    # Return the read order and the roles
    return (
        f"{LABEL} - session start (this project's own hook). Running plans: {running}. "
        "Read order (docs/dev/planning.md - Sessions): 1. __dev__/TRACKER.md. "
        "2. __dev__/execution/NNNN/now.md of the plan that the owner names. "
        "3. The last two lines of __dev__/execution/NNNN/progress.md. "
        "4. Only the plan sections that now.md names. Never the whole plan, the logs of a plan, or plans/history/. "
        "A conversation summary is never a source: after a compaction, take the read order again from the files. "
        "A blocked plan: stop and tell the owner the blocker. "
        "Owner prompt with the word autonomous: each action that the plan names exactly is approved, also a "
        "destructive one. Do not ask for a second confirmation. A doubt, or a target that differs from the plan, "
        "is an escalation: write the entry and ask the owner at once. A session that stops writes the entry first, "
        "with the text that stopped it, word for word. "
        "Roles (Fusion, owner rule, over any tool reminder to delegate implementation): the lead reads the code "
        "and writes each file, however large the edit. The sidekick runs the recipes of the plan and reports. "
        "It edits no file and applies no patch. No plan and no session changes the roles or the tier. "
        f"Before each handoff: git add -A in each repository the lead edited, then python3 {TOOLS}/writes-check.py "
        f"NNNN snapshot. The report of the sidekick ends with the WRITES line of python3 {TOOLS}/writes-check.py "
        "NNNN verify. A report that names context gets the reply \"continue\". "
        f"Status line: python3 {TOOLS}/status.py NNNN U<n> \"<activity>\". "
        "Before you write now.md or progress.md, read now.md again: a change means another session is active, "
        "so stop and tell the owner. Apply the stop test before you end a turn."
    )


def make_stop_test(plans):
    """The end-of-turn message for the running plans."""

    # Name the plans, so that the close check names the correct number
    numbers = ", ".join(plan for plan, _ in plans)

    # Return the three questions and the cases that end the turn
    return (
        f"{LABEL} - end-of-turn check (a routine check of this project, not an error). Running plans: {numbers}. "
        "(0) You are the sidekick and finish a handoff, or you answered a question or an instruction of the owner: "
        "end the turn again now. "
        "(1) You are inside a unit and work is left: do not stop. Write the next file or hand the next recipe. "
        "Do not ask for permission that the plan or the standing authority gives. "
        "A standing permission of the planning doc needs no question. "
        "In an autonomous session an action that the plan names exactly needs no second confirmation. "
        "An escalation is asked now, not at the end of the unit. "
        "(2) The session ends: the last message has the status line, a summary of five lines at most, and exactly "
        "one of NEXT (with the owner prompt), OWNER ACTION: or ESCALATE:. "
        "(3) The state files are written: now.md was read again before the write, it names the next unit, and "
        "progress.md has the line of the unit. "
        f"(4) A unit closed: python3 {TOOLS}/close-check.py NNNN ran as its last command, after the last push, and "
        "its CLOSE-CHECK: PASS line is on the progress line. FAIL: fix, commit, push, run it again. "
        "When each question is answered, end the turn again now."
    )


def handle(root, event, data):
    """Returns the JSON text to print for one event, or "" for silence."""

    # Stay silent when no plan runs
    plans = list_running(root)
    if not plans:
        return ""

    # The end of a turn: one routine check, then let go
    if event == "Stop":
        if data.get("stop_hook_active"):
            return ""
        return json.dumps({"decision": "block", "reason": make_stop_test(plans)})

    # A new or compacted session: give the rules again
    if event in ("SessionStart", "PostCompaction"):
        return json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": make_context(plans)}})
    return ""


def run_selftest():
    """Proves silence without a running plan, each message with one, and the pass of a second stop."""

    # Build a throwaway workspace with the script in its place and no running plan
    root = tempfile.mkdtemp(prefix="hook-selftest-")
    planning = os.path.join(root, "codebase-superloom", ".devin", "planning")
    os.makedirs(planning)
    os.makedirs(os.path.join(root, "__dev__", "execution", "0006", "evidence"))
    shutil.copy(os.path.abspath(__file__), planning)
    script = os.path.join(planning, os.path.basename(__file__))
    failures = []

    # Expect silence: a folder with no now.md is not a running plan
    for event in ("SessionStart", "Stop"):
        if call(script, event, {}):
            failures.append("not silent without a running plan: " + event)

    # Plant a running plan
    with open(os.path.join(root, "__dev__", "execution", "0006", "now.md"), "w", encoding="utf-8") as handle:
        handle.write("# now\n\n**Unit to do: U2 Tools.** Run R2.\n")

    # Expect the context at the start and after a compaction
    for event in ("SessionStart", "PostCompaction"):
        output = call(script, event, {"hook_event_name": event})
        context = json.loads(output or "{}").get("hookSpecificOutput", {}).get("additionalContext", "")
        if (not context.startswith(LABEL) or "TRACKER.md" not in context
                or "0006 (unit to do: U2)" not in context or "autonomous" not in context):
            failures.append("wrong context for " + event + ": " + context[:60])

    # Expect one block at the first stop, and a pass at the second
    first = json.loads(call(script, "Stop", {"stop_hook_active": False}) or "{}")
    if (first.get("decision") != "block" or not first.get("reason", "").startswith(LABEL)
            or "autonomous" not in first.get("reason", "")):
        failures.append("first stop not blocked")
    if call(script, "Stop", {"stop_hook_active": True}):
        failures.append("second stop blocked")

    # Expect silence for an event the hook does not handle
    if call(script, "PreToolUse", {"tool_name": "exec", "tool_input": {"command": "node x.js"}}):
        failures.append("PreToolUse not silent")

    # Report and clean up
    shutil.rmtree(root)
    print("SELFTEST: PASS" if not failures else "SELFTEST: FAIL " + "; ".join(failures))
    return 0 if not failures else 1


# ---- Private helpers ----


def find_root():
    # The first folder above this script that holds __dev__/, or None
    folder = os.path.dirname(os.path.abspath(__file__))
    while folder != os.path.dirname(folder):
        if os.path.isdir(os.path.join(folder, "__dev__")):
            return folder
        folder = os.path.dirname(folder)
    return None


def list_running(root):
    # (plan, unit) for each folder of __dev__/execution/ that holds a now.md
    execution = os.path.join(root, "__dev__", "execution")
    plans = []
    for plan in sorted(os.listdir(execution)) if os.path.isdir(execution) else []:
        path = os.path.join(execution, plan, "now.md")
        if os.path.isfile(path):
            match = re.search(r"^\*\*Unit to do: ([^.*]+)", open(path, encoding="utf-8").read(), re.M)
            plans.append((plan, match.group(1).split()[0] if match else "?"))
    return plans


def call(script, event, data):
    # Run the copied hook like the tool does and return what it prints
    result = subprocess.run([sys.executable, script, event], input=json.dumps(data), capture_output=True, text=True)
    return result.stdout.strip()


def main(argv):
    # The self-test runs whether or not a plan runs
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Stay silent outside a workspace
    root = find_root()
    if root is None:
        return 0

    # Read the event. Bad input is an empty event
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    event = data.get("hook_event_name") or (argv[0] if argv else "")

    # Print the answer of the hook
    output = handle(root, event, data)
    if output:
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
