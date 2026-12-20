# Testing Helper Modules Locally

> **Language:** JavaScript

This guide is the canonical reference for running module tests on a developer machine. It gives the procedure and the reasons for the healthcheck and lifecycle rules. [`pitfalls.md` → Local Module Testing](pitfalls.md#local-module-testing) records the failures that led to these rules. Before you assume an unusual failure is new, read that journal. For the local CI parity contract, see [`local-ci-parity.md`](local-ci-parity.md).

**Companion docs.**

- [`../languages/js/module-testing.md`](../languages/js/module-testing.md) - the **strategy** (testing tiers, badges, env vars, when to run what, module categories).
- [`../languages/js/unit-test-authoring.md`](../languages/js/unit-test-authoring.md) - how to author a single unit test (rules, naming, assertions).
- [`../languages/js/integration-testing.md`](../languages/js/integration-testing.md) - integration testing against real cloud services.

Use this file for **how to run tests on your machine**. Use the strategy doc for **which tier to run and why**.

## Prerequisites

- Docker Desktop running
- `~/.npmrc` configured for GitHub Packages (see `npmrc-setup.md`)
- `GITHUB_READ_PACKAGES_TOKEN` set in your shell environment

```bash
export GITHUB_READ_PACKAGES_TOKEN=<your token>
```

---

## Running Tests

All module tests live in `_test/` inside the module directory. Always run commands from `_test/` - never from the module root or the repo root.

### Step 1: Fresh install (mandatory every time)

Navigate to the module's `_test/` directory and run a **clean install** - wiping `node_modules/` and `package-lock.json` first:

```bash
rm -rf node_modules package-lock.json && npm install   # from <module>/_test
```

This is the default, not an exception. If `node_modules/` exists, a plain `npm install` can silently use stale lockfiles or dependencies hoisted from a previous repository. It can also follow `file:` links that do not reflect the current registry state. CI starts from a fresh checkout every time. Local results are meaningful only if local tests match that condition.

The few seconds saved by skipping the wipe are never worth a broken CI run, a fix commit, and wasted pipeline time. See [`pitfalls.md` entry 21](pitfalls.md#_21-stale-package-lock-json-causes-wrong-version-install-after-file-swap-or-version-reset) and [`pitfalls.md` entry 23](pitfalls.md#_23-ci-fails-after-push-local-tests-ran-against-stale-node-modules) for the failure modes this prevents.

### Step 2: Run tests

```bash
npm test
```

That is all. For modules with Docker dependencies, `npm test` runs `scripts/docker-test.js`, which manages the full container lifecycle:

1. It reads the run records in `__dev__/docker-volumes/`. For each record whose runner does not run now, it removes the containers and the networks that the record names
2. It writes the run record of this run. Docker makes a new container, and the runner writes its identifier into the record. Then the container starts on the first free host port, and the runner waits for the healthcheck to pass. The compose project of the run has the name `test_` and five random characters
3. It runs the Node.js test suite
4. It removes the container and the network that the record names, and then the run record. The data of the service was in memory, so no volume stays

**Never start Docker containers manually before running `npm test`.** The runner never uses and never stops a manually started container: it removes a container only when a run record names it. A manually started container only holds a port and stale state.

---

## Pre-Commit Protocol (All Repos)

The Pre-Publish Checklist below covers helper modules. The same principle applies to **every repo** in the Superloom ecosystem: helper modules, the components library, the demo client, and the demo server. No commit or push happens until all three gates pass locally.

### The three gates

| Gate | What | Command shape |
|---|---|---|
| 1. Fresh install | Wipe `node_modules/` and `package-lock.json`, install from registry | `rm -rf node_modules package-lock.json && npm install` |
| 2. Lint | ESLint with the shared config, exit 0, zero warnings | `npm run lint` |
| 3. Tests | Unit tests or e2e tests, exit 0, zero failures | `npm test` or `npx playwright test` |

Get every dependency from the registry except the module under test. In a helper module's `_test/` directory, use `file:../` for that module. This is the only permitted `file:` link. Do not use other `file:` links.

### Per-repo commands

**Helper modules** (`codebase-js-helper-modules`):

```bash
# Gate 1 + 3: from <module>/_test
rm -rf node_modules package-lock.json && npm install && npm test

# Gate 2: from <module> root
npm run lint
```

**Components library** (`codebase-rnw-components`):

```bash
# Gate 1 + 3: from _test/
rm -rf node_modules package-lock.json && npm install && npm test

# Gate 2: from repo root
npm run lint
```

**Demo client** (`codebase-demo-client-rnw`):

```bash
# Gate 1: from hosts/web/
cd hosts/web && rm -rf node_modules package-lock.json && npm install

# Gate 2: from repo root
npm run lint

# Gate 3: start web host, then run Playwright
npm run dev &   # from hosts/web/
sleep 5
npx playwright test   # from repo root
kill %1
```

**Demo server** (`codebase-demo-server-js`):

```bash
# Gate 1 + 3: from the appropriate _test/ directory
rm -rf node_modules package-lock.json && npm install && npm test

# Gate 2: from repo root
npm run lint
```

### Why this is mandatory

CI is the second line of defense, not the first. A CI run that fails on something testable locally is wasted pipeline time, a polluted git log with fix commits, and delayed feedback. The fresh install is the critical step: it guarantees the local environment matches what CI will see. Stale `node_modules/` can mask missing dependencies, version mismatches, and broken `file:` links that only surface in a clean checkout.

See [`pitfalls.md` entry 23](pitfalls.md#_23-ci-fails-after-push-local-tests-ran-against-stale-node-modules) for the failure mode this prevents.

### Local CI parity - a gate that exists only in CI is not locally verified

A workflow policy gate must have a local entry point that runs the command from the workflow. Do not copy a regex into a local script by hand and compare only gate counts. A workflow regex can change without changing the count or the copy. The local checks then pass while CI fails on the real gate. The local verifier reads the workflow file and extracts the current gate body. A workflow edit does not require a second edit to a copy.

`git grep` searches tracked and indexed content. It does not validate a brand-new untracked file. A verifier that runs `git grep` gates must fail when nonignored untracked files exist, or the operator must run `git add -N path/to/new-file` before trusting a clean result. An empty `git grep` result is not evidence while the file is invisible to the index.

Full local verification runs after the final edit and immediately before push, not only at the start of the session. Any edit between two clean passes resets the convergence count to zero.

---

## Pre-Publish Checklist

Before bumping the version in `package.json` and pushing to `main`, **both gates must pass locally**. CI always runs lint before tests. If you skip lint locally, a lint failure breaks the push. A second commit is then necessary and the pipeline loses time.

### Gate 1: Lint (run from module root)

```bash
# From the module root
npm run lint
```

Must exit `0` with no errors and no warnings. Common failures that only show up here and not in `npm test`:

- Trailing spaces or blank lines with whitespace (`no-trailing-spaces`)
- Stale `// eslint-disable-line` directives on lines where ESLint no longer reports the suppressed rule (`--report-unused-disable-directives`)
- Unused variables introduced during a refactor

Fix all lint issues before proceeding.

### Gate 2: Tests (run from `_test/`)

```bash
# From the module's _test/ directory
rm -rf node_modules package-lock.json && npm install && npm test
```

Must exit `0` with `fail 0`. See [Running Tests](#running-tests) above for the full contract.

### Then commit

Only after all three gates of the [Pre-Commit Protocol](#pre-commit-protocol-all-repos) pass (fresh install, lint, tests):

1. Bump `version` in the module root `package.json` (patch / minor / major as appropriate)
2. `git add` only the files belonging to the module being published
3. Commit and push - CI will detect the version change and publish

**Never push a version bump with a lint failure.** It wastes pipeline time and pollutes the git log with a follow-up fix commit.

The failure mode that produced this rule is journaled in [`pitfalls.md` → CI/CD Publishing entry 13](pitfalls.md#_13-ci-fails-on-lint-after-local-tests-pass-pre-publish-checklist-not-followed).

## Test Patterns You'll Encounter

Most modules follow the Docker-backed pattern above. A few use other patterns that are equally valid - knowing which is which prevents wasted debugging time.

### Pattern: Real in-process server (Express adapter)

`js-server-helper-http-gateway-adapter-express` starts a real Express 5 server in each `describe` block's `before` hook. The server listens on a random free port (`app.listen(0)`). The suite tests it with native `fetch` and stops it in `after`. It uses no Docker and no mocked `req`/`res` objects.

Why this matters: it caught **Express 5 dropping the `?` optional-parameter route syntax** that would never surface against a mocked Express. When you see `server-helper.js` with `startTestServer` / `makeRequest` in an `_test/` directory, this is the pattern.

### Pattern: JSON event fixtures (AWS adapter)

`js-server-helper-http-gateway-adapter-aws-apigateway` runs against 23 real API Gateway v2.0 event JSONs stored in `_test/fixtures/`. Six are exact copies from `aws/aws-lambda-go events/testdata`, the AWS SDK's own test inputs. The other 17 are hand-written for scenarios AWS does not publish.

No Docker, no AWS SDK, no SAM, no LocalStack. Each fixture is loaded via `fs.readFileSync` and piped through the adapter. When you see `_test/fixtures/*.json`, this is the pattern. Adding a new scenario means adding a new JSON file - no extra test boilerplate.

### Pattern: In-process stub adapter (gateway module itself)

`js-server-helper-http-gateway` ships with an in-process stub adapter (`_test/stub-adapter.js`) that satisfies the 3-method adapter contract with fixed outputs. The stub is not a simulation of any real runtime - it exists only to let the gateway exercise its own logic in isolation. Real-runtime coverage lives in the two adapter packages above.

---

## Test Infrastructure Dependencies

Some modules require direct access to underlying SDK classes for test setup/teardown, even though the main module wraps these dependencies internally. This creates a dependency duplication pattern that must be documented to prevent accidental removal.

### When Test Infrastructure Dependencies Are Needed

**Pattern:** Test needs direct access to SDK classes that the main module does not export

Common scenarios:
- **Database table management** - `CreateTableCommand`, `DeleteTableCommand` for test lifecycle
- **Cloud resource setup** - Bucket creation, queue setup, or other infrastructure commands
- **Service client mocking** - Direct client instances for test doubles

### Nomenclature Convention

Use descriptive `devDependency` names that make purpose obvious:

```json
{
  "devDependencies": {
    "test-infra-aws-sdk": "npm:@aws-sdk/client-dynamodb@^1.2.3",
    "test-infra-aws-sdk-s3": "npm:@aws-sdk/client-s3@^1.2.3",
    "test-infra-aws-sdk-sqs": "npm:@aws-sdk/client-sqs@^1.2.3"
  }
}
```

**Why this naming:**
- `test-infra-` prefix clearly indicates test infrastructure purpose
- Prevents accidental removal during cleanup
- Makes version-matching requirements obvious

### Version Matching Discipline

The test infrastructure dependency **must stay version-matched** with the main module's dependencies:

```javascript
// In test.js - document the contract
// NOTE: This devDependency must stay version-matched with ../package.json
import { SomeCommand } from '@aws-sdk/client-dynamodb';
```

When upgrading the main module's SDK version, update the corresponding test infrastructure dependency simultaneously.

### Extensible Pattern

The `test-infra-` prefix and naming convention apply to any SDK or service client, not only AWS. Add new entries using the same shape: `test-infra-[provider]-[service]`.

---

## Healthcheck Philosophy (Mandatory)

A healthcheck must verify the same level of readiness that the test code requires. Probing the process is not enough. Probing a public port is rarely enough. The probe must exercise the application path the test will use.

Each module's `_test/docker-compose.yml` defines its own healthcheck. `docker compose up --wait` only returns once the healthcheck passes, which guarantees the service is ready for real traffic before any test code runs.

### Principles

1. **Probe the application protocol, not the process.** `java -version`, `process exists`, or `port open` only confirm the binary started - not that it can serve requests. Use `pg_isready`, `mongosh rs.status()`, an HTTP request that returns a body, or a query against the test schema.

2. **Probe with the credentials and database the tests will use.** A healthcheck that authenticates as `root` against a server that is still creating `test_user` is a false positive. Probe as `test_user` against `test_db`. The check then implicitly confirms init has completed.

3. **Use TCP (`127.0.0.1`), not the local socket (`localhost`).** Tests connect from outside the container over TCP. A healthcheck that succeeds via Unix socket can pass while TCP listening is still being set up. Match the transport the tests use.

4. **The healthcheck must work on the slowest CI runner you target.** Set `interval`, `timeout`, `retries`, and `start_period` for a cold pull and a cold start on a constrained runner. A warm Docker Desktop on the developer's laptop does not prove that budget is enough. A healthcheck that passes locally but times out in CI is of no use.

5. **`--wait` plus a real healthcheck is sufficient. Sleeps are not.** If you find yourself adding `&& sleep 5` after `docker compose up -d --wait`, the healthcheck is wrong. Fix the healthcheck.

### Why this matters: MySQL's two-phase init

The official `mysql:8` image runs init in two phases:

1. Start `mysqld` in temporary mode - only `root` exists.
2. Apply config, create `test_user`, create `test_db`.
3. **Stop and restart `mysqld`** in normal mode.

A healthcheck of `mysqladmin ping -u root` passes during step 1. `--wait` returns. Tests start connecting as `test_user`. Step 3 then drops every live connection with `PROTOCOL_CONNECTION_LOST`.

Probe with `test_user` instead. Initialization creates `test_user` at the end of step 2. The check then succeeds only after initialization is complete.

This pattern applies to other databases. The test relies on an artifact that appears late in initialization. Each database image has a similar sequence. Design its healthcheck around that sequence.

---

## Test Concurrency (Mandatory for Stateful Modules)

The Node.js built-in test runner runs top-level `describe()` blocks **concurrently** by default. In one test file, setup hooks (`before`/`after`) and tests from different `describe` blocks interleave. This includes their first calls into the module under test.

For a module that uses lazy initialization (a connection pool, an AWS SDK client, a singleton adapter), concurrent first-calls race each other. The first parallel `before` may create a half-initialized resource that the second `before` then reuses incorrectly. Symptoms range from "test did not finish before its parent and was cancelled" to spurious connection errors.

### Rule

A DB pool, persistent client, or reused SDK can have lazy state. If a test file exercises **any per-instance lazy state**, wrap the entire test in one outer `describe` with `concurrency: false`:

```javascript
describe('ModuleName', { concurrency: false }, function () {

  before(async function () {
    // Setup that the lazy-init relies on
  });

  describe('feature one', function () {
    it('...', function () { ... });
  });

  describe('feature two', function () {
    it('...', function () { ... });
  });

  after(async function () {
    // Teardown
  });

});
```

Stateless modules (pure functions, no shared resources) do not need this wrapper, but adding it is harmless and makes the file pattern uniform.

---

## Known Failure Modes

Every symptom, root cause, and durable fix this testing setup has ever produced is journaled in [`pitfalls.md` → Local Module Testing](pitfalls.md#local-module-testing).

If you find a new testing failure, reproduce it. Confirm its root cause. Add an entry to `pitfalls.md` under *Local Module Testing* (Symptom → Cause → Lesson). Do **not** add it here. This file is for positive rules only. If the rule fits in `AGENTS.md`, recompile the compact one-line rule into it. Never edit the derived `AGENTS.md` directly.

---

## When something does not match this guide

Doc drift is the slowest bug to find. If this guide does not cover a failure, record it as part of the fix. Add an entry to [`pitfalls.md` → Local Module Testing](pitfalls.md#local-module-testing) in the same change that fixes the problem. Then recompile `AGENTS.md` to reflect the new state.
