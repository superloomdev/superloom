# Testing Strategy

> **Language:** JavaScript

The test **layout** defines where tests live, how they load, and what runs them. For unit test rules, see [`unit-test-authoring.md`](unit-test-authoring.md). For testing tiers and CI/CD setup, see [`module-testing.md`](module-testing.md).

## On This Page

- [Philosophy](#philosophy)
- [Test Directory Structure](#test-directory-structure)
- [Test File Pattern](#test-file-pattern)
- [Test `package.json` Pattern](#test-package-json-pattern)
- [Testing Levels](#testing-levels)
- [Testing Adapter-Based Modules (Three-Tier Pattern)](#testing-adapter-based-modules-three-tier-pattern)
  - [The Three Tiers](#the-three-tiers)
  - [In-Memory Fixture Pattern (Tier 2 Enabler)](#in-memory-fixture-pattern-tier-2-enabler)
  - [Shared Contract Suite Copy Pattern (Tier 3 Enabler)](#shared-contract-suite-copy-pattern-tier-3-enabler)
  - [Reference Implementations](#reference-implementations)
- [Testing Modules with Dependencies (Simulating Loader)](#testing-modules-with-dependencies-simulating-loader)
- [Global Test Runner Pattern](#global-test-runner-pattern)
- [Memory Guard](#memory-guard)
- [Rules](#rules)
- [Further Reading](#further-reading)

---
## Philosophy

- Every module must be **independently testable**
- Tests live inside each module in a `_test/` directory
- Tests must be runnable with `npm test` from the module root
- JavaScript modules use the Node.js built-in test runner (`node --test`) - no external test framework required
- Each test file is self-contained: load dependencies, set up data, run tests, report results

---

## Test Directory Structure

Every module (helper, model, controller, core) follows this test layout:

```
[module-name]/
  _test/
    package.json        # Test-specific dependencies (references parent module + helpers)
    test.js             # Main test file
    mock-data/          # (Optional) Test fixtures and mock data
      sample-input.json
      sample-output.json
    README.md           # (Optional) Notes on test setup requirements
```

---

## Test File Pattern

**Standard pattern for modules with dependencies (Models, Core, Controllers):**

```javascript
// _test/test.js
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

// Load via simulating loader for proper dependency injection
import { loadLib } from './loader.js';
const Lib = loadLib();
const UserModel = Lib.UserModel;

describe('User Model', function () {

  it('should create user with valid data', function () {

    const user = UserModel.data.create({ name: 'John', email: 'john@example.com' });
    assert.strictEqual(user.name, 'John');

  });

});
```

**Pattern for pure modules without dependencies (Config, Errors):**

```javascript
// _test/test.js
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

// Direct import for pure modules
import CONFIG from '../user.config.js';

describe('Config', function () {

  it('should have valid status values', function () {

    assert.ok(Array.isArray(CONFIG.STATUS_VALUES));

  });

});
```

---

## Test `package.json` Pattern

[`publishing.md` → Test Directory Structure](publishing.md#test-directory-structure) defines `_test/package.json`: the private flag, `file:../` self-reference, registry semver for shared helpers, and required scripts. Keep the example there. Do not duplicate it here.

---

## Testing Levels

| Level | What | Where | Runner |
|---|---|---|---|
| Unit Tests | Individual functions in isolation | `[module]/_test/test.js` | `node --test` |
| Integration Tests | Module interactions (e.g., controller + model) | `src/server/_test/` | `node --test` |
| End-to-End Tests | Full request flow through interface | `src/server/interfaces/_test/` | `node --test` |

---

## Testing Adapter-Based Modules (Three-Tier Pattern)

Modules that use the [Adapter Pattern](module-structure#adapter-pattern-multi-backend-helper-modules) - a parent module plus N standalone backend packages - test in three tiers. Each tier runs at a different layer and answers a different question.

### The Three Tiers

| Tier | Where it lives | Loads | Docker | What it answers |
|---|---|---|---|---|
| **Tier 1 - Adapter unit** | `[adapter]/_test/test.js` | The adapter only (no parent module) | Optional - only the adapter's backend | Does the adapter's translation layer work? Identifier quoting, type coercions, hash-mismatch behavior, batch chunking |
| **Tier 2 - Parent logic** | `[parent]/_test/test.js` | The parent module + an in-memory adapter fixture | None | Does the parent's pure logic work? Loader validation, policy decisions, cookie handling, JWT rotation |
| **Tier 3 - Contract integration** | `[adapter]/_test/test.js` | The parent module + the real adapter | Yes - the adapter's backend | Does this adapter satisfy the parent's contract end-to-end? Every public parent API path against a real backend |

The split lets each tier run at maximum speed. Tier 2 has zero Docker latency and exercises every parent code path. Tier 1 isolates adapter-specific concerns. Tier 3 checks integration seams that the other two cannot check.

### In-Memory Fixture Pattern (Tier 2 Enabler)

The parent module's `_test/` directory contains a `createInMemory<Adapter>()` helper that implements the **full adapter contract** using a plain in-process Map or array. This is what makes Tier 2 possible:

```
[module-root]/
  _test/
    memory-store.js     createInMemory<Adapter>() - full contract, in-process
    test.js             Tier 2 tests - load parent with memory store
    loader.js           Test-time DI helper
```

Required properties of the in-memory fixture:

- Implements **every** method of the adapter contract, with the **same return shapes** as a real adapter (success/error envelopes, `record` vs `records`, etc.)
- Holds state in module-private structures (Map, array). One fixture instance = one isolated dataset
- No external dependencies beyond Node built-ins
- Lives **only** in `_test/`. Never published, never imported from outside the test directory, never used in production code

The fixture is a **structural duck-typed substitute** for any real adapter. The parent's loader cannot tell it apart from the published packages - that is the whole point.

### Shared Contract Suite Copy Pattern (Tier 3 Enabler)

When N adapters all implement the same contract, the integration tests for that contract are written **once** and run against each adapter. The suite lives in the parent module's `_test/` directory and is **copied** (not exported, not deep-required) into each adapter's `_test/` directory:

```
js-server-helper-[parent]/_test/store-contract-suite.js          ← canonical source
js-server-helper-[parent]-store-sqlite/_test/store-contract-suite.js   ← copy
js-server-helper-[parent]-store-postgres/_test/store-contract-suite.js ← copy
js-server-helper-[parent]-store-mysql/_test/store-contract-suite.js    ← copy
js-server-helper-[parent]-store-mongodb/_test/store-contract-suite.js  ← copy
```

Why copy instead of export and import:

| Concern | Outcome with copy | Outcome with export-and-import |
|---|---|---|
| Test code in published runtime package | Never - suite stays in `_test/` | Test code leaks into runtime exports |
| Cross-package version coupling | None - each adapter has its own pinned snapshot | Adapter must follow parent's package version exactly |
| `npm install` graph in `_test/` | One `file:../` for the adapter under test, registry pins for siblings | Deep import pulls test source from another package - fragile in CI |
| Audit which contract version an adapter was built against | Trivial - the file is right there | Requires inspecting parent's published source |

The parent module's `package.json` `exports` do not expose the suite. The test-only suite belongs in the parent's `_test/` directory. The per-adapter copies are working snapshots.

### Reference Implementations

Two modules in the JS implementation repository implement this pattern end-to-end:

- **`js-server-helper-auth`** (canonical). Parent ships an in-memory fixture (`_test/memory-store.js`) and a shared contract suite (`_test/store-contract-suite.js`). Each storage adapter copies the contract suite and runs it against the real backend in its own `_test/test.js`.
- **`js-server-helper-verify`** (same pattern, second example). Parent ships `_test/memory-store.js` and `_test/shared-store-suite.js`. Each storage adapter copies and runs the suite against its backend.

The number of adapters per parent is not part of the contract and varies as new backends are added.

> **Note:** The in-memory fixture for verify is currently defined inline in `_test/test.js`. It must be extracted to `_test/memory-store.js` before the adapter `_test/` directories can be created (they need to import it).

---

## Testing Modules with Dependencies (Simulating Loader)

If a module such as Model or Core uses `Lib` dependencies, inject them through a **simulating loader** (`_test/loader.js`) during testing. It runs the same loading pattern as production `loader.js` in isolation.

**When to use the simulating loader:**
- Tests that access cross-module dependencies (e.g., User tests that need `Lib.ContactModel`)
- Tests for modules that use `Lib.Utils` or other helpers
- Tests for process functions that receive `Lib` injection

**When direct import is sufficient:**
- Tests for pure modules with no external dependencies (e.g., simple config or errors modules)
- Tests that only test the module's internal logic without calling other models/helpers

#### Simulating Loader Pattern:
```javascript
// _test/loader.js
export function loadLib() {
  const Lib = {};
  
  // Load helpers
  Lib.Utils = (await import('js-helper-utils')).default;
  
  // Load models with dependency injection
  const UserConfig = (await import('../user/user.config.js')).default;
  Lib.UserModel = (await import('../user/index.js')).default(Lib, UserConfig);
  
  // Inject Lib into process functions
  Lib.UserProcess = Lib.UserModel.process(Lib);
  
  return Lib;
}
```

#### Test Usage:
```javascript
// _test/test.js
import { loadLib } from './loader.js';
const Lib = loadLib();

describe('UserProcess', function() {
  it('should format display name using Lib.Utils', function() {
    const user = Lib.UserModel.data.create({ name: 'Shiv' });
    const result = Lib.UserProcess.formatDisplayName(user);
    assert.strictEqual(result, 'Shiv');
  });
});
```

---

## Global Test Runner Pattern

For complex layers like Models, we use a single global test runner that executes entity-specific test suites. This ensures that all model-layer cross-references are tested together.

**Location:** `src/model/_test/test.js`  
**Execution:** `node --test test.js [sub-test-paths]`

---

## Memory Guard

The guard of [Testing - Containment](../../principles/testing.md#containment) is two files with no dependency: `scripts/guard.js` and `scripts/guard-memory.js`.

- **Each repository has its copy.** The copies are equal. The unit tests of the guard are in the component library. Change the guard there first. Then copy both files to each other repository in the same piece of work.
- **A script starts the guard.** The script that a person or an agent runs keeps its usual name, such as `test` or `build`. It starts the guard. The guard runs the real command, which is in a script with the suffix `:raw`.
- **A helper module has both scripts in `_test/package.json`.** `test:raw` holds the test command with its environment variables. `test` is the same line in each module. Its path goes from `_test/` to the root of the repository. For a module that needs a service, `test:raw` starts `scripts/docker-test.js`, which owns the Docker lifecycle. The scripts `pretest` and `posttest` do not exist.

```json
"scripts": {
  "test": "node ../../../../scripts/guard.js -- npm run test:raw --silent",
  "test:raw": "node --test test.js"
}
```

- **The `test` script of a module root starts the script of `_test/`.** It is `cd _test && npm test`. It never starts `node --test` directly.
- **The guard prints the last 60 lines of a run.** The full output of the last run is in `_test/test-results/last-run.log`, beside the `scripts/` folder of the guard. Each kill adds one line to `guard.log` in the same folder. Git ignores both files.
- **The limits have defaults.** One process gets 6 GB, the process tree gets 12 GB, and the run gets 30 minutes. A longer job sets `--seconds`.
- **One check reads each repository.** From the workspace root, run `python3 codebase-superloom/.devin/planning/guard-check.py`. It prints `GUARD-CHECK: PASS` when each repository has the guard, the copies are equal and each test script starts the guard.

---

## Rules

- **Every exported function** must have at least one test case.
- **Tests must not depend on external services** (DB, network) unless explicitly marked as integration tests.
- **Mock external dependencies** by injecting fake `Lib` objects or using the simulating loader.
- **Test naming convention:** `should [expected behavior] when [condition]`
- **No test should modify files** or have side effects outside its scope.
- **Run all module tests** before committing: `npm test` from module root or using the global runner.
- **Application-tier repos must have an offline test suite.** Every application repo (demo, template, product) ships a `_test/` directory. The suite builds `Lib` through the real loader with stub adapters. It renders shared components with `react-test-renderer`. It runs with `node --test`, without Metro, an emulator, or a browser. The test tier is a host. It supplies stub adapters but never rebuilds the container by hand. See [Client Architecture](client/client-architecture.md) for the host model and [React Native Testing](client/rn-testing.md) for the RNW alias tier.
- **A smoke suite that walks a component/plugin/handler roster runs with the target library's strictest contract mode enabled.** Themed components throw when they read an undeclared utility or token during the walk. A dead reference fails the test instead of resolving to `undefined`. Lenient roster rendering proves only reachability, not styling correctness. If no strict mode exists, add a static contract audit. Compare every literal reference with the generated registry. Fail the audit on any literal key the runtime registry does not declare.
- **Generated reference theme packages record source provenance and verify it at test time.** A generated package such as Carbon records the default package version, default distribution shasum, and generator schema revision in its metadata. Tests fail if the installed default shasum differs from the registry shasum. They also fail if provenance is stale or missing. Tests regenerate into a temporary directory and fail if the output differs from the committed data files by even one byte. Package contract tests use `deepEqual` for exact type-role values: size, line height, weight, tracking, and family. After a same-version default republish, regenerate and republish every shipped downstream generated package. Refresh every consumer lockfile. See [Theming - Generated artifact provenance](client/theming.md#generated-artifact-provenance).

---

## Further Reading

- [Unit Test Authoring (JavaScript)](unit-test-authoring.md) - how to write a single unit test
- [Module Testing](module-testing.md) - testing tiers, badges, and CI/CD
- [Integration Testing](integration-testing.md) - testing against real cloud services
- [Module README Structure](module-docs.md) - what every README must contain (Universal Sections, class-specific sections, three-tier model with `ROBOTS.md`)
- [Module Publishing](publishing.md) - `_test/` layout and the `package.json` shape it requires
- [Module Structure (JavaScript)](module-structure) - the factory pattern that test loaders mirror
