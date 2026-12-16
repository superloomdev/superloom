# File Archetypes

Every source file in a Superloom codebase belongs to a named **archetype**. An archetype defines a fixed skeleton, section order, and set of responsibilities. Two files of the same archetype have the same structure. Only their domain content differs. Each language layer publishes the concrete skeleton for every archetype it uses.

## On This Page

- [The Concept](#the-concept)
- [Why Archetypes Work](#why-archetypes-work)
- [The Universal Archetype Set](#the-universal-archetype-set)
- [Skeletons Are the Standard](#skeletons-are-the-standard)
- [Conformance](#conformance)
- [Adding an Archetype](#adding-an-archetype)
- [Language Implementations](#language-implementations)

---
## The Concept

An archetype answers one question about a file before anyone opens it: **what shape will this file have?** A module entry file always has the same regions in the same order. An error catalog always looks like every other error catalog. A test suite opens the same way in every module.

The archetype is not a template to start from and then diverge. It is a standing contract: files of the same archetype remain structurally aligned for their entire life. When the archetype changes, every file of that archetype is brought along.

## Why Archetypes Work

**For humans:** a developer who has read one file of an archetype navigates every other instantly. The cost of learning the codebase is the number of archetypes, not the number of files. In practice this is a dozen shapes covering hundreds of files.

**For AI agents:** pattern repetition is what agents do best, and structural invention is where they fail. A codebase whose files declare their archetype gives an agent an exact target: generate a file of shape X with content Y. Review then becomes a conformance check rather than an open-ended reading.

**For review:** structural deviation signals a defect. A missing section, a reordered region, or a nonstandard banner shows a problem with the change to a file of a known archetype. A reviewer can see the deviation before reading any logic.

The framework's own history shows the value of this check. Audits that compared files with their skeleton caught real defects that rule checklists and automated linting missed.

## The Universal Archetype Set

The specific archetypes vary by language, but every implementation covers these roles:

| Role | What the archetype holds |
|---|---|
| **Module entry** | The loader, dependency wiring, and public interface of a module |
| **Configuration** | Plain default values the module reads, each with a one-line reason |
| **Error catalog** | The module's frozen set of operational error definitions |
| **Validators** | Input and configuration validation, co-located with the module |
| **Parts** | Internal implementation units too large for the entry file |
| **Test loader** | The only file that reads the environment. It builds the test dependency container |
| **Test suite** | The tests, organized one description block per function |
| **Domain model** | An entity's data shapes, builders, validation, and domain errors |
| **Controller** | A thin adapter between transport and business logic |
| **Service** | Business logic and orchestration for one entity |

A language layer can add archetypes, such as a store adapter or a framework extension. Each file belongs to exactly one archetype.

## Skeletons Are the Standard

A **skeleton** defines each archetype. It is a complete annotated file that shows every region, banner, and fixed element. Placeholders show where the domain content goes. The skeleton is normative. Prose rules explain the skeleton. They do not replace it.

Rules for skeletons:

- **One skeleton per archetype per language**, kept in that language's documentation. There is exactly one authoritative copy.
- **Skeletons are complete files**, not fragments. Every fixed element appears, including the elements that are easy to forget (step comments in the loader, unused-but-reserved interface slots, closing banners).
- **Real modules defer to the skeleton.** If a passing, published module differs from the skeleton, decide how to resolve the difference. Record the decision. Neither side wins without a decision.

## Conformance

A file conforms to its archetype when an element-by-element comparison against the skeleton finds every fixed element present, in order, in standard form. Conformance checking is a first-class review activity:

- **On creation:** a new file is generated from the skeleton, never from memory or from copying a sibling that may itself have drifted.
- **On review:** compare the skeleton with the file element by element. Linting and keyword search do not replace the review. They do not detect a missing step comment or a reordered region.
- **On standard change:** when a skeleton changes, the change ships with a sweep plan covering every existing file of that archetype.

## Adding an Archetype

A new file role can require a new archetype. A variation of an existing role does not. Before you add an archetype, confirm these points:

1. The role recurs. A single file does not define a role. Name the shape when the third instance appears.
2. No existing archetype covers it with a minor, documented variation.
3. The skeleton can be written completely, including its banners, fixed slots, and section order.

Put the new skeleton in the language layer. Add the archetype to that language's catalog. Each workflow that generates a file of the new archetype embeds the skeleton.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/module-structure.md`](../languages/js/module-structure.md) (module archetypes) and [`languages/js/server/`](../languages/js/server/model-modules.md) (application archetypes) |
