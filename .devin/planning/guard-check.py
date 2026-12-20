#!/usr/bin/env python3
"""Check the memory guard of each repository of the workspace.

Usage:
  guard-check.py [--allow <path>]...
  guard-check.py selftest

The rule is docs/principles/testing.md - Containment and
docs/languages/js/testing-strategy.md - Memory Guard. The workspace root is the
first folder above this script that holds __dev__/. A repository is a folder
`codebase-*` of the root with a `.git`. Only tracked files are read.

Prints:
- NO-GUARD <repo>: the repository has a `package.json` and no pair of
  `scripts/guard.js` and `scripts/guard-memory.js`.
- DIFFERENT <path>: a copy of one of the two files is not equal to the copy
  that most repositories have.
- ALLOWED <path>: a different copy that an `--allow` argument names. The path
  is relative to the workspace root.
- STALE-ALLOW <path>: an `--allow` argument that names no different copy.
- NOT-GUARDED <path>: <script>: a script that does not start the guard. The
  scripts are the `test` script of each `_test/package.json`, and the `build`
  script of the `package.json` beside a `scripts/` folder with the guard.
Then `GUARD-CHECK: PASS` or `GUARD-CHECK: FAIL` with the counts. Exit 0 or 1.
It edits nothing.
"""
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

STARTS_GUARD = re.compile(r'(^|[ ;&|(])node (\.\./)*scripts/guard\.js( [^ ]+)* -- ')
FILES = ('guard.js', 'guard-memory.js')


def find_root():
    folder = os.path.dirname(os.path.abspath(__file__))
    while folder != os.path.dirname(folder):
        if os.path.isdir(os.path.join(folder, '__dev__')):
            return folder
        folder = os.path.dirname(folder)
    return None


def tracked(repo):
    out = subprocess.run(['git', '-C', repo, 'ls-files'], capture_output=True, text=True).stdout
    return [line for line in out.split('\n') if line]


def digest(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def check(root, allow):
    """Return (finding lines, note lines, counts)."""
    findings = []
    notes = []
    copies = {name: [] for name in FILES}
    repos = 0
    scripts = 0
    for entry in sorted(os.listdir(root)):
        repo = os.path.join(root, entry)
        if not entry.startswith('codebase-') or not os.path.exists(os.path.join(repo, '.git')):
            continue
        files = tracked(repo)
        manifests = [f for f in files if os.path.basename(f) == 'package.json']
        if not manifests:
            continue
        repos += 1
        present = set(files)

        # A guard is the pair of files in one scripts/ folder
        guard_folders = [os.path.dirname(f) for f in files
                         if os.path.basename(f) == 'guard.js' and os.path.basename(os.path.dirname(f)) == 'scripts'
                         and os.path.join(os.path.dirname(f), 'guard-memory.js') in present]
        if not guard_folders:
            findings.append('NO-GUARD ' + entry)
            continue
        for folder in guard_folders:
            for name in FILES:
                relative = os.path.join(entry, folder, name)
                copies[name].append((relative, digest(os.path.join(root, relative))))

        # The scripts that must start the guard
        beside = {os.path.join(os.path.dirname(folder), 'package.json') for folder in guard_folders}
        for manifest in manifests:
            wanted = []
            if os.path.basename(os.path.dirname(manifest)) == '_test':
                wanted.append('test')
            if manifest in beside:
                wanted.append('build')
            if not wanted:
                continue
            try:
                found = json.load(open(os.path.join(repo, manifest))).get('scripts', {})
            except ValueError:
                findings.append('NOT-GUARDED ' + os.path.join(entry, manifest) + ': not JSON')
                continue
            for name in wanted:
                if name not in found:
                    continue
                scripts += 1
                if not STARTS_GUARD.search(found[name]):
                    findings.append('NOT-GUARDED ' + os.path.join(entry, manifest) + ': ' + name)

    # Each copy is equal to the copy that most repositories have
    different = []
    total = 0
    for name in FILES:
        total += len(copies[name])
        tally = collections.Counter(value for _, value in copies[name]).most_common()
        if len(tally) > 1:
            tie = tally[0][1] == tally[1][1]
            different += [path for path, value in copies[name] if tie or value != tally[0][0]]
    for path in sorted(different):
        if path in allow:
            notes.append('ALLOWED ' + path)
        else:
            findings.append('DIFFERENT ' + path)
    for path in sorted(allow):
        if path not in different:
            findings.append('STALE-ALLOW ' + path)
    return findings, notes, (repos, total, scripts)


def report(root, allow):
    findings, notes, counts = check(root, allow)
    for line in findings + notes:
        print(line)
    tail = '%d repositories, %d files of the guard, %d scripts' % counts
    if findings:
        print('GUARD-CHECK: FAIL %d findings, %s' % (len(findings), tail))
        return 1
    print('GUARD-CHECK: PASS %s, %d allowed' % (tail, len(notes)))
    return 0


def selftest():
    def write(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w').write(text)

    def commit(repo):
        subprocess.run(['git', '-C', repo, 'add', '-A'], check=True)

    failures = []

    def expect(name, root, allow, want):
        got = check(root, allow)[0]
        if got != want:
            failures.append(name + ': ' + str(got))

    guard_line = 'node ../../../../scripts/guard.js -- npm run test:raw --silent'
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, '__dev__'))
        a = os.path.join(root, 'codebase-a')
        b = os.path.join(root, 'codebase-b')
        c = os.path.join(root, 'codebase-c')
        for repo in (a, b, c):
            os.makedirs(repo)
            subprocess.run(['git', 'init', '-q', repo], check=True)
        for repo in (a, b):
            write(os.path.join(repo, 'scripts', 'guard.js'), 'guard\n')
            write(os.path.join(repo, 'scripts', 'guard-memory.js'), 'memory\n')
        write(os.path.join(a, 'src', 'x', 'js-m', '_test', 'package.json'), json.dumps({'scripts': {'test': guard_line, 'test:raw': 'node --test test.js'}}))
        write(os.path.join(a, 'src', 'x', 'js-m', 'package.json'), json.dumps({'scripts': {'test': 'node --test _test/test.js'}}))
        write(os.path.join(b, 'package.json'), json.dumps({'scripts': {'build': 'node scripts/guard.js --seconds 600 -- npm run build:raw --silent'}}))
        write(os.path.join(c, 'README.md'), 'no command\n')
        for repo in (a, b, c):
            commit(repo)
        expect('clean', root, set(), [])

        # A repository with a manifest and no guard
        write(os.path.join(c, 'package.json'), '{}')
        commit(c)
        expect('no guard', root, set(), ['NO-GUARD codebase-c'])
        write(os.path.join(c, 'scripts', 'guard.js'), 'guard\n')
        write(os.path.join(c, 'scripts', 'guard-memory.js'), 'memory\n')
        commit(c)
        expect('three equal', root, set(), [])

        # One copy differs, then an argument allows it, then the argument is stale
        write(os.path.join(b, 'scripts', 'guard.js'), 'old guard\n')
        expect('different', root, set(), ['DIFFERENT codebase-b/scripts/guard.js'])
        expect('allowed', root, {'codebase-b/scripts/guard.js'}, [])
        write(os.path.join(b, 'scripts', 'guard.js'), 'guard\n')
        expect('stale', root, {'codebase-b/scripts/guard.js'}, ['STALE-ALLOW codebase-b/scripts/guard.js'])

        # A test script and a build script that do not start the guard
        write(os.path.join(a, 'src', 'x', 'js-m', '_test', 'package.json'), json.dumps({'scripts': {'test': 'node --test test.js'}}))
        write(os.path.join(b, 'package.json'), json.dumps({'scripts': {'build': 'vitepress build . # scripts/guard.js -- x'}}))
        expect('scripts', root, set(), ['NOT-GUARDED codebase-a/src/x/js-m/_test/package.json: test', 'NOT-GUARDED codebase-b/package.json: build'])

    print('SELFTEST: FAIL ' + '; '.join(failures) if failures else 'SELFTEST: PASS')
    return 1 if failures else 0


if __name__ == '__main__':
    arguments = sys.argv[1:]
    if arguments == ['selftest']:
        sys.exit(selftest())
    allowed = set()
    while len(arguments) >= 2 and arguments[0] == '--allow':
        allowed.add(arguments[1])
        arguments = arguments[2:]
    if arguments:
        print(__doc__)
        sys.exit(2)
    workspace = find_root()
    if workspace is None:
        print('GUARD-CHECK: FAIL no folder above this script holds __dev__/')
        sys.exit(1)
    sys.exit(report(workspace, allowed))
