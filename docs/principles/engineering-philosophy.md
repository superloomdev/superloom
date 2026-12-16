# Engineering Philosophy

Superloom expresses its engineering principles as an enforceable house style. The first principle is consistency. **A codebase should look like one careful person wrote it on one calm day.** This applies regardless of the people, machines, or years involved. Every rule in this documentation supports that principle.

This document states the convictions. The documents beside it turn each conviction into concrete, checkable rules, and the `languages/` layer turns those rules into exact syntax for each implementation language.

## On This Page

- [The Five Convictions](#the-five-convictions)
- [Consistency Is the Product](#consistency-is-the-product)
  - [Before Inventing, Search](#before-inventing-search)
  - [Reserved Vocabulary](#reserved-vocabulary)
- [Modularity and Decoupling](#modularity-and-decoupling)
- [Wrap Everything External](#wrap-everything-external)
- [Build Once, Run Anywhere](#build-once-run-anywhere)
- [Idempotency Guards Compare Fingerprints](#idempotency-guards-compare-fingerprints)
- [Designed for AI-Assisted Development](#designed-for-ai-assisted-development)
- [How the Documentation Is Layered](#how-the-documentation-is-layered)
- [Language Implementations](#language-implementations)

---
## The Five Convictions

| Conviction | One-line consequence |
|---|---|
| **Consistency is the product** | Two files of the same kind are structurally identical, byte for byte where the rules reach |
| **Modules own one responsibility** | Adding or removing a feature touches a known set of files in a known order |
| **External code is always wrapped** | A third-party library is imported in exactly one place, behind an interface the project owns |
| **The same logic runs anywhere** | Business code does not know its transport, host, or vendor. Only thin adapters at the edge do |
| **Structure is written for review** | Every file is organized so a human or an AI can scan it, orient in seconds, and spot what is wrong |

Each conviction has a home document where its rules live in full: [Code Readability](code-readability.md), [Module Design](module-design.md), [Third-Party Libraries](third-party-libraries.md), [Server Architecture](server-architecture.md), and [File Archetypes](file-archetypes.md).

---

## Consistency Is the Product

Most style debates are arguments between defensible options. Superloom ends the debate by picking one option and enforcing it everywhere. The value is not that the chosen option is objectively best. The value is that there is exactly one, so nothing needs to be re-decided, re-reviewed, or re-learned.

The rule: **one way to structure data, one way to inject dependencies, one way to handle errors, one way to lay out a file.** A developer who has read one module can navigate every module. An AI agent that has learned one pattern reproduces it correctly in the next file, because there is no second pattern to confuse it with.

This conviction is what makes the framework durable under high-volume AI-assisted development. Code generators drift when a codebase offers them choices. A codebase with one visible answer per question gives them nothing to drift toward.

### Before Inventing, Search

If another module has solved the same problem, adopt its answer. This applies to names, config keys, return shapes, and testing approaches. Searching for the precedent is a necessary part of module development.

When the existing answer is wrong, it is changed everywhere at once, and the new answer is recorded in the conventions registry. A module never ships a second answer to a settled question. "The old one is wrong" is a reason to run a migration, not a license to diverge.

Two answers to one question are as serious as a broken test. They make the codebase look inconsistent.

### Reserved Vocabulary

If a concept has a widely standardized term, do not reuse the term for a different concept. The conflict is permanent. Readers who know its standard meaning misread the framework's use. Readers who learn the framework's meaning first misread the standard. Every future reader pays the cost, not only the person who chose the term.

`scope` is the standing example. RFC 6749 defines it as an OAuth permission set carried in a token. If a module uses `scope` for a tenancy boundary or namespace segment, readers must set aside the standard meaning in that context. They must then restore the standard meaning elsewhere. The framework reserves that term. Use `tenant_id` for the isolation boundary. Use `namespace` for a composite-key segment with no domain meaning.

---

## Modularity and Decoupling

The rule: **every module has one responsibility, states its dependencies explicitly, and communicates through a stable published contract.**

The reason is replaceability. A replaceable module owns one job, receives dependencies by injection, and uses a fixed interface. You can rewrite, mock, or swap it without affecting consumers. A module that uses globals, imports dependencies ad hoc, or exposes its internals does not have this property.

Three rules carry the conviction:

- **Single responsibility.** A module does one job. Collections of unrelated utility functions ("kitchen sinks") are split until each piece has one reason to change.
- **Dependency injection.** A module receives its dependencies through its loader at initialization. It does not construct them, locate them, or import sibling modules directly. See [Module Design](module-design.md).
- **DRY through delegation.** Before you write a utility inline, check if a foundation module provides it. Application code contains business logic and integrations. Write reusable mechanics once in helper modules. Test them there once.

---

## Wrap Everything External

The rule: **third-party libraries are imported only inside designated wrapper modules. Application code consumes the wrapper, never the library.**

The reason is reversibility. A dependency confined to one file costs one edit to replace. A dependency scattered across a codebase costs a migration project. The wrapper also normalizes the library's error behavior and calling conventions into the project's own, so upstream churn stops at the wrapper boundary.

The default is stronger than wrapping: **a new module ships with zero runtime dependencies unless a strict set of criteria is met.** The criteria, the layers where third-party imports are permitted, and the mandatory README disclosure rule live in [Third-Party Libraries](third-party-libraries.md).

---

## Build Once, Run Anywhere

The rule: **business logic is written once and runs unchanged in every deployment target. Only the adapter at the edge changes.**

In JavaScript, the same services run behind Express in a Docker container and behind AWS Lambda handlers. Business code does not branch by host or transport. Adapters handle all hosts, transports, and vendors.

Two supporting rules:

- **JSON is the universal transport.** All internal and external data shapes are plain JSON. No serialization format that ties data to a language or vendor.
- **Configuration is data, not objects.** Config files carry plain values. Live objects (clients, drivers, connections) arrive through dependency injection, never through configuration keys.

The architecture itself is language-independent. The interface, controller, service, and model separation described in [Server Architecture](server-architecture.md) is a pattern, not a language feature. The same structure applies whether the implementation is JavaScript, Python, Java, or C#.

---

## Idempotency Guards Compare Fingerprints

**If a guard detects "already done", give it a fingerprint of the work.** Never use the name of the work as this input.

A guard keyed on a name cannot distinguish "already done, nothing to do" from "not done, and the name was reused". These states need opposite outcomes. The guard sees the same name in both states. It gives one answer, so it is silently wrong in the other state. This guard exists to skip work. Its dangerous failure is to skip necessary work and report success.

A fingerprint carries the information the name lacks. Comparing a content hash, a normalized payload digest, or a version vector separates the two states. The guard can then fail loudly on the third case it previously could not see: the name matches but the content does not.

The pattern recurs wherever work is deduplicated:

| Guard | Name-keyed (wrong) | Fingerprint-keyed (correct) |
|---|---|---|
| Package publish | Version string exists | Content checksum matches |
| Cache read | Key exists | Key plus a hash of the inputs that produced the value |
| Migration ledger | Migration filename applied | Filename plus a checksum of the migration body |
| Webhook replay | Event id seen | Event id plus a digest of the payload |
| Build cache | Target path newer than source | Hash of the full input set |

The tell that a guard is name-keyed: a bug report of the form "it said it was done but nothing happened". Reach for the fingerprint before adding a special case, because each special case narrows the gap without closing it.

A worked instance of this principle, including the failure it produced in this project's release pipeline, is [CI/CD Publishing entry 26](../dev/pitfalls.md#ci-cd-publishing).

---

## Designed for AI-Assisted Development

Superloom treats AI agents as a permanent audience, equal in standing to human developers. This changes how code and documentation are written:

- **Predictable structure over cleverness.** An agent trained on one Superloom file generates the next one correctly. Novel structures force it to guess.
- **Explicit contracts over convention-by-folklore.** Every rule an agent needs is written down, in a file it can read. Nothing load-bearing lives only in a maintainer's head.
- **Review-oriented formatting.** Section banners, step comments, and strict vertical rhythm exist so a reviewer can audit AI-generated code quickly. See [Code Readability](code-readability.md).
- **A dedicated AI documentation layer.** Agent configuration, workflow authoring, and model-tiering standards live in [`docs/ai/`](../ai/index.md).

---

## How the Documentation Is Layered

The documentation has three layers, separated by how the content varies:

| Layer | Location | Varies by | Audience |
|---|---|---|---|
| **Principles** | `docs/principles/` | Never. Universal rules and their reasons | Architects, evaluators, language extenders |
| **Language implementations** | `docs/languages/[lang]/` | Per language. Exact syntax, spacing, and tools | Developers writing code |
| **AI-assisted development** | `docs/ai/` | Per generation of tools. Agent config and workflow standards | Developers using AI agents, and the agents themselves |

A developer working in one language reads only its layer. Each language document is complete on its own. The principles layer records decisions that outlive any one language. A new language implementation must meet that contract. [Extending to a Language](extending-to-a-language.md) gives the procedure.

---

## Language Implementations

| Language | Entry point | Status |
|---|---|---|
| JavaScript | [`languages/js/index.md`](../languages/js/index.md) | Reference implementation |
