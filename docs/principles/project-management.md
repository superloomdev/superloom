# Project Management

Product documentation records what the product is, what it does, and how it changes. A product owner, product manager, new engineer, or AI agent can understand the project in minutes. They can maintain its documentation without inventing a structure. These rules apply to any product repository and do not depend on a language.

## On This Page

- [The Canonical File](#the-canonical-file)
- [PROJECT.md Structure](#project-md-structure)
- [The Feature Ledger](#the-feature-ledger)
- [The Changelog](#the-changelog)
- [The Decision Log](#the-decision-log)
- [Update Triggers](#update-triggers)
- [Size Budgets and Overflow](#size-budgets-and-overflow)
- [Multi-Repo Products](#multi-repo-products)
- [Provenance Neutrality](#provenance-neutrality)
- [Why These Formats](#why-these-formats)

---
## The Canonical File

Every product has exactly one management entry point: **`PROJECT.md` at the root of the product's main repository**. The main repository is the one that owns the domain - usually the server repository. Client repositories, SDK packages, and other satellites link to it from their `README.md` and never duplicate its content.

`PROJECT.md` is the product owner's view. It gives the problem, solution, and users in that order. It then gives the applications and services, the features and their states, and the top-level architecture. It links to engineering documentation without duplicating it.

Two companions are standard files with standard names, because tooling and readers expect them:

| File | Holds |
|---|---|
| `PROJECT.md` | Identity, applications, services, feature ledger, architecture overview, decision log |
| `CHANGELOG.md` | Release history in Keep a Changelog format |
| `docs/` (product repo) | Deep engineering documentation that `PROJECT.md` links into |

## PROJECT.md Structure

Fixed section order. A section that does not apply is kept with the line "Not applicable" and a reason, so absence is a statement rather than an oversight.

1. **Identity.** Product name, one-line description, the problem in two or three sentences, the solution in two or three sentences. A reader who stops here still knows what the product is.
2. **Actors.** Who touches the system, one row per actor: role, what they want, which application serves them.
3. **Applications.** One row per application: name, audience, purpose, status. For a super-app, every shape is a row, and the launcher is a row. This table is the definition of the product surface.
4. **Services.** Give one row per deployable server: name, owned entities, and transport. A product with one server has one row. For several connected servers, list each server. This table makes a multi-server product legible.
5. **Common thread.** One short paragraph stating what binds the applications into one product: shared account, shared tenancy, shared data, shared pass, whatever the binding is. A super-app without a stated common thread is a bundle, not a product.
6. **Scale assumptions.** The numbers the architecture is designed against: tenants, daily active users, peak concurrent operations, data volume, retention. Numbers may be illustrative but must be internally consistent and labeled as assumptions. They exist because architecture choices are otherwise unjustifiable - a queue, a cache, or a read replica is only explainable against a number.
7. **Architecture overview.** The map of the territory: layers, stores, service boundaries, and the system invariants that must not be violated. Describe boundaries and responsibilities, not file trees. Link to deeper documentation for everything below the top level.
8. **Feature ledger.** See [The Feature Ledger](#the-feature-ledger). Moves to `FEATURES.md` on overflow.
9. **Decision log.** See [The Decision Log](#the-decision-log).
10. **Links.** `CHANGELOG.md`, satellite repositories, engineering docs, operational runbooks.

## The Feature Ledger

The ledger is the source of truth for what the product does, did, and will do. Commits, releases, and planning all reference features by ID, so the format is fixed and machine-followable.

One entry per feature:

```
F-012  Booking hold countdown
Apps:      member, kiosk
Actor:     signed-in member
Summary:   one sentence
Entities:  booking
Modules:   client timer, sdk booking module
Status:    shipped
Outcome:   -
```

Rules:

- **IDs are permanent.** Never reused, never renumbered. A retired feature keeps its ID forever
- **Status vocabulary is closed:** `proposed`, `approved`, `building`, `shipped`, `retired`. Nothing else
- **Retired features record an outcome:** `succeeded` (served its purpose, superseded or sunset), `failed` (did not achieve its goal), each with a one-line reason. This is how the ledger answers which features worked and which did not - retirement without a recorded outcome loses the only knowledge retirement produces
- **Every feature names at least one application, one entity, and one module.** An entry that names none of them is a wish. Keep wishes in planning, not in the ledger
- **`proposed` rows are cheap and welcome.** Use the ledger to record what needs to be added. The product manager reads the `proposed` rows as the backlog summary

## The Changelog

Put `CHANGELOG.md` in the main repository. Follow Keep a Changelog, the most widely adopted open-source format. People and tools can both parse it:

- One `## [version] - date` section per release, newest first, with an `## [Unreleased]` section on top
- Entries grouped under `### Added`, `### Changed`, `### Fixed`, `### Removed`, `### Deprecated`, `### Security`
- Entries cite feature IDs where a feature is involved: `Added booking hold countdown (F-012)`
- Versions follow Semantic Versioning as applied to the product's public surface

The product changelog records product-level change. Module and package changelogs follow their own conventions in the language documentation. Link to them from the product changelog instead of including their contents.

## The Decision Log

Give each major decision a short dated record so future maintainers do not need to decide it again. Give the context in one or two sentences. Record the decision, the reason, and the rejected options. Keep a table or short list in `PROJECT.md`. If it becomes too large, move each decision to its own file under `docs/decisions/`. Keep the table as an index.

A decision belongs in the log when reversing it would be expensive or when the reasoning would be invisible from the code. Store choices, service boundaries, protocol choices, and buy-versus-build calls qualify. Formatting preferences do not.

## Update Triggers

Stale management documents are worse than absent ones, because readers trust them. Each artifact has a defined trigger, and the update travels in the same change as the work:

| Event | Update |
|---|---|
| Feature work ships | Ledger row flips to `shipped` in the same change |
| Feature is abandoned or removed | Row flips to `retired` with outcome and reason, in the same change |
| Release is cut | `Unreleased` section becomes the release section in `CHANGELOG.md` |
| Service or store is added or removed | Services table and architecture overview, in the same change |
| Application or shape is added | Applications table, in the same change |
| Major decision is made | Decision log entry, when the decision lands |

The rule that makes this work: **a change that alters the product surface is incomplete until the management layer reflects it.** Review should reject the change, not schedule a follow-up.

## Size Budgets and Overflow

`PROJECT.md` targets 300 lines with a hard ceiling of 400. At the ceiling, overflow in this order:

1. Move the feature ledger to `FEATURES.md`. Keep a five-line summary (counts by status) and the link in `PROJECT.md`
2. Move the architecture overview to `ARCHITECTURE.md`. Keep the invariants and the link in `PROJECT.md`
3. Move the decision log to `docs/decisions/`. Keep the index table in `PROJECT.md`

Identity, actors, applications, services, common thread, and scale assumptions never move out. If those alone breach the budget, the product description is bloated, not the format.

## Multi-Repo Products

The main repository owns `PROJECT.md`. Each satellite repository's `README.md` identifies its product and links to the main repository's `PROJECT.md`. Satellites do not have feature ledgers or product changelogs. They only have package changelogs where the language conventions require them.

The applications table in `PROJECT.md` names the repository each application lives in, so the file is also the map of the product's repositories.

## Provenance Neutrality

Do not name other projects, clients, or products that informed the design. This includes predecessors, inspirations, and prior work the team can access. The rule applies to `PROJECT.md`, feature descriptions, code comments, sample data, and names inside the product. Choose domain vocabulary for the current product.

Other parties can own prior work or be associated with it without having agreed to a reference. A product described through another product is also unclear to readers who do not know the other product. Transfer knowledge, not names.

## Why These Formats

Chosen for three properties simultaneously:

- **Open-source native.** Readers and tools already know `CHANGELOG.md` with Keep a Changelog, SemVer, and a root-level project file. No proprietary tools are necessary. Plain Markdown in the repository is versioned with the code it describes
- **AI-executable.** Fixed section orders, closed status vocabularies, stable IDs, and defined update triggers specify the structure. An agent can create, update, and audit the documents. It uses judgment for the content, not the structure
- **Human-sufficient.** The product owner reads `PROJECT.md` to understand the product. The product manager reads the ledger's `proposed` and `retired` rows for the backlog and lessons. An engineer reads the architecture overview for the boundaries. Each audience has one place to look
