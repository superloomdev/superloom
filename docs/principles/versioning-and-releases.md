# Versioning and Releases

Version each module semantically. Publish it independently and only through the automated pipeline. Consumers can trust version ranges, and maintainers can release with less effort and risk. These rules apply to all languages. The language layers give the bump checklists, pipeline procedures, and dependency graphs.

## On This Page

- [Semantic Versioning](#semantic-versioning)
- [Conventional Commits](#conventional-commits)
- [Releases Are Pipeline-Only](#releases-are-pipeline-only)
- [The Pre-Publish Gate](#the-pre-publish-gate)
- [Dependency Ranges](#dependency-ranges)
- [Language Implementations](#language-implementations)

---
## Semantic Versioning

Every module follows [Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`.

| Bump | When |
|---|---|
| **MAJOR** | Any observable breaking change. Examples: public function removal or rename, different parameter order or return shape, error catalog entry removal, higher runtime requirement |
| **MINOR** | New capability, backward compatible: a new public function, a new optional parameter, a new catalog entry |
| **PATCH** | A fix or internal change with no observable contract difference |

For versioning, the public surface includes everything a consumer can depend on. It includes function signatures, return envelope shapes, error catalog types, and configuration keys. Documentation-only changes are patches. If two bump levels are possible and the choice is not clear, take the higher one. A conservative major costs consumers a review. An optimistic minor can cause an outage.

Version numbers increase only. After a bad release, publish a higher version with the fix. Never publish again over an existing version number. Consumers resolve ranges against the registry. A version number must always identify the same release.

## Conventional Commits

Commit messages follow [Conventional Commits](https://conventionalcommits.org): `type(scope): summary`. The scope names the changed module. The commit type matches the version bump: `fix` for patch, `feat` for minor, and a breaking marker for major. The log alone is sufficient to reconstruct the release history. Use one line unless the body adds information.

## Releases Are Pipeline-Only

The rule: **no human publishes a package manually. Ever.**

To release, bump the version in the module's manifest and push to the main branch. The pipeline detects that the registry does not have that version. It runs the module's lint and tests. It publishes only if the checks pass. After a registry wipe or organization migration, the same detection republishes missing versions. A safety check prevents it from overwriting a live version.

The reasoning: a manual publish bypasses the test gate, produces artifacts that do not correspond to a commit, and cannot be reconstructed later. The pipeline makes every published artifact traceable to a green build of a specific commit.

## The Pre-Publish Gate

Before you push a version bump, run the full local gate from a clean dependency install. Lint must find no issues and the complete test suite must pass. The pipeline runs the same checks. An unverified bump can break the pipeline and block downstream work. The contributor runs the gate. The pipeline enforces it.

## Dependency Ranges

- **Modules depend on each other through published versions**, using compatible-range specifiers (caret ranges), never through local file links outside a module's own test setup.
- **Pin the range to the version that provides the API in use.** If a function first appears in `1.2.0`, the consumer declares `^1.2.0`, not `^1.0.0`. A fresh install could otherwise select an older version. The missing API then causes a runtime failure far from the cause.
- **Foundation modules stay conservative.** The lowest-level modules have the most dependents. Their major releases are rare and deliberate. Each has migration notes.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/versioning/index.md`](../languages/js/versioning/index.md) (bump checklist, changelog format, CI dependency graph, API stability) and [`languages/js/publishing.md`](../languages/js/publishing.md) |
