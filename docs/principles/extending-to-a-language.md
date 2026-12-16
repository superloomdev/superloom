# Extending to a Language

Superloom's principles layer is a contract that any language can implement. This procedure gives the required answers and their order for a new language layer. It does not change the core. You can write an implementation from scratch or derive one from a mature codebase with conventions the team trusts.

## On This Page

- [What an Implementation Is](#what-an-implementation-is)
- [The Contract to Answer](#the-contract-to-answer)
- [Path One: Authoring from Scratch](#path-one-authoring-from-scratch)
- [Path Two: Deriving from an Existing Codebase](#path-two-deriving-from-an-existing-codebase)
- [Repository and Naming Conventions](#repository-and-naming-conventions)
- [What Never Changes](#what-never-changes)
- [Forking and Re-Opinionating](#forking-and-re-opinionating)

---
## What an Implementation Is

A language implementation has two parts. The directory `docs/languages/[lang]/` gives complete, self-sufficient answers to every principles document. The module repository (`[lang]-helper-modules`) demonstrates every answer. The JavaScript layer is the reference. Its structure is the template for each subsequent language.

An implementation is complete when a developer fluent in the language but new to Superloom can build a conforming module. The developer uses only `docs/languages/[lang]/` and the reference modules. No principles document or document for another language is necessary.

## The Contract to Answer

Each principles document poses questions a language layer must answer concretely. The core set:

| Principles document | The language layer must fix |
|---|---|
| [Code Readability](code-readability.md) | Exact blank-line counts, with compression under a formatter's cap. Banner syntax and widths, comment syntax, documentation-header format, and casing per identifier kind. Step-comment checker in the lint command |
| [File Archetypes](file-archetypes.md) | The full archetype catalog with one complete skeleton per archetype |
| [Module Design](module-design.md) | Loader signature, companion file names, container conventions, interface slot order, package manifest rules |
| [Error Handling](error-handling.md) | Envelope field names, catalog file shape, freezing mechanism, error prefix format |
| [Validation](validation.md) | Validator file shape, injection signature, verdict format |
| [Testing](testing.md) | Runner and assertion choice, suite layout, loader pattern, emulator lifecycle wiring |
| [Versioning and Releases](versioning-and-releases.md) | Registry, pipeline implementation, bump procedure, range syntax |
| [Third-Party Libraries](third-party-libraries.md) | The dependency-free baseline for the language and the accepted exceptions |

Each answer follows the same pattern. Name the principle first. Restate it in one line. Then specify how the language implements it. If a runtime or ecosystem constraint forces a deviation, state the deviation and reason where they apply in the language document.

## Path One: Authoring from Scratch

1. **Read the principles layer end to end.** Every document, in full. The implementation must answer all of it, and gaps discovered late force rework.
2. **Fix the archetype catalog first.** Archetypes drive everything else: once the file shapes exist, formatting, module structure, and testing rules have concrete objects to attach to.
3. **Write the skeletons before the prose.** A skeleton exposes each undecided detail. Prose written first can hide gaps. Each skeleton function body shows its step comments. Write the step-comment checker before the first module. Add the checker to the lint command. Its first clean run is against the skeletons.
4. **Build the first foundation module against the skeletons.** The first real module tests the whole layer. Each obstacle found during this build is a documentation defect. Fix the documents, not only the module.
5. **Wire the pipeline.** Registry, test-then-publish automation, and the pre-publish gate, per [Versioning and Releases](versioning-and-releases.md).
6. **Add the implementations table rows.** One row per principles document, linking to the new layer. This is the only edit the core receives.

## Path Two: Deriving from an Existing Codebase

A team with a mature codebase in the target language already has opinions that work. The task is extraction and mapping, not invention, and it is well suited to an AI agent working under review:

1. **Give the agent the principles layer and the codebase.** The instruction: for each principles document, locate how this codebase answers it.
2. **Extract the observed conventions.** Recurring file shapes become archetype candidates. The error style, test layout, and dependency policy become the draft answers. The agent cites real files as evidence for every extracted convention.
3. **Map gaps and conflicts.** Where the codebase has no answer, the principles default stands and the layer says so. Where the codebase contradicts a principle, the team decides deliberately: adopt the principle, or record a reasoned deviation in the language document.
4. **Write the layer in the standard document pattern**, then validate it the same way as path one: build or retrofit one module to full conformance using only the new documents.

The result is a language layer that codifies what the team already does, normalized into the Superloom structure, with every deviation deliberate and written down.

## Repository and Naming Conventions

| Artifact | Pattern | Example |
|---|---|---|
| Documentation layer | `docs/languages/[lang]/` | `docs/languages/py/` |
| Module repository | `[lang]-helper-modules` | `py-helper-modules` |
| Demo application | `[lang]-demo-project` | `py-demo-project` |
| Core module | `[lang]-helper-[name]` | `py-helper-utils` |
| Server module | `[lang]-server-helper-[name]` | `py-server-helper-sql-postgres` |
| Client module | `[lang]-[platform]-helper-[name]` | `js-client-helper-crypto` |

`[lang]` is the lowercase language identifier (`js`, `py`, `java`, `cs`, `go`). The full repository layout rules live in [`dev/org-structure.md`](../dev/org-structure.md).

## What Never Changes

A language implementation adapts syntax. It does not change the architecture. These rules are fixed across all languages:

- The layered server pattern and its dependency direction ([Server Architecture](server-architecture.md))
- The module contract: loader, companions, injection, envelope ([Module Design](module-design.md))
- The class taxonomy and its dependency rules
- The three error categories and the throw-versus-return boundary
- JSON as the universal transport
- Pipeline-only releases and semantic versioning
- If a language layer adds a platform or framework tier, write its testing documentation before you create the first module. Without the docs, modules ship without a test floor. The gap appears later instead of at creation. The testing chapter defines test double patterns, loader shape, and CI placement. Without it, each module invents its own approach.

If an implementation cannot satisfy one of these, the finding goes to the principles layer as a proposed amendment, argued at the concept level. The core changes by deliberate amendment for everyone, never by one language quietly diverging.

## Forking and Re-Opinionating

The whole documentation is designed to be forked. A team that wants Superloom's structure but different opinions changes them in layers:

- **Different language answers** (spacing counts, naming casings, tool choices): edit the forked `languages/[lang]/` documents. The principles layer is untouched.
- **Different universal opinions.** Examples include a different validation policy or service layer shape. Edit the forked `principles/` documents. Retain the rule-reason-example pattern so the rules stay enforceable.
- **Keep the maintenance mechanisms.** The derived-artifact rule, validation workflows, and pitfall journals ([Documentation Authoring](documentation-authoring.md)) keep the fork coherent. Without them, its rules become informal.
