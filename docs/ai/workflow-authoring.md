# Workflow Authoring

A workflow is a named procedure an AI agent executes. Its Markdown file gives ordered steps for a complex operation. The steps require no judgment calls at execution time. A workflow can run accurately on an inexpensive model if its design is complete. The model is not what prevents drift, skipped steps, or improvisation. The seven mandatory design properties come from prior executions.

## On This Page

- [When to Write a Workflow](#when-to-write-a-workflow)
- [The Seven Properties](#the-seven-properties)
  - [1. Self-contained execution content](#_1-self-contained-execution-content)
  - [2. Hard gates with visible evidence](#_2-hard-gates-with-visible-evidence)
  - [3. Convergence exit conditions](#_3-convergence-exit-conditions)
  - [4. Fixed phase order with stop points](#_4-fixed-phase-order-with-stop-points)
  - [5. Exact commands with substitution tokens](#_5-exact-commands-with-substitution-tokens)
  - [6. Skeletons over rule recall](#_6-skeletons-over-rule-recall)
  - [7. A self-improvement hook](#_7-a-self-improvement-hook)
- [Structure of a Workflow File](#structure-of-a-workflow-file)
- [Embedded Content and the Compile Rule](#embedded-content-and-the-compile-rule)
- [Command Discipline](#command-discipline)
- [The Verb Pattern](#the-verb-pattern)
- [Self-Improvement](#self-improvement)
- [Anti-Patterns](#anti-patterns)

---
## When to Write a Workflow

Use a workflow for a **repeated operation with multiple steps where correctness is critical**. Examples are module creation, review against the standard, publishing, and recovery of a drifted session. Direct instructions cost less for a one-off task. Put knowledge in a document. See [Documentation Authoring](../principles/documentation-authoring.md).

The most capable available model or person writes the workflow once. The least expensive model that can follow it runs it many times. Make each judgment during authoring to avoid paying for it on each run. See [Model Tiering](model-tiering.md).

## The Seven Properties

Every workflow has all seven. A workflow missing one is not done.

### 1. Self-contained execution content

Everything the executor needs during a step is written in the step: the exact command, the complete checklist, the full skeleton, the precise pass condition. Links are for background reasoning only. An agent that must follow a link mid-procedure to know what to do will eventually not follow it, and will improvise instead.

### 2. Hard gates with visible evidence

A gate is a step that cannot pass without **evidence in the reply**. An exact quote proves that the agent read a document during this run. A per-file table proves coverage. A named verdict line records the result ("Review verdict: clean"). The user can audit evidence that the agent displays. Under context pressure, an agent can silently skip a gate that does not require evidence.

### 3. Convergence exit conditions

Iterative phases such as audit, fix, and verify exit on a measured state, not on effort. Require "two consecutive full passes with zero new findings", not "when everything is fixed". Agents tend to underestimate remaining work. A convergence condition replaces "I think it is done" with "the last two passes prove it is done". Any fix after a clean pass resets the count.

### 4. Fixed phase order with stop points

Run phases in the declared order. Do not skip, merge, or parallelize them. Add explicit STOP points where the agent must wait for the user. Stop before an irreversible action such as publishing, deleting, or committing. Also stop if an instruction has no matching situation. At a stop, report the exact observation.

Ask for a decision. Wait for the reply. Working around ambiguity causes most agent damage.

### 5. Exact commands with substitution tokens

Write every terminal command literally. Use square-bracket tokens (`[module-path]`) for the only variable parts. The executor substitutes tokens. It does not compose commands. Written commands preserve details such as the working directory, output limits, and safe flags. Mark steps that can run without confirmation, such as read-only or idempotent steps.

Never mark mutation steps this way.

### 6. Skeletons over rule recall

For a structure check, compare against a complete skeleton or embedded checklist, element by element. Do not instruct the agent to "verify it follows the standard". A recall-based check finds only what the agent remembers. A conformance comparison finds missing elements. This check finds structural defects that linting and keyword search miss. It has the highest yield of the design properties.

### 7. A self-improvement hook

The final phase tells the executor to record each new failure mode in the appropriate pitfall journal. If the workflow itself has the gap, the executor amends the workflow. This improves the workflow with use and prevents known gaps from recurring.

## Structure of a Workflow File

```text
---
description: [one line: what it does and its verbs]
---

# [Name] Workflow

[Two or three lines: purpose, invocation form, scope per run.]

## Operating Principle          (the mindset rule, e.g. trust files, not memory)
## Execution Contract           (binding numbered rules: order, scope, stops)
## [Verb or Phase sections]     (the procedure, with embedded content and gates)
## Loop-backs                   (what returns where when a check fails)
## Per-run Verification Checklist  (every gate as a tickable line)
```

The executor fills the closing checklist at the final gate. Each tick points to the evidence in the conversation. An unticked line blocks completion. The user can audit the entire run on one screen.

**Write a workflow in the agent register**, ASD-STE100 Simplified Technical English ([Two Registers](../principles/documentation-authoring.md#two-registers)). Use one instruction per sentence, with 20 words or fewer. Put the condition before the command. Use the imperative. Use one name for one thing. If you reword a workflow, keep headings, step numbers, gate names, commands, and output templates stable.

Plans and other workflows refer to those elements. Write embedded blocks in the same register. Keep the meaning of the source.

## Embedded Content and the Compile Rule

Property 1 (self-containment) collides with the single-source-of-truth rule: embedded checklists and skeletons duplicate canonical documentation. The resolution is the same as for `AGENTS.md`:

> **Embedded execution content is compiled from its canonical source, marked with its source path, and verified against it by the validation workflow. Drift between an embedded block and its source is a release-blocking defect in the workflow.**

Practically: when a skeleton or rule changes in the documentation, the same change session updates every workflow that embeds it. The validation workflow checks the correspondence. The workflow file states, above each embedded block, the source it mirrors, so the linkage is auditable in both directions.

## Command Discipline

Rules for every command an agent workflow contains, each tracing to a journaled failure:

- **No directory-changing inside commands.** The working directory is set through the tool's parameter, never with `cd`. Each command runs in a fresh shell.
- **One line per command**, or a single chain. Do not append text or filler.
- **Truncate long output at the source** (`| tail -N`). Specify the output budget in the procedure.
- **Keep multi-line strings out of the shell.** Heredocs and multi-line quoted arguments hang non-interactive shells. Use file-writing tools and temporary files for that content.
- **Detection commands and mutation commands are visually distinct**, and only detection commands are ever marked auto-runnable.

## The Verb Pattern

A workflow for one lifecycle owns its build operations as **verbs** (`create`, `fix`). The workflow dispatches from the invocation text. A table at the top of the file maps input to verb. If the input is ambiguous, ask instead of guessing.

Verbs share the workflow's embedded standards. `fix` checks the same embedded checklist that `create` uses to build. This keeps the lifecycle consistent.

**Workflow families.** A lifecycle that spans multiple distinct operations (deep audit, publishing) is split into a **family** of workflows, each a standalone file with its own invocation. The family pattern and its archetypes are defined in [Workflow Archetypes](workflow-archetypes.md). The naming convention is `[prefix]` (build), `[prefix]-audit` (read-only audit), `[prefix]-publish` (release). Family members hand off to each other by name, never by embedding each other's steps.

## Self-Improvement

When an executed run hits a failure mode the workflow did not anticipate:

1. **Journal it first** in the domain's pitfall journal (Symptom, Cause, Lesson), before fixing the immediate problem.
2. **Amend the workflow** with the missing check, sweep, or gate, so the next run benefits.
3. **Recompile derived artifacts** if the lesson changed any canonical source.

Write the journal entry while the diagnosis is fresh. If you fix a failure without recording it, the next session that encounters it must diagnose it again.

## Anti-Patterns

| Anti-pattern | Why it fails |
|---|---|
| "Follow the standard in [document]" as an execution step | The agent recalls a summary instead of reading the document. This violates property 1 |
| Gates that demand action but no displayed evidence | The agent skips them silently under context pressure. This violates property 2 |
| "Repeat until everything passes" | The agent exits on optimism, not measured state. This violates property 3 |
| A workflow that both decides scope and executes it | Scope can expand during execution. Define scope in the invocation argument and the contract |
| Duplicating another workflow's steps inline | Two versions of one procedure drift. Invoke the other workflow or extract a shared source |
| Product-specific instructions in shared workflows | Breaks portability across agent tools. See [Agent Configuration](agent-configuration.md) |
| Referencing a dependent repo's workflows or internals from the constitution repo | The constitution cannot know about dependent repositories. See [Repository Independence](agent-configuration.md#repository-independence) |
