#!/usr/bin/env python3
"""Compare protected Markdown structure before and after a prose edit."""

from collections import Counter
from pathlib import Path
import re
import sys


FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^\s{0,3}#{1,6}(?:[ \t]|$)")
SETEXT = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
LINK = re.compile(r"\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^()\s\\]|\([^()\n]*\))+))")
DEFINITION = re.compile(r"^ {0,3}\[[^\]]+\]:[ \t]*(?:<([^>\n]+)>|(\S+))", re.M)
AUTOLINK = re.compile(r"<((?:[a-zA-Z][\w+.-]*:[^<>\s]+)|(?:[^<>\s@]+@[^<>\s@]+))>")
HTML_LINK = re.compile(r"""\b(?:href|src)=["']([^"']+)["']""")
SEPARATOR = re.compile(r":?-{3,}:?")
LIST_ORDINAL = re.compile(r"^\s*(?:>\s*)*\d+[.)]\s+")
NUMERIC = r"[+-]?\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?"
UNIT = (
    r"%|[\u00b0\u00ba](?:[CF])?|px|pt|rem|em|ms|s|min|h|B|kB|KB|MB|GB|TB|KiB|MiB|GiB|"
    r"ns|\u00b5s|mm|cm|m|km|Hz|kHz|MHz|GHz|bps|kbps|Mbps|GBps|dB|"
    r"bytes?|words?|lines?|sentences?|seconds?|minutes?|hours?|days?|weeks?|months?|years?"
)
NUMBER = re.compile(rf"(?<![\w.])({NUMERIC})(?:[ \t]*({UNIT})(?![\w-]))?(?!\w)")
PIPE = re.compile(r"(?<!\\)(?:\\\\)*(\|)")


def markdown_parts(text):
    """Collect full fence blocks and the lines outside them."""
    fences, prose = [], []
    block = []
    marker = ""
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line.rstrip("\r\n"))
        if marker:
            block.append(line)
            if match and match[1].startswith(marker) and not match[2].strip():
                fences.append("".join(block))
                block, marker = [], ""
        elif match and (match[1][0] != "`" or "`" not in match[2]):
            marker, block = match[1], [line]
        else:
            prose.append(line)
    if block:
        fences.append("".join(block))
    return fences, prose


def table_cells(line):
    """Divide a row at pipes outside code spans or escapes."""
    masked = SPAN.sub(lambda match: " " * len(match[0]), line)
    pipes = [match.start(1) for match in PIPE.finditer(masked)]
    if not pipes:
        return []
    bounds = [-1, *pipes, len(line)]
    cells = [line[left + 1:right].strip() for left, right in zip(bounds, bounds[1:])]
    if not cells[0]:
        cells.pop(0)
    if cells and not cells[-1]:
        cells.pop()
    return cells


def table_parts(lines):
    """Collect each table's shape and its literal code-and-number rows."""
    shapes, literals = [], []
    i = 0
    while i + 1 < len(lines):
        header = table_cells(lines[i].strip())
        separator = table_cells(lines[i + 1].strip())
        if not header or len(header) != len(separator) or not all(map(SEPARATOR.fullmatch, separator)):
            i += 1
            continue
        widths = [len(header), len(separator)]
        i += 2
        while i < len(lines) and (cells := table_cells(lines[i].strip())):
            widths.append(len(cells))
            content = " ".join(SPAN.sub("", cell) for cell in cells)
            if any(cells) and not NUMBER.sub("", content).strip():
                literals.append(lines[i])
            i += 1
        shapes.append(tuple(widths))
    return shapes, literals


def signature(text):
    """Extract the seven protected features."""
    fences, lines = markdown_parts(text)
    headings = []
    for i, line in enumerate(lines):
        if ATX.match(line):
            headings.append(line)
        elif i and SETEXT.fullmatch(line.rstrip("\r\n")):
            title = lines[i - 1]
            if title.strip() and not title.lstrip().startswith(("#", "-", "*", "+", ">", "|")):
                headings.append(title + line)

    prose = "".join(lines)
    spans = {match[2] for match in SPAN.finditer(prose)}
    outside_code = SPAN.sub(" ", prose)
    targets = Counter()
    for pattern in (LINK, DEFINITION, AUTOLINK, HTML_LINK):
        targets.update(next(group for group in match.groups() if group is not None)
                       for match in pattern.finditer(outside_code))

    quantities = []
    for line in outside_code.splitlines():
        line = LIST_ORDINAL.sub("", line)
        quantities.extend((match[1], match[2] or "") for match in NUMBER.finditer(line))

    tables, literals = table_parts(lines)
    return {
        "headings": headings,
        "fenced code blocks": fences,
        "inline code spans": spans,
        "link targets": targets,
        "table dimensions": tables,
        "numbers and their units": Counter(quantities),
        "code-and-number table rows": literals,
    }


def differences(old, new):
    """Return the features that differ."""
    before, after = signature(old), signature(new)
    return [feature for feature in before if before[feature] != after[feature]]


def selftest():
    """Plant one difference of each kind and verify an allowed prose edit."""
    base = (
        "# Heading\n\nThe prose [label](guide.md) takes 12 ms.\n\n"
        "```sh\nprintf ok\n```\n\n"
        "| Name | Value |\n|---|---|\n| prose | editable |\n| `limit` | 20 ms |\n"
    )
    plants = {
        "headings": ("# Heading", "# Other"),
        "fenced code blocks": ("printf ok\n", "printf ok \n"),
        "inline code spans": ("`limit`", "`max`"),
        "link targets": ("(guide.md)", "(other.md)"),
        "table dimensions": ("| prose | editable |", "| prose | editable |\n| new | row |"),
        "numbers and their units": ("12 ms", "12 s"),
        "code-and-number table rows": ("| `limit` | 20 ms |", "| 20 ms | `limit` |"),
    }
    failures = [feature for feature, (old, new) in plants.items()
                if feature not in differences(base, base.replace(old, new, 1))]
    edited = base.replace("The prose [label](guide.md) takes", "It takes").replace(
        "12 ms.", "12 ms. See [the guide](guide.md)."
    )
    if differences(base, edited):
        failures.append("permitted prose edit")
    print("SELFTEST: FAIL " + ", ".join(failures) if failures else "SELFTEST: PASS")
    return int(bool(failures))


def main(args):
    """Run a comparison or the self-test."""
    if args == ["selftest"]:
        return selftest()
    if len(args) != 2:
        print("Usage: prose-only-check.py <old file> <new file> | selftest", file=sys.stderr)
        return 2
    try:
        old, new = (Path(path).read_bytes().decode("utf-8") for path in args)
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2
    before, after = signature(old), signature(new)
    failed = False
    for feature, original in before.items():
        edited = after[feature]
        if original == edited:
            continue
        failed = True
        print(f"PROSE-ONLY: DIFFERENCE: {feature}")
        removed = Counter(original) - Counter(edited)
        added = Counter(edited) - Counter(original)
        for sign, changes in (("-", removed), ("+", added)):
            for value, count in sorted(changes.items()):
                print(f"  {sign} {count} x {value!r}")
        if not removed and not added:
            print("  Order changed")
    if not failed:
        print("PROSE-ONLY: PASS")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
