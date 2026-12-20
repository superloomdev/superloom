# Module README Structure

How every helper module documents itself. Each module ships three files: `README.md`, `docs/*.md`, and `ROBOTS.md`. Each one targets a distinct reader and serves a distinct purpose. This page defines **what goes where, in what order, and why**.

**Companion docs.**

- [`module-classes.md`](module-classes.md) - the six module classes and which class each existing module belongs to.
- [`../../principles/documentation-authoring.md`](../../principles/documentation-authoring.md) - writing-style rules (voice, prose mechanics, em-dash ban, table-cell rules, placeholder syntax).
- [`module-docs-complex.md`](module-docs-complex.md) - deep guide for `docs/` folders in Class E feature modules.
- [ROBOTS.md - The AI Surface](#robots-md-the-ai-surface) - the specification for the AI-consumption file.

## On This Page

- [The Three-Tier Model](#the-three-tier-model)
- [Audiences and Personas](#audiences-and-personas)
- [Universal README Sections](#universal-readme-sections)
  - [Section 4. Why Use This Module](#section-4-why-use-this-module)
  - [Section 5. Hot-Swappable with Other Backends *(class-conditional)*](#section-5-hot-swappable-with-other-backends-class-conditional)
  - [Section 7. Aligned with Superloom Philosophy](#section-7-aligned-with-superloom-philosophy)
  - [Section 8. Extended Documentation](#section-8-extended-documentation)
  - [Section 9. Adding to Your Project](#section-9-adding-to-your-project)
  - [Section 10. Dependencies](#section-10-dependencies)
  - [Section 11. Testing Status](#section-11-testing-status)
- [Class-Specific Sections](#class-specific-sections)
- [`docs/` Folder Pattern by Class](#docs-folder-pattern-by-class)
  - [`docs/data-model.md` Key Field Semantics](#docs-data-model-md-key-field-semantics)
  - [`docs/api.md`](#docs-api-md)
  - [`docs/configuration.md`](#docs-configuration-md)
- [ROBOTS.md - The AI Surface](#robots-md-the-ai-surface)
  - [Section Order (fixed)](#section-order-fixed)
  - [Function Entry Format (fixed)](#function-entry-format-fixed)
  - [Rules](#rules)
- [Class-Specific Templates and Reusable Wording](#class-specific-templates-and-reusable-wording)
  - [Universal "Why Use This Module" Bullets](#universal-why-use-this-module-bullets)
  - [Class A. Foundation Utility](#class-a-foundation-utility)
  - [Class H. Extension](#class-h-extension)
  - [Class B. Extended Utility](#class-b-extended-utility)
  - [Class C. Driver Wrapper](#class-c-driver-wrapper)
  - [Class D. Cloud Service Wrapper](#class-d-cloud-service-wrapper)
  - [Class E. Feature Module with Adapters](#class-e-feature-module-with-adapters)
  - [Class G. Feature Module with Extensions](#class-g-feature-module-with-extensions)
  - [Class F. Dependent Adapter](#class-f-dependent-adapter)
- [Cross-Cutting Patterns](#cross-cutting-patterns)
  - [Code Examples Are ESM](#code-examples-are-esm)
  - [AWS Family Pattern (DynamoDB, S3, SQS, and any future AWS service wrapper)](#aws-family-pattern-dynamodb-s3-sqs-and-any-future-aws-service-wrapper)
  - [Repo-Root Family Table](#repo-root-family-table)
  - [Hot-Swap Families](#hot-swap-families)
  - ["Required (override)" Pattern in Configuration Tables](#required-override-pattern-in-configuration-tables)
  - [Response Envelope Illustration in "What This Is"](#response-envelope-illustration-in-what-this-is)
  - [Lazy Initialization Note](#lazy-initialization-note)
  - [`close()` / Lifecycle Convention](#close-lifecycle-convention)
- [Link Form](#link-form)
- [Section Order and Why It Matters](#section-order-and-why-it-matters)
- [Readability Test Passes](#readability-test-passes)
  - [Pass 1. Layman pass (Persona 1)](#pass-1-layman-pass-persona-1)
  - [Pass 2. Integrator pass (Persona 3)](#pass-2-integrator-pass-persona-3)
- [Writing Style and Prose Quality](#writing-style-and-prose-quality)
  - [No Em Dashes Anywhere](#no-em-dashes-anywhere)
  - [Table Cells Do Not End With Periods](#table-cells-do-not-end-with-periods)
  - [Sentence Length](#sentence-length)
  - [AI-Sounding Phrases](#ai-sounding-phrases)
  - [American English](#american-english)
- [Anti-Patterns to Avoid](#anti-patterns-to-avoid)
- [Authoring Checklist](#authoring-checklist)
- [Further Reading](#further-reading)

---
## The Three-Tier Model

Each module's documentation is split across three files. Each file has one audience and one job. They do not duplicate each other.

| File | Audience | Tone | Length budget |
|---|---|---|---|
| `README.md` | Non-technical evaluator, developer evaluating, developer integrating (first read) | Plain language, value-first | ~150 lines |
| `docs/*.md` | Developer integrating (deep), maintainer, code reviewer | Reference-grade, exhaustive | No fixed limit |
| `ROBOTS.md` | AI assistant generating or reviewing code | Compact, dense, machine-friendly | ~100-150 lines |

**The README is the entry point.** It explains *what the module is and why it exists* in plain language. It links into `docs/` for reference detail. It does not link to `ROBOTS.md` and does not name it. It does not contain configuration tables, function signatures, or return shapes. Those belong in `docs/`.

**The `docs/` folder is the reference layer.** It gives complete reference detail for integrators and maintainers. Every class ships at least `docs/api.md` and `docs/configuration.md`. Class D may add `iam.md`. Class E adds `data-model.md` and optional `runtime.md`. Class F stores add `schema.md` and `cleanup.md`. Class F adapters ship only the universal pair. Any module that ships a `*.validators.js` also adds `docs/schemas.md` for its validated boundary contracts.

**`ROBOTS.md` is the AI surface.** Compact, structured, every exported function with its signature and return shape. See [ROBOTS.md - The AI Surface](#robots-md-the-ai-surface) below for the full specification.

---

## Audiences and Personas

Five personas guide README authoring. Run a readability pass against each one before publishing.

| # | Persona | Reads | Looking for |
|---|---|---|---|
| 1 | **Manager / decision-maker** | README only | Identity, value, social proof, philosophy frame |
| 2 | **Developer evaluating** | README + skims `docs/` | What it does, what it does NOT do, how it differs from raw `pg`/`mysql2`/etc. |
| 3 | **Developer integrating** | README quick-start, then `docs/api.md` + `docs/configuration.md` | Install, minimal example, full API |
| 4 | **Code reviewer / auditor** | README "Why use this" + scans source | Confidence the wrapper is well-built, predictable, well-tested |
| 5 | **AI assistant** (Cascade, Cursor, Copilot) | `ROBOTS.md` first, README only on user request | Exact signatures, return shapes, gotchas, config keys |

**The single most important rule:** persona 1 (manager) must be able to read the README from top to bottom. They must finish with a clear, accurate understanding of what the module is and why it exists. The README must do this without a configuration table or function signature.

---

## Universal README Sections

Every module README follows this section order, regardless of class. Two sections depend on the class and go between the Why bullets and the Aligned-with-Superloom paragraph. All other sections are universal.

| # | Section | Purpose |
|---|---|---|
| 1 | **Title + Identity Badges** | Visual identity. The H1 heading must be the exact published package name (e.g. `@superloomdev/js-server-helper-sql-postgres`). License + runtime version badges only. The CI / test status badges are NOT here. They belong with the testing block at the bottom. |
| 2 | **Tagline** | One sentence in plain English. It ends with "Part of [Superloom](https://superloom.dev)". Do NOT mention sibling backends or competitor modules in the tagline. See [Anti-Patterns](#anti-patterns-to-avoid). Strip Markdown from the tagline, including the link in "Part of Superloom". The resulting text must equal `description` in `package.json`. Both the npm package page and GitHub repo display that field. A mismatch looks careless. |
| 3 | **What this is** | 1-2 short paragraphs in plain English explaining the module's role. May include a tiny vertically-spaced illustration of the module's response shape. Never a full code example. |
| 4 | **Why use this module** | Value bullets (5-7 points) - the core marketing pitch. Jargon-free, vendor-neutral. Each bullet is one sentence + at most one supporting sentence. |
| 5 | **Hot-Swappable with Other Backends** *(class-conditional)* | Bullet list of sibling modules with the same API. Present for any module with at least one sibling (Class C drivers, some Class D cloud wrappers, some Class E feature modules). |
| 6 | **Class-Specific Section** *(class-conditional)* | One section per [Class-Specific Sections](#class-specific-sections) (e.g. "Architecture overview" for Class E feature modules). |
| 7 | **Aligned with Superloom Philosophy** | One short paragraph explaining that the module follows Superloom conventions, so adopting it preserves consistency for projects already on Superloom. |
| 8 | **Extended Documentation** | Links to extended documentation in `docs/` and to Superloom. Does NOT link to `ROBOTS.md` and does not name it. That file is for AI assistants, not human readers. |
| 9 | **Adding to Your Project** | Recommends installation as a peer dependency through the project's loader pattern. Does NOT include a copy-paste `npm install` snippet. Links to the loader-pattern doc instead. |
| 10 | **Dependencies** | Every bundled npm package with a one-sentence rationale. Must explicitly state whether the module has external service dependencies (database, message queue, network service) or none at all. Points to `docs/configuration.md` for peer dependencies and full version constraints. |
| 11 | **Testing Status** | Status table showing which test tiers have passed (Emulated / Integration). Test runtime details (Docker lifecycle, env vars) live in `docs/configuration.md` under "Testing Tiers", not here. |
| 12 | **License** | MIT |

### Section 4. Why Use This Module

This is the heart of the README. The bullets articulate the value of the wrapper pattern in concrete, persona-friendly language. Most modules can adapt these recurring themes. But adapt the **wording** to the module class and audience:

| Theme | Framing example |
|---|---|
| **Insulation** | "When the underlying driver ships a breaking change, only this module needs updating. Your application code stays exactly as it is." |
| **Pre-tested** | "A full test suite runs against a real instance in CI on every push. Your project trusts the wrapper instead of re-verifying plumbing on each release." |
| **Reviewability** | Frame around what a reviewer can SEE: clearly-marked visual sections, short functions, comments as checkpoints, scannable top-to-bottom flow. Do NOT use the word "metaprogramming". Invite the reader to open the source to verify. |
| **Observability** | Frame around capabilities (timing, slow-query review, toggle for prod vs dev). Do NOT name the specific functions or config keys. Those go in `docs/`. |
| **Deployment flexibility** | "Works on both serverless and persistent infrastructure". Use industry-neutral category names. Vendor names (Lambda, EC2, Kubernetes) only as illustrative examples in parentheses, never as headline categories. |

Pick the five-to-seven themes that apply to the module's class. The principle behind these bullets lives in [`project-structure.md`](project-structure.md#coding-practices) - "All external libraries wrapped".

### Section 5. Hot-Swappable with Other Backends *(class-conditional)*

A short paragraph followed by a bullet list of sibling modules. Each bullet links to the sibling on GitHub. Drives home that switching backends is a one-line loader change. Belongs in its own section so adding a new sibling is a single-line edit, not a hunt across the whole README.

### Section 7. Aligned with Superloom Philosophy

One short paragraph. Frames Superloom alignment as **consistency for projects that already use Superloom**, not as a "why use this wrapper" benefit. The framing is: "if your project is built on Superloom conventions, this module slots in without you needing to learn anything new."

This deliberately is NOT one of the Why bullets. See [Anti-Patterns](#anti-patterns-to-avoid).

### Section 8. Extended Documentation

A short list pointing to:

- `docs/api.md` (if present) - full API reference
- `docs/configuration.md` (if present) - all config keys, environment variables, patterns
- `docs/schemas.md` describes validated boundary contracts when `*.validators.js` enforces them. Every module ships the validators file, but a no-op validators file needs no schemas page.
- `docs/data-model.md` (Class E only)
- [Superloom](https://superloom.dev) - the framework

Do NOT link to `ROBOTS.md` from the README, and do NOT name it there. This rule applies to each section of the README. `ROBOTS.md` is the AI surface, and it ships in the package, where an agent reads it. The file can get a new name later. A README that does not name it stays correct.

### Section 9. Adding to Your Project

Frame integration as **package peer-dependency through the loader pattern**, not a `npm install <pkg>` command. Recommend the published package. Warn against vendoring or local file dependencies. Link to:

- [Server Loader Architecture](https://github.com/superloomdev/superloom/blob/main/docs/server/server-loader.md) - the loader pattern doc on GitHub
- [npmrc setup](https://github.com/superloomdev/superloom/blob/main/docs/dev/npmrc-setup.md) - one-time GitHub Packages registry setup

### Section 10. Dependencies

Every module documents its runtime dependencies and peer dependencies. The format is consistent across all modules:

**With third-party runtime dependencies:**

```markdown
## Dependencies

This module bundles {N} runtime npm package(s):

- **`{package}`** ({org}). {What it does}. {Why used - rationale}
- ...

It expects {N} peer module(s) in the `Lib` container ({list}). For the full dependency breakdown, see [`docs/configuration.md`](docs/configuration.md).
```

**With no third-party runtime dependencies:**

```markdown
## Dependencies

This module has no external dependencies.

This module expects {peer info}.
```

Examples:

- `js-server-helper-http-gateway` (with deps): "This module bundles two runtime npm packages... It expects three peer modules..."
- `js-helper-utils` (zero deps): "This module has no external dependencies. This module expects no peer modules in the `Lib` container. It is a foundation utility module."

List every bundled npm package with a short rationale for why it is used rather than building in-house. The peer dependency line explains which modules must be injected through the loader pattern.

For optional adapters, version constraints, and full configuration details, point to `docs/configuration.md`.

### Section 11. Testing Status

A status table showing which tiers have passed:

| Tier | Runtime | Status |
|---|---|---|
| Emulated | (e.g. Postgres 17 in Docker) | CI badge |
| Integration | (e.g. real PostgreSQL 15+) | Status badge |

Detailed test instructions (Docker lifecycle, env vars, integration setup) live in `docs/configuration.md` under "Testing Tiers", not in the README.

---

## Class-Specific Sections

Every module belongs to one of eight classes (enumerated in [`module-classes.md`](module-classes.md)). Each class can add one section between sections 4 (Why bullets) and 7 (Aligned with Superloom). The class-specific section sits at position 6 in the section order.

| Class | Section name | Contents |
|---|---|---|
| **A. Foundation utility** | "API Categories" | Grouped overview of available functions, one line each. No signatures. |
| **H. Extension** | "Extension vs Parent" | Comparison table showing parent vs extension responsibilities. Brief explanation of the extension pattern. |
| **C. Driver wrapper** | (none extra) | The Hot-Swappable section at position 5 already serves Class C's special case. |
| **D. Cloud service wrapper** | "Credentials & Permissions" | Short section on credentials, regional config, IAM/permissions. Vendor-neutral wording. |
| **B. Extended utility** | "Behavior" | Explains lifecycle semantics (cleanup ordering, background tasks). |
| **E. Feature module with adapters** | "Architecture Overview" + "Storage Adapters" or "Transport Adapters" | Two adjacent README subsections. Architecture Overview is a high-level diagram or tree. Use "Storage Adapters" for persistence-backed modules and "Transport Adapters" for runtime-backed modules. List available adapters in a short list or table. Give a one-sentence selection rule and point to each adapter package's README for backend-specific details. **No separate `docs/storage-adapters.md` file.** |
| **G. Feature module with extensions** | "Architecture Overview" + "Extensions" | Two adjacent README subsections. Architecture Overview showing extension points for framework integration. The "Extensions" subsection lists available Class H packages with a one-sentence selection rule. **No separate `docs/extensions.md` file.** |
| **F. Dependent adapter** | (none extra) | Class F READMEs use only the universal sections. The tagline presents the adapter as an "extension of the parent module". The factory-protocol explanation lives in `docs/api.md`. |

The Hot-Swappable section at position 5 is itself class-conditional. It appears whenever a module has at least one sibling, irrespective of class.

---

## `docs/` Folder Pattern by Class

The `docs/` folder is where the dense technical material lives. Different classes need different depths.

Every class ships **at minimum** `docs/api.md` and `docs/configuration.md`. Class-specific extras stack on top.

| Class | Recommended `docs/` files |
|---|---|
| **A. Foundation** | `docs/api.md`, `docs/configuration.md` |
| **G. Extension** | `docs/api.md` (hooks/components), `docs/philosophy.md` (extension pattern). No `configuration.md` - config lives in core |
| **B. Extended utility** | `docs/api.md`, `docs/configuration.md` |
| **C. Driver** | `docs/api.md`, `docs/configuration.md` |
| **D. Cloud service** | `docs/api.md`, `docs/configuration.md`, optionally `docs/iam.md` |
| **E. Feature** | `docs/api.md`, `docs/configuration.md`, `docs/data-model.md`, optionally `docs/runtime.md`. Storage-adapter documentation lives in each Class F adapter package, not in the parent |
| **F. Dependent adapter** | Stores: `docs/api.md`, `docs/configuration.md`, `docs/schema.md`, `docs/cleanup.md`. Adapters: `docs/api.md`, `docs/configuration.md`. Each Class F package is the authoritative source for its own backend or runtime's operational detail |

The canonical reasoning, audience map, and per-class footprint are documented in [`module-classes.md` → Universal Documentation Footprint](module-classes.md#universal-documentation-footprint).

For the long-form structure of feature-module `docs/` folders see [`module-docs-complex.md`](module-docs-complex.md).

### `docs/data-model.md` Key Field Semantics

Every module's `docs/data-model.md` must define its key fields without conflicting with another module's use of the same word. If two modules use the same field name for different concepts, their data-model pages show the distinction. Different meanings for the same field name violate reserved vocabulary. See [Engineering Philosophy - Reserved Vocabulary](../../principles/engineering-philosophy.md#reserved-vocabulary). The data-model page states the chosen meaning plainly. A reader who sees the word in another module can check rather than assume.

### `docs/api.md`

Full function reference. One subsection per function with:

- Signature
- Parameter table (name, type, required, description)
- Return shape (success and error envelopes)
- Examples
- Semantics, gotchas, library-specific notes

The intro of `docs/api.md` cross-references `docs/configuration.md` (the user often needs both). It does NOT cross-reference `ROBOTS.md`. That file is for AI agents and lives in a separate flow. The same rule applies to each page of `docs/`. No page links to `ROBOTS.md` or names it.

### `docs/configuration.md`

Every config key the loader accepts. Every environment variable consumed by `_test/loader.js`. Peer dependencies. Multi-instance patterns. Pool tuning guidance. SSL configuration for managed services.

**Internal ordering rule:** the page splits into two halves:

| Half | Sections |
|---|---|
| **Reference** (top) | Loader Pattern → Configuration Keys → Environment Variables → Peer Dependencies → Direct Dependencies |
| **Patterns and Examples** (bottom) | Multi-instance / Multi-DB Setup → SSL / TLS Configuration → Pool / Resource Tuning → Testing Tiers |

The reference half answers "what can I set?". The patterns half answers "how do I combine those settings for X scenario?". An example needs the reader to have absorbed the keys first, so examples never sit between the keys.

The `Configuration Keys` table includes a **Required** column. If a key has a default but that default is never useful in production, use "Yes (override)" (`HOST`, `DATABASE`, `USER`, `PASSWORD`). Use "No" for all other keys.

---

## ROBOTS.md - The AI Surface

`ROBOTS.md` is the one file an AI assistant reads before calling the module. It is COMPILED from the module's `README.md`, `docs/*.md`, and entry-file JSDoc - it introduces no facts of its own. If a fact appears only in ROBOTS.md, that is a bug: the fact belongs in `docs/` first.

### Section Order (fixed)

| # | Section | Content |
|---|---|---|
| 1 | H1 | The exact published package name |
| 2 | Summary block (no heading) | 2-4 lines: what the module is, hot-swap compatibility notes if any |
| 3 | `## Type` | Class + service dependency statement (Docker for emulated, real service for integration, or none) |
| 4 | `## Peer Dependencies` | Every injected `Lib` entry with its injection name |
| 5 | `## Direct Dependencies` | Every bundled npm package, one line each |
| 6 | `## Companion Files` | The config, errors, and validators triple. Config lists ALL keys inline. Errors lists ALL error constants inline |
| 7 | `## Loader Pattern` | Copy-paste code block for the factory call. Show multi-instance use when supported |
| 8 | Module-specific semantic sections | Zero or more H2s for behavior an AI needs to generate correct calls. Examples include placeholder translation, insert_id semantics, safety nets, and TTL behavior. Include no filler |
| 9 | `## Config Keys` | Full table: Key, Type, Default, Required. Must match `[name].config.js` exactly |
| 10 | `## Exported Functions (N total)` | The core. Grouped by category (H3). Every exported function, no exceptions |
| 11 | `## Patterns` | Implementation patterns as bold-term bullets (factory-per-loader, lazy init, performance logging, etc.) |

### Function Entry Format (fixed)

```text
functionName(arg1, arg2?) → { success, data, error } | async:yes
  One to three indented lines: what it does, when to use it, the one gotcha.
```

### Rules

- Size budget 100-150 lines. An AI reads it all under context pressure. A 400-line ROBOTS.md defeats its purpose.
- Zero marketing prose. No value bullets, no philosophy, no personas. Signature density is the quality metric.
- The function count in the H2 (`(12 total)`) must equal the module's actual export count - it is the completeness checksum an auditor greps for.
- Return shapes written as the literal envelope (`{ success, rows, count, error }`), never prose descriptions.
- `async:yes|no` on every function - the single most common AI call-site error is a missing `await`.
- Regeneration trigger: any change to README, `docs/*.md`, the config file, the errors file, or an exported signature regenerates ROBOTS.md in the same commit. An audit finding of "ROBOTS.md stale" is always a Bucket 2 (code drift) finding.
- Adapter (Class F) ROBOTS.md additionally states the parent contract it implements and the provisioning it performs in `setupNewStore` (schema/DDL summary, native TTL behavior).
- Reference exemplar: `js-server-helper-sql-postgres/ROBOTS.md`.

---

## Class-Specific Templates and Reusable Wording

Concrete starting points per class so two modules in the same class look like near-twins. Fill in each class subsection from the first completed pilot for that class.

**Principle:** *structural choices are universal, wording is class-specific, source-specific tweaks come last.* When migrating a new module, copy the closest pilot's README and adjust only the parts called out as class-specific in this section.

**Family visual consistency.** Two modules of the same class must have READMEs that differ ONLY in module-specific content. Section order, section headings, badge placement, tagline structure, and value-bullet framing are identical across same-class siblings. This uniformity gives the family one visual identity. An audit can diff two READMEs from the same class. The diff should show only module-specific nouns and class-specific wording in bullet 5. It should never show structural or heading differences.

### Universal "Why Use This Module" Bullets

Four of the five value bullets transfer near-verbatim across Class C + Class D. Only **bullet 5** is class-specific. Use these four as a copy-paste starting point:

**Bullet 1. Insulation:**

> **Library updates will not break your code.** When the underlying [driver | SDK] ships a breaking change, only this module needs updating. Your application code stays exactly as it is.

**Bullet 2. Pre-tested:**

> **Pre-tested at every release.** CI runs the full test suite on every push. The suite uses [a real PostgreSQL instance | MongoDB single-node replica set | DynamoDB Local in Docker | Garage | ...]. Your project trusts the wrapper instead of re-verifying [SQL | NoSQL | object-storage | ...] plumbing on each release.

**Bullet 3. Designed for human review:**

> **Designed for human review.** Section banners, short functions, and scoped comments divide the code into clear sections. A reviewer reads from top to bottom and uses section breaks as checkpoints. This prevents the reviewer from getting lost in dense logic. It matters most when AI generates a change and a person must approve it. Open the module's source file (e.g. `postgres.js`, `mysql.js`, `s3.js`) to see the structure.

**Bullet 4. Built-in observability:**

> **Built-in observability.** The module can time each operation against the active request and send it to structured logs automatically. It includes [Slow-query | slow-upload | slow-call] review and request profiling. A toggle enables this during local development or silences it in production. You do not need to write instrumentation code.

**Bullet 5. Class-specific.** See per-class subsections below.

These four bullets do not apply unchanged to Class A foundation modules (which often have no wrapped third-party library to insulate against). Class B extended-utility modules also need different framing. See the relevant subsection.

### Class A. Foundation Utility

No external dependencies. Pure JavaScript that runs in any modern JS environment (Node, browser, edge, mobile). Ships `docs/api.md` and `docs/configuration.md` per the [universal footprint](module-classes.md#universal-documentation-footprint). For the full conceptual definition see [`module-classes.md` → Class A](module-classes.md#class-a-foundation-utility).

**Tagline template:**

> A [domain] helper for [Node.js | the browser | both] that ships pre-tested and has zero runtime dependencies. Part of [Superloom](https://superloom.dev).

**Value bullets. Four total**, ordered as:

1. **Zero runtime dependencies.** Adding the module to a project adds zero packages to the dependency tree. The supply chain ends at this package.
2. **Runs everywhere.** Pure JavaScript with no platform-specific globals. Works under Node.js, in a browser bundle, in an edge runtime, in a Lambda, in a Cloudflare Worker.
3. **Pre-tested at every release.** Copy the [universal pre-tested bullet](#universal-why-use-this-module-bullets) with these changes. Keep "in CI on every push", but omit the backing service. In the closing clause, replace "SQL plumbing" with "utility plumbing".
4. **Designed for human review.** Copy the [universal designed-for-review bullet](#universal-why-use-this-module-bullets). Change only the source filename in the closing sentence (`utils.js`, `debug.js`, etc.).

Class A does **not** carry the universal Bullet 1 (insulation against driver/SDK churn) or Bullet 4 (observability). Foundation modules wrap nothing and time nothing.

**README class-specific section.** None. The categorized function survey moves to `docs/api.md`. The README does not duplicate it.

**No Hot-Swappable section.** Foundation modules typically have no functional siblings. The `js-helper-crypto` server/client pair is the exception and may cross-link in Hot-Swappable form.

### Class H. Extension

Framework-specific binding for a parent module (Class G). The parent provides the core functionality. The extension adds framework bindings such as React hooks or Vue composables. The extension imports the parent. The parent never knows about the extension. See [`module-classes.md` → Class H](module-classes.md#class-h-extension) for the full definition.

**Naming convention:** `[parent-name]-ext-[framework]`. Example: `js-client-helper-themer-ext-react`.

**Entry point:** `extension.js` (not `index.js`). This makes the module type discoverable by filename.

**Tagline template:**

> React hooks and components for the [parent-name] theme engine. Part of [Superloom](https://superloom.dev).

**Value bullets. Four total:**

1. **Keeps the parent framework-agnostic.** The parent module stays pure JavaScript. This module adds only the React bindings.
2. **Hooks for every use case.** `useTheme()` for reading, `useStyles()` for utilities, `useThemeController()` for runtime theme switching.
3. **Pre-tested with React.** Full test suite runs against React's test renderer in CI on every push.
4. **Designed for human review.** Short functions, clear variable names, comments as checkpoints. Open the source to verify.

**README class-specific section. "Extension vs Parent":** A comparison table showing the boundary between parent and extension:

| | Parent Module | This Extension |
|---|---|---|
| **What it is** | Pure JavaScript theme engine | React bindings |
| **Dependencies** | None | React 18+ |
| **Exports** | Functions (derive, assemble, etc.) | Hooks and components |
| **Where to use** | Anywhere (Node, browser, RN) | React apps only |

Followed by a brief explanation of the extension pattern: extension imports parent, not the other way around. Extension is boss - it decides when to call the parent, how to cache results, and when to trigger React re-renders.

**No Install section.** Extension modules have no `npm install` snippet. They are peer dependencies loaded through the project's loader pattern. The README points to the parent module's install instructions and adds "Also load this extension if using React."

**`docs/` folder:** `docs/api.md` (hooks/components reference), `docs/philosophy.md` (extension pattern explained). No `configuration.md` - configuration lives in the parent module.

### Class B. Extended Utility

Depends only on the Node.js runtime (Node built-ins like `crypto`, `process`, `fetch`, `Buffer`). No third-party npm packages, no external services. Examples: `js-server-helper-instance`, `js-server-helper-crypto`, `js-server-helper-http`. Ships `docs/api.md` and `docs/configuration.md` per the [universal footprint](module-classes.md#universal-documentation-footprint). For the full conceptual definition see [`module-classes.md` → Class B](module-classes.md#class-b-extended-utility).

**Class-specific section. "Behavior":** short, central. Explains the lifecycle semantics. Cleanup ordering, background tasks, scope boundaries.

**Value bullets.** Class B modules often need different bullets because they do not wrap a third-party library or do I/O. Bullets 3 (human review) and 4 (observability) usually still apply. The first migration of a Class B module sets the pattern.

**Reference implementation:** `js-server-helper-instance`.

### Class C. Driver Wrapper

**Tagline template. Server-required driver** (Postgres, MySQL, MongoDB):

> A pre-tested [DB Name] helper for Node.js that shields your application from driver changes and removes the need to retest [SQL | NoSQL] connectivity. Part of [Superloom](https://superloom.dev).

**Tagline template. Embedded / in-process driver** (SQLite):

> A pre-tested in-process [DB Name] helper for Node.js with no external infrastructure and no need to recheck [SQL | NoSQL] connectivity. Part of [Superloom](https://superloom.dev).

**Bullet 5 variants:**

| Variant | Bullet 5 wording |
|---|---|
| **SQL driver. Server-required** | "Works on both serverless and persistent infrastructure. The same module configures cleanly for serverless deployments (cloud functions, on-demand workers) and persistent ones (containers, virtual machines, orchestrated platforms). Switch deployment shape by changing one config value, not by changing the driver or the calling code." |
| **SQL driver. Embedded** | "Runs in-process, with zero infrastructure. [DB] is embedded. There is no server to provision, no credentials to manage, no network to debug. The same module powers an in-memory test database, a local file-backed cache, an offline-first desktop or edge app, or a per-process analytics store. Switch between in-memory and on-disk by changing one config value." |
| **NoSQL driver. Managed** | Either the universal serverless-or-persistent framing, **or** a domain-specific safety-net bullet ("Built-in safety nets against accidental full-collection writes. `query()`, `count()`, and `deleteRecordsByFilter()` reject empty filters at runtime. There is no path by which an empty or `null` filter can accidentally read or wipe an entire collection."). Pick whichever is the stronger pitch for the module. |

*Note: cloud-only NoSQL services (e.g. DynamoDB) are Class D, not Class C. The dividing line is whether the database can be self-hosted on commodity infrastructure. See [`module-classes.md`](module-classes.md#class-d-cloud-service-wrapper).*

**Hot-Swappable section template** (replace the placeholders in `[...]` with concrete values):

```text
## Hot-Swappable with Other Backends

This module is part of a [SQL or NoSQL] family of database helpers that share the same calling shape. Switch by changing the loader line. The rest of your code keeps working.

- [`@superloomdev/[sibling-1-package-name]`]([full GitHub URL]) - [one-line description]
- [`@superloomdev/[sibling-2-package-name]`]([full GitHub URL]) - [one-line description]
```

**Do NOT add a closing paragraph pointing to "the other family" (NoSQL→SQL or SQL→NoSQL).** The Extended Documentation section and the Superloom site already give cross-discovery. Keep the Hot-Swappable section focused on direct siblings only.

**`docs/api.md` structure. SQL driver variant:**

- Conventions
- Placeholders
- `insert_id` Semantics
- Read Helpers (`getRow`, `getRows`, `getValue`, `get`)
- Write Helper (`write`)
- Manual Transactions (`getClient(instance)`, `releaseClient(instance, client)`)
- Query Builders (`buildQuery`, `buildRawText`, `buildMultiCondition`)
- Connection Lifecycle (`close(instance)`, `addProcessCleanupRoutine`, `CLOSE_ON_CLEANUP`)

**`docs/api.md` structure. NoSQL driver variant:**

- Conventions
- Safety Nets *(if the module rejects unsafe inputs)*
- Single-Record CRUD (`getRecord`, `writeRecord`, `updateRecord`, `deleteRecord`)
- Query / Count / Scan
- Batch Operations
- Transactions
- Indexes *(if applicable)*
- Connection Lifecycle (`close(instance)`, `addProcessCleanupRoutine`, `CLOSE_ON_CLEANUP`)

**`docs/configuration.md` structure. SQL driver (server-required):**

Reference block:
- Loader Pattern
- Configuration Keys (with `Required` column)
- Environment Variables
- Peer Dependencies (Injected)
- Direct Dependencies (Bundled)

Patterns block:
- Multi-Database Setup
- SSL Configuration
- Connection Pool Tuning
- Testing Tiers

**`docs/configuration.md` structure. SQL driver (embedded, e.g. SQLite):**

Reference block: same.

Patterns block: drop SSL Configuration and Connection Pool Tuning. Add **In-Memory vs On-Disk** and **Journal Mode and Concurrency** before Testing Tiers.

**`docs/configuration.md` structure. NoSQL driver (managed, e.g. MongoDB):**

Reference block: same.

Patterns block: replace SSL + Pool Tuning with the domain-specific concerns (e.g. **Replica-Set Requirement for Transactions** for MongoDB).

**Pilot references.** If migrating a Class C module, use the closest existing Class C module in the JS implementation repository as the template. Use `js-server-helper-sql-mysql` for generic SQL. Use `js-server-helper-sql-sqlite` for embedded SQL. Use `js-server-helper-nosql-mongodb` for NoSQL.

*DynamoDB lives under Class D, not Class C. See the Class D section below.*

**Connection Lifecycle requirement.** A module that holds a shared resource documents its ownership in `docs/api.md`. The Connection Lifecycle section names the cleanup function, its `addProcessCleanupRoutine` registration, and the `CLOSE_ON_CLEANUP` deployment policy. See [Connection Lifecycle](server/connection-lifecycle.md) for the doctrine.

### Class D. Cloud Service Wrapper

**Tagline template:**

> A [Service Name] helper for Node.js that insulates your application from SDK changes and ships pre-tested, so your project never has to re-verify [domain] connectivity. Part of [Superloom](https://superloom.dev).

**Bullet 5. Explicit credentials** *(reusable across every AWS-family or other-cloud wrapper):*

> **Explicit credentials, not implicit ones.** Credentials are passed through the loader, not picked up from an ambient SDK environment chain. This makes it impossible to accidentally talk to the wrong account from a developer machine, a CI runner, or a multi-tenant deployment. *(Optional second sentence. Add when an emulator exists:)* Local emulator runs the same way as real [service] - only the `ENDPOINT` config changes.

**Hot-Swappable section.** Only when there's a real same-API sibling. S3 ↔ URL-signer is NOT a Hot-Swap (different surfaces). DynamoDB ↔ MongoDB IS a Hot-Swap (NoSQL family). When in doubt, omit and surface the related module in Extended Documentation instead.

**`docs/api.md` structure. Three-Layer pattern.** Use this pattern for SDK-wrapped CRUD as the recommended form. It works when the SDK exposes Command objects, including AWS SDK v3:

- Conventions
- Three-Layer Pattern *(Builder → Executor → Convenience)*
- Command Builders *(pure, no I/O)*
- Command Executors *(async I/O)*
- Domain operations *(convenience layer: single-record CRUD, file ops, etc.)*
- Connection Lifecycle *(if the module holds a persistent client: `close(instance)`, `addProcessCleanupRoutine`, `CLOSE_ON_CLEANUP`)*

**`docs/configuration.md` structure. AWS-flavour cloud wrapper:**

Reference block: same as Class C.

Patterns block:
- **Credentials and IAM Permissions** *(required for any Class D wrapper around a cloud SDK)*
- **Local Emulator vs Real Service** *(only if an emulator exists)*
- **Multi-Region / Multi-Account Setup**
- Testing Tiers

**Required content of the "Credentials and IAM Permissions" section:**

1. Statement of explicit-credentials policy (no fallback to the SDK's ambient provider chain)
2. **Minimum IAM permissions table.** One row per exported function, listing the cloud-specific actions it uses
3. Resource ARN format example
4. **Worked example minimal IAM policy** (JSON)
5. Brief note about credential rotation. The module does not refresh in-flight. Pass refreshed values on a new loader call.

**Pilot references.** Use `js-server-helper-nosql-aws-dynamodb` for the cloud database shape and `js-server-helper-storage-aws-s3` for the cloud storage shape, both in the JS implementation repository.

### Class E. Feature Module with Adapters

Full-featured business-logic module. It may combine Class A utilities, Class B services, and Class C/D backends through Class F adapters. Each Class E module already has a `docs/` folder from the framework's earlier era. The migration audits and reorganizes it instead of rebuilding it. See [`module-classes.md` → Class E](module-classes.md#class-e-feature-module-with-adapters) for the full definition.

**Class-specific README subsections.** Class E uses **two** adjacent class-specific subsections in the README:

- **Architecture Overview.** High-level diagram or tree. Shows the loader factory shape, the `parts/` split, and how the chosen Class F adapter is wired in.
- **Storage Adapters** or **Transport Adapters**, depending on what the module delegates. List the available adapters briefly, or use a table with one row per Class F package. Give a one- or two-sentence selection rule. Point to each adapter README for backend-specific details. **No separate `docs/storage-adapters.md` file.** Each Class F adapter is the source for its own backend or runtime. The parent README only points to the list.

**`docs/` folder shape** per [`module-docs-complex.md`](module-docs-complex.md):
- `docs/data-model.md`. Record fields and design rationale
- `docs/configuration.md`. Config keys, env vars, patterns
- `docs/runtime.md`. Persistent-server vs serverless-function runtime differences only. Not a framework cookbook *(optional)*

Storage-adapter detail is owned by each Class F adapter package, not by the parent's `docs/`.

### Class G. Feature Module with Extensions

Full-featured business-logic module designed for framework integration. Similar to Class E, but provides extension points for Class H modules rather than adapter contracts for Class F modules. For the full conceptual definition see [`module-classes.md` → Class G](module-classes.md#class-g-feature-module-with-extensions).

**Value bullets.** Similar to Class E (insulation, pre-tested, human review, observability), but bullet 5 highlights the extension-ready design: "Extension-ready. Clean JavaScript API that Class H extensions can wrap with React, Vue, or Angular bindings."

**README class-specific sections. "Architecture Overview" + "Extensions":**

- **Architecture Overview** - A short paragraph or diagram showing the module's extension points. What can be customized? What does a Class H extension hook into?
- **Extensions** - A short table listing available Class H packages:

| Extension | Framework | Purpose |
|---|---|---|
| `js-client-helper-themer-ext-react` | React 18+ | Hooks and ThemeProvider for React apps |

> **Need a different framework?** The parent module is pure JavaScript. Build your own Class H extension following the extension pattern.

**`docs/` folder:** `api.md`, `configuration.md`, `data-model.md`, optional `runtime.md`. Extension documentation lives in each Class H package.

**Pilot status:** `js-client-helper-themer` is the active Class G pilot.

### Class F. Dependent Adapter

Cannot function on its own. Implements a Class E parent module's adapter contract for a single backend or runtime. For the full conceptual definition see [`module-classes.md` → Class F](module-classes.md#class-f-dependent-adapter).

Class F has two subtypes: **stores** (`-store-[backend]`, data persistence) and **adapters** (`-adapter-[name]`, everything else: runtimes, transports, integrations). Both subtypes share the standard injected-Lib factory shape (loader takes `(shared_libs, config)`, companion files, factory `createInterface`). See `module-structure.md` → "Storage Adapter Skeleton" and "Adapter Skeleton" for the code templates.

**Tagline templates:**

> **Store subtype:** A [Backend Name]-backed implementation of the [Parent] module's storage contract. Plug it into the parent's `Store` config. The [Parent] module's calling shape stays identical for every storage backend. Part of [Superloom](https://superloom.dev).

> **Adapter subtype:** A [Runtime/Integration Name] adapter for the [Parent] module. Plug it into the parent's `Adapter` config. The [Parent] module's calling shape stays identical for every runtime. Part of [Superloom](https://superloom.dev).

The tagline does not name competitor adapters or promise multi-backend support for one adapter. That promise belongs to the Class E parent's README.

**README structure.** Class F READMEs follow the **same Universal Section list as every other class**. Shorten each section instead of skipping sections. Position 6 is empty because Class F has no class-specific section. The tagline (position 2) and brief "What This Is" paragraph (position 3) frame the adapter as an "extension of the parent module". Do not add a "How This Fits Into the Parent Module" subsection. The factory-protocol explanation lives in `docs/api.md`, not the README.

The README does not duplicate the schema, contract, configuration table, environment variables, or testing-runtime detail. Those live in `docs/`. **Section 9 ("Adding to Your Project") points to the parent's install instructions and the loader-pattern doc. It does NOT contain its own `npm install` snippet.** Class F packages cannot install alone because the parent and underlying driver helper or runtime are mandatory peers. The parent's README gives the canonical install command for the parent and adapter pair. The adapter README links into that section instead of duplicating it.

A realistic Class F README is **~70-90 lines**, about the same as a Class C driver like `sql-postgres`. It has fewer Why bullets than the Class E parent's README (4-5 instead of 5-7). It has no Architecture Overview because the parent owns it.

**Value bullets.** Bullets 1-4 from the [universal set](#universal-why-use-this-module-bullets) transfer near-verbatim. The wrapped object is the underlying driver helper (e.g. `Lib.Postgres` / the `pg` driver) for stores, or the underlying runtime (e.g. Express, AWS API Gateway event) for adapters. Bullet 5 is the **class-specific bullet for Class F**:

> **Store subtype:** **[Backend Name]-correct semantics handled for you.** [List the backend-specific operational concerns the adapter handles. For PostgreSQL, explain `INSERT ... ON CONFLICT ... DO UPDATE` UPSERT and BIGINT-as-string coercion at the `pg` driver boundary. Also cover double-quoted identifiers, native `BOOLEAN`, and JSON encoding of the canonical record's free-form fields. For MongoDB, cover native `expireAfterSeconds` TTL indexes, BSON encoding, and the replica-set requirement for transactions. For DynamoDB, cover native AWS table-level TTL, GSI design, and conditional UPSERT via `PutItem`.] Application code writes against the parent module. The adapter makes [Backend Name] behave correctly.

> **Adapter subtype:** **[Runtime Name] specifics handled for you.** [List the runtime-specific concerns the adapter normalizes. For AWS API Gateway, cover payload format v1 vs v2 detection, multi-value headers, base64-encoded body, and Lambda context extraction. For Express, cover req/res object mapping, cookie parsing middleware, and originalUrl preservation.] Application code interacts with the parent module. The adapter normalizes [Runtime Name] into the parent's standard shape.

**Hot-Swappable section.** Present whenever sibling adapters exist for the same parent (true for every current Class F family: `auth-store-*`, `verify-store-*`, `logger-store-*`, `http-gateway-adapter-*`). Short list of sibling adapter packages with a one-sentence framing that swapping is a one-line config change.

**`docs/` folder shape (store subtype):**

- `docs/api.md`. The store contract this adapter implements. Give each method a subsection with its signature, return shape, and any backend-specific semantics. Examples include timing-safe lookups, batch deletes, programmer-error guards, and integer coercion at the driver boundary.
- `docs/configuration.md`. The adapter owns its config keys. The parent does not pass them through. List those keys and the peer dependencies. List the environment variables `_test/loader.js` uses. State the testing tier.
- `docs/schema.md`. What `setupNewStore` creates. The DDL or `createIndex` / `CreateTable` calls verbatim. Backend-specific syntax notes (identifier quoting, integer coercion at the driver boundary, JSON serialization, UPSERT semantics, native-TTL configuration).
- `docs/cleanup.md`. The TTL behavior of this specific backend (none, native via index, or table-level). The recommended cleanup mechanism for this backend. How `cleanupExpired*` is implemented in this adapter.

**`docs/` folder shape (adapter subtype):**

- `docs/api.md`. The adapter contract this package implements. One subsection per method with its signature, return shape, and any runtime-specific notes.
- `docs/configuration.md`. Any adapter-specific configuration. Peer dependencies. Environment variables consumed by `_test/loader.js`. Testing tier.

**No `docs/data-model.md` or `docs/runtime.md`.** The Class E parent owns the data model (`auth/docs/data-model.md`). The adapter documents column-to-field mapping only where the encoding differs from the parent's canonical record. Examples include BIGINT-as-string from a driver and JSON encoding of a structured field. The parent also owns the runtime shape. The adapter links to the parent's `docs/runtime.md` only when discussing cleanup scheduling.

**No comparison to sibling adapters.** Each Class F adapter documents only its own backend. No "Postgres has X, MongoDB has Y" tables anywhere in the package. The Class E parent's README points to each adapter in a short "Storage Adapters" list. Each adapter's Hot-Swappable section lists its siblings as a flat package list. Sibling adapters appear together only in those places.

**Pilot status:** `auth-store-postgres` is the SQL pilot (Wave 9). The five `verify-store-*` packages were the first Class F migrations under the previous shape. They had no `docs/` and put installation and usage in the README. Wave 9 cleanup will migrate them again to this shape.

---

## Cross-Cutting Patterns

These patterns span multiple classes and modules. When working on a new module, check whether any apply.

### Code Examples Are ESM

All code examples in module documentation (`README.md`, `docs/*.md`, `ROBOTS.md`) must use ES Module syntax: `import` / `export default` / `export const`, never CJS import or export syntax. Every helper module is an ESM package (`"type": "module"`), and documentation must match the actual syntax a consumer uses. A CJS-style example in a module's README is a defect.

### AWS Family Pattern (DynamoDB, S3, SQS, and any future AWS service wrapper)

All AWS-service wrappers share:

- **Value bullet 5.** The "Explicit credentials, not implicit ones" wording (no fallback to ambient SDK provider chain).
- **`docs/configuration.md` "Credentials and IAM Permissions" section.** Minimum-IAM-action table per function, resource ARN format, and a worked example IAM policy in JSON.
- **`docs/configuration.md` "Local Emulator vs Real Service" section.** Only if an emulator exists (DynamoDB Local, Garage, LocalStack, ElasticMQ).
- **`docs/configuration.md` "Multi-Region / Multi-Account Setup" section.** Reuse the same boilerplate. Change only the config keys.
- **Configuration keys.** `REGION`, `KEY`, `SECRET`, `ENDPOINT`, and `MAX_RETRIES` apply across AWS modules. Add service-specific keys, such as `FORCE_PATH_STYLE` for S3-compatible stores.
- **Environment variable convention.** `AWS_*` for cross-service shared values (`AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`), service-specific prefixes for overrides (`DYNAMODB_ENDPOINT`, `S3_ENDPOINT`, etc.).
- **Cross-link in Extended Documentation.** If an AWS module has a related sibling, reference at least one such sibling in its Extended Documentation section. For example, S3 and the S3 URL signer can cross-link.

If adding an AWS-service wrapper, copy `docs/configuration.md` from the closest existing AWS module. Change the service-specific parts. The structural sections transfer almost word for word.

### Repo-Root Family Table

The `codebase-js-helper-modules` root `README.md` has a table of family packages. Each module has one row with a package name linked to its directory, a one-line description, and its class. This README is the monorepo landing page and the first page a visitor sees. Exemplar families such as aws-sdk-js-v3, @jmlweb, and @babel have this table or an equivalent index.

Maintenance trigger: adding a new module adds a row. This is the same trigger as the Hot-Swap sibling chore (adding a sibling updates every existing sibling's Hot-Swappable section). Both chores are checklist items in the Authoring Checklist.

### Hot-Swap Families

Modules that share an API shape should reference each other in their Hot-Swappable sections. Current and planned families:

| Family | Members | Status |
|---|---|---|
| **SQL drivers** | `sql-postgres` ↔ `sql-mysql` ↔ `sql-sqlite` | All three migrated |
| **NoSQL drivers** | `nosql-mongodb` ↔ `nosql-aws-dynamodb` | Both migrated. Disclaimer in each: overlap is API-shape, not feature-parity |
| **Auth storage adapters** | `auth-store-dynamodb` ↔ `auth-store-mongodb` | Pending |
| **Crypto** | `js-server-helper-crypto` ↔ `js-client-helper-crypto` | Pending. Different runtimes (Node vs Web Crypto), same conceptual surface |

**Adding a new sibling to a family** triggers a small chore: every existing sibling's README must add a bullet to its Hot-Swappable section. This is an explicit checklist item.

### "Required (override)" Pattern in Configuration Tables

Configuration keys that have technically-valid defaults but practically must be overridden in every deployment should be marked `Yes (override)` in the `Required` column. Examples:
- DB drivers: `HOST`, `DATABASE`, `USER`, `PASSWORD`
- AWS wrappers: `REGION` (when default is `us-east-1`), `KEY`, `SECRET`

A brief sentence after the Configuration Keys table explains the semantic:

> "Required (override)" means the default exists but is unlikely to match a real deployment. Practically every project must override it.

### Response Envelope Illustration in "What This Is"

Every module's "What This Is" section includes a small vertically-spaced illustration of the response shape:

````markdown
Every read and every write returns the same envelope:

```
success / data / error
```

Error handling, result reading, and exception expectations are the same in every place you touch the [database | storage | service]. There are no surprises between functions, and operational failures never throw.
````

This sets the response-shape expectation before the reader hits the API details.

### Lazy Initialization Note

Most Class C and Class D modules lazy-initialize their underlying client (pool, SDK client, file handle) on the **first call**, not at loader time. This belongs in `docs/configuration.md` under "Loader Pattern" as a bullet:

> The [pool | client | handle] is **not** created at loader time. It is created lazily on the first call. This keeps cold-start fast in serverless deployments.

### `close()` / Lifecycle Convention

Class C and Class D modules that hold connection state expose a `close()` function (or `close(instance)` for some MongoDB-style modules) documented under "Lifecycle" in `docs/api.md`. The README does not need to mention `close()`. That's a `docs/api.md` concern.

For SDK-managed connections where there's no pool to close (e.g. AWS SDK clients), omit `close()` from the API entirely rather than implementing a no-op.

---

## Link Form

**README.md ships to npm and is rendered on the package page.** npm does not resolve relative paths. Therefore:

- **Every link in `README.md` must be a fully-qualified GitHub URL** (`https://github.com/superloomdev/superloom/blob/main/...` for files, `.../tree/main/...` for directories). Relative paths (`docs/api.md`, `../foo`) silently break on the npm page.
- Links inside `docs/*.md` may use relative paths or full GitHub URLs. Prefer full GitHub URLs for cross-references. Relative paths may fail in standalone viewers such as GitHub raw or search results.
- Use `blob/main/...` for files, `tree/main/...` for directories.

---

## Section Order and Why It Matters

The universal section order serves four reading paths simultaneously:

| Reader path | Sections read | Outcome |
|---|---|---|
| **Manager skim** (60 seconds) | 1 → 2 → 3 → 4 → stop | Understands identity and value. Can decide whether to read further |
| **Developer evaluating** (5 minutes) | 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → stop | Knows what it does, what it does NOT do, what's swappable, where to go next |
| **Developer integrating** (15+ minutes) | 1 → 8 → 9 → `docs/api.md` → `docs/configuration.md` | Skips marketing, jumps to install / loader / API |
| **Code reviewer** | 4 → source | Confirms the wrapper claims and verifies them in `postgres.js` |

The "Why use this module" section at position 4 (before any code, before installation, before configuration) is the single biggest structural choice. It serves the manager/evaluator before they bounce.

"Adding to Your Project" at position 9 is intentional. An npm package's job is to be installed via `package.json`, not via copy-paste. The readers who need to install it want a pointer to the loader pattern, not a `npm install` line that bypasses the project's existing peer-dependency conventions.

---

## Readability Test Passes

Before publishing a README, run two passes:

### Pass 1. Layman pass (Persona 1)

Read the README top-to-bottom with a non-technical hat on. After each section, ask:

- Did I understand what this section said in plain language?
- Did anything assume technical knowledge I would not have?
- By the end of section 4, do I know what the module is and why someone would use it?

If the answer to either of the first two is "no", revise. If the answer to the third is "no" by the end of section 4, the Why bullets need work.

### Pass 2. Integrator pass (Persona 3)

Read the README looking at sections 8 (Extended Documentation) and 9 (Adding to Your Project). Ask:

- Do I know which extended docs to read for the API and the configuration?
- Do I know how to add this module to my project as a peer dependency?
- Did I have to copy-paste a shell command, or did the README direct me to the loader pattern?

If any answer is "no" or you copy-pasted a shell command, sections 8 / 9 need work.

---

## Writing Style and Prose Quality

The full prose-style guide lives in [`documentation-authoring.md`](../../principles/documentation-authoring.md). The spelling and prose-quality table lives in [`code-formatting.md`](code-formatting.md#spelling-and-prose-quality). Every module `README.md`, every `docs/*.md` file, and every `ROBOTS.md` follows those rules. The list below is a fast reference for the rules most often violated when authoring new module docs. It is not a replacement for the writing guide.

### No Em Dashes Anywhere

The project does not use em dashes (the `—` character, U+2014) in any file: `.js`, `.md`, `package.json`, `ROBOTS.md`, or commit messages. Em dashes read as AI-generated prose. Use one of the patterns below instead.

| Where the em dash appeared | Use this instead |
|---|---|
| Sentence aside, like `X — Y` | Split into two sentences: `X. Y.` Use a comma if the aside is short, or parentheses for a true parenthetical. |
| Bullet item with bold lead, like `- **Term** — explanation` | Format as `- **Term.** Explanation sentence.` Bold the term, end it with a period, then write a complete sentence. |
| Bullet item with link lead, like `- [link](url) — description` | Use a hyphen separator: `- [link](url) - description`. The hyphen-with-spaces form is the canonical compound separator. |
| Compound modifier, like `per — request` | Use a hyphen: `per-request`, `transport-agnostic`, `hand-written`. |
| Two em dashes mid-sentence, like `X — Y — Z` | Use parentheses: `X (Y) Z`. Or split into separate sentences. |
| List separator inside running prose | Restructure. Two ideas joined by an em dash usually become two sentences without losing anything. |

The same rule applies to ASCII double-hyphen (`--`) used as a stand-in for an em dash. Do not write `X -- Y`. Split, comma, or parenthesize.

### Table Cells Do Not End With Periods

Table cells are not sentences. If a cell contains multiple sentences and the last is complete, a final period is allowed. Otherwise omit it.

### Sentence Length

Aim for 30 words or fewer per sentence. If a sentence grows past 30 words, split at the conjunction (`and`, `but`, `because`, `so`). Long sentences are harder to scan and harder for AI agents to parse unambiguously.

### AI-Sounding Phrases

The full ban-list lives in [`documentation-authoring.md`](../../principles/documentation-authoring.md#banned-vocabulary). The most-violated entries while authoring module docs are: `facilitate`, `leverage`, `utilize`, `comprehensive`, `robust`, `streamline`, `it is worth noting`, `this ensures that`, `in order to`. Every one of these has a shorter plain replacement.

### American English

All project text uses American English (`-ize` not `-ise`, `-or` not `-our`, `license` not `licence`). The full table lives in [`documentation-authoring.md`](../../principles/documentation-authoring.md#prose-mechanics).

---

## Anti-Patterns to Avoid

These were the failure modes surfaced when the rubric was first applied to the Postgres pilot. Codified here so future migrations skip them.

- **Sibling-backend mention in the tagline.** "Same API across Postgres, MySQL, SQLite" in the tagline reads as "this module does all three" to a non-technical evaluator. Hot-swap goes in its own section (position 5), not in the headline.
- **Vendor lock-in language.** Cloud product names (AWS Lambda, EC2, RDS) at category headings make the module read as AWS-only. Use industry-neutral category names ("serverless", "persistent infrastructure", "auto-scaling managed databases") with vendor names only as illustrative examples in parentheses.
- **Jargon in marketing prose.** Words like *metaprogramming*, *idempotent*, *cargo cult* mean nothing to persona 1 and are pretentious to persona 4. Replace with concrete observable claims ("clearly-marked visual sections you can scan top to bottom").
- **Function names as marketing.** Listing `getRow / getRows / getValue / write / buildQuery` in a Why bullet is tone-deaf to persona 1. Function listings live in `docs/api.md` and `ROBOTS.md`. The Why bullet talks about capability, not surface.
- **"Part of Superloom" as a Why bullet.** Framework membership is not a benefit. Consistency with the project's existing philosophy is a benefit. Present alignment in its own section ("if your project uses Superloom conventions, this slots in"), not as a value bullet.
- **Quick Start in the README.** Pilot showed Quick Start adds noise without serving any persona well. The layman skips it, the integrator wants real examples in `docs/api.md`. Drop it. If a class genuinely needs an example block, it goes in `docs/api.md`.
- **"What this module is NOT" section.** Pilot showed boundary clarity is better served by precise wording in "What this is" than by a separate negative-list section. Drop it.
- **"Installation" with `npm install` snippet.** This gives the wrong instructions for a published peer dependency. The intended reader follows the loader pattern, not a copy-paste install command. Point to the peer-dependency and loader instructions instead.
- **Missing or vague Dependencies section.** "See package.json" is not documentation. Every README must list bundled packages with a short rationale. If the module has no bundled packages, state that explicitly. Do not describe service dependencies here. The class and tagline already explain them.
- **Test instructions in the README.** Test runtime detail, such as Docker lifecycle and env vars, belongs in `docs/configuration.md`. The README shows only testing **status** at the bottom.
- **Relative links in the README.** npm strips relative paths. Always use full `https://github.com/superloomdev/superloom/blob/main/...` URLs in `README.md`.
- **CI / test status badges at the top of the README.** They distract from identity. Put identity badges (license, runtime) at the top. Put test status badges in the testing-status block at the bottom.
- **Cross-family "see the other family" closing paragraph in Hot-Swappable.** Tried in the first v2 wave and dropped after review. It adds noise without serving any persona. The Extended Documentation section and the Superloom site already provide cross-discovery. Keep the Hot-Swappable section focused on direct siblings only.
- **Em dashes (`—`) anywhere in the module docs.** Tell-tale sign of AI-generated prose. Use the patterns in [Writing Style and Prose Quality](#writing-style-and-prose-quality). Source of truth: [`documentation-authoring.md`](../../principles/documentation-authoring.md).
- **Table cells ending with a period.** Cells are not sentences. Ending them with a period reads as machine-generated.

---

## Authoring Checklist

When writing or revising a module README:

- [ ] Section order matches [Universal README Sections](#universal-readme-sections)
- [ ] Class-conditional sections (Hot-Swappable, class-specific) are present where applicable
- [ ] Value bullets at section 4 use plain language. No jargon ([Anti-Patterns](#anti-patterns-to-avoid))
- [ ] No vendor product names as category headings (Lambda, EC2, RDS, etc.) - only as illustrative examples
- [ ] No function names in marketing prose. They live in `docs/api.md` / `ROBOTS.md`
- [ ] Sibling backends (if any) are listed in the Hot-Swappable section, not in the tagline or Why bullets
- [ ] "Aligned with Superloom" sits in its own section, not in the Why bullets
- [ ] No `npm install` snippet. Section 9 points to the loader pattern instead
- [ ] Section 10 (Dependencies) lists every bundled npm package with a short rationale. If there are no bundled packages, states that explicitly
- [ ] No detailed test instructions. Section 11 shows status only. Details live in `docs/configuration.md`.
- [ ] Test status badges sit in the testing block at the bottom. Only license and runtime badges sit at the top.
- [ ] Every link in the README is a full `https://github.com/...` URL (no relative paths)
- [ ] No configuration tables in the README. They live in `docs/configuration.md`
- [ ] No function signature tables in the README. They live in `docs/api.md`
- [ ] The README does not link to `ROBOTS.md` and does not name it, in any section. `ROBOTS.md` is for AI agents, not human readers
- [ ] No page of `docs/` links to `ROBOTS.md` or names it
- [ ] `ROBOTS.md` is current and matches the actual exported surface
- [ ] `docs/configuration.md` reference block (Loader, Keys, Env Vars, Deps) precedes its patterns block (Multi-instance, SSL, Pool tuning, Testing)
- [ ] Tagline ends with "Part of [Superloom](https://superloom.dev)". No sibling backends or competitor modules mentioned in the tagline itself
- [ ] **Universal value bullets 1–4** use nearly the same wording as [Class-Specific Templates → Universal Bullets](#universal-why-use-this-module-bullets). Only bullet 5 is class-specific.
- [ ] **License section** at bottom is present and names the license explicitly (typically `## License\n\nMIT`)
- [ ] **Identity badges** use the standard `img.shields.io/badge/...` URL pattern. The runtime version badge reflects `engines.node` from `package.json`.
- [ ] **Testing Status table** at bottom uses the standard `Tier \| Runtime \| Status` columns
- [ ] **For Class D cloud wrappers:** `docs/configuration.md` includes a "Credentials and IAM Permissions" section. This section has a minimum-IAM-action table per function and a worked example IAM policy. See [Cross-Cutting Patterns → AWS Family](#aws-family-pattern-dynamodb-s3-sqs-and-any-future-aws-service-wrapper).
- [ ] **For modules in a Hot-Swap family:** Each existing sibling's README references this module in its Hot-Swappable section. See [Cross-Cutting Patterns → Hot-Swap Families](#hot-swap-families).
- [ ] **H1 heading** is the exact published package name (`@superloomdev/...`)
- [ ] **`package.json` `description` field** equals the README tagline in plain text (markdown stripped, link syntax removed)
- [ ] **Repo-root family table** (`codebase-js-helper-modules/README.md`) has a row for this module (if adding a new module)
- [ ] **No em dashes (`—`)** in `README.md`, `docs/*.md`, `ROBOTS.md`, or any commit message that ships with the migration (see [Writing Style and Prose Quality](#writing-style-and-prose-quality))
- [ ] **No table cells end with a period** (cells are not sentences)
- [ ] **No AI-sounding phrases** (`facilitate`, `leverage`, `utilize`, `comprehensive`, `robust`, `streamline`, `in order to`, `this ensures that`)
- [ ] **Sentences are 30 words or fewer** wherever possible (split at conjunctions when they grow longer)
- [ ] **American English** spelling throughout (`initialize`, `behavior`, `optimization`, `license`)
- [ ] Passes the Layman pass (Persona 1)
- [ ] Passes the Integrator pass (Persona 3)

---

## Further Reading

- [`documentation-authoring.md`](../../principles/documentation-authoring.md) is the canonical writing guide. It defines the human-first prose style, em-dash ban, AI-sounding-phrase ban-list, and table-cell-period rule. It also defines the spelling and sentence-length rules that every module README and `docs/*.md` file follows.
- [`code-formatting.md`](code-formatting.md#spelling-and-prose-quality) holds the spelling and prose-quality table that applies to every file the project ships, including `.js` comments, `.md` docs, `package.json`, `ROBOTS.md`, and commit messages.
- [`module-classes.md`](module-classes.md) lists the six module classes and which class each existing module belongs to.
- [`module-docs-complex.md`](module-docs-complex.md) is the deep guide for `docs/` folders in Class E feature modules.
- **Pilot module READMEs** are the canonical starting templates. Copy the closest pilot for the class you are migrating. For Class C SQL with a server, use `js-server-helper-sql-mysql/`. For embedded Class C SQL, use `js-server-helper-sql-sqlite/`. For Class C NoSQL, use `js-server-helper-nosql-mongodb/`. For Class C/D cloud-managed NoSQL, use `js-server-helper-nosql-aws-dynamodb/`. For Class D cloud storage, use `js-server-helper-storage-aws-s3/`. See [Class-Specific Templates and Reusable Wording](#class-specific-templates-and-reusable-wording) for the choice by class.
- [`project-structure.md`](project-structure.md#coding-practices) - the "All external libraries wrapped" principle that the value bullets articulate
