---
description: Author, activate, run, amend, close, and replace plans - the persistent memory layer for multi-session work. Handles the author, activate, run, amend, close, replace, and status verbs.
---

# Plan Workflow

This workflow manages the plans of the workspace. A plan is the memory that continues across sessions and agents. The source of truth is `docs/dev/planning.md`. This workflow gives the operations for each usual transition.

An expensive model writes a plan. A less expensive model executes it. The executor does not ask questions, and it improvises when the plan has a gap. The authoring contract below exists because of this difference.

## Operating Principle

> **A plan is a handoff artifact.** A model that cannot ask questions must be able to execute it.
> Each path is in the Locations section of the plan. Each command can be copied and run as written.
> Each unit has an exit test. Each judgment call is decided in the plan.

## When To Run

- Write a new plan for work that continues across sessions
- Start a plan that the owner approved
- Continue a plan in a new session
- Change a plan, close it, or replace it
- Show the position of the work

## The Files

All paths are relative to the workspace root.

| File | Holds |
|---|---|
| `__dev__/TRACKER.md` | `Last plan number`, one row for each plan, the layout exceptions |
| `__dev__/plans/NNNN-<slug>.md` | One plan |
| `__dev__/plans/backlog.md` | Work that has no plan yet |
| `codebase-superloom/ROADMAP.md` | The future modules and features of the framework |
| `__dev__/plans/history/` | Closed and replaced plans |
| `__dev__/execution/NNNN/now.md` | The unit to do, the start state, the open items |
| `__dev__/execution/NNNN/progress.md` | One line for each closed unit or event |
| `__dev__/execution/NNNN/escalations.md` | One entry for each blocked item |
| `__dev__/SUPERLOOM-MANAGER.md` | The note of the planner for the next planner thread |
| `__dev__/notes/` | Private notes that last. Not plan state: a plan does not move a note |

The scripts are in `codebase-superloom/.devin/planning/`. Each script has a `selftest` argument.

## Verbs

| Verb | Who | What |
|---|---|---|
| **author** | Planner | Write a new plan |
| **activate** | Planner | Start an approved plan |
| **run** | Executor | Do the next run of a running plan |
| **amend** | Planner | Change a plan |
| **close** | Executor | Close a complete plan |
| **replace** | Planner | Replace a plan with a new plan |
| **status** | Any | Show the position |

## Author

1. Read `Last plan number` in `__dev__/TRACKER.md`. The new plan takes the next number.
2. Read `__dev__/plans/backlog.md`. Take the items that the plan covers. Send each item that is not a task to its home (`docs/dev/planning.md` - Backlog Format).
3. Write `__dev__/plans/NNNN-<slug>.md` in the format of `docs/dev/planning.md` - Plan File Format. Set `Status: draft`.
4. Fill the header. `Touches` names each repository, folder and published package that the plan changes.
5. When the plan can change a published package, ask the owner: the same version, or a bump. Write the answer in `Release policy`.
6. When the plan moves or removes existing things, write the list in the ledger. The owner agrees to the list before the plan is final. Name each action that destroys something in the roles section of the plan, as one authority line.
7. Run each command of the recipes. Put the real output in the plan, or in `__dev__/execution/NNNN/evidence/` when it is long.
8. Check the [No-Questions Authoring Contract](#the-no-questions-authoring-contract).
9. Add the row of the plan to the tracker with the state `draft`. Set `Last plan number`.
10. Give the plan to the owner for approval. After approval, set the state to `ready`.

## Activate

1. Compare the `Touches` line with each `running` plan of the tracker. When the lists meet, set the state to `blocked` and name the blocker. Stop.
2. Set `Status: running` in the plan file and in the tracker.
3. Create `__dev__/execution/NNNN/` with `now.md`, `progress.md` and `escalations.md`.
4. Write `now.md`: the first unit, the start state of each repository, and the plan sections to read.
5. Create the work branches that the plan names.
6. Add one line to `progress.md`. End with `NEXT` and the owner prompt `dev mode, autonomous. Continue plan NNNN.` Leave out `autonomous` when the owner wants to confirm each action that destroys something.

## Run

1. Read `__dev__/TRACKER.md`. When the plan is `blocked`, stop and tell the owner the blocker.
2. Read `__dev__/execution/NNNN/now.md`.
3. Read the last two lines of `__dev__/execution/NNNN/progress.md`.
4. Read only the plan sections that `now.md` names. Do not read the whole plan, the logs of a plan, or `plans/history/`.
5. Do the units of the run. A conversation summary is never a source.
6. Before you write `now.md` or `progress.md`, read `now.md` again. When it changed, another session is active. Stop and tell the owner.
7. Close each unit: push the last commit, write `now.md` for the next unit, and add one line to `progress.md`.
8. Run `close-check.py NNNN` as the last command of the unit. Put its `CLOSE-CHECK: PASS` line on the progress line.
9. Go on to a second unit only when each line of the continue test of the plan is true.
10. End with the closing message: the status line, a summary of five lines at most, and one of `NEXT`, `OWNER ACTION:` or `ESCALATE:`.
11. When you stop before the end of the run, write the entry in `escalations.md` first. It holds what you did, the exact question, and the text that stopped you, word for word (`docs/dev/planning.md` - A stop leaves an escalation).

`status.py NNNN U<n> "<activity>"` prints the status line. The executor never rewrites the plan. A rule of the plan that proves wrong two times is an `ESCALATE:`.

With the word `autonomous` in the owner prompt, the executor does each action that the plan names exactly. It asks for no second confirmation. It asks at once when it has an escalation (`docs/dev/planning.md` - The autonomous word).

Before an escalation, read the standing permissions (`docs/dev/planning.md` - Standing Permissions). When one applies, use it, record it, and go on.

## Amend

Only a planner session amends a plan. To answer a stop, follow `docs/dev/planning.md` - When a session stops. Read the escalation first. Write the smallest text that answers it. Do not write `now.md` while a session runs the plan.

1. Edit the plan file. A settled decision changes only by a new decision line with its date.
2. Add a `## Discoveries` entry that tells what changed and why.
3. When the next unit changes, write `now.md` again.
4. Set `Last touched` to today.

## Close

1. Make sure that `escalations.md` has no `OPEN` entry. A plan does not close while an escalation is open.
2. Write each resolved escalation as one line of the decisions of the plan.
3. Write one line for each unit in `## Steps`. Add `## Outcome`: what shipped, the commits, the versions, the run ids.
4. Send the lessons to the docs through `/learn`. List them in the plan.
5. Write each item of unfinished work as a backlog entry. An idea for a future module or feature goes to `ROADMAP.md` of the Superloom repository.
6. Move each script worth reuse to `codebase-superloom/.devin/planning/` or to its project repository.
7. Set `Status: closed`. Move the plan file to `__dev__/plans/history/`. Remove its row from the tracker.
8. Move `__dev__/execution/NNNN/` to `__dev__/_to-delete/<today>/`.
9. From the workspace root, run `python3 codebase-superloom/.devin/planning/layout-check.py` after the last close-out edit. Require `LAYOUT: PASS`. If it fails, fix the finding and run the check again before you report closure.
10. End with `NEXT` and tell the owner that the plan is closed.

## Replace

1. Author the new plan with `Replaces: NNNN` in its header.
2. In the old plan, set `Replaced by` with the new number and a reason. Set `Status: replaced`.
3. When the old plan was running, the first unit of the new plan takes what it needs from the old execution folder. Then the old folder moves to `_to-delete/`.
4. Move the old plan file to `__dev__/plans/history/`. Remove its row from the tracker.

## Status

Read the tracker, `now.md` of each running plan, and the last two lines of each `progress.md`. Report the status line of each running plan. Use plain names in the report. A code can follow a name in brackets.

## Mandatory Plan Sections

When a plan does not have all of these sections, it is not executable. Do not hand it off.

| Section | Contains |
|---|---|
| Header | Status, Created, Last touched, Mode, Touches, Blocked by, Replaces, Replaced by, Execution tier, Governing protocol, Escalation policy, Release policy |
| Provenance | The parent plan. The events that made this plan. What failed before, and why. What this plan replaces |
| Purpose | One paragraph: what done looks like |
| Out of scope | The adjacent work that is not included |
| Decisions | Four lists: settled by the owner, settled by the planner, open for the executor, open for the owner |
| Locations | Each path that the plan uses |
| Roles | Who writes, who runs, the form of a handoff, and the authority line: each action of the plan that destroys something |
| Units | A code, a plain name, the content and the exit test of each unit |
| Runs | Split mode only: the units of each session |
| Recipes | The exact commands of the execution tier |
| Ledger | Necessary when the plan has more than five targets |
| Steps | One checkbox for each unit |
| Loop-backs | A table that maps each expected failure to an action |
| Completion checklist | Items that a command can verify |
| Close-out | How the plan applies the six close-out steps |
| Discoveries | Dated findings that the plan did not expect |

## The No-Questions Authoring Contract

The executor does not ask questions, and it improvises when the plan has a gap. Before the handoff, the author verifies each item:

- [ ] Each path is in the Locations section of the plan. Do not write "the module directory".
- [ ] Each command can be copied and run as written. The only placeholders are bracketed tokens that the ledger resolves.
- [ ] Each unit has an exit test: an exit code, an exact string, or an emptiness check. Do not write "looks correct".
- [ ] Each expected failure has a loop-back. A failure is never implicit.
- [ ] Each judgment call is decided in the plan text. When a step says "judge each hit", the plan writes the criteria.
- [ ] Each read-only command was run, and its output is in the plan or in a named evidence file.
- [ ] Each open question names the unit that answers it, and the rule or the owner that decides it.
- [ ] Each move has a line in the ledger that the owner agreed to.
- [ ] Each action that destroys something names its exact target, and a check runs before it.
- [ ] Work over many targets has a ledger, so the progress stays after a crash.
- [ ] The close-out applies the six steps.
- [ ] Before a recipe deletes a remote branch, check that the branch exists on that remote. If it is absent, skip the delete.
- [ ] When a recipe deletes the only version of a package, accept the exact `404 Package not found` as evidence of absence. Other errors do not establish absence.
- [ ] List each shipped file that a plan rule can change in the changed-file ledger. Do not list only the entry files.
- [ ] When the plan changes a language document, name each workflow file compiled from that document.
- [ ] When a planned change makes a check invalid, remove the check before you make the change.
- [ ] The Roles section of the plan has one line for the standing permissions. The line names each repository that the plan changes.

## Anti-Patterns to Reject at Authoring Time

- "Run the audit and fix what it finds" with no criteria
- "Verify it works"
- "Repeat for each module" without a ledger
- A command that the author did not run
- A unit whose failure mode the author cannot describe
- An open question that names no unit
