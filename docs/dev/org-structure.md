# Organization Structure

How the Superloom project is divided across repositories and how they relate to each other.

## On This Page

- [Repository Map](#repository-map)
  - [Repository Root Content](#repository-root-content)
- [Naming Convention](#naming-convention)
- [Local Workspace Layout](#local-workspace-layout)
- [Personal Workspace (`__dev__/`)](#personal-workspace-dev)
- [Agent Folders](#agent-folders)
- [When to Create a New Repo](#when-to-create-a-new-repo)

---
## Repository Map

```
superloomdev/
  superloom              - Framework constitution: docs, conventions, architecture, website
  js-helper-modules      - All JavaScript helper modules (published as @superloomdev/*)
  rnw-components  - RNW component library (published as @superloomdev/rnw-components)
  demo-client-rnw        - Demo client application (React Native Web)
  demo-server-js         - Demo server application (Express)
  [future]
  py-helper-modules      - Python helper modules (when ready)
  js-helper-modules-specialized  - Non-core or community JS wrappers (when ready)
```

| Repository | Purpose | What lives here |
|---|---|---|
| `superloom` | The constitution | `docs/`, `website/`, framework conventions, architectural philosophy, this file |
| `js-helper-modules` | JS implementation | `src/helper-modules-core/`, `src/helper-modules-server/`, `src/helper-modules-client/`, CI/CD publish pipeline |
| `rnw-components` | RNW component library | Shared React Native Web components, theme tokens, accessibility layer; published as `@superloomdev/rnw-components` |
| `demo-client-rnw` | Demo client app | React Native Web client consuming helper modules and the component library |
| `demo-server-js` | Demo server app | Express server with entity modules, model, ops runbook |

The `superloom` repo is language-agnostic. It defines patterns, not implementations. Language-specific implementations live in their own repos and reference `superloom` for conventions.

### Repository Root Content

The root of a `[lang]-helper-modules` repository contains **only**: `src/` (the module tiers), `.github/` (CI), tool-specific workflow folders, `.gitignore`, `README.md`, `LICENSE`, and the environment bootstrap script (`init-env.sh`). Nothing else. The canonical `AGENTS.md` remains in the constitution repository.

In particular, the repo root never carries a `package.json`, a lockfile, or `node_modules/`. Every module is self-contained with its own `package.json` and lint config; repo-wide operations live in CI job definitions, which run per module with an explicit working directory. A root package has no consumer and drifts silently (see the orphaned-root-artifacts entry in [`pitfalls-migration.md`](../languages/js/pitfalls-migration.md)).

After any repo extraction or restructure, diff the resulting root against this list and delete anything not named here.

---

## Naming Convention

| Repo type | Pattern | Example |
|---|---|---|
| Core language modules | `[lang]-helper-modules` | `js-helper-modules`, `py-helper-modules` |
| Specialized/non-core modules | `[lang]-helper-modules-specialized` | `js-helper-modules-specialized` |
| Component library | `[platform]-components-[name]` | `rnw-components` |
| Demo/reference application | `demo-[tier]-[stack]` | `demo-client-rnw`, `demo-server-js` |

`[lang]` is the lowercase language identifier: `js`, `py`, `go`, etc.

A specialized repo is warranted when modules are non-core (community wrappers, niche SDKs, opinionated integrations) and should be distributed separately from the main module set.

---

## Local Workspace Layout

All repositories in the project share a single parent directory on the developer's machine:

```
project-superloom/
  codebase-superloom/              - clone of superloomdev/superloom
  codebase-js-helper-modules/      - clone of superloomdev/js-helper-modules
  codebase-rnw-components/  - clone of superloomdev/rnw-components
  codebase-demo-client-rnw/        - clone of superloomdev/demo-client-rnw
  codebase-demo-server-js/         - clone of superloomdev/demo-server-js
  __dev__/                         - personal workspace (never committed, see below)
  superloom.code-workspace         - multi-root workspace file for VSCode / Windsurf
```

The `superloom.code-workspace` file ties all repos together into a single IDE window. Each repo has its own `.git/` and its own CI/CD, but a developer works across all of them from one IDE session.

---

## Personal Workspace (`__dev__/`)

The `__dev__/` folder is at the **workspace root** (`project-superloom/__dev__/`), one level above all repository clones. It is never committed to a repository.

This location is deliberate. `__dev__/` spans all repositories. Plans, secrets and notes belong to the workspace as a whole, not to one repository.

The block below is the one list of what `__dev__/` can hold. The layout check of the [planning system](planning.md#automation) reads it between its two markers. An entry that is not in the block is a layout failure, unless `TRACKER.md` lists it as an exception.

<!-- dev-layout:start -->
```
__dev__/
  ME.md
  TRACKER.md
  SUPERLOOM-MANAGER.md
  secrets.json
  .env.*
  plans/
    backlog.md
    NNNN-<slug>.md
    history/
  execution/
    NNNN/
  notes/
  playground/
    downloaded-repos/
    downloads/
  _to-delete/
```
<!-- dev-layout:end -->

| File / Folder | Purpose |
|---|---|
| `ME.md` | Your GitHub user name, SSH key name, local aliases, notes about this machine |
| `TRACKER.md` | The entry point of each session: the last plan number, one row for each plan, the layout exceptions ([The Tracker](planning.md#the-tracker)) |
| `SUPERLOOM-MANAGER.md` | The note of the planner for the next planner thread ([The Manager File](planning.md#the-manager-file)) |
| `secrets.json` | Secret values. Only the secrets helper reads it ([Layer 3 - Secrets](../principles/operations-documentation.md#layer-3-secrets-dev-secrets-json)) |
| `.env.dev`, `.env.integration`, `.env.production` | Environment values (copied from the templates in `codebase-superloom/docs/dev/`) |
| `plans/` | The plan files, the backlog and the closed plans ([The Plans Folder](planning.md#the-plans-folder)) |
| `execution/` | One folder for each running plan: its state, its tools, its evidence ([The Execution Folder of a Plan](planning.md#the-execution-folder-of-a-plan)) |
| `notes/` | Private notes that last: the migration log, the machine setup ([The Notes Folder](planning.md#the-notes-folder)) |
| `playground/` | Experiments, probes and downloads. Volatile ([The Volatile Folders](planning.md#the-volatile-folders)) |
| `_to-delete/` | What waits for deletion, grouped by the date of the move. Volatile |

The three Markdown files at the root have names in capitals. Each file inside a folder has a lowercase name.

A note in `notes/` lasts. It is not plan state, and it is not volatile: no plan moves it to `_to-delete/` without the word of the owner. A note can name private projects, so it never goes into a public repository.

`__dev__/` is outside each git repository, so it needs no `.gitignore` entry. Git never tracks it.

---

## Agent Folders

Agent tools read skills, workflows and hooks from a `.devin/` folder. Each kind of content has one home:

| Folder | Holds |
|---|---|
| `.devin/` of the Superloom repository | What each project can use: `skills/`, `workflows/`, `planning/` (the planning scripts) and `secrets/` (the secrets helper) |
| `.devin/` of a project repository | The skills, workflows and hooks of that project only |
| `.devin/` of the workspace root | Only the files that `setup-workspace.py` writes. Nobody edits them by hand |

A skill is a short file that points to its workflow with a path relative to its own folder. A path in a skill or a workflow never names one machine.

---

## When to Create a New Repo

Create a new language module repo (`[lang]-helper-modules`) when:
- A first production-quality module exists in that language
- The module follows the same loader/factory/adapter patterns defined in `superloom` docs
- CI/CD for testing and publishing is ready to be wired up

Create a specialized module repo (`[lang]-helper-modules-specialized`) when:
- Modules are opinionated wrappers around niche third-party SDKs
- They should be opt-in rather than part of the standard module set
- They may have different quality/maintenance expectations than core modules

Do not create a new repo for a single experimental module. Use a branch in the relevant repo until the module is stable.
