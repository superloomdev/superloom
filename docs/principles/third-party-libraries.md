# Third-Party Library Policy

The project's default is **self-contained code**. Each npm dependency introduces long-term risks: supply-chain compromise, version churn, license drift, or abandoned maintenance. Its behavior can also diverge from our needs. For most utility libraries, write a few lines of in-house code instead. Put the code next to the caller. Review it under the same standards as other code.

This document defines:

1. The default rule and the criteria for accepting an exception.
2. Where third-party code is allowed to live in the codebase.
3. The mandatory documentation rule that applies to every module that uses a third-party dependency.
4. The review cadence.

## On This Page

- [The Default Rule](#the-default-rule)
- [Decision Criteria](#decision-criteria)
- [Where Third-Party Code Is Allowed to Live](#where-third-party-code-is-allowed-to-live)
- [Module Documentation Requirement](#module-documentation-requirement)
  - [Required Section in README](#required-section-in-readme)
  - [Template](#template)
  - [Examples](#examples)
- [Generated Data and Its Sources](#generated-data-and-its-sources)
- [Review Cadence](#review-cadence)
- [Related Documents](#related-documents)

---
## The Default Rule

> **A new helper module should ship with zero npm `dependencies` unless every criterion in the next section is satisfied.**

For most utility problems, write 20-50 lines of in-house code. Examples are string manipulation, date math, basic crypto wrappers, and simple parsers. Put the code in a `parts/` file or a Class A core helper. Take responsibility for it.

This default is about correctness and longevity, not cost. We can read the code we wrote. We can debug it at 2am. No supply-chain attacker can replace it through a dependency.

When in doubt, **fall back to self-contained**. It is always safe to *add* a dependency later if real evidence accumulates that we cannot maintain the in-house version. It is much harder to *remove* a dependency once it has spread.

---

## Decision Criteria

A third-party dependency is acceptable **only** when **all** of the following are true. Failing any one of these reverts to the default rule.

| Criterion | Why it matters |
|---|---|
| **The surface is specialized, not generic.** The library encodes domain knowledge we would otherwise have to derive again. Examples are an RFC grammar, a public-suffix list, a cryptographic primitive, or a vendor SDK contract. Generic utility functions (`isEmpty`, `flatten`, `debounce`) do not qualify | A maintained library keeps specialized knowledge current. Tracking that knowledge ourselves is costly |
| **The library has zero runtime dependencies.** Indirect deps multiply supply-chain surface area and version-conflict pain | Each transitive dep is a separately-trusted party |
| **The library is the de-facto standard for its problem.** Check weekly npm downloads in the top 1% for its category. Check for broad reverse dependence (1000+ packages) and use as a transitive dependency of major frameworks | A library that Express, Fastify, Koa, and Hono all use has wide practical exposure in the Node ecosystem. A niche library does not |
| **The maintainer is a recognized org with multiple active maintainers**, not a single hobbyist account | Solo-maintained packages are the canonical supply-chain attack vector (cf. `event-stream`, `colors.js`, `node-ipc`) |
| **The license is MIT, ISC, BSD-2/3, or Apache-2.0**, with no copyleft (GPL family) reach | License compatibility with downstream commercial use |
| **The bundle size is small** (typically under 10 KB minified) | Cold-start cost on AWS Lambda, build-time cost on the client |
| **The behavior cannot be reasonably re-implemented in-house** without re-deriving specification knowledge that has known edge cases or known security pitfalls | The library's value is the cumulative debugging that landed there over years |
| **The surface we use is narrow and stable.** We import the library at one point in the codebase (one helper module), wrap it behind an internal interface, and never let it leak elsewhere | Allows future replacement with zero ripple |

---

## Where Third-Party Code Is Allowed to Live

Even within an accepted third-party dependency, the `import` is confined to specific layers. This confinement is what makes a dependency reversible - swapping a library costs one PR against one file, not N PRs scattered across application code.

| Layer | Allowed to import third-party code directly? |
|---|---|
| **Helper module wrappers** (`parts/*.js` inside any helper module) | **Yes** - this is the only layer where a third-party `import` belongs. The whole reason the library exists in this codebase is to be wrapped here |
| **Helper module loaders / validators / config / errors** | No. These files compose the wrapper. They do not bypass it |
| **Adapter packages** (e.g. `js-server-helper-http-gateway-adapter-aws-apigateway`) | **Yes**, but only for the runtime SDK the adapter targets (e.g. AWS SDK for the AWS adapter, `express` for the Express adapter). Not for cross-cutting utilities |
| **Application service / controller / model layers** | No - application code consumes wrappers via `Lib.*`, never imports a third-party package directly |
| **Test fixtures** (`_test/**/*.js`) | No, with rare exceptions. Tests should reflect production import patterns. If a test needs functionality, the production wrapper should expose it |

---

## Module Documentation Requirement

**Every helper module that declares a runtime `dependency` in its `package.json` must document that dependency in its `README.md`.**

The reason to use a third-party library is not obvious from `package.json`. The README is the first file a new developer or reviewer reads. It must identify the dependency, give the reason for it, and state which security concerns it addresses. Then readers do not need to revisit the entire decision.

This applies equally to all dependency categories:

- A pure-string codec (e.g. cookie parsing)
- A data-list library (e.g. public suffix lookup)
- A runtime SDK that the module fundamentally cannot operate without (e.g. AWS SDK in a DynamoDB helper - the module is the AWS SDK wrapper, and that is self-evident, but still documented)
- Any future accepted dependency

### Required Section in README

If a module has at least one runtime dependency, its README must have a **"Third-Party Dependencies"** section. Place it **after the configuration reference and before the unit tests section**.

The section must cover each dependency listed in the module's `package.json` `dependencies` field (not `devDependencies`, not `peerDependencies`). For each dependency, document:

1. **Package name and what it does** - the specific surface the module uses, not the library's full feature set.
2. **Why the module uses it instead of in-house code** - the concrete technical reason. If the reason is security pitfalls in the problem space, name them.
3. **What criteria it satisfied** - a brief cross-reference to the eight criteria above, enough that a reader can verify the decision was deliberate.

The section does NOT need to repeat the full decision matrix from this document. A few sentences per dependency, plus a pointer to this document for the full rationale, is enough.

### Template

```markdown
## Third-Party Dependencies

This module declares the following runtime npm dependencies. Each was accepted
under the criteria in `docs/principles/third-party-libraries.md`.

### [package-name]

[One sentence: what the library does and what specific surface this module uses
from it.]

[One paragraph: why in-house code is not used instead. Name the concrete
technical concerns - RFC grammar edge cases, security CVE classes, data sets
that cannot be re-derived, vendor SDK contracts that require the library to
exist at all.]
```

### Examples

A cookie codec dependency (security-driven carve-out):

> **`cookie` (jshttp).** The library provides RFC 6265-compliant cookie string serialization (`stringifySetCookie`) and request header parsing (`parseCookie`). Cookie handling has security risks that make in-house code unsuitable. These include attribute injection via unencoded values, prototype pollution via hostile `__proto__=...` Cookie headers (CVE-2024-47764 class), and percent-decode crashes on malformed sequences. The library includes 13 years of fixes to these problems. It tracks RFC 6265bis grammar revisions. In-house code in `parts/cookies.js` handles SameSite=None browser-quirk detection. It is a product decision based on past browser bugs, not part of an RFC.

A data-list dependency (knowledge-set carve-out):

> **`tldts`.** The library uses the Mozilla Public Suffix List to split a hostname into its registrable domain and public suffix. The list has thousands of entries. It changes monthly with new ccTLDs and private suffixes. An in-house rule cannot approximate the list. No algorithm can determine that `.co.uk` is a public suffix without the list.

A vendor SDK dependency (required-to-exist carve-out):

> **`@aws-sdk/client-dynamodb` and `@aws-sdk/lib-dynamodb`.** This module is the DynamoDB wrapper. The AWS SDK is the only supported mechanism for communicating with DynamoDB. No alternative is available and an in-house implementation is not possible.

---

## Generated Data and Its Sources

Some modules ship a table that a script generates from an outside package. Examples are a list of countries, the lengths of phone numbers and the patterns of postal codes. The outside package is the source of the table. It is a development dependency, and it is not in the bundle of an application.

| Rule | Reason |
|---|---|
| The source has one exact version in the manifest of the module | A range gives a different table on a different day. An exact version gives the same table to each person who generates it |
| The exact version is the latest version of the source that is older than seven days | The table follows the standard of the world. A version of the last days can be a mistake that its author takes back |
| The docs of the module name the source, the exact version and the steps of an update | A frozen version does not move by itself. The reader must see that it is frozen, and how it moves |
| A test of the module runs the generator again and compares the result with the shipped table | A table that is not the output of its source is a defect |
| A module that takes a list from a data pack names the pack in its docs | A change of the pack can change each module that depends on it |
| When a data pack changes, the tests of each module that depends on it run in the same pipeline run | The modules that depend on the pack learn of the change at once, not at their own next change |
| A scheduled check compares each exact version with the latest version of its source and opens an issue when they differ | Nobody remembers to look. The check looks each month |

A move to a newer version is one change with its own proof. Move the exact version, generate the table again and read each changed row. Run the tests of the module and of each module that depends on it. Then publish. A changed row can break a consumer. That is accepted, because a table that is behind the world is wrong for each consumer.

---

## Review Cadence

Every accepted dependency is re-evaluated under two triggers:

1. **Every new helper module.** When a new module's `package.json` declares a runtime `dependency`, the PR must include a "Third-Party Dependencies" section in that module's README as described above. Any dependency not matching a prior category must additionally justify against the eight criteria in this document.

2. **Annually.** Once per calendar year, check every dependency across all modules. Check maintenance status, disclosed CVEs, better alternatives, and the cost of replacing it with in-house code. For example, Node might add a native API that replaces the library.

If the trade-off changes, a dependency can be *removed* at any time and replaced with in-house code. To add a dependency, follow the README documentation requirement. The READMEs are the inventory, so no central registry is necessary.

---

## Related Documents

- [Architectural Philosophy](../languages/js/project-structure.md) - "All external libraries wrapped" is one of the four coding-practice rules. This document gives its implementation details
- [Error Handling](error-handling.md) - third-party libraries that throw exceptions are normalized at the wrapper boundary into the framework's error envelope
- [Module Categorization](../languages/js/module-classes.md) - which module classes are allowed to declare runtime dependencies
