# Planning System

This document tells how a developer and an AI agent keep track of long work. The work can continue across sessions that are days or weeks apart. The system is a folder of Markdown files and a small set of check scripts. It has no database. The discipline is the system.

## On This Page

- [Why This Exists](#why-this-exists)
- [Two Layers: Ephemeral and Persistent](#two-layers-ephemeral-and-persistent)
- [The Workspace Layout](#the-workspace-layout)
  - [The Plans Folder](#the-plans-folder)
  - [The Execution Folder of a Plan](#the-execution-folder-of-a-plan)
  - [The Notes Folder](#the-notes-folder)
  - [The Volatile Folders](#the-volatile-folders)
- [The Tracker](#the-tracker)
- [Plan File Format](#plan-file-format)
  - [Header](#header)
  - [Sections](#sections)
  - [Decisions](#decisions)
  - [Template](#template)
- [Modes](#modes)
- [Sessions](#sessions)
  - [Read order](#read-order)
  - [The autonomous word](#the-autonomous-word)
  - [Standing Permissions](#standing-permissions)
  - [The status line](#the-status-line)
  - [The closing message](#the-closing-message)
  - [A stop leaves an escalation](#a-stop-leaves-an-escalation)
  - [When the conversation drifts off-topic](#when-the-conversation-drifts-off-topic)
- [Plans Side by Side](#plans-side-by-side)
- [Units](#units)
- [Evidence and Checks](#evidence-and-checks)
- [The Release Question](#the-release-question)
- [The Verify Question](#the-verify-question)
- [Lineage](#lineage)
- [Lists Before Moves](#lists-before-moves)
- [Commits and Reports](#commits-and-reports)
- [The Manager File](#the-manager-file)
- [Close-Out](#close-out)
- [Backlog Format](#backlog-format)
- [The Roadmap](#the-roadmap)
- [How to Plan](#how-to-plan)
  - [Deciding whether something needs a plan](#deciding-whether-something-needs-a-plan)
  - [Writing a good purpose](#writing-a-good-purpose)
  - [Scoping units](#scoping-units)
  - [Using Out of scope aggressively](#using-out-of-scope-aggressively)
  - [When the plan changes mid-flight](#when-the-plan-changes-mid-flight)
  - [When a session stops](#when-a-session-stops)
- [Workflow Verbs](#workflow-verbs)
- [Two-Pass Audit](#two-pass-audit)
- [Common Pitfalls and Fixes](#common-pitfalls-and-fixes)
- [Automation](#automation)
- [Further Reading](#further-reading)

---
## Why This Exists

Long work in this workspace often continues across many AI conversations. Each conversation has a limited context. Without a persistent record, these problems occur:

- The original purpose drifts while side tasks collect.
- Discoveries are lost between sessions.
- Each conversation starts with the question "What were we doing?".
- Work that was found and deferred disappears.

The planning system prevents these problems. It is the persistent memory that completes the working memory of an AI session.

---

## Two Layers: Ephemeral and Persistent

| Layer | Lifetime | Granularity | Where | Tool |
|---|---|---|---|---|
| **Ephemeral working memory** | One conversation | Fine: tool calls and tactical steps | In memory | The todo list of the agent |
| **Persistent plan memory** | Across conversations | Coarse: a purpose and units | `__dev__/plans/` and `__dev__/execution/` | This system |

The two layers work together. The todo list of the agent tracks the work of this moment. The plan files track the work of the week. A session writes the persistent files when a unit closes and before the session ends.

---

## The Workspace Layout

The `__dev__/` folder is at the workspace root, above all repository clones. It is outside each git repository and is never committed. The rules of this document are tracked in the Superloom repository. The plan files are personal and local.

The root of `__dev__/` holds only these files: `ME.md`, `TRACKER.md`, `SUPERLOOM-MANAGER.md`, `secrets.json` and the `.env.*` files. It holds only these folders: `plans/`, `execution/`, `notes/`, `playground/` and `_to-delete/`. Nothing else is permitted. The marked block in [Organization Structure](org-structure.md#personal-workspace-dev) is the one list, and the layout check reads it.

A file name inside a folder is lowercase. The three Markdown files at the root have names in capitals, so a reader finds them first.

### The Plans Folder

```
__dev__/plans/
  backlog.md           Work that has no plan yet
  NNNN-<slug>.md       One file for each plan that is not closed
  history/
    NNNN-<slug>.md     Closed and replaced plans
```

One file holds one plan. After the plan closes, that file is the whole record of the plan. The slug is a short kebab-case description.

A plan number has four digits with leading zeros. A number never changes and is never used again. The tracker holds the last number in use. The next plan takes the number after it.

### The Execution Folder of a Plan

`__dev__/execution/NNNN/` holds the state of one plan. Its name is the plan number only.

| Entry | Holds | Present |
|---|---|---|
| `now.md` | The unit to do, the start state, the open items. 5 KB at most | Always |
| `progress.md` | One line for each closed unit or event | Always |
| `escalations.md` | One entry for each blocked item | Always |
| `recipes.md` | Recipes too long for the plan file | When needed |
| `tools/` | Scripts that only this plan needs | When needed |
| `evidence/` | Command output, measurements, dry-run output | When needed |
| `scratch/` | Files that a run can lose | When needed |

The folder exists while the plan is `running`. It can also exist for a `ready` plan when its dry-run output is too long for the plan file. When the plan closes, the folder moves to `_to-delete/`.

`now.md` has three sections, in this order: `## Start`, `## State` and `## Open`. Each open entry names the unit that closes it.

### The Notes Folder

`notes/` holds private notes that last, for example `notes/migration-log.md`. A note is there when a doc or a workflow names it, or when the owner keeps it.

- A note is not plan state, and it is not volatile. No plan moves a note to `_to-delete/` without the word of the owner.
- The first lines of a note tell its purpose and the date of its last check.
- A note does not repeat a doc. Knowledge that each user of Superloom needs goes to the docs.
- A note can name private projects. A public repository must not name them.

### The Volatile Folders

`playground/` holds experiments, probes and downloads. It has `downloaded-repos/` and `downloads/`. A file in it can be lost at any time. No plan and no tracked script depends on a file in it. One exception applies: a plan can name a path in `downloaded-repos/` as reading material.

`_to-delete/` holds what waits for deletion. It can be emptied at any time. Entries are grouped by the date of the move, in the form `_to-delete/YYYY-MM-DD/<name>/`. The plan that makes a move records it. No file in the workspace names a path inside `_to-delete/`. The folder has no README.

---

## The Tracker

`__dev__/TRACKER.md` is the entry point of each session. Its first line is `Last plan number: NNNN`. Then it has one table, with one row for each plan in `plans/`:

| Column | Holds |
|---|---|
| Plan | The number |
| Title | The plain name |
| State | `draft`, `ready`, `running`, `blocked` or `parked` |
| Mode | `continuous` or `split` |
| Touches | The repositories, folders and published packages that the plan changes |
| Blocked by | A plan, one unit of a plan, or `none` |
| Replaces | A plan number, or `none` |

| State | Meaning |
|---|---|
| `draft` | The planner writes it. The owner did not approve it |
| `ready` | Approved. It can start when nothing blocks it |
| `running` | It has an execution folder and a session works on it |
| `blocked` | Another plan touches the same things. The row names the blocker |
| `parked` | Stopped by the owner or by a missing condition. The plan file says why |

A closed plan leaves the table. After the table, the section `## Layout exceptions` lists each path that the layout does not permit for the moment. Each line names the path, the plan that owns it and the reason.

---

## Plan File Format

Each plan file has the same shape. An expensive model writes the plan. A less expensive model executes it. The executor does not ask questions, and it improvises when the plan has a gap. Thus each section is mandatory: a missing section becomes a question that the executor cannot ask.

### Header

| Field | Holds |
|---|---|
| Status | The tracker state, then `closed` or `replaced` in `history/` |
| Created, Last touched | Dates |
| Mode | `continuous` or `split` ([Modes](#modes)) |
| Touches | The repositories, folders and published packages that the plan changes |
| Blocked by | A plan, one unit of a plan, or `none` |
| Replaces, Replaced by | Plan numbers, or `none` ([Lineage](#lineage)) |
| Execution tier | The tier or the tier combination ([Model Tiering](../ai/model-tiering.md)) |
| Governing protocol | [Autonomous Execution](autonomous-execution.md), binding |
| Escalation policy | What stops a unit, and what is parked |
| Release policy | The answer to [the release question](#the-release-question), or "inapplicable" |

### Sections

The sections come in this order:

| Section | Holds |
|---|---|
| Provenance | The parent plan, the events that made this plan, what failed before and why, and what this plan replaces |
| Purpose | One paragraph: what done looks like |
| Out of scope | The adjacent work that is not included |
| Decisions | Four lists ([Decisions](#decisions)) |
| Locations | Each path the plan uses, written one time and never searched |
| Roles | Who writes, who runs, and the form of a handoff |
| Units | A table: a code, a plain name, the content and the exit test |
| Runs | Split mode only: which units each session does |
| Recipes | The exact commands that the execution tier runs |
| Ledger | Each target, when the plan has more than five targets |
| Steps | One checkbox for each unit |
| Loop-backs | A table that gives an action for each expected failure |
| Completion checklist | Items that a command can verify |
| Close-out | How this plan applies the [close-out](#close-out) |
| Discoveries | Dated findings that the plan did not expect |

The close-out adds a section `## Outcome` at the end.

Each command of a recipe is run at authoring time. Its real output goes into the plan. When the output is longer than one screen, it goes into `execution/NNNN/evidence/`, and the plan names the file. A command that the author did not run is a guess.

A recipe that changes a remote system and then reads it expects a late answer. It names the wait and the number of reads. It never repeats the change.

The loop-backs of each plan have a row for a fault that is older than the plan. The executor records the fault in a file that the row names, changes nothing for it and continues.

### Decisions

The decisions section has four lists. Two lists hold what is settled:

- **Settled by the owner.** One line for each decision, with a code.
- **Settled by the planner.** One line for each choice, with its reason and the date that the owner approved it.

Two lists hold what is open:

- **Open for the executor.** Each question has the unit that answers it and the rule that decides it.
- **Open for the owner.** Each question names the unit that stops until the owner answers.

The executor does not open a settled decision again. A decision that proves wrong is an escalation to a planner session.

A decision of the owner holds the date and the words of the owner. A standing rule of the owner is never an option in a question to the owner, and no plan has an exception to it. The standing rules are the roles of each tier, the choice of the tier, the docs-first rule and the rulings in [the manager file](#the-manager-file). When a plan and a standing rule disagree, the plan is wrong.

### Template

```markdown
# Plan NNNN - <Title>

> **Status:** draft
> **Created:** YYYY-MM-DD  **Last touched:** YYYY-MM-DD
> **Mode:** continuous | split
> **Touches:** <repositories, folders, packages>
> **Blocked by:** none
> **Replaces:** none  **Replaced by:** none
> **Execution tier:** <tier>
> **Governing protocol:** `docs/dev/autonomous-execution.md`, binding
> **Escalation policy:** <what stops a unit>
> **Release policy:** <same version for each named package | bump | inapplicable>

## PROVENANCE
## Purpose
## Out of scope
## DECISIONS
### Settled by the owner
### Settled by the planner
### Open - the executor decides by the rule given
### Open - the owner decides
## LOCATIONS
## ROLES
## UNITS
| Unit | Plain name | Content | Exit test |
|---|---|---|---|
## RUNS
## RECIPES
## LEDGER
## Steps
- [ ] U1 <plain name> - <description>
## Loop-backs
| Situation | Action |
|---|---|
## Completion Checklist
- [ ] <item that a command verifies>
## Close-out
## Discoveries
```

---

## Modes

| Mode | Meaning |
|---|---|
| `continuous` | One session runs the plan from the start to the end |
| `split` | The plan is cut into runs. One session does one run |

The planner chooses the mode by the size of the work and records it in the header. The owner can change it. Choose `continuous` when the work fits in one session, including waits. Choose `split` when a long ledger of similar targets, substantial authoring between gates, or the number of gates makes one session impractical.

In a split plan, `## Runs` lists each run and the reason for each cut. A gate unit is alone in its run. Proof or close-out work alone does not justify another cut. If a repair needs its own unit, append a letter to the preceding unit's code, such as `U3n`, without renumbering any existing unit.

---

## Sessions

### Read order

The owner starts a session with the prompt `dev mode. Continue plan NNNN.` The session reads these files, in this order:

1. `__dev__/TRACKER.md`.
2. `__dev__/execution/NNNN/now.md` of the plan that the owner names.
3. The last two lines of `__dev__/execution/NNNN/progress.md`.
4. Only the sections of the plan file that `now.md` names.

The session never reads the whole plan, the logs of a plan, or `plans/history/`. A conversation summary is never a source. When a summary and `now.md` disagree, `now.md` is correct.

A session that opens a `blocked` plan stops and tells the owner the blocker.

### The autonomous word

The owner can start a session with `dev mode, autonomous. Continue plan NNNN.` The word means that the owner does not watch the session. Each action that the plan names exactly is confirmed in advance, also an action that destroys something. [Authorization Boundary](autonomous-execution.md#authorization-boundary) has the four conditions.

An autonomous session ends a turn for three things only:

- An escalation. The session asks it at once, with one exact question. It does not wait for the end of the unit.
- A decision that the plan lists as open for the owner.
- A thing that only the owner can do, for example a login.

An autonomous session never uses `OWNER ACTION:` to confirm an action that the plan names exactly. Without the word, the session asks one time before each action of the plan that destroys something.

### Standing Permissions

A plan cannot name each fact of the world. Two permissions stand in each plan. The executor uses them without a question.

| Permission | The executor can do this | Conditions, all necessary |
|---|---|---|
| Consequence | Change a file that the plan does not name | The file is in a repository that the plan changes. The file states the old form of a rule, a name or a command that the plan changes. The change makes that statement agree with the new form, and it changes nothing else. The change starts no publish of a package |
| Goal already true | Count a step as done without its action | The state that the step makes is true before the step runs. An example is a branch to delete that is not there |

The executor records each use on the progress line of the unit, with the file or the step and what it saw. The closing message of the plan lists each use.

These cases are not in the permissions. Each one is an escalation:

- A file in a repository that the plan does not change.
- A change that adds a rule, or that changes the meaning of a rule.
- A destructive action on a target that the plan does not name.
- A result that differs from the plan in a number, a name or a count.
- A choice between two results that are both possible.

### The status line

Each report to the owner starts with the status line:

```
[NNNN U<n>] units <closed>/<all> | <activity>
```

The script `status.py` writes it from the `## Steps` of the plan file ([Automation](#automation)).

### The closing message

The last message of a session has three parts:

1. The status line.
2. A summary of five lines at most.
3. Exactly one of these endings:

| Ending | Means |
|---|---|
| `NEXT` | The next session can start. The owner prompt follows in a code block |
| `OWNER ACTION:` | One line names the one thing that only the owner can do, or one open decision of the owner. The owner prompt follows |
| `ESCALATE:` | The reason in one line. The owner gives the conversation to a planner thread |

A continuous session advances after the close check of each unit. In a split plan, one session does one run. A run of two units goes on to the second unit only when each line of the continue test of the plan is true. The owner starts each new session.

### A stop leaves an escalation

A session that stops before the end of its run writes an entry in `escalations.md` first. The entry holds three things: what the session did, the exact question, and the text that stopped the session, word for word. That text can be a line of the plan, a rule of the docs or an instruction of the tool. A stop with no entry gives the planner nothing to read.

### When the conversation drifts off-topic

When a side task appears, the session tells the owner at once. It has two options:

- **Quick capture.** Add the task to `backlog.md` and continue the plan. This is the default for small items.
- **New plan.** When the side task needs its own purpose and units, a planner session writes a new plan.

A session never abandons a plan in progress without a word. Drift detection is the most important behavior of this system.

---

## Plans Side by Side

Each plan names what it touches: repositories, folders and published packages. Two plans whose lists meet do not run together. The later plan is `blocked`, and it names its blocker. The blocker is a plan or one unit of a plan. The tracker shows which plan blocks which.

Before a session writes `now.md` or `progress.md`, it reads `now.md` again. A difference from the text that the session last read or wrote means that another session is active. The session then stops and tells the owner.

A planner session does not write `now.md` while an executor session runs the plan. It writes the plan file and the manager file. It writes `now.md` when the executor session is stopped, or at the preparation of the next run.

---

## Units

A unit is the step of a plan. Each unit has a code, a plain name and an exit test.

- Each open item names the unit that closes it.
- The unit that finds a question for the owner asks it. The question does not wait for a later unit.
- A gate unit starts with no open item carried into it.
- The last command of a unit is the close check. Its `CLOSE-CHECK: PASS` line goes on the progress line of the unit.
- Each unit has a budget of handoffs or of time. Past the budget, the unit closes at its checkpoint, and `now.md` tells where.
- The executor never rewrites the plan. A planner session does. A rule of the plan that proves wrong two times is an escalation.

A unit closes in this order. The last commit is pushed. The session writes `now.md` for the next unit. It adds one line to `progress.md`. Then the close check runs.

---

## Evidence and Checks

An evidence value is one of three things: a measurement, a path, or `PARKED:` with the name of its escalation. `N/A`, `TBD` and `pending` are not values.

A new check is proven before it is trusted. Plant a violation in the format that real files use. Make sure that the check fails. Then restore the file.

A new checker for code is attacked before it measures. Write one case for each form of the syntax that its rule names. The forms include a body with braces and a body without them. They also include a label, a comment at the end of a line, and a directive on the line of an opening brace. Measure the repositories only after each case gives the correct answer.

A search that proves that no old text is left removes each permitted sentence from a line first. Then it searches the rest of the line. A number in a backlog entry is a first estimate. Search each form of the text again before the plan names a number.

When two checks can do a job, use the more robust check, not the cheaper check. A check that is too slow for each cycle moves to a gate. It is not deleted.

---

## The Release Question

A plan can change a published package. Then the planner asks the owner before the plan is final: the same version, or a bump. The answer goes into the header field `Release policy`. A same-version answer names each package. That list names the exact registry deletions that the executor can make. [Release Policy Is Repository-Local](../ai/agent-configuration.md#release-policy-is-repository-local) tells where a repository declares its policy.

---

## The Verify Question

Some repositories have a verify run that takes hours. The component library is one: its browser gates and its fault rows take almost three hours. Such a repository gives each change a class, and the class decides how deep the run goes ([Match the Depth to the Change](local-ci-parity.md#match-the-depth-to-the-change)).

A plan that changes such a repository answers this question before it is final: which class does each of its commits get?

- The planner makes the change on a copy and runs the class script of the repository there. The plan records the class of each commit and the time of its run.
- A change that is the same in many repositories reaches such a repository as commits with no code change. New comments and a new lint rule are examples. A code change that the bulk change needs goes into a commit of its own.
- A plan does not put a light change and a heavy change into one push. One push gets the class of its heaviest file.
- A full run is planned one time for each plan, on the final content. The proof on a copy, the run before the push and the CI run of the same content are three runs of the same check. The plan names which of them it needs.

---

## Lineage

A plan number never changes. A plan that replaces another plan has `Replaces` in its header. Before the old plan moves to `history/`, it gets `Replaced by` and a reason.

When the old plan was running, the first unit of the new plan takes what it needs from the old execution folder. The old folder then moves to `_to-delete/`.

---

## Lists Before Moves

A plan that moves or removes existing things lists them first, in its ledger. The owner agrees to the list. Then the things move. An item that is not on the list does not move. Such an item is an escalation.

The agreement of the owner to the list is the approval of each item on it ([The autonomous word](#the-autonomous-word)).

---

## Commits and Reports

A commit on `main` has a short title that tells what was done. Its body lists the changes, one line each. [Commit and Attribution Policy](../ai/agent-configuration.md#commit-and-attribution-policy) has the full rule.

A report to the owner uses plain names. A code can follow a name in brackets, for example "the tools unit (U2)". A code alone is not a name.

---

## The Manager File

`__dev__/SUPERLOOM-MANAGER.md` is the note of the planner for the next planner thread. It holds four things:

- The position: which plans run, which wait, and why.
- The queue of plans that come next.
- The open decisions of the owner.
- The standing rulings of the owner.

A planner thread rewrites the file at its end. An executor never writes it.

The file points to a rule of the docs and does not repeat the rule. A lesson of a plan goes to the docs through `/learn` at the close of that plan, not into this file.

---

## Close-Out

A plan does not close while an escalation is open. The close-out has six steps:

1. Each escalation is resolved and becomes one line of the decisions of the plan.
2. The progress log becomes one line for each unit in `## Steps` and a short `## Outcome`. The outcome tells what shipped, with the commits, the versions and the run ids.
3. The lessons go to the docs through `/learn`. The plan lists them.
4. Unfinished work becomes backlog entries. An idea for a future module or feature goes to the roadmap.
5. A script that is worth reuse moves to `.devin/planning/` of the Superloom repository, or to the repository of its project.
6. The plan file moves to `plans/history/`. Its row leaves the tracker. `execution/NNNN/` moves to `_to-delete/`.

---

## Backlog Format

`backlog.md` holds tasks that a session found while it did something else. A `---` line separates two items. Each item has a small fixed header, then free text.

```markdown
# Backlog

Discovered tasks not yet attached to a plan. Reviewed when starting a new plan or when asked "what's next?".

---

**Added:** 2026-05-07  **Tag:** mongodb
Review index recommendations for the sessions collection - the write pattern changed after auth-store refactor and the current index may be suboptimal for the new query shape.

---

**Added:** 2026-05-07  **Tag:** mongodb
Implement `createSchema` in `js-server-helper-nosql-mongodb` (currently returns `NOT_IMPLEMENTED`). Discovered while writing auth-store tests.

---
```

**Header fields** (each item has both):

- `Added`: the date of the capture (YYYY-MM-DD).
- `Tag`: a short module or area name, for example `mongodb`, `auth`, `docs`, `ci` or `tests`. Use a tag that exists before you make a new tag.

The text after the header is free. More context is better. A future session must be able to act on the item without the discovery work again.

The backlog holds tasks only. Four kinds of item have a different home:

| Kind | Home | How |
|---|---|---|
| A lesson, a rule or a gap of the docs | The docs | `/learn`, in the session that finds it or at the close of its plan |
| An idea for a future module or feature of the framework | `ROADMAP.md` ([The Roadmap](#the-roadmap)) | A planner session adds the item |
| A proposed feature of a product | The feature ledger of the product ([Project Management](../principles/project-management.md#the-feature-ledger)) | A `proposed` row |
| A private fact that lasts | `notes/` ([The Notes Folder](#the-notes-folder)) | A note |

A session that cannot write a lesson at once can put it into the backlog. The entry names the plan that writes it into the docs. That plan is the plan that found the lesson, or the next plan that edits the docs.

An item leaves the backlog in one of four ways:

1. A new plan takes it. Remove the item, and name it in the provenance of the plan.
2. It is done or obsolete. Remove the item.
3. It is a lesson. `/learn` writes it into the docs. Remove the item.
4. It is an idea, a proposed feature or a private fact. Move it to its home. Remove the item.

A planner session reads the whole backlog before it writes a plan. Each item that is not a task leaves the backlog in that session.

Sweep the backlog before it has more than about 30 items. A backlog that is too long is the same as no backlog.

---

## The Roadmap

`ROADMAP.md` is at the root of the Superloom repository. It holds the shared intent of the framework: the modules and the features that are planned, and the event that starts each one. It is tracked and public. It is not a plan, and it has no dates.

- Each item has a title, a `Trigger` line and a short text. The text holds the design notes that are settled and the questions that are open.
- An item names no plan number, no date and no private project.
- A plan that takes an item names it in its provenance. The item leaves the roadmap when the work ships. The docs and the module catalog then hold it.
- A product does not use this file. A product records its proposed features in its feature ledger ([Project Management](../principles/project-management.md#the-feature-ledger)).

---

## How to Plan

The sections above tell how the files work. This section tells how to think before you write a plan file.

### Deciding whether something needs a plan

Not each task needs a plan file. Use this filter:

- **No plan.** A change that one session can complete, with a clear end: a bug fix, a README update, a missing field. Add each discovery to the backlog and continue.
- **A plan.** Work that continues across sessions, that touches many files or subsystems, or that can grow past its scope. When you think "I must note that for later" more than one time, you have a plan.

### Writing a good purpose

The `## Purpose` section is the most important part of the plan. Write it before the units.

A good purpose has these qualities:

- It tells the result, not the activity. Write "The verify path of the auth module uses the adapter pattern", not "refactor the auth module".
- A future session can test it, and say "done" or "X is missing".
- It fits in one paragraph. A purpose that needs two paragraphs is usually two plans.

### Scoping units

A unit is the measure of progress. One session can complete one unit.

- **Too big:** "Implement the adapter pattern". Split it into design, scaffold, implementation, tests and docs.
- **Too small:** "Add one import statement". Put it into the unit around it.
- **Correct:** "Write the loader of `auth.js` again, so that it injects the store adapter through `Lib`". It is concrete, it fits one session, and a test can verify it.

Write each unit that you can see before the start. Surprises go into `## Discoveries`.

### Using Out of scope aggressively

Each temptation that `## Out of scope` names is a drift that cannot occur. Be specific:

```markdown
## Out of scope
- Migrating the dynamodb store adapter (separate plan)
- Changing the auth public API surface
- Updating other modules that depend on auth
```

When a side task appears, read this list first. When the list names the task, add it to the backlog and continue. No discussion is necessary.

### When the plan changes mid-flight

A plan can change. Only a planner session changes it. When the executor finds that the purpose or the scope is wrong, it escalates. The planner session then does these steps:

1. Edit `## Purpose` to agree with the work.
2. Add a `## Discoveries` entry that tells why the scope changed.
3. Edit `## Out of scope` to agree with the new limits.

Do not abandon the plan file for a new plan, unless the new scope is different work. A corrected purpose is more honest than two plans that are half done.

### When a session stops

A planner session answers a stop with these rules, in this order:

1. Read the entry in `escalations.md` first. When the file has no entry for the stop, ask the owner for the last message of the session. Change no file before you have that text.
2. A standing rule of the owner decides before the plan decides ([Decisions](#decisions)). Ask the owner only when two standing rules disagree.
3. Write the smallest text that answers the question. Add no new stop condition, no new mode and no advice about the tool. Before you write a line, ask one question: can this line stop a session that works today?
4. State a fact about the tool only after you saw it work in the tool of the owner. A page of the tool's documentation is not proof.
5. Follow the rule for `now.md` in [Plans Side by Side](#plans-side-by-side).

---

## Workflow Verbs

Seven operations cover each usual transition. Each verb maps to a file change, so a person can do it by hand.

| Verb | What | File change |
|---|---|---|
| **author** | Write a new plan | Create `plans/NNNN-<slug>.md` with `Status: draft`. Add its row to the tracker. Set `Last plan number` |
| **activate** | Start an approved plan | Set the status to `running`. Create `execution/NNNN/` with `now.md`, `progress.md` and `escalations.md`. Create the work branches |
| **run** | Do the next run | Follow the read order. Do the units of the run. Write `now.md` and `progress.md` |
| **amend** | Change a plan | A planner session edits the plan file and adds a `## Discoveries` entry |
| **close** | Close a complete plan | The six steps of [Close-Out](#close-out) |
| **replace** | Replace a plan with a new plan | The steps of [Lineage](#lineage) |
| **status** | Show the position | Read the tracker, `now.md` and the last lines of `progress.md` |

---

## Two-Pass Audit

A workflow that nobody measures drifts silently. To measure it, audit one target two times. The first pass runs the workflow. The second pass is independent and does not know the first result. Compare the findings. A finding that only the second pass caught is a gap of the workflow. Record it in `## Discoveries` of the plan, and send the lesson through `/learn`. Do not only fix the target. Independence is the whole mechanism. Run the second pass in a new agent that shares no context with the first pass.

---

## Common Pitfalls and Fixes

| Pitfall | Effect | Recommended approach |
|---|---|---|
| Backlog items of one word (`refactor`, `tests`) | Nobody can act on them without the discovery work again | Each item holds enough context to act on it alone |
| A plan with more than 30 open units | The plan is really an epic | Split it into plans with one purpose each |
| No `## Out of scope` section | Drift is almost certain | Always write it, also when it holds "(none)" |
| A move to `history/` with no status change | The status and the location disagree | Edit the file, then move it |
| A product roadmap in this system | A roadmap belongs in `ROADMAP.md` ([The Roadmap](#the-roadmap)) | `ROADMAP.md` is for the framework. A product uses its feature ledger |
| A lesson that stays in the backlog | Nobody reads it, and the next session repeats the failure | `/learn` writes it at the close of the plan that found it |
| An executor that edits the plan | The plan no longer records what the planner decided | The executor escalates. A planner session amends |
| A plan that gives the sidekick an edit | The plan contradicts the Fusion rules, and a session stops on the difference | No plan changes the roles ([Model Tiering](../ai/model-tiering.md#owner-vocabulary)) |
| A planner that answers a stop without its text | The fix answers another problem and adds text that stops the next session | [When a session stops](#when-a-session-stops) |
| A fix for a stop that changes the tier or adds a stop condition | Sessions that worked stop | The owner chooses the tier. The fix is the smallest text |
| A file in `__dev__/` that the layout does not permit | The next session cannot find the state | Move it by a plan ledger, or add a layout exception to the tracker |

---

## Automation

The scripts in `.devin/planning/` of the Superloom repository check the rules of this document. Each script finds the workspace root as the first folder above itself that holds `__dev__/`. Each script has a `selftest` argument that plants a violation.

| Script | Does |
|---|---|
| `status.py` | Prints the status line from the plan file |
| `now-check.py` | Checks the shape of `now.md` |
| `close-check.py` | The close check of a unit. Prints `CLOSE-CHECK: PASS` or `CLOSE-CHECK: FAIL` |
| `writes-check.py` | The handoff check of [Fusion Handoff Checks](../ai/model-tiering.md#fusion-handoff-checks) |
| `layout-check.py` | Compares `__dev__/` with the marked layout block and the tracker exceptions |
| `guard-check.py` | Checks the memory guard of each repository: the copies and the scripts that start it. The rule is [Testing - Containment](../principles/testing.md#containment) |
| `hook.py` | The session-start message, and the stop test at the end of a turn |
| `setup-workspace.py` | Writes the workspace hook file and the empty layout, `notes/` included |

The files are the source of truth. A person can do each verb by hand, and the scripts only check the result.

---

## Further Reading

- [Organization Structure](org-structure.md#personal-workspace-dev): the layout block of `__dev__/`, and where skills and workflows live
- [Autonomous Execution](autonomous-execution.md): the escalation log, the progress log and the resume rule
- [Agent Configuration](../ai/agent-configuration.md): the session modes, the commit rule and the hooks
- [Migration Pitfalls](../languages/js/pitfalls-migration.md): the journal pattern that this system extends to work in progress
