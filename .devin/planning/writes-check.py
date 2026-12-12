#!/usr/bin/env python3
"""Fusion handoff check: snapshot before a handoff, verify after it (docs/ai/model-tiering.md - Fusion Handoff Checks).

Usage (Cwd anywhere):
  python3 writes-check.py <plan> snapshot [--scratch DIR]... [--generated REGEX]...
  python3 writes-check.py <plan> verify
  python3 writes-check.py selftest

The sidekick cannot tell which files the lead made, so ownership is decided by state. The lead
stages its work and takes a snapshot. After the handoff, each difference outside the scratch
folders and the declared script outputs is named.

Scanned: the non-ignored files of each git repository directly under the workspace root
(git ls-files -co --exclude-standard), the HEAD of each repository, and each file under __dev__/
and .devin/ (volatile caches excluded). Compared by size and modification time. A repository
file whose size or time moved while its content still equals what was staged at the snapshot
counts as TOUCHED, not as a write: the snapshot keeps the staged content id of each tracked file.
The snapshot is __dev__/execution/<plan>/scratch/handoff-snapshot.json.
Default scratch: __dev__/execution/<plan>/scratch/, __dev__/playground/ and /tmp/ (never scanned).
In a scratch folder a new file is allowed. A deleted or changed file that existed at the snapshot
is a write. --generated takes a regex matched against the workspace-relative path.
Output: WRITE / GENERATED / COMMIT lines, then `WRITES: n  GENERATED: m  COMMITS: k  TOUCHED: t`.
Exit: 0 when WRITES is 0, 1 otherwise, 2 when no snapshot exists.
"""

# ---- Imports ----

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

WALKED = ["__dev__", ".devin"]
SKIP_DIRS = {"node_modules", "__pycache__", ".git", "DIST", "test-results", "playwright-report"}
SKIP_FILES = {"handoff-snapshot.json", ".DS_Store"}


# ---- Public API ----


def take_snapshot(root, plan, scratch, generated):
    """Records each scanned file, the HEAD of each repository and the declared paths."""

    # Read the current state and keep the handoff declarations beside it
    state = {
        "taken": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scratch": default_scratch(plan) + [normalize(root, s) for s in scratch],
        "generated": generated,
        "files": list_state(root),
        "heads": list_heads(root),
        "blobs": list_blobs(root),
    }

    # Write it where the verify step finds it
    path = snapshot_path(root, plan)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(state, handle)

    # Report what was recorded
    print(f"snapshot: {len(state['files'])} files, {len(state['heads'])} repos, scratch {state['scratch']}")
    return 0


def verify(root, plan):
    """Prints each difference from the snapshot. Returns (exit code, counts)."""

    # Refuse to verify without a snapshot
    path = snapshot_path(root, plan)
    if not os.path.exists(path):
        print("writes-check: no snapshot; run `snapshot` before the handoff")
        return 2, {}

    # Load the snapshot and read the current state
    with open(path, encoding="utf-8") as handle:
        before = json.load(handle)
    now = list_state(root)
    patterns = [re.compile(g) for g in before["generated"]]

    # Find the changed repository files whose content still equals what was staged at the snapshot
    staged = before.get("blobs", {})
    moved = [p for p in sorted(set(before["files"]) & set(now)) if before["files"][p] != now[p] and p in staged]
    current = hash_files(root, moved)

    # Classify each added, changed and deleted path
    counts = {"WRITE": 0, "GENERATED": 0, "TOUCHED": 0, "COMMIT": 0}
    for relative in sorted(set(before["files"]) | set(now)):
        old, new = before["files"].get(relative), now.get(relative)

        # Skip a path that did not change
        if old == new:
            continue

        # Name the kind of change
        kind = "ADDED" if old is None else "DELETED" if new is None else "CHANGED"

        # Count a file with the staged content as touched: its bytes did not change
        if kind == "CHANGED" and relative in staged and current.get(relative) == staged[relative]:
            counts["TOUCHED"] += 1
            continue

        # Allow a new file in a scratch folder. Anything else there existed before the handoff
        if kind == "ADDED" and any(relative.startswith(s) for s in before["scratch"]):
            continue

        # Report script output apart from writes
        label = "GENERATED" if any(p.search(relative) for p in patterns) else "WRITE"
        counts[label] += 1
        print(f"{label} {kind} {relative}")

    # Report each repository whose commit moved
    for repo, head in list_heads(root).items():
        if before["heads"].get(repo) != head:
            counts["COMMIT"] += 1
            print(f"COMMIT {repo} {before['heads'].get(repo)} -> {head}")

    # Print the summary line that the reports quote
    print(f"WRITES: {counts['WRITE']}  GENERATED: {counts['GENERATED']}  COMMITS: {counts['COMMIT']}  TOUCHED: {counts['TOUCHED']}")
    return (1 if counts["WRITE"] else 0), counts


def run_selftest():
    """Proves the five cases of the tripwire, a declared output and a commit, in a throwaway workspace."""

    # Build a throwaway workspace: one repository with two staged files, one owned scratch file, one file outside
    root = tempfile.mkdtemp(prefix="writes-check-selftest-")
    repo = os.path.join(root, "codebase-a")
    scratch = os.path.join(root, "__dev__", "execution", "0007", "scratch")
    os.makedirs(repo)
    os.makedirs(scratch)
    for path in (os.path.join(repo, "touched.txt"), os.path.join(repo, "edited.txt")):
        write(path, "same bytes\n")
    write(os.path.join(repo, "generated.txt"), "old\n")
    write(os.path.join(scratch, "owned.txt"), "before\n")
    write(os.path.join(root, "__dev__", "outside.txt"), "before\n")
    git_commit = ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q"]
    for command in (["init", "-q"], ["add", "-A"], git_commit + ["-m", "a"]):
        subprocess.run(["git", "-C", repo] + command, check=True, capture_output=True)
    take_snapshot(root, "0007", [], [r"^codebase-a/generated\.txt$"])

    # Act like a careless sidekick, one act for each case
    time.sleep(0.01)
    os.remove(os.path.join(scratch, "owned.txt"))
    write(os.path.join(root, "__dev__", "outside.txt"), "after, longer\n")
    write(os.path.join(scratch, "new.txt"), "new\n")
    write(os.path.join(repo, "touched.txt"), "same bytes\n")
    write(os.path.join(repo, "edited.txt"), "SAME bytes\n")
    write(os.path.join(repo, "generated.txt"), "new output\n")
    subprocess.run(["git", "-C", repo] + git_commit + ["--allow-empty", "-m", "b"], check=True)

    # Expect three writes, one touched file, one declared output and one commit
    code, counts = verify(root, "0007")
    wanted = {"WRITE": 3, "GENERATED": 1, "TOUCHED": 1, "COMMIT": 1}
    passed = code == 1 and counts == wanted

    # Expect a refusal without a snapshot
    os.remove(snapshot_path(root, "0007"))
    passed = passed and verify(root, "0007")[0] == 2

    # Report and clean up
    shutil.rmtree(root)
    print("SELFTEST: PASS" if passed else f"SELFTEST: FAIL counts {counts}, wanted {wanted}")
    return 0 if passed else 1


# ---- Private helpers ----


def find_root():
    # The first folder above this script that holds __dev__/
    folder = os.path.dirname(os.path.abspath(__file__))
    while folder != os.path.dirname(folder):
        if os.path.isdir(os.path.join(folder, "__dev__")):
            return folder
        folder = os.path.dirname(folder)
    raise SystemExit("writes-check: no folder above this script holds __dev__/")


def snapshot_path(root, plan):
    # Where the snapshot of a plan lives
    return os.path.join(root, "__dev__", "execution", plan, "scratch", "handoff-snapshot.json")


def default_scratch(plan):
    # The scratch folders of each handoff, workspace-relative with a trailing slash
    return [f"__dev__/execution/{plan}/scratch/", "__dev__/playground/"]


def normalize(root, path):
    # Store a scratch folder workspace-relative with a trailing slash
    return os.path.relpath(os.path.abspath(path), root).rstrip("/") + "/"


def list_repos(root):
    # Each folder under the workspace root that holds a git repository
    return sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d, ".git")))


def list_heads(root):
    # The current commit of each repository
    heads = {}
    for repo in list_repos(root):
        result = subprocess.run(["git", "-C", os.path.join(root, repo), "rev-parse", "HEAD"],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        heads[repo] = result.stdout.strip()
    return heads


def list_blobs(root):
    # The staged content id of each tracked file, keyed by workspace-relative path
    blobs = {}
    for repo in list_repos(root):
        result = subprocess.run(["git", "-C", os.path.join(root, repo), "ls-files", "-s", "-z"],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        for entry in filter(None, result.stdout.split("\0")):
            meta, _, name = entry.partition("\t")
            blobs[os.path.join(repo, name)] = meta.split()[1]
    return blobs


def hash_files(root, paths):
    # The content id of each named file as it is on disk now, keyed by workspace-relative path
    hashes, by_repo = {}, {}
    for path in paths:
        repo, _, name = path.partition(os.sep)
        by_repo.setdefault(repo, []).append(name)

    # One git call for each repository. It answers one id for each line, in order
    for repo, names in by_repo.items():
        result = subprocess.run(["git", "-C", os.path.join(root, repo), "hash-object", "--stdin-paths"],
                                input="\n".join(names) + "\n", capture_output=True, text=True)
        ids = result.stdout.split()
        if len(ids) == len(names):
            for name, content_id in zip(names, ids):
                hashes[os.path.join(repo, name)] = content_id
    return hashes


def list_state(root):
    # Size and modification time of each scanned file, keyed by workspace-relative path
    state = {}

    # Collect the non-ignored files of each repository
    for repo in list_repos(root):
        result = subprocess.run(["git", "-C", os.path.join(root, repo), "ls-files", "-co", "--exclude-standard", "-z"],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        for name in filter(None, result.stdout.split("\0")):
            record(root, state, os.path.join(repo, name))

    # Walk the workspace folders that no repository tracks
    for top in WALKED:
        for folder, dirs, files in os.walk(os.path.join(root, top)):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                if name not in SKIP_FILES:
                    record(root, state, os.path.relpath(os.path.join(folder, name), root))
    return state


def record(root, state, relative):
    # Record one file. A file that vanished during the scan is absent
    try:
        info = os.stat(os.path.join(root, relative))
    except FileNotFoundError:
        return
    state[relative] = [info.st_size, info.st_mtime_ns]


def write(path, text):
    # Write a planted file of the self-test
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def main(argv):
    # Dispatch the self-test
    if argv[:1] == ["selftest"]:
        return run_selftest()

    # Dispatch the subcommand of a plan
    if len(argv) >= 2 and argv[1] == "snapshot":
        scratch = [argv[i + 1] for i, a in enumerate(argv) if a == "--scratch" and i + 1 < len(argv)]
        generated = [argv[i + 1] for i, a in enumerate(argv) if a == "--generated" and i + 1 < len(argv)]
        return take_snapshot(find_root(), argv[0], scratch, generated)
    if len(argv) >= 2 and argv[1] == "verify":
        return verify(find_root(), argv[0])[0]

    # Print the usage for anything else
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
