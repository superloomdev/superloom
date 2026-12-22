# Model Tiering

AI-assisted development uses models with different costs and capabilities. Each tool call sends the accumulated conversation again. The total cost grows with the product of the number of calls and the context size. Model tiering assigns work to the least expensive tier that can do it correctly. Plan files are the interface between tiers. Experience with the framework shows that a well-written workflow runs accurately on an inexpensive model.

The workflow supplies the precision, not the model.

## On This Page

- [The Two Tiers](#the-two-tiers)
- [Owner Vocabulary](#owner-vocabulary)
- [Fusion Handoff Checks](#fusion-handoff-checks)
- [The Division of Labor](#the-division-of-labor)
- [Plans as the Interface](#plans-as-the-interface)
- [Session Discipline](#session-discipline)
- [Hand-off Within a Plan](#hand-off-within-a-plan)
- [Token Discipline Within a Session](#token-discipline-within-a-session)

---
## The Two Tiers

| Tier | Character | Paid for |
|---|---|---|
| **Reasoning tier** | The most capable model available | Judgment: resolving contradictions, designing standards, authoring documents and workflows, deciding what correct means |
| **Execution tier** | The least expensive model that follows procedures reliably | Throughput: running workflows, sweeps, full-file verification reads, commits, pipeline watching |

The boundary is judgment. Work with written steps belongs to the execution tier, regardless of its importance. Work that requires a choice among defensible options belongs to the reasoning tier, regardless of its size. The criterion is ambiguity, not importance.

## Owner Vocabulary

Short words the owner uses to name the session setup. Every agent understands them without asking:

| Word | Meaning | Who reads and decides | Who edits and runs |
|---|---|---|---|
| **High** | One session on the reasoning tier alone | The session | The session |
| **Low** | One session on the execution tier alone | Nobody. The session follows a written plan and stops at owner gates | The session |
| **Fusion** | One session: a reasoning-tier lead plus an execution-tier sidekick | The lead: reads the code, decides, and authors every tracked file | The lead edits. The sidekick runs commands and reports |
| **Lean Fusion** | Fusion with minimal reading by the lead. Applies only when the owner names it | The lead, from reports only | The sidekick, including reading the plan |

**Fusion rules**, the default whenever a tool pairs a lead with a sidekick:

- **The lead authors.** The lead writes every character of source, tests, specs, data, configuration and documentation, after reading the code it changes.
- **The sidekick runs.** Installs, builds, checks, test suites, probes, publication steps from a written recipe, and pipeline or device waits. It reports exit codes, counts, each failing test's name with its expected and actual values, and artifact paths.
- **The sidekick edits no file outside its scratch folder.** Files that a script produces, such as generated docs, a lockfile, or evidence, are script outputs. Declare them in the brief. The lead reviews them. The sidekick reports a needed fix. It does not make the edit. It deletes only files it created in that handoff.
- **The lead commits; the sidekick publishes.** A commit message is authored content, so the lead stages and commits. The sidekick pushes, publishes, dispatches and watches CI from the brief's exact commands.
- **A workflow keeps its steps and changes hands.** The lead performs authoring and mutation steps. The sidekick runs command and verification steps.
- **The boundary has a mechanical check** ([Fusion Handoff Checks](#fusion-handoff-checks)). The lead stages its work before each handoff. It then takes a snapshot. The sidekick is responsible for any change after the handoff outside its scratch folder and the declared outputs. The lead restores the change and repeats the handoff.
- **The sidekick never ends a handoff to save context** where the tool summarizes a full context automatically. A context usage counter is then not a budget ([pitfall](../dev/pitfalls.md#rule-delivery)). A report that names context as its reason is answered with "continue", never with a narrower brief.
- **No plan changes the roles.** A plan never gives the sidekick an edit. A comment line and a blank line are edits. A decision of a plan cannot make an exception. Only Lean Fusion changes the roles, and only the owner names it.
- **The rules are over the tool.** A tool that pairs a lead with a sidekick can tell the lead to give each larger edit to the sidekick. That instruction does not apply. The lead writes each edit with its own tools, however large the edit is. The sidekick never applies a patch that the lead wrote. This difference is not a reason to stop or to ask ([pitfall](../dev/pitfalls.md#rule-delivery)).
- **The owner chooses the tier.** The plan header names the tier that the owner chose. A planner and an executor never change the tier. They never propose another tier as the fix for a problem, and they never stop a session because of its tier.
- **Bulk mechanical editing is not Fusion work.** A workspace-wide rename or sweep runs as a Low session from a written plan, or under Lean Fusion when the owner names it.

The reason: a sidekick that authors makes the lead pay three times for one change. The lead writes a brief, the sidekick re-reads the same sources to act on it, and the lead reviews and reworks the result. A wrong guess arrives as a plausible diff. When the lead authors, the judgment is spent once, and the sidekick's low cost goes where it is safe: running, waiting and reporting.

**Lean Fusion rules**, for when the owner names it because the reasoning tier's tokens are the scarce resource:

- **The lead reads only** the pasted session prompt, the last lines of the `progress.md` of the plan, and the sidekick's reports. It opens another file only when a report's decision line names it.
- **The lead has only these tasks.** Give one-line handoffs ("next unit" or "continue"). Answer a decision line in three lines or fewer, with one choice. Make design decisions that no written plan settles. Give owner-level approvals. Review the run's commits once at the end.
- **The sidekick does everything else:** reads the plan and briefs, edits, runs gates, commits and pushes to work branches. It updates the state files of the plan and writes the next session prompt.
- **One handoff is one unit** under an hour. End at a clean boundary. The report has at most fifteen lines. Its fields are `UNIT`, `COMMITS`, `GATES`, `OUTSIDE-BRIEF`, `DECISION`, `WARN`, and `NEXT`. Give options and a recommendation for the decision, or "none".
- **If the sidekick fails one unit twice**, it reports a decision line. The lead answers. The lead takes over hands-on work only if the sidekick fails that unit twice more after the answer.

## Fusion Handoff Checks

A sidekick cannot tell which files the lead made, so the checks never ask it to. Ownership is decided by state captured before the handoff, and every difference after it is named.

| Check | Rule |
|---|---|
| Ownership | The lead stages work in each repository. Immediately before the handoff, it records a snapshot of every repository file and of the workspace folder. A rewritten file with the same content ID as the staged version is unchanged byte for byte. This can follow a restored mutation or regeneration. It counts as touched, not as a write. The snapshot holds each file's path, size, and modification time, each repository's commit, and each staged file's content ID |
| Scratch | The brief names one scratch folder. The sidekick creates files only there and in the system temporary folder, and deletes only files it created in that handoff |
| Declared outputs | The brief lists the paths that the scripts it runs may rewrite (generated docs, lockfiles, evidence). A change there is reported as script output for the lead to review, not as a write |
| After the handoff | A verify step compares the current state with the snapshot. It prints added, changed, or deleted files outside the scratch folder and declared outputs. It also prints each new commit. A touched file counts separately and is not a change. The count must be zero. The lead restores anything else |
| Stop rules | Each step runs once. A transient registry error gets the documented retries. The same error twice stops that step: the sidekick reports the exact error lines and continues with the next independent step. It never edits a file, changes a command or disables a check to make a step pass, and never stops to save context |
| Report evidence | Every identifier in a report (run, commit, version, URL) is copied from the output of the command that established it. The lead confirms that a CI run's commit is the commit that was pushed |
| Lead takeover | A step that fails twice for the same reason after the lead's answer becomes the lead's |

The lead does not edit the workspace while it waits for a handoff. If it must edit during a non-blocking handoff, it first takes a new snapshot. A sidekick can remove a file it thinks is stale even with good intentions. A misunderstood rule can go unnoticed until someone needs the file. The snapshot makes each such act visible as a named line for the lead to review.

## The Division of Labor

| Work | Tier | Why |
|---|---|---|
| Writing and amending standards, principles, skeletons | Reasoning | Every downstream file inherits the decision |
| Authoring and revising workflows | Reasoning | Judgment removed here is judgment the execution tier never needs |
| Long-horizon planning, contradiction resolution | Reasoning | The plan is the interface. Its quality limits all later work |
| Executing a workflow end to end | Execution | The seven properties of [Workflow Authoring](workflow-authoring.md) exist precisely to make this safe |
| Mechanical sweeps, renames, full-file double reads | Execution | High token volume, zero ambiguity |
| Verification passes, lint and test loops, CI watching | Execution | Written pass conditions, no judgment |
| Website builds, compilations, pushes and publication per written instructions | Execution | Procedural |

**The reasoning tier does not spend its context on mechanical volume.** Full-file verification reading belongs to the execution tier, even if the reasoning tier found that it was necessary. The reasoning tier writes the instruction into the plan and ends its session.

The table assigns work to a tier. In a Low session, the execution tier edits and runs commands. In Fusion, the sidekick only runs commands and reports from the execution rows. The lead makes edits ([Owner Vocabulary](#owner-vocabulary)).

## Plans as the Interface

Tiers cooperate through the persistent plan files of the [Planning System](../dev/planning.md), not through shared conversation context:

- The reasoning tier ends a session by writing decisions, dispositions, and next steps in the plan. Include enough detail for a fresh execution session to proceed without another briefing.
- The execution tier starts from the plan, executes against it, and writes results and surprises back into it.
- Anything the execution tier finds that requires judgment goes into the plan as an open question, not into an improvised decision.

A plan entry that cannot be executed without asking what it means is a defect of the reasoning session that wrote it.

## Session Discipline

- **One phase, one session.** Long conversations are the cost multiplier, since every call re-sends everything. End sessions at phase boundaries. Write state to the state files of the plan (`now.md`, `progress.md`). Start the next phase clean.
- **Never mix authoring and mechanical execution in one session.** A design discussion dragging behind a sweep pass taxes every remaining call with dead context.
- **A session states its plan position at start** (which plan, which unit) and writes the state files of the plan at end. An executor never edits the plan file itself. The ritual is what makes fresh sessions cheap.
- **A long run starts a session; it never ends a long one.** A waiting session is not free: a tool can re-send the waiting lead's whole context at intervals to keep it cached. Start a run of an hour or more in a fresh session, while the context is small.

## Hand-off Within a Plan

**One session with a sidekick (the default when the tool offers it).** A lead on the reasoning model and a sidekick on the execution model share one session under the Fusion rules of [Owner Vocabulary](#owner-vocabulary). The lead decides, authors every tracked file, reviews generated output and contact sheets, and talks to the owner. The sidekick runs the gates and the commands the lead names, and reports with numbers and artifact paths. Steps carry no tier tags, nobody stops for a model switch, and no tier guard runs. The progress file and the plan remain the memory between sessions, and numbers in evidence still come only from scripts.

**Two sessions, switched by hand (when no sidekick is available).** If a plan alternates between judgment and execution, tag each step `[HIGH]` (reasoning) or `[LOW]` (execution). The two tiers hand off through the progress file, not through conversation:

- **`now.md` of the plan carries a `TIER` field** beside the plan, part and step. It names the tier that owns the next step. Whoever finishes a step writes the next step's tier, prints exactly `>>> SWITCH TO LOW <<<` or `>>> SWITCH TO HIGH <<<`, and ends the turn. The owner switches the model and says "continue".
- **A tier switch is a hard stop.** Before starting a step, compare its tag with `TIER`. If they differ, write the step's tier. Print the switch line and stop. Do not start the step in the same turn. Do not chain a step of the other tier because the owner said "continue".

  If the owner's tier does not match the file, report the difference without doing the work. A skipped handoff is silent because the model that skipped it is the one that would have noticed.
- **The boundary is mechanical, not a convention.** A tier guard runs before every commit. It fails if `TIER` is `LOW` and a changed path belongs to the reasoning tier. Those paths include tests, specs, API data, sample data, roster and icon data, `notes.md`, constitution docs, decision records, and plan files. The execution tier can run, regenerate, commit, and push. It cannot author a decision, test, spec value, fidelity classification, or numeric evidence value.

  Prove that the guard rejects a planted forbidden file under `LOW`. Record the proof before you trust the guard.
- **The reasoning tier reads a fixed briefing pack** that the plan names. The pack contains the decision record and the rows in scope. It contains the authoring guide, behavior reference, one exemplar, current defects list, and latest contact sheet. Do not read raw logs, plan history, or the progress file beyond its header. The execution tier puts the necessary information in the pack. Scripts write its numbers, not people.
- **Existing workflows are execution-tier work even in a reasoning-tier plan.** Run module audits, publishes, documentation propagation, clean installs, and CI watching through their workflows. Mark them `[LOW]` in the plan. The reasoning tier does not spend context on them.

## Token Discipline Within a Session

Rules that hold for both tiers, hardest-won first:

- **Batch before acting.** Run the complete detection pass once, collect all findings, then fix file by file with one edit call each. Alternating detect-fix-detect multiplies calls against a growing context.
- **Blocking calls for short commands.** Any command expected under half a minute runs blocking: one call, no polling round-trips. Non-blocking with status polls is reserved for genuinely long jobs.
- **One combined sweep command** per target, with labeled sections, instead of one command per pattern.
- **Read with intent.** The reasoning tier reads sections and greps first, whole files only when authoring against them. The execution tier reads whole files when its workflow demands it, and that demand stays in the workflow.
- **Parallelize independent calls.** Independent reads and searches go in one batch, not sequential turns.
- **Broad retrieval at most once per session**, with a narrow question. Repeated exploratory searches over a known codebase are targeted reads that lost their way.
