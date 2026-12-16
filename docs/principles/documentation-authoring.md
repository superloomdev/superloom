# Documentation Authoring

This contract sets the voice, prose mechanics, placement rules, and maintenance procedures for Superloom documentation. They keep eighty documents coherent over years of change. Every file under `docs/`, every module README, every agent-facing file, and every workflow follows this contract. It also applies to prose in source files, such as comments and error messages.

## On This Page

- [Voice](#voice)
- [Two Registers](#two-registers)
- [The Rule, Reason, Example Pattern](#the-rule-reason-example-pattern)
- [Prose Mechanics](#prose-mechanics)
- [Banned Vocabulary](#banned-vocabulary)
- [Placement: Where Knowledge Goes](#placement-where-knowledge-goes)
- [The Three-Layer Structure](#the-three-layer-structure)
- [Derived Artifacts and the Golden Rule](#derived-artifacts-and-the-golden-rule)
- [Cross-Reference Integrity](#cross-reference-integrity)
  - [Anchor Targets Use the Site Form](#anchor-targets-use-the-site-form)
  - [On This Page Blocks Are Generated](#on-this-page-blocks-are-generated)
- [Path Portability](#path-portability)
- [Pitfall Journals](#pitfall-journals)
- [Maintenance Rituals](#maintenance-rituals)

---
## Voice

The documentation speaks as a senior practitioner dictating house style: declarative, specific, calm. It states positions and stands behind them with reasons. It does not hedge, does not sell, and does not apologize for being opinionated.

- **Prescriptive over prohibitive.** State what to do. Negative lists ("do not do X, Y, Z") are unbounded. Positive rules are finite and checkable. If a specific error recurs, one short "common mistake" callout is acceptable.
- **Third person for reference prose.** Describe the module, the rule, the system, not the reader. "The loader validates configuration at initialization", not "you should validate your configuration". A bare imperative is reserved for genuine command steps in a procedure.
- **Confidence with mechanism.** Every strong claim carries its reasoning in the same breath. A claim without an adjacent mechanism is marketing, and marketing is out of scope.
- **Generic over specific.** Framework rules use placeholders (`[module]`, `[entity]`, `[lang]`), never real module or project names. Specific examples belong in the specific module's own documentation.

## Two Registers

The rule: **every file has one audience, and the audience sets the register.** A file that agents read as working context is written in the agent register. A file that people read is written in the human register, with the voice and mechanics of this document.

| Register | Style | Files in Superloom | Files in an adopted project |
|---|---|---|---|
| Agent | ASD-STE100 Simplified Technical English | All authored files except the human-first files in this table | `AGENTS.md`, `MEMORY.md`, `docs/principles/`, `docs/platform/`, `docs/ai/`, decision records, `docs/conventions.md`, plans, skills, the closing "For AI agents" section of `README.md` |
| Human | The voice and prose mechanics in this document | Each `README.md` and the website business pages: `website/index.md`, `website/privacy.md`, and `website/terms.md` | `README.md` above its closing section, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, operator guides, code comments and docstrings, interface copy |

Write the Superloom `docs/` in the agent register, except for files named `README.md`. The docs section of the website shows the same text. `AGENTS.md` summarizes the rules for agents.

Every `README.md` ends with a short "For AI agents" section in the agent register. The section gives the read order, the commands to run before a commit, and the files that hold the rules.

The agent register applies the writing rules of ASD-STE100, the controlled language of aircraft maintenance manuals:

| Rule | Detail |
|---|---|
| Short sentences | An instruction has 20 words or fewer. A descriptive sentence has 25 words or fewer. A code name, a path, or a number with its unit counts as one word |
| One instruction per sentence | Two actions share a sentence only when they happen at the same time |
| Condition first | "If the build fails, stop the run." Never the command first and the condition after it |
| Imperative and active | Instructions use the imperative. Descriptions use the active voice and the simple present tense |
| No omitted words | Keep the subject, the verb and the articles. No contractions. No semicolons: split the sentence |
| One word, one meaning | The same technical name every time. A noun cluster has three words or fewer |
| Structure over paragraphs | Numbered steps, tables and vertical lists. A paragraph has one topic and six sentences or fewer |

Superloom applies the STE writing rules, not the STE dictionary. The one-term-per-concept rule and the banned vocabulary list below take the dictionary's place.

An agent reads its files at the start of each session. Each extra word costs on every run. An ambiguous sentence can cause the agent to act incorrectly with confidence. Short, regular sentences have one reading. Human-register files are for people, for whom a full explanation is worth its length.

**Human register example:** "A sidekick never ends a handoff to save context where the tool summarizes a full context automatically."

**Agent register example:** "Do not end a handoff to save context. The tool summarizes a full context automatically."

## The Rule, Reason, Example Pattern

Every normative section follows the same internal order:

1. **The rule**, in one or two sentences, stated so a reader could enforce it without reading further.
2. **The reason**, in one short paragraph. If the document has no reason for a rule, readers question it again. The reason makes the rule durable.
3. **The example**, only when the rule cannot be fully understood from text, and then minimal and real.

A returning reader can find the rule at once. A first-time reader can continue to the reason. Neither reader must read the motivation to find the instruction.

## Prose Mechanics

- **Short sentences.** Roughly thirty words maximum. Split at conjunctions when a sentence grows past that.
- **Active voice.** "The module returns an error", not "an error is returned by the module".
- **No em dashes.** Not in any file, of any format. Use a comma, a period, or a plain hyphen surrounded by spaces where a break is genuinely needed. Restructure the sentence only when it reads better restructured.
- **American English.** `initialize`, `behavior`, `license`, `organization`, in prose and code alike.
- **Table cells do not end with periods.** Cells are fragments, not sentences.
- **Tables and lists over paragraphs for rules.** Give reasons in prose. Give rules in tables or lists. Use one line per rule where possible.
- **No preamble.** Delete "this section explains", "it is important to note", and every equivalent. Start with the content.
- **No emoji, no exclamation marks, no rhetorical questions** in reference material.
- **Placeholders in prose use square brackets** (`[module]`, `[entity]`). Angle brackets outside backticks break HTML parsing in the site build. Curly braces collide with template syntax. In fenced template blocks, use uppercase angle-bracket placeholders (`<PACKAGE_NAME>`). Set the block language to plain text.
- **Code blocks contain only real comments.** Instructional labels ("correct", "wrong") live in the prose above the block, never inside it as fake comments.
- **One term per concept.** Use loader, config, returns, and required. Do not vary the terms for variety. Different terms make the meaning ambiguous.

## Banned Vocabulary

These words and phrases are removed on sight, not softened. They are the shared tells of machine-generated and marketing prose, and their presence undermines the authority of everything around them:

`comprehensive`, `seamless`, `robust`, `powerful`, `blazing`, `effortless`, `leverage`, `facilitate`, `battle-tested`, `cutting-edge`, `world-class`, `simply`, `easily`, `just` (as filler), `in order to`, `it is important to note`, `please note`, `feel free to`, `out of the box`, `a wide range of`.

## Placement: Where Knowledge Goes

Every piece of knowledge has exactly one canonical home. When new knowledge arrives, place it by this table:

| Kind of knowledge | Canonical home |
|---|---|
| Universal engineering rule with its reasoning | `docs/principles/[topic].md` |
| Language-specific rule, syntax, or skeleton | `docs/languages/[lang]/[topic].md` |
| AI agent configuration or workflow standard | `docs/ai/[topic].md` |
| Step-by-step task procedure for an agent | A workflow file in the relevant repository |
| Module-specific behavior and usage | That module's `README.md`, `docs/`, and `ROBOTS.md` |
| Contributor machine setup and onboarding | `docs/dev/` |
| Generic infrastructure guide | `docs/ops/[category]/[vendor-service].md` |
| Project-specific runbook step | The project's own `ops/` directory |
| A failure that was diagnosed and fixed | The pitfall journal beside the domain it belongs to |

If a piece of knowledge spans categories, split it. Put each part in its canonical home and cross-reference it from the other documents. If the correct home is unclear, stop to make a deliberate decision. Readers cannot find a misplaced rule.

## The Three-Layer Structure

The documentation is organized in three layers, and the layering carries maintenance rules:

- **`principles/`** holds universal rules and their reasoning. A principles document never contains language-specific syntax beyond short illustrative fragments. Each principles document ends with a **Language Implementations** table linking to its per-language counterparts.
- **`languages/[lang]/`** holds one language's complete, self-sufficient implementation of the principles. Each document opens by naming the principle it implements. A developer in that language never needs the principles layer for daily work.
- **`ai/`** holds the standards for AI-assisted development: agent configuration, workflow authoring, model tiering.

**Extending a language never edits a principles file** beyond adding one row to its implementations table. This keeps the core stable as the ecosystem grows. See [Extending to a Language](extending-to-a-language.md) for the full procedure.

When language treatments of one concept are structurally similar, the principles document may show short parallel fragments in tabbed code groups. When they differ structurally, each language document handles the concept its own way, and the principles document stays at the concept level. Never force parallel structure where the languages genuinely diverge.

## Derived Artifacts and the Golden Rule

Some files are **compiled from** the documentation rather than authored directly: the canonical root `AGENTS.md` and the embedded rule blocks inside workflows. For these:

> **Never edit a derived artifact directly. Change the source document, then recompile.**

Editing a derived file creates two versions of the truth. An agent can confidently follow a rule the documentation no longer states. The compile and verification workflows make the correct path cheaper than the shortcut. See [`ai/agent-configuration.md`](../ai/agent-configuration.md) and [`ai/workflow-authoring.md`](../ai/workflow-authoring.md) for the full mechanism.

**The dependency is one-way.** Workflows are compiled from documentation and refer to it. Documentation does not refer to workflows. A rule in a document is complete on its own. It does not defer authority, enforcement, or any step to a workflow. Workflows can change names or numbers, or be retired. References to them in documents can break.

The `ai/` layer is the only exception because it documents the workflow system itself.

**Documentation never references plans.** Plans (`__dev__/plans/`) are temporary working files outside every repository. Plan numbers mean nothing to a reader and go stale when the plan is archived. Never cite a plan number, track work "per plan NNNN", or keep a roster of planned modules in a document. Catalogs list only shipped modules used as examples. If a plan produces a durable decision, document the decision and its reason. It must stand on its own without the plan as provenance.

The planning system document can describe `__dev__/plans/` as its subject. Placement tables can name it as the home for open questions. Neither can name a specific plan.

## Cross-Reference Integrity

Whenever a rule is added, moved, renamed, or reworded:

1. Search all repositories for the old terminology and update every reference in the same change.
2. Recompile derived artifacts (agent files, embedded workflow blocks).
3. Align any code comments that quote the rule. A quoted rule matches its source verbatim.
4. Keep published heading anchors stable because external references rely on them. If you rename a published heading, check all inbound links.

### Anchor Targets Use the Site Form

Anchor targets in markdown links (the `#anchor` fragment of a `[text](path)` link) are written in the **site's generated form**, not GitHub's. The two slugifiers disagree on punctuation, and the site is the surface the public reads. Obtain anchors from the built HTML (`website/DIST/**/*.html`) or the audit script (`website/scripts/anchor-audit.py`), never from GitHub's "copy link to heading" button, which yields the GitHub form.

VitePress does not validate heading fragments. A strict `ignoreDeadLinks: []` setting checks that linked files exist. It does not prove that the `#fragment` resolves. The anchor audit gate checks fragments that the build does not validate.

### On This Page Blocks Are Generated

The `## On This Page` block in each document is generated by `website/scripts/toc-generate.py` from the built HTML's heading ids. Do not hand-edit a generated block. The `--check` gate fails on the next build if a block has been touched. To change what appears in the block, change the headings in the document and re-run the generator.

## Path Portability

Documentation is read on every contributor's machine and rendered on the public site. Paths in prose, examples, and links must never assume one person's filesystem.

- **Never write an absolute local path** - anything rooted at `/Users/...`, `/home/...`, `C:\...`, or a specific machine or user name. These are release-blocking defects: they break on every other machine and leak the author's environment.
- **Use repository-relative paths** for anything inside a repo (`docs/languages/js/index.md`, `src/helper-modules-core/...`), and **home-relative paths** (`~/.npmrc`, `~/.ssh/config`) or documented environment variables (`%USERPROFILE%`) for user-specific locations that are genuinely portable.
- **Links between documents are relative.** Use full `https://` URLs for external sites and package pages.
- Generated build artifacts that embed absolute paths (for example a rendering tool's cache) are never committed - they belong in `.gitignore`.

## Pitfall Journals

Record diagnosed and fixed failures in **pitfall journals**. A journal is an append-only file with Symptom, Cause, and Lesson entries. Keep it beside the documents for its domain. Use one journal per documentation folder that needs one.

- Journals hold failures. Rule documents hold only positive rules. If a failure teaches a durable rule, put the rule in its canonical document. Keep the story in the journal.
- A new failure mode is journaled **before** it is fixed. The entry is cheapest to write while the diagnosis is fresh, and the discipline is what makes the same lesson never need re-learning.
- Journal entries are never rewritten for style. They are evidence, not literature.

## Maintenance Rituals

- **After any documentation change**, run the validation workflow (link integrity, terminology consistency, style checks, derived-artifact sync) before committing.
- **After changing any source a derived artifact mirrors**, run the compile workflow for that artifact in the same session.
- **Documentation changes ride with the change that caused them.** A behavior change and its documentation update are one commit, not two intentions.
