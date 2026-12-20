# Module Testing

> **Language:** JavaScript

How to test helper modules. This document covers the **strategy** (testing tiers, when to run what, badges, env vars).

**Companion docs.**

- [`../../dev/testing-local-modules.md`](../../dev/testing-local-modules.md) - the **operational** how-to for running tests on a developer machine (Docker prerequisites, pre-publish lint+test gate, healthcheck philosophy, test concurrency rules).
- [`unit-test-authoring.md`](unit-test-authoring.md) - how to actually write a single unit test (rules, naming, assertion methods, template).
- [`integration-testing.md`](integration-testing.md) - integration testing against real cloud services (sandbox accounts).
- [`pitfalls-migration.md`](pitfalls-migration.md) - testing issues encountered while migrating modules.

Use this file to decide **what to test and in which tier**. The companion docs explain **how to run the tests** and **how to write a test file**.

## On This Page

- [Testing Tiers - Industry Standard](#testing-tiers-industry-standard)
  - [Module-Level Testing (Tiers 1 and 2)](#module-level-testing-tiers-1-and-2)
  - [README Badges (Standard)](#readme-badges-standard)
  - [Testing Section (Standard)](#testing-section-standard)
- [Environment Variable Registration](#environment-variable-registration)
- [Environments](#environments)
- [Running Tests](#running-tests)
- [Module Categories](#module-categories)
  - [Offline Modules (no external services)](#offline-modules-no-external-services)
  - [Service-Dependent Modules (need Docker or cloud credentials)](#service-dependent-modules-need-docker-or-cloud-credentials)
  - [CI/CD for Service-Dependent Modules](#ci-cd-for-service-dependent-modules)
- [Integration Testing](#integration-testing)
  - [When to Run](#when-to-run)
  - [Setup Requirements](#setup-requirements)
  - [Credentials](#credentials)
- [Test Loader Pattern](#test-loader-pattern)
- [Adding Tests to a New Module](#adding-tests-to-a-new-module)
- [Framework Module Testing (Class H / Class I)](#framework-module-testing-class-h-class-i)
  - [What Gets Injected](#what-gets-injected)
  - [Test Loader Shape](#test-loader-shape)
  - [CI Placement](#ci-placement)
  - [What About Component Tests?](#what-about-component-tests)

---
## Testing Tiers - Industry Standard

The project follows the standard 4-tier testing model. **This framework handles tiers 1 and 2.** Tiers 3 and 4 are the responsibility of the application project that consumes these modules.

| # | Tier | Scope | What It Tests | Where | CI/CD |
|---|---|---|---|---|---|
| 1 | **Emulated** | Module | Logic against local emulators (DynamoDB Local, Garage, etc.) | Developer machine (Docker) | ✅ Automated |
| 2 | **Integration** | Module | Module against real cloud services (real DynamoDB, real S3, etc.) | AWS sandbox account (isolated resources) | ✅ Can be automated (needs credentials) |
| 3 | **Staging** (Sandbox) | Application | Full application end-to-end in a production-mirror environment | Dedicated AWS account | ✅ Automated (app CI/CD) |
| 4 | **Production** | Application | Live system | Production AWS account | N/A |

**Key principles:**
- **Emulated tests** run in CI/CD automatically - they gate publishing
- **Integration tests** can be automated in CI/CD once AWS credentials are provided via GitHub Secrets. Until then, they are developer-triggered locally
- **Staging** (also called **sandbox** at the application level) is a full application deployment in a separate AWS account that mirrors production. Handled by the application project (e.g., `my-project/`), not by individual modules
- **Production** is never a testing environment - it is the live system

### Module-Level Testing (Tiers 1 and 2)

This is what this framework manages. Every service-dependent module should aim to have both tiers:

| Tier | Docker Required | AWS Credentials | Costs | Same Test Code |
|---|---|---|---|---|
| **Emulated** | Yes | No (dummy values) | Free | Yes - config switches endpoint |
| **Integration** | No | Yes (sandbox IAM) | Small | Yes - no endpoint override |

The same test file (`_test/test.js`) runs against both tiers. The only difference is the config: emulated sets `DYNAMODB_ENDPOINT=http://localhost:8000`, integration leaves it unset so the SDK hits real AWS.

### README Badges (Standard)

README header badges follow the [canonical section order](module-docs.md#universal-readme-sections): license and runtime version only. Test and integration status belong with the Testing section below, not in the header.

### Testing Section (Standard)

Every module README must include a `## Testing` section **near the end**, after all API, config, and dependency sections. It usually goes just before `## Notes` or at the end of the file. The `## Testing` section comes last because it serves contributors and maintainers, not most users. Include a status table, minimal run commands, and a link to the full ops guide. Keep full setup steps (docker-compose start, env var blocks, teardown) only in `_test/ops/`.

**Offline modules** (1 row):

```markdown
## Testing

| Tier | Runtime | Status |
|---|---|---|
| **Unit Tests** | Node.js `node --test` | [![Test](https://github.com/superloomdev/superloom/actions/workflows/ci-publish-helper-modules.yml/badge.svg?branch=main)](https://github.com/superloomdev/superloom/actions/workflows/ci-publish-helper-modules.yml) |

Run locally:

\`\`\`bash
cd _test
npm install && npm test
\`\`\`

See [Module Testing](https://github.com/superloomdev/superloom/blob/main/docs/languages/js/module-testing.md) for the full testing architecture.
```

**Service-dependent modules** (2 rows - emulated + integration):

```markdown
## Testing

| Tier | Runtime | Status |
|---|---|---|
| **Emulated Tests** | [Emulator] (Docker) | [![Test](https://github.com/superloomdev/superloom/actions/workflows/ci-publish-helper-modules.yml/badge.svg?branch=main)](https://github.com/superloomdev/superloom/actions/workflows/ci-publish-helper-modules.yml) |
| **Integration Tests** | Real [Service] (sandbox) | ![Integration Tests](https://img.shields.io/badge/Integration_Tests-not_yet_tested-lightgrey) |

### Emulated (Docker)

\`\`\`bash
cd _test && npm install && npm test
\`\`\`

Docker lifecycle is automatic: `npm test` runs `scripts/docker-test.js`, which starts the [emulator] container on a free host port, waits for its healthcheck and stops it after the tests. No manual `docker compose up` needed.

Full guide: `_test/ops/00-local-testing/[module]-setup.md`

### Integration (Real Service)

\`\`\`bash
source init-env.sh   # select 'integration'
cd _test && npm install && npm test
\`\`\`

Full guide: `_test/ops/01-integration-testing/[module]-integration-setup.md`

See [Module Testing](https://github.com/superloomdev/superloom/blob/main/docs/languages/js/module-testing.md) for the full testing architecture.
```

**Integration test badge values** (use whichever matches current reality):

| Status | Badge |
|---|---|
| Not yet tested | `![Integration Tests](https://img.shields.io/badge/Integration_Tests-not_yet_tested-lightgrey)` |
| Passing | `![Integration Tests](https://img.shields.io/badge/Integration_Tests-passing-brightgreen)` |
| Failing | `![Integration Tests](https://img.shields.io/badge/Integration_Tests-failing-red)` |

The integration test badge is a static shield (not linked to CI) because integration tests are manual. Update it manually in the Testing table after running integration tests against the sandbox environment.

## Environment Variable Registration

When a module reads any environment variable in `_test/loader.js`, that variable **must** be registered in all four places before the module is considered complete:

| File | Value type |
|---|---|
| `docs/dev/.env.dev.example` | Dummy value (matches docker-compose) |
| `docs/dev/.env.integration.example` | Placeholder (e.g. `your-db-host`) |
| `__dev__/.env.dev` | Dummy value (matches docker-compose) |
| `__dev__/.env.integration` | Placeholder |

**Rules:**
- Every key present in `.env.dev` must also be present in `.env.integration` - never skip a key in one file
- Dummy values for dev must match the credentials in `_test/docker-compose.yml` exactly
- Use `us-east-1` as the default region for all dummy/placeholder values
- Never hard-code env var values in `_test/loader.js`. The module's `config.js` handles defaults. The loader only reads `process.env`.
- The `_test/ops/00-local-testing/` setup guide must include an explicit block showing exactly which keys to add to `__dev__/.env.dev` and their dummy values

## Environments

| Environment | Purpose | Config Source |
|---|---|---|
| **dev** | Local machine, Docker emulators | `__dev__/.env.dev` via `source init-env.sh` |
| **integration** | Real cloud services (sandbox account), isolated test data | `__dev__/.env.integration` via `source init-env.sh` |

Staging and production environments are managed by the application project, not by this framework.

## Running Tests

The contract every module follows:

- **Runner:** Node.js built-in test runner (`node --test`)
- **Assertions:** `import assert from 'node:assert/strict'`
- **Location:** `_test/test.js` inside each module
- **Naming:** `should [expected behavior] when [condition]`
- **Coverage:** Every exported function must have at least one test
- **Lifecycle:** `npm test` is self-contained. For service-dependent modules, `scripts/docker-test.js` starts the emulator, waits for its healthcheck and stops it. No manual `docker compose up/down` needed.

For the **operational** step-by-step (which directory to `cd` into, when to re-run `npm install`, the pre-publish lint+test gate, healthcheck philosophy, test concurrency rules), see [`../../dev/testing-local-modules.md`](../../dev/testing-local-modules.md).

## Module Categories

Modules fall into two categories based on what they need to run tests:

### Offline Modules (no external services)

These run with just Node.js installed. No credentials, no Docker, no network.

### Service-Dependent Modules (need Docker or cloud credentials)

These require external services. Each module has a `_test/docker-compose.yml` for local emulation.

**The rules for a test that needs a service:**

- The test starts the service in Docker through `scripts/docker-test.js`. The runner owns the lifecycle. It starts a new container for each run and waits for the healthcheck. After the tests it removes the container.
- The runner gives the containers of each run a name that starts with `test_` and has five random characters. Two runs do not collide, also two runs of the same module. No compose file has a fixed project name or a fixed container name.
- The runner removes a container or a network only when a run record names it. Before it starts a container, it writes a run record in `__dev__/docker-volumes/<name of the run>/` at the root of the repository. The record has the name of the run and the process number of the runner. Docker then makes the containers and the network of the run, and starts nothing. The runner writes their identifiers into the record. Only then it starts the containers. After the tests the runner removes the containers and the network that the record names, each by its identifier. Then it removes the record. It never removes an image.
- A container of a run that was killed stays, and its record stays. A later run of a module with a service reads each record. It removes the containers of a record when the runner of that record does not run now. It also removes them when the record is older than two hours. It removes a container or a network only when a record names it, and it removes each by its identifier. It never searches Docker for a container to remove by a name or by a folder. With a container, Docker removes the anonymous volumes of that container. The runner removes no other volume.
- One case stays. A run that was killed while Docker made its containers can leave a container that no record names. No run removes such a container. Remove it by hand.
- A test container has no volume that Docker manages. The data of the service is in memory: the compose file has a `tmpfs` line for each data path of the image. The runner fails the run when a container has such a volume. A file that must be on the disk goes into the folder of the run. The runner gives its path in `TEST_VOLUMES`.
- Each image has an exact version tag, never `latest`.
- A plan that changes a test setup moves the image to the newest stable version. An exception is a project that states it must stay compatible with an older version.
- The host port is not fixed. The runner starts at the usual port of the service and takes the next free number. The compose file maps the port as `"127.0.0.1:${TEST_PORT:-<usual>}:<port>"` and the test reads it from the environment the runner sets.
- The S3 emulator is Garage. The key-value emulator is Valkey.

### CI/CD for Service-Dependent Modules

Each service-dependent module gets its own CI job (not a matrix entry). The job runs `npm test` in `_test/`, which starts the module's `_test/docker-compose.yml` through `scripts/docker-test.js`, the same as a local run. CI fails the run when a compose file uses `latest`, a fixed host port, a fixed name or a named volume. CI also fails the run when a test script does not go through `scripts/docker-test.js`.

## Integration Testing

Integration testing uses real cloud services with isolated test data. This validates behavior with features not available in emulators (e.g., DynamoDB Streams, TTL, IAM policies). Full guide: `docs/languages/js/integration-testing.md`.

### When to Run

- Before a major version release
- After changing cloud-specific logic (e.g., IAM, encryption, streams)
- Optional for patch releases if emulated tests cover the change

### Setup Requirements

Each service-dependent module documents its integration testing setup in:
```
_test/ops/01-integration-testing/
```

Typical requirements:
1. An AWS sandbox account (see the cloud-provider runbook in `ops/01-cloud-provider/` of the JS reference application)
2. An IAM unit-tester user with restricted permissions (only `test_` prefixed resources)
3. Credentials stored in `__dev__/secrets.json` through the secrets helper (never committed)
4. Environment loaded via `source init-env.sh` (select `integration`)

### Credentials

Integration test credentials are **never committed**. They are stored in `__dev__/secrets.json`, outside every repository, and reach a test only through its environment. The CI/CD pipeline does **not** run integration tests - only emulated tests.

## Test Loader Pattern

Every module's `_test/` directory should use a **loader.js** that mirrors the main project loader.

**Loader rules (`_test/loader.js`):**
- **`process.env` is ONLY read here** - never in test.js or any other test file
- Reads all environment variables into a `Config` object
- Builds sub-configs from `Config` and passes them to module loaders
- Builds the `Lib` dependency container (Utils, Debug, module under test)
- Returns `{ Lib, Config }` - `Lib` for the dependency container, `Config` for resolved env values
- **No fallback defaults** (`||`) - the module's own `config.js` handles defaults
- **Inline export:** Use `export default function loader () {` - no separate `const` declaration followed by `export default loader`. This matches the factory pattern used in main module files

**Test file rules (`_test/test.js`):**
- Imports `{ Lib, Config }` from loader
- **NEVER accesses `process.env`** - uses `Config` from loader for everything
- Owns all test infrastructure (e.g., AdminClient for table setup/teardown)
- Test infrastructure uses `Config` values (region, credentials, endpoint)
- `DYNAMODB_ENDPOINT` is present in `Config` only for emulated testing. In integration tests it is `undefined`, so the SDK uses real AWS.

This means the same test code runs against both emulated and real services - only the environment variables change.

```
_test/
  loader.js     ← ONLY file that reads process.env, returns { Lib, Config }
  test.js       ← imports { Lib, Config } from loader, owns test infrastructure
  package.json
  docker-compose.yml  (service-dependent only)
```

**README dependency documentation:**
- **Peer Dependencies (Injected via Loader):** `@your-org/*` modules injected through `shared_libs`
- **Direct Dependencies (Bundled):** Third-party packages in `package.json` `dependencies`

See `js-server-helper-nosql-aws-dynamodb/_test/loader.js` for the reference implementation.

## Adding Tests to a New Module

Before writing tests, identify every external dependency: storage backend, runtime adapter, cloud SDK, or storage engine. Choose a test double pattern for each. See [Test Double Patterns](unit-test-authoring.md#test-double-patterns-memory-store-vs-stub-adapter-vs-engine-stub-vs-emitter-stub) in the unit-test authoring guide. The four patterns are `memory-store`, `stub-adapter`, `engine-stub`, and `emitter-stub`. A module can use more than one.

1. Create `_test/` directory in the module
2. Create `_test/loader.js` - reads env vars, builds `Lib` container
3. Create `_test/test.js` - imports from loader, uses `Lib.ModuleName`
4. Add `"test": "cd _test && npm test"` to the scripts of the module's `package.json`. Add `test` and `test:raw` to `_test/package.json`, as [Memory Guard](testing-strategy.md#memory-guard) shows
5. Document required environment variables in the module's `README.md`
6. Add env vars to `docs/dev/.env.dev.example` and `.env.integration.example`
7. For service-dependent modules: add `_test/docker-compose.yml` with emulator
8. For service-dependent modules: add `_test/ops/` with setup docs per testing tier
9. For service-dependent modules: add a dedicated `test-*` job in `.github/workflows/ci-publish-helper-modules.yml` (not in the matrix) AND a matching `publish-*` job with the same service container
10. For offline modules: add the module path to the `test-offline` matrix in `.github/workflows/ci-publish-helper-modules.yml` - the publish job auto-detects it from the `detect` job output
11. Verify: `npm test` from `_test/` directory
12. All exported functions must have at least one test
13. Update module `README.md` with badges and testing status

## Framework Module Testing (Class H / Class I)

Framework modules (Class H extensions and Class I standalone framework modules) and client-side driver wrappers (Class C) test in **pure Node**. They need no Metro, emulator, or browser. The test loader injects the framework or engine through `shared_libs`. Tests for server modules inject adapters and cloud SDKs the same way.

### What Gets Injected

| Module tier | Injected as | Stub strategy |
|---|---|---|
| `js-react-helper-*` (Class I) | `shared_libs.React` | Real `react` + `react-test-renderer` from `node_modules` - no stub needed |
| `js-rnw-helper-*` (Class I) | `shared_libs.React`, `shared_libs.FontLoader`, etc. | Real `react` and `react-test-renderer`. Stubs expose the platform API the module calls (e.g. `{ useFonts: () => [true] }`) |
| `js-client-helper-*-ext-react` (Class H) | `shared_libs.React`, `shared_libs.Themer` (or other parent) | Real `react` and `react-test-renderer`. Load the parent from the registry or `file:../` |
| `js-client-helper-kv-*` / `js-rn-helper-kv-*` (Class C) | `shared_libs.WebStorage` or `shared_libs.MMKV` | An engine stub in `_test/` implements the native interface (Web Storage or MMKV). See the `engine-stub` pattern in [`unit-test-authoring.md`](unit-test-authoring.md#pattern-3-engine-stub-an-engine-fake) |

### Test Loader Shape

The test loader builds the `shared_libs` container with the framework entry, then calls the module loader:

```javascript
// _test/loader.js

import React from 'react';
import ReactTestRenderer from 'react-test-renderer';

import helperUtils from 'helper-utils';
import helperDebug from 'helper-debug';

const Utils = helperUtils();
const Debug = helperDebug();

// Class I module under test - React injected via shared_libs
import helperIdle from 'helper-idle';
const Idle = helperIdle({
  React,
  Utils,
  Debug
});

export default { React, ReactTestRenderer, Idle, Utils, Debug };
```

If a module needs font loading, the loader injects a stub. Name the slot for the capability, not the vendor. The same module can then use an Expo-backed loader, a bare loader, or this stub without an edit:

```javascript
import helperFont from 'helper-font';

const FontLoader = {
  useFonts: () => [true, null]   // [isLoaded, error]
};

const Font = helperFont({
  React,
  FontLoader,
  Utils,
  Debug
});
```

### CI Placement

Framework modules are **offline modules**. They need no Docker, no AWS credentials, and no dedicated CI job. Add the module path to the `test-offline` matrix in `.github/workflows/ci-publish-helper-modules.yml`. The publish job detects it from the `detect` job output.

### What About Component Tests?

A Class I module that ships hooks (e.g. `useIdle`, `useTimer`) tests the hook's logic by calling it inside a test component rendered with `react-test-renderer`. The test asserts on the rendered output or on side effects (callback calls, state transitions). This is the same pattern used by `js-client-helper-themer-ext-react` today.

For the full RN and Expo testing guide, including test loader shapes for Expo-bound modules, component testing patterns, and CI placement, see [React Native Testing](client/rn-testing.md).
