# Agent Configuration

These rules define agent configuration files, their contents, and their size limits in the Superloom workspace. The limits reduce the recurring cost of standing context. The configuration is tool-neutral. It works unchanged across agent products and their configuration conventions.

## On This Page

- [The File Set](#the-file-set)
- [AGENTS.md: the Open Standard](#agents-md-the-open-standard)
- [AGENTS.md Is Compiled, Never Authored](#agents-md-is-compiled-never-authored)
- [Session Modes and Code Words](#session-modes-and-code-words)
- [The Size Budget](#the-size-budget)
- [What Belongs In and Out](#what-belongs-in-and-out)
- [Tool-Specific Folders](#tool-specific-folders)
- [Repository Independence](#repository-independence)
- [Module-Level ROBOTS.md](#module-level-robots-md)
- [Personal Configuration](#personal-configuration)
- [Working Memory: MEMORY.md](#working-memory-memory-md)
- [Owner Reports](#owner-reports)
- [Commit and Attribution Policy](#commit-and-attribution-policy)
- [Release Policy Is Repository-Local](#release-policy-is-repository-local)
- [Hooks and Command Guards](#hooks-and-command-guards)
  - [Command guards](#command-guards)
- [Autonomous Execution](#autonomous-execution)

---
## The File Set

| File | Scope | Committed | Purpose |
|---|---|---|---|
| `AGENTS.md` | Constitution repository root | Yes | Canonical standing rules for the workspace |
| `ROBOTS.md` | Each module | Yes | Compact per-module API reference: signatures, return shapes, critical behavior |
| Workflow files | Tool folder in the repository that owns the procedure | Yes | Step-by-step procedures invoked on demand. See [Workflow Authoring](workflow-authoring.md) |
| Personal meta-instructions | Workspace root tool folder | No | Individual operating preferences, not framework rules |
| `MEMORY.md` | Adopted project root | Yes | Working memory: current state, the reasons behind changes, measurements, pitfalls ([Working Memory](#working-memory-memory-md)) |

## AGENTS.md: the Open Standard

`AGENTS.md` is a cross-vendor open convention: a Markdown file that agent tools load as standing context. Superloom keeps one canonical file at the constitution repository root.

Rules:

- **One canonical `AGENTS.md` in the workspace**, at the constitution repository root
- **No copies or symlinks in dependent repositories.** A second path creates a second distribution surface and can drift from the source
- **Vendor-neutral content.** Nothing in the file assumes a specific agent product. Product-specific needs are handled by pointers (see [Tool-Specific Folders](#tool-specific-folders)), not duplicated content
- **The file serves the ambient case.** Lifecycle operations (creating a module, publishing, reviewing) remain workflow territory

## AGENTS.md Is Compiled, Never Authored

> **`AGENTS.md` is a derived artifact, compiled from `docs/`. It is never edited directly. To change a rule: change the source document, then run the compile workflow.**

This is the Golden Rule of agent configuration. A direct edit to `AGENTS.md` can state rules that the documentation does not contain. Agents follow such rules confidently, and the divergence stays invisible until it causes incorrect work. The compile workflow maintains a section map from each source document to its `AGENTS.md` section. An inventory finds rules without a compressed mirror. Verify mode reports drift without writing.

Even one-word fixes go through the source document. Compilation costs less than drift.

## Session Modes and Code Words

> **Superloom serves two jobs, chosen by a code word before any other rule applies: `start` (use mode) and `dev mode`.**

| Code word | Mode | Working project | The agent |
|---|---|---|---|
| `start` | Use | Another project, with this folder added to its workspace | Follows the adoption workflow from [Adopting Superloom](../principles/adopting-superloom.md). Treats the JavaScript rules in `AGENTS.md` as a worked example to study, never as rules for the other project's code. Never edits Superloom files. Once the project has its own `AGENTS.md`, that file governs |
| `dev mode` | Dev | Superloom itself | Runs the [session read order](../dev/planning.md#read-order): `TRACKER.md`, `now.md` of the named plan, the end of its `progress.md`, then the plan sections that `now.md` names |

Rules:

- **No code word:** infer the mode from the working project. When it is unclear, ask one line: "Use mode or dev mode?"
- **A pasted Superloom plan prompt counts as `dev mode`.**
- **`autonomous` after `dev mode`** means that the owner does not watch the session. The owner confirms in advance each action that the plan names exactly, also an action that destroys something. The session ends a turn for three things only. They are an escalation, an open decision of the owner, and a thing that only the owner can do. Without the word, the session asks one time before each action of the plan that destroys something. See [The autonomous word](../dev/planning.md#the-autonomous-word).
- **`start` with no other project in the workspace** offers to create one ([Starting a New Project](../principles/adopting-superloom.md#starting-a-new-project)).
- **The reply to a code word is at most six lines:** a bold tag cloud of two or three words per tag, then one line naming the current plan or phase and the next step. Nothing else.
- **Repeated instructions.** If the owner restates known rules, reply "Already known." Show the tag cloud. Add "Next time, say start." or "Next time, say dev mode." Do not explain the rules again.
- **Owner vocabulary is understood without explanation:** High, Low, Fusion and Lean Fusion, as defined in [Model Tiering](model-tiering.md#owner-vocabulary).

The reason: an owner who cannot see that the agent holds the rules repeats them in every session, which costs tokens and attention. A short, fixed acknowledgement makes the loaded state visible, and the code word removes the repetition.

The adopted project's `AGENTS.md` gives the same two-line reply for its own work. For `start`, the reply gives the project's tag cloud and plan position ([The Detach Test](../principles/adopting-superloom.md#the-detach-test)).

## The Size Budget

`AGENTS.md` is injected into every agent conversation, so its length is a tax on every single interaction. The budget:

> **Target 300 lines. The hard ceiling is 400 lines. If a sync would exceed the ceiling, move content to documents or workflows. Do not raise the ceiling.**

The compile workflow checks the budget on every run. Three pressure valves, in order:

1. **Compress harder.** Use one line per rule. Prefer tables to prose. Keep the condition and conclusion. Remove everything else.
2. **Demote to reference.** A rule needed only in specific situations becomes one line plus a path to its full document.
3. **Move to a workflow.** A rule needed only during a lifecycle operation belongs embedded in that operation's workflow, not in ambient context.

## What Belongs In and Out

| In `AGENTS.md` | Out (and where it goes) |
|---|---|
| The Golden Rule callout, first block in the file | Full authoring contract (`principles/documentation-authoring.md`) |
| Persona, tech stack, repository map | Architecture reasoning (`principles/`) |
| Boundaries: always allowed, ask first, never | Procedure details (workflows) |
| The high-frequency operational rules (terminal safety, test contract, session rituals) | One-off setup guides (`dev/`) |
| The workflow inventory: one line per workflow, when to use it | The workflow contents themselves |
| Pointers to pitfall journals | The journal entries |

The test for any candidate line: **would an agent editing an arbitrary file need this without knowing to ask?** If yes, it earns ambient space. If it is needed only when doing X, it lives with X.

## Tool-Specific Folders

Agent products read workflows and configuration from product-specific locations (`.devin/`, `.windsurf/`, `.claude/`, and equivalents). The rules:

- **Content lives once.** Workflows are authored in one canonical folder per repository. If a second product needs a different location, it gets a pointer or a copy produced by tooling, never a hand-maintained second version.
- **No product names inside the content.** A workflow says "the agent", not the name of a vendor's product. Renaming a tool must never require editing procedure content.
- **Capability differences are handled at the boundary.** If a product cannot execute some workflow feature, the limitation is noted in the personal configuration layer, not worked around inside shared files.

## Repository Independence

The Superloom repository is the constitution: it defines patterns, not implementations. Language-specific module repositories are built from the documentation, never the other way around. The dependency is one-way.

| Repository | Role | References Superloom docs? | References dependent repos? |
|---|---|---|---|
| `superloom` | Constitution: documentation and website | Is the source | Never: not workflows, not internals, not implementation details |
| `[lang]-helper-modules` | Reference implementation built from the docs | Yes, and should | Not applicable |
| `[lang]-demo-project` | Reference application built from the docs | Yes, and should | Not applicable |

Rules:

- **The constitution repository's workflows, README, and docs never invoke, name, or describe a dependent repository's workflows or internal structure.** The constitution does not know which implementations exist.
- **The constitution repository may name dependent repositories as organizational context** (for example, in `dev/org-structure.md`) but never describes their internals or invokes their workflows.
- **Dependent repositories reference the constitution's docs freely.** Their workflows embed standards compiled from `docs/`. Their READMEs link to the published documentation
- **Dependent repositories have a small repo-local `AGENTS.md`.** It is never a copy of the constitution's file. Include only that repository's build and test commands and policies that the constitution defers to it, such as [release policy](#release-policy-is-repository-local). A framework rule stays in `docs/` and reaches the constitution's `AGENTS.md` by compilation. Copying it into a dependent repository is drift
- **Documentation is the prime guide.** Language-specific patterns, skeletons, catalogs, and pitfalls live in `docs/languages/[lang]/`. Any team can build its own implementation from that source. A helper modules repository checks the docs against real-world use. It is one implementation and does not own the knowledge.
- **This is an architectural constraint, not a style preference.** A violation couples the constitution to one implementation and breaks the language-independent design.

## Module-Level ROBOTS.md

Every published module has `ROBOTS.md`, a compact API reference for agents. The README helps a person decide whether to use the module. `ROBOTS.md` gives agents the exact surface. It lists every public function with its signature and return shape, the loader call, and the configuration keys. It states the behavioral rules that prevent misuse.

- `ROBOTS.md` is **compiled last** in a module's documentation pass, from the finalized README and reference documents, so it never leads the sources it summarizes.
- Signatures in `ROBOTS.md` match the reference documentation exactly. A mismatch blocks release.
- Agents read `ROBOTS.md` **before calling a module's functions**. This rule appears in `AGENTS.md` because it is ambient.

## Personal Configuration

Individual developers keep personal agent instructions (working style, meta-preferences, personal plan conventions) in the workspace-level tool folder, outside every repository, never committed. Framework rules never live there: anything a second developer's agent would need is by definition framework content and belongs in the committed set.

## Working Memory: MEMORY.md

> **An adopted project keeps a tracked `MEMORY.md` at its root. Agents read it after `AGENTS.md`. They update it in the same commit as the work. Git records what changed. `MEMORY.md` records why, what was measured, what was tried, and what the next session must know.**

| Section | Holds | Rule |
|---|---|---|
| Current state | The repository as it is now, one fact per line | Rewrite it at the end of each session. Its first line is `**Updated:** [date] · [author]` |
| Notes | Facts a reader must know: untested platforms, known limits | A note is removed when it stops being true |
| Log | One entry per session, newest first, headed `### [YYYY-MM-DD] · [author] · [title]` | Sections Changed, Why, Verified and Pitfalls, each only when it has content. Never edit another author's entry. Write a new entry for a correction |
| Pitfalls | Lessons that cost time and apply beyond one session | Appended at the end |

Rules:

- **Author format:** `[git-user] ([harness])`. The harness is the tool that ran the session. Use lowercase with words joined by hyphens. Name the product and its surface, not its vendor or model (`claude-code`, `claude-desktop`, `devin`). A person working without a tool writes the git user alone.
- **Same commit as the work**, or a `docs(memory):` commit directly after it. A session that changes code, documentation or a decision updates the file.
- **Facts only.** Measurements carry units. A decision record or document is named, not repeated.
- **Nothing private.** No host names, addresses, machine paths, container identifiers, tokens, keys, device serials or personal details. The git user is the only identity in the file.
- **AI product names** appear only in the entry headings and the `Updated` line, because the author format names the harness. The project's audit script allows them there and nowhere else in the repository.
- **Register:** the agent register ([Two Registers](../principles/documentation-authoring.md#two-registers)).
- **Compaction:** if the log exceeds about 400 lines, an admin compacts it. The admin is the owner or a person the owner names. Merge entries older than the last release into one entry per release. Keep each decision's reason, each measurement, and each open pitfall. Put the compaction in its own commit, `docs(memory): compact`. Git keeps the full text.

How it relates to the other memory files:

| File | Tracked | Scope | Holds | Updated |
|---|---|---|---|---|
| `MEMORY.md` | Yes | One adopted repository | Current state, reasons, measurements, pitfalls | Each session that changes the repository, in the same commit |
| `__dev__/execution/NNNN/now.md`, `progress.md` | No | One running plan of the Superloom workspace | The unit to do, the open items, one line for each closed unit | At each unit close ([Progress Journal](../dev/autonomous-execution.md#progress-journal)) |
| Pitfall journals | Yes | One documentation domain of Superloom | Symptom, cause and lesson of a diagnosed failure | Before the fix ([Pitfall Journals](../principles/documentation-authoring.md#pitfall-journals)) |

The Pitfalls section of `MEMORY.md` is the only pitfall journal in an adopted project. A second journal would split one kind of knowledge across two homes. Superloom's repositories have no `MEMORY.md`. The Golden Rule puts the constitution's knowledge in `docs/`. Plan state stays in `__dev__/`, outside every repository.

The reason: a fresh session starts with no memory, and a commit log says what changed but not why, what was measured or what failed. A short tracked file that every session reads and updates carries that context across sessions, tools and people without a conversation transcript.

## Owner Reports

The rule: **the final summary of a task is quick-glance bullets in four groups, in this order.** One line per bullet. A group with nothing to report reads "none".

| Group | Holds |
|---|---|
| Done | What was finished, each with its evidence: the gate, the count, the commit |
| Changed | The files and the behavior that changed |
| Overridden | Each instruction, rule or plan step not followed as written, and why |
| Choices made | Each decision taken without asking, with the option chosen |

The reason: the owner reads the report to decide what to check, not to relive the session. Fixed groups put the two items that need the owner's eye, overrides and unasked choices, where they cannot be missed. A plan's fixed closing message carries this report inside it.

---

## Commit and Attribution Policy

**No AI contributor attribution in commits.** Git commits must not include `Co-Authored-By`, `Generated with`, or any other attribution to AI tools or automated systems. The only author is the project maintainer. Commit messages follow Conventional Commits and contain no machine-generated boilerplate.

This rule overrides an AI tool's built-in or default commit template. This includes templates from the tool's own system prompt. Only add attribution if the user explicitly asks for it in that session. Each repository an agent commits to must have this rule in its own `AGENTS.md`. If the rule is only in the constitution repository, it does not apply elsewhere.

**No AI-generated contributor entries** in `package.json` `contributors` arrays or `author` fields. These fields list human contributors only.

**A commit on `main` tells what was done.** The title is short and tells the change. The body lists the changes in plain words, one line each. A title that names only a milestone, a phase or a plan code is not permitted. Conventional Commits and the rule on attribution stay in force.

The reason: a reader of the history of `main` does not have the plan files. A plan code means nothing to that reader, and a milestone name does not tell what changed.

## Release Policy Is Repository-Local

The framework default is normal SemVer: a source change earns a new version number. The publish guard in [`../dev/cicd-publishing.md`](../dev/cicd-publishing.md#the-publish-guard-compares-content-not-version-presence) proves content equality by shasum and fails on a mismatch, but it does not choose the remedy. The remedy is the release policy of the repository being published, and that repository's own `AGENTS.md` declares it.

| Declared policy | Remedy for a shasum mismatch |
|---|---|
| **Normal SemVer**, the default when nothing is declared | Bump the version |
| Fixed version, republished by delete-then-push | Delete the registry version, then push |

If a repository chooses the second option, state it in its own `AGENTS.md`. Mark it as a transitional pre-release convenience, not a framework rule. State the cost of removing it. Delete-then-push changes the artifact tarball checksum. After the republish, regenerate each consumer's committed `package-lock.json`. Delete the relevant `package-lock.json` and run `npm install` fresh before verifying the consumer.

The constitution never records which policy a dependent repository currently runs. That is an internal detail of that repository ([Repository Independence](#repository-independence)).

## Hooks and Command Guards

> **A hook runs at an event of the agent tool. The Superloom workspace has one generic hook. A command guard is a rule of one project, and its hook lives in that project.**

The generic hook is `.devin/planning/hook.py` of the Superloom repository. It does three things:

| Event | The hook |
|---|---|
| Session start | Prints the read order of the [planning system](../dev/planning.md#read-order) and the roles |
| After a compaction | Prints the same message again |
| End of a turn | Blocks the first end of a turn one time with the stop test. A second end in a row passes |

The stop test asks three questions. Is the ending one of `NEXT`, `OWNER ACTION:` and `ESCALATE:`? Are the state files written? Did the close check run when a unit closed? The hook is active only when `__dev__/execution/` holds a folder with a `now.md`. Each message starts with `SUPERLOOM HOOK`. The generic hook has no command guard.

The workspace hook file `.devin/hooks.v1.json` is not written by hand. The script `setup-workspace.py` of the planning system writes it, with the entries of each project hook file.

The tool loads hook definitions when it creates an agent, not each time a session starts. To verify a hook change, run its self-test, call the configured command directly with representative events, and check the tool's hook discovery log. A new session alone does not prove that it loaded the change.

Before moving or removing a hook script, check whether a live agent still calls it. If it does, leave a pass-through stub at the old path until that agent stops. A missing Python script exits with status 2, which this tool treats as a block.

### Command guards

A project can have a command that can harm the machine or the work, for example a test run that fills the memory. Such a project makes a guard with two parts:

1. **A wrapper script** in the repository of the project. It runs the command inside limits.
2. **A project hook** in `<repository>/.devin/hooks/`. It blocks the command when the command does not go through the wrapper.

Rules for the hook:

- **It reads a command as the shell reads it.** Text in a quoted string, in a comment or in a here-document body is not a command.
- **It has a self-test with planted commands.** The self-test proves that the hook blocks each planted command and passes each safe one.
- **It is registered by the tool.** The workspace setup script registers it, or the hook file of the repository does when the tool reads that file.

Superloom gives the pattern, and recommends it for each project. Each project writes its own guard in its own language. The reason: the harmful command and its safe limits are facts of one project. A guard in the generic hook would block other projects for no reason.

## Autonomous Execution

When plans execute unattended through a lower-tier LLM, `docs/dev/autonomous-execution.md` defines the protocol. It covers authorization, the convergence loop, escalation, the progress journal and registry ordering. A session with the owner asks about an escalation at once. A run without the owner logs the escalation and continues independent work. The protocol is binding for any plan chain that references it.
