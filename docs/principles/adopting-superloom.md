# Adopting Superloom

A project can adopt Superloom's engineering principles in any language or platform. It puts them in its own documents and then continues without Superloom. Adoption is the use mode of this repository. Add the folder to the other project's workspace. The agent translates the principles into that project's conventions and verifies that the result stands alone. Then remove the folder.

## On This Page

- [What Adoption Is](#what-adoption-is)
- [What Carries Over Unchanged](#what-carries-over-unchanged)
- [What Gets Translated](#what-gets-translated)
- [Native First](#native-first)
- [The Adopted Layout](#the-adopted-layout)
- [Two Registers of Writing](#two-registers-of-writing)
- [Licensing and Clean-Room Work](#licensing-and-clean-room-work)
- [Credit, Git, and Attribution](#credit-git-and-attribution)
- [The Detach Test](#the-detach-test)
- [Refreshing an Adopted Project](#refreshing-an-adopted-project)
- [Starting a New Project](#starting-a-new-project)

---
## What Adoption Is

> **An adopting project keeps its own complete copy of the principles, rewritten in its own platform's idiom. After adoption it never reads Superloom again.**

A project relates to Superloom in exactly one of two ways:

| Relationship | Lives where | Reads Superloom docs | Carries its own principles |
|---|---|---|---|
| Dependent repository | Beside the constitution, in the Superloom workspace | Yes, continuously | No. Only a small repo-local `AGENTS.md` ([Repository Independence](../ai/agent-configuration.md#repository-independence)) |
| Adopted project | Anywhere. Superloom is present only during adoption or refresh | Only during adoption or refresh | Yes, the full translated set |

Adoption applies [Forking and Re-Opinionating](extending-to-a-language.md#forking-and-re-opinionating) to one project instead of to the full documentation. A principle recorded only in an external folder no longer applies when that folder is removed. A project that outlives its first author cannot depend on that workspace arrangement.

## What Carries Over Unchanged

These are concept-level rules. The adopted documents restate each one in their own words, with the reason, and never renegotiate it:

| Principle | Source |
|---|---|
| Consistency is the product, with one way per question | [Engineering Philosophy](engineering-philosophy.md) |
| Before inventing, search the settled conventions registry | [Engineering Philosophy](engineering-philosophy.md#before-inventing-search) |
| Platform and third-party APIs sit behind project-owned interfaces | [Composition and Adapters](composition-and-adapters.md) |
| One responsibility per module. One composition root wires everything once | [Module Design](module-design.md) |
| A normative skeleton for every file kind. Conformance checks element by element | [File Archetypes](file-archetypes.md) |
| A step comment on every block under the full rule set. A checker in lint enforces it | [Code Readability](code-readability.md#step-comments) |
| Three error categories with three disposals. Frozen error catalogs | [Error Handling](error-handling.md) |
| Fakes instead of real system calls in tests. Assertions that pin exact values | [Testing](testing.md) |
| Rule, reason, example. Compilation, not editing, of derived artifacts. Pitfall journals | [Documentation Authoring](documentation-authoring.md) |
| Workflows carry hard gates, evidence, convergence, fixed order, self-improvement | [Workflow Authoring](../ai/workflow-authoring.md) |
| Cheapest correct model tier per kind of work | [Model Tiering](../ai/model-tiering.md) |
| Conventional Commits, SemVer, no AI attribution | [Versioning and Releases](versioning-and-releases.md), [Agent Configuration](../ai/agent-configuration.md#commit-and-attribution-policy) |

## What Gets Translated

> **The platform owner's official guidelines decide syntax and style. Superloom's JavaScript layer is a worked example of answering the principles, never a style to transplant.**

Each row below is a question the adopted platform layer answers concretely, the same contract a language layer answers in [Extending to a Language](extending-to-a-language.md#the-contract-to-answer):

| Superloom answer in JavaScript | The adopted layer fixes |
|---|---|
| 3/2/1 blank-line spacing, banner comments | The platform's own spacing and section markers, as its official formatter and IDE expect. If the formatter caps blank lines, reduce the counts. Banners mark the largest break ([The formatter wins](code-readability.md#vertical-rhythm)) |
| Step-comment conformance gate in the JavaScript workflows | A step-comment checker in the platform's lint command, proven to fire on a planted block ([Mechanical Enforcement](code-readability.md#mechanical-enforcement)) |
| Verb catalog and return shapes | A verb catalog expressed in the platform's naming guidelines, with banned placeholder names |
| Success and error envelopes | The platform's error idiom (typed errors, result types) mapped onto the three categories |
| Loader and `shared_libs` injection | The platform's dependency injection at one composition root |
| `node --test`, ESLint | The platform's test framework, linter and formatter, with the commands in `AGENTS.md` |
| Module companions (config, errors, validators) | The file archetype catalog for the platform, one skeleton each |

Every adaptation is written down at its point of use with its reason. The reason: an unrecorded adaptation looks like drift to the next agent, which "fixes" it back toward the JavaScript example.

A Swift project can replace the 3/2/1 counts with one blank line between members and `// MARK: -` sections in a fixed order. Xcode's navigator and the standard formatter use that structure. The adopted code-shape document gives the substitution and the reason in one line.

## Native First

> **A platform application uses the platform's own components, materials and accessibility services before any custom construction.**

- **System components first.** A custom control is justified only by a written gap in the system set.
- **New platform materials through one owned factory.** Availability checks live in one place with a graceful fallback for older systems and for accessibility settings. Callers never branch on system version.
- **Accessibility is necessary for completion.** Label each control for screen readers. Support full keyboard operation. Respect reduced motion, reduced transparency, increased contrast, and text scaling. Never convey state by color alone. Check each changed screen with the platform's screen reader and inspector.
- **Unverified platform claims are marked unverified.** A behavior the official documentation does not state is recorded as a hypothesis until a test or a run proves it.

The reason: native components carry the performance, accessibility and future visual updates the platform owner ships. Custom construction forfeits all three silently.

## The Adopted Layout

The adopted project receives this set. Names are fixed so every adopted project is navigable the same way:

| Path | Audience | Holds |
|---|---|---|
| `AGENTS.md` | AI | Session block, code words, hard rules, commands, document map, the Memory section. Target 200 lines, hard ceiling 300 |
| `MEMORY.md` | AI | Tracked working memory: current state, notes, log with the reasons, pitfalls ([Working Memory](../ai/agent-configuration.md#working-memory-memory-md)) |
| `CLAUDE.md` and tool folders | AI | One-line pointer to `AGENTS.md`. Tool skill folders are symlinks to `.agents/skills/` |
| `.agents/skills/` | AI | Canonical project workflows, tool-neutral, including a conformance audit |
| `docs/principles/` | AI | The universal rules restated in the project's words |
| `docs/platform/` | AI | The platform's way: code shape and skeletons, naming, UI, packaging, new-project bootstrap |
| `docs/conventions.md` | AI | The settled-answers registry |
| `docs/references.md` | AI | Inspiration log, permissive licenses only |
| `docs/ai/` | AI | Agent operation: read path, cheap scan order, model vocabulary, hand-off rules, tool configuration |
| `docs/plans/` | AI | The code migration plan and later plans |
| `README.md`, `CONTRIBUTING.md`, `LICENSE` | Human | Project purpose, contribution instructions, and credit line. `README.md` ends with a short "For AI agents" section in the agent register |

A project keeps its existing documents. Adoption maps them into this layout and records the mapping in the digest.

## Two Registers of Writing

The adopted project writes each file in the register of its audience, as specified in [Two Registers](documentation-authoring.md#two-registers). The agent register is ASD-STE100 Simplified Technical English. The human register is plain, complete English.

| Register | Files |
|---|---|
| Agent | `AGENTS.md`, `MEMORY.md`, `docs/principles/`, `docs/platform/`, `docs/ai/`, decision records, `docs/conventions.md`, plans, skills, the closing "For AI agents" section of `README.md` |
| Human | `README.md` above its closing section, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, operator guides, code comments and docstrings, interface copy |

Agents read their documents on every session, so length is a recurring cost. People who inherit the project must be able to read its code without help from an agent.

## Licensing and Clean-Room Work

> **Learn from anything. Copy only from permissively licensed sources, with attribution. Do not name a non-permissive project anywhere in the repository.**

- **Industry-standard patterns are free.** A pattern present across many independent products is common practice, not anyone's expression.
- **Permissive sources** (MIT, BSD, Apache 2.0) may be referenced in `docs/references.md` with their license.
- **Non-permissive sources** are studied, if at all, outside the repository. Their names, code, assets and exact visual expression never enter it.
- **Original implementation.** Code is written from the project's own documents and the platform owner's documentation.

One copied passage or named competitor in a public repository can create permanent legal liability. A later cleanup cannot fully remove it from history.

## Credit, Git, and Attribution

- **One credit line**, in `README.md` and the principles index: `Engineering principles adapted from [superloom.dev](https://superloom.dev).` No other mention of Superloom, its paths or its modules.
- **Local Git first.** `git init` locally. No remote is added and nothing is pushed until the owner says so.
- **No AI attribution** in commits or contributor fields. Any AI tool can assist. The human operator is the sole author. Put this rule in the adopted `AGENTS.md`. If it is only in Superloom, it does not apply in the project.

## The Detach Test

Adoption is complete only when all three checks pass:

1. **No residue.** A search of the project for the Superloom folder name, its paths and JavaScript-layer identifiers returns only the credit line. The search is first proven to fire on a planted example.
2. **Fresh start.** With Superloom removed from the workspace, a new session told `start` answers with the project's own session block and current plan.
3. **Cold feature.** A new agent asked how to add a representative feature answers from the project's documents alone, naming the module, the skeleton and the tests.

## Refreshing an Adopted Project

After Superloom returns to an adopted project, wait for the owner to say `start`. Then compare the project's principles with the current Superloom principles. Give the owner a list of proposed changes to accept. Do not overwrite recorded adaptations. After the refresh, run the detach test again.

## Starting a New Project

If the owner says `start` with no other project in the workspace, offer to create one. Ask for its name and platform. Run `git init` locally. Then adopt Superloom. The adopted project has a new-project bootstrap document in `docs/platform/`. It can seed more projects on the same platform without Superloom, preserving one house style across them.

> **A sibling outranks a fresh translation.** If the owner names an adopted project on the same platform, inherit its platform layer, conventions, design language, and agent setup first. Superloom fills only the gaps.

The reason: the sibling's platform choices were already decided, reviewed and proven in real code. Translating again from the principles would produce defensible but different answers, and two projects by one owner would drift apart in style.
