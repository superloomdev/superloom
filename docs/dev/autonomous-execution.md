# Autonomous Execution

How to let a lower-tier LLM execute plans unattended, with a self-correcting verification loop, without silently lowering the quality bar. This is standing doctrine, not scoped to any single plan.

## On This Page

- [Why This Exists](#why-this-exists)
- [Authorization Boundary](#authorization-boundary)
  - [Pre-authorized: proceed without asking](#pre-authorized-proceed-without-asking)
  - [Authorized by the plan: named exactly](#authorized-by-the-plan-named-exactly)
  - [Never authorized: hard stop, write to the escalation log, move to other work](#never-authorized-hard-stop-write-to-the-escalation-log-move-to-other-work)
  - [The judgment rule](#the-judgment-rule)
- [The Convergence Loop](#the-convergence-loop)
  - [The loop](#the-loop)
  - [Converged means two consecutive clean passes](#converged-means-two-consecutive-clean-passes)
  - [The iteration cap is a real stop](#the-iteration-cap-is-a-real-stop)
  - [Never mark a gate green without evidence](#never-mark-a-gate-green-without-evidence)
  - [Prove every check fires before trusting an empty result](#prove-every-check-fires-before-trusting-an-empty-result)
- [Escalation Log](#escalation-log)
  - [The file](#the-file)
  - [Escalate, then keep going](#escalate-then-keep-going)
  - [Undecided conventions get a default, not a guess](#undecided-conventions-get-a-default-not-a-guess)
- [Progress Journal](#progress-journal)
  - [Why](#why)
  - [The file](#the-file-1)
  - [Resume rule](#resume-rule)
- [Publish Ordering](#publish-ordering)
  - [The rule](#the-rule)
  - [Verify the publish actually landed](#verify-the-publish-actually-landed)
  - [Registry transients are expected](#registry-transients-are-expected)
- [Registry and Publish Ordering](#registry-and-publish-ordering)
- [What Counts as Done](#what-counts-as-done)
- [The Things Most Likely to Go Wrong](#the-things-most-likely-to-go-wrong)

---
## Why This Exists

The module workflows contain hard-stop gates that require a human. They are correct for interactive use and they make unattended execution impossible. This protocol names exactly which of those are pre-authorized and which remain hard stops. It does not remove the gates from the workflow files. The workflows stay correct for interactive use; this protocol is an explicit, bounded authorization that applies while executing a plan chain.

---

## Authorization Boundary

### Pre-authorized: proceed without asking

- Editing, creating, and deleting source files inside the plan's target packages
- Auto-fixing audit findings, then re-auditing
- Running lint, tests, and clean installs any number of times
- `git add`, `git commit`, `git push` to the working branch
- Creating a new GitHub repository when the plan calls for one
- `npm publish` of a **new** package name, or a **new version** of a package this plan authored
- Continuing to the next module or wave once the current one's gate passes
- Journaling findings and running `/finalize-docs`
- Adding a dependency the plan explicitly names

### Authorized by the plan: named exactly

The approval of a plan by the owner is the approval of each action that the plan names exactly. This is also true for an action that destroys something. In an autonomous session the executor does not ask for a second confirmation ([The autonomous word](planning.md#the-autonomous-word)).

An action is named exactly when four things are true:

1. The owner approved the plan, and the tracker shows it as `running`.
2. A ledger row or a recipe names the target itself: one repository, one branch, one tag, one package version, one file or one folder. A pattern is not a name.
3. The check that the recipe gives for the target passed in this run, and its output is in the evidence.
4. The executor has no doubt about the target. A target that differs from the plan in a detail is a doubt.

When one of the four is not true, the action is not authorized. The executor writes an escalation and asks the owner at once.

A plan can name these actions in this way:

- The deletion of a repository, a branch, a tag or a package version
- The removal of a listed file or folder
- A merge into `main`

### Never authorized: hard stop, write to the escalation log, move to other work

These are not blocked by caution; they are blocked because they destroy work or are irreversible in a way that cannot be undone by a later commit.

- `git push --force`, any history rewrite
- The deletion of a repository, a branch or a tag that the plan does not name exactly
- `git checkout` or `git reset --hard` over uncommitted changes
- Deleting or unpublishing a published package version that the active plan does not name
  explicitly. Where the target repository's `AGENTS.md` declares delete-then-push as its release
  mechanism, a plan that names the package authorizes its deletion. Where it does not, the remedy
  is a version bump and deletion stays unauthorized. A blanket or bulk deletion is never
  authorized, regardless of what the plan says.
- `rm -rf` on any directory the run did not itself create
- Modifying `minimumReleaseAge`, `.npmrc` security settings, branch protection, or any CI security control
- Adding a dependency the plan does **not** name, when the purpose is to work around a failing test
- Editing another plan's target packages
- Any command whose failure mode the run cannot articulate

### The judgment rule

Forward progress is authorized. An action that destroys or overwrites existing work needs exact plan authority and must not be on the never-authorized list. When in doubt, log an escalation. [Escalate, then keep going](#escalate-then-keep-going) distinguishes a run with the owner from one without.

---

## The Convergence Loop

This is the mechanism that makes unattended execution self-correcting: run the workflow, find gaps, fix them, run again, until it stops finding issues.

### The loop

For each module or wave, after the implementation work is written:

```
iteration = 0
loop:
  iteration = iteration + 1

  1. Run /js-helper-module-audit Phases 1 through 4.5 on the target.
     Phase 0.2 ("suspend edits") and Phase 5 ("do not auto-fix", "STOP and ask")
     are waived per the authorization boundary.

  2. Collect findings. Classify each with the audit's own Phase 4.5 buckets:
       Bucket 1  Docs Drift          -> docs changed after the code. Update the CODE.
       Bucket 2  Code Drift          -> code diverged from correct docs. Update the CODE.
       Bucket 3  Intentional         -> deliberate divergence. Requires a written
                                        justification in the module's THOUGHTS.md.
                                        With no justification it is Bucket 2, not Bucket 3.

  3. If findings is empty:
       clean_passes = clean_passes + 1
       if clean_passes == 2: BREAK, converged
       else: continue loop
     else:
       clean_passes = 0
       Fix every Bucket 1 and Bucket 2 finding.
       For Bucket 3, write the justification or fix it.

  4. Re-run the hard gates:
       npm run lint      (Cwd = module root)      must exit 0, zero warnings
       npm install && npm test  (Cwd = _test/)    must exit 0, zero failures

  5. if iteration >= 5: STOP this target, write to escalation log, move to the next
```

### Converged means two consecutive clean passes

One clean pass is not convergence. A fix frequently introduces a new finding, and a single pass cannot see it.

### The iteration cap is a real stop

Five iterations without convergence means the run is oscillating: fix A breaks B, fix B breaks A. Do not attempt a sixth. Write both findings and both attempted fixes to the escalation log and move on. An oscillating loop burns the whole run on one module.

### Never mark a gate green without evidence

For every gate, the run must be able to name the command it executed and quote the output. An assertion that lint passed, without having run lint in that iteration, is a protocol violation.

### Prove every check fires before trusting an empty result

An enforcement grep that has never produced a hit has not been shown capable of producing one. For each new grep: introduce a deliberate violation in a scratch file, confirm the grep matches it, delete the scratch file, then run the grep for real.

**A check must be able to see what it is checking.** When a rule depends on context - block nesting, enclosing indentation, scope, or multi-line structure - a line-oriented `grep` cannot enforce it, and neither can an `awk` with a hardcoded column. Choose a check that reads the enclosing context, and prove it fires on a planted violation before trusting an empty result.

Worked example. A JSDoc indentation rule was enforced three times before it held. First with `grep -nE "^    @param|^    @return"`, which cannot see description prose because prose does not start with `@`. Then with an `awk` matching exactly four leading spaces, which over-stripped blocks nested at column two, missed content at column eight, and silently corrupted a reference module. Only the third attempt, an `awk` that records the `/*` column for each block and compares every content line and the closer against it, was correct. The rule was always relative to the delimiter column; two implementations assumed it was absolute.

---

## Escalation Log

### The file

Each running plan has its own log: `__dev__/execution/NNNN/escalations.md` ([The Execution Folder of a Plan](planning.md#the-execution-folder-of-a-plan)). An entry is never rewritten. Only its status line changes. One entry for each blocked item:

```markdown
## [date] [unit] [target]

**Category:** unauthorized-action | oscillating-loop | undecided-convention | external-failure
**Status:** OPEN | RESOLVED [date] ([the answer in one line])
**What I was doing:**
**What blocked me:**
**Evidence:** exact command and output, or file and line
**What I did instead:** the documented default I applied, or "skipped this target"
**What I need from you:** the specific decision required, answerable by yes, no or one choice
```

A plan does not close while an entry is `OPEN`. At the close, each resolved entry becomes one line of the decisions of the plan.

### Escalate, then keep going

An escalation is not a halt. Log it, apply the documented default if the plan gives one, and continue with the next independent item. The run should end with as much done as possible plus a precise list of what needs a human.

**The one exception:** if a dependency of the remaining work is blocked, the dependent work is also blocked. Skip the whole dependent subtree and say so in the entry. Do not attempt to publish an adapter whose core failed to publish.

**In a session with the owner:** the session asks at once. It ends the turn with the one question of the entry. It does not hold the question until the end of the run. A run with no owner in the chat continues as this section says.

### Undecided conventions get a default, not a guess

If the run hits a convention the plan does not settle, it must not invent one silently. It:

1. Searches for precedent in the settled conventions registry
2. If precedent exists, follows it and records the occurrence count as evidence
3. If no precedent exists, applies the plan's stated default, or the most common form in the
   published catalog, and logs the choice as an escalation with `undecided-convention`

The difference between this and guessing is that the choice is recorded with its evidence and can be reversed in one place.

---

## Progress Journal

### Why

An unattended run can exceed one context window. Without a durable journal, a fresh context restarts from zero, re-does finished work, and may undo it.

### The file

Each running plan has two state files in `__dev__/execution/NNNN/`:

| File | Holds | Written |
|---|---|---|
| `now.md` | The unit to do, the start state, the open items. Three sections: `## Start`, `## State`, `## Open`. 5 KB at most | Again at each unit close, and when the state changes |
| `progress.md` | One line for each closed unit or event, appended | At each unit close, with the `CLOSE-CHECK: PASS` line |

A progress line has this form:

```markdown
[NNNN U<n>] YYYY-MM-DD - <what closed, the commits, the gates>. CLOSE-CHECK: PASS NNNN <repo>=<sha>. Next: U<n+1>.
```

The files are written during the run, not at the end. A crash then loses one unit at most.

### Resume rule

At the start of each session, before any other action, read the files in the order of [Sessions](planning.md#read-order). Read `__dev__/TRACKER.md`, then `now.md` of the plan that the owner names, then the last two lines of `progress.md`. Then read only the plan sections that `now.md` names. State the current position. Never start work without this read, and never trust a conversation summary over these files.

An agent cannot clear its own context, so a session boundary is not what makes a unit boundary safe. What makes it safe is that the unit's state lives in files and the next unit reads it again from them. Two units can share one session only behind a written continue test. The first unit closed inside its budget, added no open entry or escalation, and left the machine at normal pressure. The next unit then takes the read order again from the files. Give a unit that starts with a long run a session of its own, so that the run starts while the context is small.

---

## Publish Ordering

### The rule

A package cannot be installed by a consumer until it is on the registry. So a core must publish before its adapter's `_test/` can install it, and the shared ESLint config must publish before anything that lints.

**Only the module under test uses `file:../` in `_test/package.json`.** Every sibling dependency uses a registry semver range. This is not a style preference: a `file:` link to a sibling means the test never exercises the published artifact, and a broken publish passes its own tests.

### Verify the publish actually landed

Publishing is not done when `npm publish` exits 0. It is done when a clean install from the registry succeeds:

```
# Cwd = a scratch directory outside every repo
npm view [scope]/[name]@[version] version        # must print the version
npm install [scope]/[name]@[version]             # must succeed from a clean cache
```

Only then is the next package unblocked.

### Registry transients are expected

`E409` and checksum mismatches from GitHub Packages are transient. Wait 30 to 60 seconds and clean install again. Retry up to 3 times. **Never pass `--legacy-peer-deps`** to make an install succeed; that hides a real peer conflict. After 3 failures, escalate with `external-failure`.

---

## Registry and Publish Ordering

Three rules from a real incident where 18 packages were stranded off the registry and two consumer repos went red:

1. **Delete before push, never after.** The CI `detect` job snapshots registry state at run start. Deleting after that snapshot leaves publish jobs already stamped skip and strands the packages.

2. **Never `gh run rerun --failed` to recover a publish.** `detect` succeeds, so a failed-only re-run skips it and reuses the stale publish list. Recovery requires a new run from a new push.

3. **A push to `main` publishes every module absent from the registry**, not only those the commit touched. `detect` iterates all modules independent of the diff. Multi-module work therefore stages on a branch, and per-module publishing requires an otherwise complete registry.

---

## What Counts as Done

A target is done when all of the following hold, each with named evidence:

- [ ] The convergence loop reached two consecutive clean audit passes
- [ ] `npm run lint` exits 0 with zero warnings, run in the final iteration
- [ ] `npm install && npm test` from `_test/` exits 0 with zero failures, run in the final iteration
- [ ] Every enforcement grep passes and each was proven to fire first
- [ ] The plan's own gate for that target passes, including any asserted count
- [ ] Documentation for the target is complete, including `ROBOTS.md`
- [ ] `now.md` and `progress.md` of the plan written
- [ ] Committed

A target is **not** done because the code looks finished.

---

## The Things Most Likely to Go Wrong

1. **Skipping the second clean pass.** One clean pass is not convergence
2. **Asserting a gate without running it.** The exact failure that ships a defect behind green gates
3. **Trusting an empty grep that was never proven to fire**
4. **Publishing an adapter before its core is installable from the registry**
5. **Using `file:../` for a sibling dependency**, which makes the test pass while the package is broken
6. **Letting one oscillating module consume the whole run.** Cap at 5, escalate, move on
7. **Not writing `now.md` and `progress.md`**, so a context reset re-does or undoes finished work
8. **Adding a dependency to make a test pass.**
9. **`--legacy-peer-deps` to force an install through**
10. **Editing `AGENTS.md` directly** instead of `docs/` then `/finalize-docs`
11. **Treating an escalation as a halt.** Log it and continue with independent work
12. **Marking Bucket 3 "intentional" without writing the justification.** Undocumented deviation is Bucket 2
13. **Deleting a published package after pushing, not before.** The snapshot has already been taken
14. **Using `gh run rerun --failed` to recover a publish.** It skips `detect` and reuses a stale list
