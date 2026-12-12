#!/usr/bin/env python3
"""Secrets helper: the only reader of __dev__/secrets.json (docs/principles/operations-documentation.md - Layer 3).

Usage (Cwd anywhere):
  python3 secrets-helper.py run --env NAME=<path> [--env NAME=<path>]... -- <command> [<argument>]...
  python3 secrets-helper.py keys
  python3 secrets-helper.py gen <path> [--prefix XX] [--len N]
  python3 secrets-helper.py set <path>
  python3 secrets-helper.py selftest

A value lives at a dotted path of the JSON file (`aws.sandbox.access_key`). A value that starts
with `@` is a reference to another path (`@aws.shared.key`).
- run: runs the command with each named value in its environment. The exit code is the code of the command.
- keys: prints each dotted path that holds a value, never the value.
- gen: makes a random value, stores it, and prints the path and the length.
- set: reads a value from the terminal with no echo, and stores it.
No command prints a value: not to standard output, not to an argument list, not to a log.
The file keeps mode 600. A missing file is made as `{}` by gen and set.
"""

# ---- Imports ----

import getpass
import hashlib
import io
import json
import os
import secrets
import string
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout

ALPHABET = string.ascii_letters + string.digits


# ---- Public API ----


def run_command(store, pairs, command):
    """Runs the command with each named value in its environment. Returns its exit code."""

    # Resolve each value before the command starts
    env = dict(os.environ)
    data = load(store)
    for pair in pairs:
        name, _, path = pair.partition("=")
        if not name or not path:
            raise UsageError(f"--env needs NAME=<path>, got the name {name or '(none)'}")
        env[name] = str(resolve(data, path))

    # Run the command with the values in its environment only
    if not command:
        raise UsageError("run needs a command after --")
    return subprocess.run(command, env=env).returncode


def list_keys(store):
    """Prints each dotted path that holds a value."""

    # Walk the tree and print the paths of its leaves
    for path in sorted(walk(load(store))):
        print(path)
    return 0


def generate(store, path, prefix, length):
    """Makes a random value at the path and prints the path and the length."""

    # Make the value and store it
    value = prefix + "".join(secrets.choice(ALPHABET) for _ in range(length))
    data = load(store, missing_ok=True)
    place(data, path, value)
    save(store, data)

    # Report the path and the length, never the value
    print(f"stored {path} (length {len(value)})")
    return 0


def set_value(store, path, reader=getpass.getpass):
    """Reads a value with no echo and stores it at the path."""

    # Read the value from the terminal
    value = reader(f"value for {path}: ")
    if not value:
        raise UsageError("an empty value is not stored")

    # Store it and report the path and the length
    data = load(store, missing_ok=True)
    place(data, path, value)
    save(store, data)
    print(f"stored {path} (length {len(value)})")
    return 0


def run_selftest():
    """Stores a planted value in a temporary file and proves that no output line holds it."""

    # Make a temporary store with a planted value and a reference to it
    planted = "planted-" + secrets.token_hex(8)
    folder = tempfile.mkdtemp(prefix="secrets-selftest-")
    store = os.path.join(folder, "secrets.json")
    save(store, {"aws": {"sandbox": {"key": planted}, "alias": "@aws.sandbox.key"}})
    failures = []
    captured = io.StringIO()

    # Run each command with its output captured
    with redirect_stdout(captured), redirect_stderr(captured):
        list_keys(store)
        check = ("import hashlib, os, sys; a = os.environ['A']; "
                 "sys.exit(0 if a == os.environ['B'] and hashlib.sha256(a.encode()).hexdigest() == sys.argv[1] else 7)")
        digest = hashlib.sha256(planted.encode()).hexdigest()
        code = run_command(store, ["A=aws.sandbox.key", "B=aws.alias"], [sys.executable, "-c", check, digest])
        generate(store, "app.token", "XX", 24)
        set_value(store, "app.typed", reader=lambda prompt: planted + "-typed")
        try:
            run_command(store, ["C=aws.none"], [sys.executable, "-c", "pass"])
            failures.append("a missing path did not stop the run")
        except UsageError as error:
            print(error)
    output = captured.getvalue()
    data = load(store)

    # Expect the values in the environment of the command, and the reference resolved
    if code != 0:
        failures.append(f"the command did not see the values (exit {code})")

    # Expect each stored value, and no value in any output line
    for value in (planted, data["app"]["token"], data["app"]["typed"]):
        if value in output:
            failures.append("a value is in the output")
    if not data["app"]["token"].startswith("XX") or len(data["app"]["token"]) != 26:
        failures.append("gen made a wrong value")
    if "aws.sandbox.key" not in output.split("\n") or "stored app.token (length 26)" not in output:
        failures.append("keys or gen printed the wrong lines")

    # Expect the file to keep mode 600
    if oct(os.stat(store).st_mode & 0o777) != "0o600":
        failures.append("the store is not mode 600")

    # Report and clean up
    os.remove(store)
    os.rmdir(folder)
    print("SELFTEST: PASS" if not failures else "SELFTEST: FAIL " + "; ".join(failures))
    return 0 if not failures else 1


# ---- Private helpers ----


class UsageError(Exception):
    """A wrong argument or a missing path. Its message never holds a value."""


def find_store():
    # __dev__/secrets.json of the first folder above this script that holds __dev__/
    folder = os.path.dirname(os.path.abspath(__file__))
    while folder != os.path.dirname(folder):
        if os.path.isdir(os.path.join(folder, "__dev__")):
            return os.path.join(folder, "__dev__", "secrets.json")
        folder = os.path.dirname(folder)
    raise SystemExit("secrets-helper: no folder above this script holds __dev__/")


def load(store, missing_ok=False):
    # The parsed store. A missing store is empty only when the caller writes it
    if not os.path.exists(store):
        if missing_ok:
            return {}
        raise UsageError(f"no store at {store}")
    with open(store, encoding="utf-8") as handle:
        return json.load(handle)


def save(store, data):
    # Write the store through a temporary file with mode 600, then put it in place
    descriptor, temporary = tempfile.mkstemp(dir=os.path.dirname(store), prefix=".secrets-")
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    os.chmod(temporary, 0o600)
    os.replace(temporary, store)


def resolve(data, path, seen=()):
    # The value at a dotted path, with each reference followed
    if path in seen:
        raise UsageError(f"a reference loop at {path}")
    node = data
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            raise UsageError(f"no value at {path}")
        node = node[part]
    if isinstance(node, dict):
        raise UsageError(f"{path} is a group, not a value")
    if isinstance(node, str) and node.startswith("@"):
        return resolve(data, node[1:], seen + (path,))
    return node


def place(data, path, value):
    # Put a value at a dotted path, with each missing group made
    parts = path.split(".")
    node = data
    for part in parts[:-1]:
        node = node.setdefault(part, {})
        if not isinstance(node, dict):
            raise UsageError(f"{part} of {path} is a value, not a group")
    node[parts[-1]] = value


def walk(node, prefix=""):
    # Each dotted path that holds a value
    for key, value in node.items():
        path = prefix + key
        if isinstance(value, dict):
            yield from walk(value, path + ".")
        else:
            yield path


def option(argv, name, default):
    # The value after an option, or the default
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv):
    # Dispatch the self-test
    command = argv[0] if argv else ""
    if command == "selftest":
        return run_selftest()

    # Dispatch each command of the store
    try:
        if command == "run" and "--" in argv:
            split = argv.index("--")
            pairs = [argv[i + 1] for i in range(1, split) if argv[i] == "--env" and i + 1 < split]
            return run_command(find_store(), pairs, argv[split + 1:])
        if command == "keys":
            return list_keys(find_store())
        if command == "gen" and len(argv) >= 2:
            return generate(find_store(), argv[1], option(argv, "--prefix", ""), int(option(argv, "--len", "32")))
        if command == "set" and len(argv) >= 2:
            return set_value(find_store(), argv[1])
    except UsageError as error:
        print("secrets-helper: " + str(error))
        return 2

    # Print the usage for anything else
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
