# Unit Test Authoring Guide

> **Language:** [JavaScript](unit-test-authoring.md)

The complete rule set for writing unit tests. Follow it exactly and any reviewer (or AI agent) will recognize the result as a test on sight. For testing strategy across modules see [`testing-strategy.md`](testing-strategy.md). For testing tiers and CI/CD see [`module-testing.md`](module-testing.md).

## On This Page

- [Tools](#tools)
- [File Structure](#file-structure)
- [Test File Template](#test-file-template)
- [Mandatory Rules](#mandatory-rules)
  - [1. One `describe` block per exported function](#_1-one-describe-block-per-exported-function)
  - [2. Test naming convention](#_2-test-naming-convention)
  - [3. One assertion per test where possible](#_3-one-assertion-per-test-where-possible)
  - [4. Group by category with numbered section headers](#_4-group-by-category-with-numbered-section-headers)
  - [5. Test every exported function](#_5-test-every-exported-function)
  - [6. Include edge cases from the source code](#_6-include-edge-cases-from-the-source-code)
  - [7. Use `strictEqual` for primitives, `deepStrictEqual` for objects](#_7-use-strictequal-for-primitives-deepstrictequal-for-objects)
  - [8. No console.log in tests](#_8-no-console-log-in-tests)
  - [9. Test inputs and expected outputs must be explicit](#_9-test-inputs-and-expected-outputs-must-be-explicit)
  - [10. No mutation side effects between tests](#_10-no-mutation-side-effects-between-tests)
  - [11. Assertion operands are primitives or plain data](#_11-assertion-operands-are-primitives-or-plain-data)
- [How to Write Tests for a New Module (Step by Step)](#how-to-write-tests-for-a-new-module-step-by-step)
- [Reference - Assertion Methods](#reference-assertion-methods)
- [Reference - Test Output](#reference-test-output)
- [Test Double Patterns: memory-store vs stub-adapter vs engine-stub vs emitter-stub](#test-double-patterns-memory-store-vs-stub-adapter-vs-engine-stub-vs-emitter-stub)
  - [Pattern 1: `memory-store` (a Fake)](#pattern-1-memory-store-a-fake)
  - [Pattern 2: `stub-adapter` (a Stub)](#pattern-2-stub-adapter-a-stub)
  - [Decision Table](#decision-table)
  - [Using Several in the Same Module](#using-several-in-the-same-module)
  - [ESM Interop in Test Loaders](#esm-interop-in-test-loaders)
  - [Pattern 3: `engine-stub` (an Engine Fake)](#pattern-3-engine-stub-an-engine-fake)
  - [Pattern 4: `emitter-stub` (a Subscribable Fake)](#pattern-4-emitter-stub-a-subscribable-fake)
- [Config Absorption Contract](#config-absorption-contract)
  - [Why this matters](#why-this-matters)
  - [The four promises](#the-four-promises)
  - [The core challenge: CONFIG is private](#the-core-challenge-config-is-private)
  - [Decision tree](#decision-tree)
  - [What to assert (keep it to 3–5 `it` blocks)](#what-to-assert-keep-it-to-3–5-it-blocks)
  - [Finding the null-meaningful key](#finding-the-null-meaningful-key)
  - [`validBaseConfig()` helper](#validbaseconfig-helper)
  - [Template 1 - Validation-throw (Archetype A)](#template-1-validation-throw-archetype-a)
  - [Template 2 - Behavioral (Archetype B)](#template-2-behavioral-archetype-b)
  - [Exempt modules](#exempt-modules)
- [Further Reading](#further-reading)

---
## Tools

- **Runner:** Node.js built-in test runner (`node --test`)
- **Assertions:** `import assert from 'node:assert/strict'`
- **Test API:** `describe` and `it` from `import { describe, it } from 'node:test'`
- **No external dependencies.** No Mocha, Jest, Chai, or Sinon. Only Node.js built-ins.

---

## File Structure

```
[module-name]/
  _test/
    test.js           # All tests for this module
    mock-data/        # (Optional) JSON fixtures
```

Tests run from the module root:
```bash
npm test
```

The module's `package.json` must have:
```json
"scripts": {
  "test": "cd _test && npm test"
}
```

The test command itself is in `_test/package.json`. Its `test` script starts the memory guard. See [Memory Guard](testing-strategy.md#memory-guard).

---

## Test File Template

```javascript
// Tests for [module-name]
// Covers all exported functions with automated assertions
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';

// Import the module under test by its `_test/package.json` alias
// (which resolves to `file:../`), not by relative source path. Aliases
// keep the loader identical between local-source and published-package
// contexts. Internal `parts/*.js` testing internals may stay relative.
import ModuleName from 'helper-[module-name]';



// ============================================================================
// 1. [CATEGORY NAME]
// ============================================================================

describe('[functionName]', function () {

  it('should [expected result] when [input condition]', function () {
    assert.strictEqual(ModuleName.functionName(input), expectedOutput);
  });

});
```

---

## Mandatory Rules

### 1. One `describe` block per exported function

Each exported function gets its own `describe` block. The describe label must match the function name exactly.

```javascript
describe('isNull', function () { ... });
```

### 2. Test naming convention

Every `it()` must follow this pattern:

```
should [expected result] when [input condition]
```

Examples:
```javascript
it('should return true when value is null', ...)
it('should return false when value is empty string', ...)
it('should return 11.02 when rounding 11.01999999 to 2 decimals', ...)
```

### 3. One assertion per test where possible

Each `it()` block should ideally test one specific input → output pair. Multiple assertions in one `it()` are allowed only when testing a single logical concept (e.g., checking multiple fields of a returned object).

### 4. Group by category with numbered section headers

Use comment separators to group related functions:

```javascript
// ============================================================================
// 1. TYPE CHECKS
// ============================================================================

// ============================================================================
// 2. STRING OPERATIONS
// ============================================================================
```

Categories should follow the logical grouping of the module's API.

### 5. Test every exported function

Every public function in the module must have at least one `describe` block with tests. No exceptions.

### 6. Include edge cases from the source code

Read the function implementation. Look for:
- **Null/undefined handling** - does the function check for null? Test it.
- **Type coercion** - does the function convert types? Test boundary cases.
- **Empty inputs** - empty string, empty array, empty object.
- **Boundary values** - min/max of ranges, zero, negative numbers.
- **Return types** - does it return `false` vs `null` vs `undefined`? Test each.

### 7. Use `strictEqual` for primitives, `deepStrictEqual` for objects

```javascript
// Primitives (string, number, boolean, null, undefined)
assert.strictEqual(result, expected);

// Objects, arrays
assert.deepStrictEqual(result, expected);
```

### 8. No console.log in tests

All verification is via assertions. Tests must pass or fail automatically - no manual inspection of output.

### 9. Test inputs and expected outputs must be explicit

Do not use variables that obscure what is being tested:

```javascript
// Input and expected output are visible in the test
it('should return 11.02 when rounding 11.01999999 to 2 decimals', function () {
  assert.strictEqual(Utils.round(11.01999999, 2), 11.02);
});

// Wrong - hidden behind variable names
it('should round correctly', function () {
  assert.strictEqual(Utils.round(testInput, decimals), expectedResult);
});
```

### 10. No mutation side effects between tests

Each `it()` must be independent. Do not rely on state from a previous test. If setup is needed, declare it inside the `describe` block.

### 11. Assertion operands are primitives or plain data

Never pass a live object to an assertion: a DOM node, a list of nodes, an event, a style object, a rendered test instance. When the assertion fails, `node:assert` keeps both operands and the reporter formats them, and such an object is a graph with no practical end. One failing `assert.equal(container.querySelector('[role="menu"]'), null)` has taken 367 GB of memory.

```javascript
// Wrong: a failure formats the node
assert.equal(container.querySelector('[role="menu"]'), null);
assert.equal(document.activeElement, button);

// Right: a failure prints true or false
assert.equal(container.querySelector('[role="menu"]') === null, true, 'the menu is closed');
assert.equal(document.activeElement === button, true, 'the trigger holds focus');
```

A test host that renders (a component library, an application's `_test/`) loads an assertion guard before the tests. The guard replaces a live operand with a short label. An operand that slips through costs only a few words. The guard can also refuse live operands outright. That mode is the default once the suite has no live operands. See [Testing](../../principles/testing.md#test-structure-and-naming) and the [pitfalls journal](../../dev/pitfalls.md), entries 99 and 107.

---

## How to Write Tests for a New Module (Step by Step)

1. **Read the module source file.** List every exported function.
2. **Group functions by category** (type checks, string operations, validation, etc.).
3. **For each function:**
   a. Read the implementation and JSDoc comments
   b. Identify all code paths (if/else branches, try/catch, loops)
   c. Write one `it()` for each code path
   d. Add edge cases: null, undefined, empty string, empty object, empty array, NaN, zero, negative
4. **Check for existing handwritten tests** in `_cleanup/_old/` - convert any `console.log` tests to assertions.
5. **Run the tests:** `npm test`
6. **Verify all pass with zero failures.** Fix any assertion mismatches by checking the actual function behavior - do not change the function to match the test.

---

## Reference - Assertion Methods

| Method | Use for |
|---|---|
| `assert.strictEqual(actual, expected)` | Primitives: string, number, boolean, null, undefined |
| `assert.deepStrictEqual(actual, expected)` | Objects, arrays (deep comparison) |
| `assert.ok(value)` | Truthy check |
| `assert.throws(fn)` | Function should throw an error |

---

## Reference - Test Output

Running `npm test` produces output like:

```
▶ isNull
  ✔ should return true when value is null (0.5ms)
  ✔ should return false when value is undefined (0.03ms)
✔ isNull (1.2ms)

ℹ tests 211
ℹ suites 48
ℹ pass 211
ℹ fail 0
```

Each function is a suite. Each `it()` is a test. All results are visible in the terminal.

---

## Test Double Patterns: memory-store vs stub-adapter vs engine-stub vs emitter-stub

If a module depends on an external contract, its own tests must not call the real dependency. Examples are a storage backend, runtime adapter, third-party driver, or storage engine. Put a **test double** in `_test/` that satisfies the contract interface with minimal in-process code. The project has four named patterns. A module can use several if it has different kinds of dependency.

---

### Pattern 1: `memory-store` (a Fake)

**File name:** `_test/memory-store.js`

**What it is:** A full working implementation of a storage contract, backed by RAM (`Map`, `Array`, plain objects) instead of a real database. It has real logic: records are stored, read back, deleted, and expired. The only thing missing is persistence and a network round-trip.

**Industry term:** *Fake* - a test double with working logic, just a simpler or faster implementation of the real thing.

**When to use it:**

- The module under test depends on a **storage backend** (database, key-value store, cache).
- The contract being implemented is stateful - writes made in one call must be visible in a subsequent read call.
- The module's own logic (session policy, token rotation, eviction, TTL) is what is being tested, and the store is just the persistence layer underneath it.
- The real backend can be swapped for an in-process `Map` without changing the observable behavior of the module.

**Real examples in this project:**

| Module | File | What it fakes |
|---|---|---|
| `js-server-helper-auth` | `_test/memory-store.js` | Full 8-method session store contract (get, set, list, delete, cleanup) |
| `js-server-helper-verify` | `_test/memory-store.js` | Verification code store contract |
| `js-server-helper-logger` | `_test/memory-store.js` | Log record store contract |

**What a memory-store looks like:**

```js
// _test/memory-store.js
export default function createMemoryStore () {
  const _map = new Map();
  return {
    getSession: async function (instance, t, a, k) { ... },
    setSession: async function (instance, record) { ... },
    deleteSession: async function (instance, t, a, k) { ... },
    // ... all 8 methods, all with real Map-backed logic
  };
};
```

The key property: **state persists across calls within the same test**. A `setSession` followed by a `getSession` in the same test returns the record that was set.

A `memory-store` mirrors the behavior of the adapters it replaces, not only their method signatures. If the real adapter derives an expiry timestamp from `instance['time']`, the fake derives it the same way. A fake that reads a different clock can pass tests without proving anything about production. The passing suite hides the difference.

---

### Pattern 2: `stub-adapter` (a Stub)

**File name:** `_test/stub-adapter.js`

**What it is:** A minimal, stateless implementation of an adapter contract that returns dummy output of the correct shape for every call. It does not simulate the real system's internal behavior. It satisfies the function signatures so the module under test can run its own code paths.

**Industry term:** *Stub* - a test double that satisfies an interface with hardcoded or trivially computed responses, with no real logic.

**When to use it:**

- The module under test depends on a **runtime adapter** or **driver** (an HTTP runtime like API Gateway or Express, a queue client, a cloud SDK).
- The adapter contract is not stateful in the way a database is - there are no reads that must see prior writes.
- The test covers the module's own logic (request normalization, response building, header merging, cookie handling). The adapter is only the delivery channel.
- The real adapter cannot be replicated in memory without reimplementing the actual runtime (Lambda event parsing, Express middleware), which is out of scope.

**Real examples in this project:**

| Module | File | What it stubs |
|---|---|---|
| `js-server-helper-http-gateway` | `_test/stub-adapter.js` | 3-method adapter contract (extractRequest, buildResponseEnvelope, getCountryCode) |

**What a stub-adapter looks like:**

```js
// _test/stub-adapter.js
export default function createStubAdapter () {
  const sent = [];
  return {
    adapter: {
      extractRequest: function (raw_request, _ctx, cb) {
        const req = raw_request || {};
        return {
          headers: req.headers || {},
          query: req.query || {},
          body: req.body || {},
          params: req.params || {},
          cookies: req.cookies || {},
          method: req.method || null,
          url: req.url || '',
          response_handler: cb
        };
      },
      buildResponseEnvelope: function (status, headers, body) {
        const r = { status, headers, body };
        sent.push(r);
        return r;
      },
      getCountryCode: function () { return null; }
    },
    sent: sent   // test assertions inspect this
  };
};
```

The key property: **no state persists across calls**. The stub just returns a valid-shaped value so the module's own code can run. Tests then inspect `sent[]` or the returned object to assert on the module's behavior - not the adapter's.

---

### Decision Table

| Question | Answer → use |
|---|---|
| Does the contract involve stored state (write then read)? | `memory-store` or `engine-stub` |
| Is the contract a storage backend (SQL, NoSQL, cache)? | `memory-store` |
| Is the contract a runtime/transport adapter (HTTP, queue, cloud SDK)? | `stub-adapter` |
| Is the dependency a storage engine injected via `shared_libs` (the engine class or instance itself, not a store contract)? | `engine-stub` |
| Can the real thing be replicated in RAM with working logic? | `memory-store` or `engine-stub` |
| Is the real thing a runtime environment that cannot be replicated without reimplementing it? | `stub-adapter` |
| Does the test need to assert on what was stored and read back? | `memory-store` or `engine-stub` |
| Does the test need to assert on what was sent out (response, message, event shape)? | `stub-adapter` |
| Does the test need to assert the module constructed the engine with specific options (id, encryptionKey)? | `engine-stub` |
| Does the injected API expose subscriptions (addEventListener returning a subscription, or a change event)? | `emitter-stub` |

---

### Using Several in the Same Module

These patterns are **not exclusive**. A module can require several if it has different kinds of dependency. For example, a hypothetical `js-server-helper-notifications` module might:

- Depend on a **storage backend** (to persist notification records) → `_test/memory-store.js`
- Depend on a **runtime adapter** (to dispatch notifications via email, SMS, push) → `_test/stub-adapter.js`

The tests then build both, pass the memory-store where a store is expected, and pass the stub-adapter where a dispatch adapter is expected. The module's own logic runs fully in-process with no external dependencies.

```js
// _test/test.js - module with both patterns
import createLoader from './loader.js';
import MemStore   from './memory-store.js';
import StubAdapt  from './stub-adapter.js';
import ModuleName from 'helper-[module-name]';

const { Lib } = createLoader();
const { adapter, sent } = StubAdapt();
const store = MemStore();

// Import the module under test by its `_test/package.json` alias.
const Module = ModuleName(Lib, {
  STORE:   store,
  ADAPTER: function () { return adapter; }
});
```

When adding a module, identify each external dependency. Classify it as "stateful storage", "transport/runtime", or "engine dependency". Create one or more test doubles according to the dependency types.

---

### ESM Interop in Test Loaders

A test loader imports helper packages with `import`, never `createRequire`. Do not wrap a required peer dependency in `try/catch`. A missing required peer dependency must fail visibly as a setup error. `require()` of an ESM package returns a module namespace object, not the default export. Calling it as a function throws.

---

### Pattern 3: `engine-stub` (an Engine Fake)

**File name:** `_test/[engine]-stub.js` (e.g. `mmkv-stub.js`, `web-storage-stub.js`)

**What it is:** A working in-memory implementation of a storage engine's native interface, not a store contract. Inject it through `shared_libs`. The module under test constructs or resolves it in the same way as the real engine. The stub has state. The test can read writes, observe deletes, and enumerate keys.

**Industry term:** *Fake*, as for `memory-store`. This fake implements the engine's native API, not a Superloom store contract. Examples are MMKV's `getString`/`set`/`delete`/`contains`/`getAllKeys`/`clearAll` and Web Storage's `getItem`/`setItem`/`removeItem`/`key`/`length`.

**When to use it:**
- The module is a Class C driver wrapper that receives the engine through `shared_libs`. Construction-based wrappers like MMKV receive the engine class. Resolution-based wrappers like Web Storage receive the engine instance.
- The engine cannot load in the test runtime. MMKV requires the RN runtime + JSI. `localStorage` requires a browser.
- The test needs to assert on stored values, key existence, and namespace isolation

| Module | File | What it fakes |
|---|---|---|
| `js-client-helper-kv-localstorage` | `_test/web-storage-stub.js` | Web Storage interface (`getItem`, `setItem`, `removeItem`, `key`, `length`, `clear`) with configurable throw modes |
| `js-rn-helper-kv-mmkv` | `_test/mmkv-stub.js` | MMKV class (`getString`, `set`, `delete`, `contains`, `getAllKeys`, `clearAll`) with configurable throw modes, constructor captures `id`/`encryptionKey` |

**What an engine-stub looks like:**

```js
// _test/mmkv-stub.js
function createMmkvStub () {
  const data = {};
  let throwOnWrite = false;
  let throwOnRead = false;

  function MmkvStub (options) {
    this._id = options.id;
    this._encryptionKey = options.encryptionKey;
  }

  MmkvStub.prototype.getString = function (k) {
    if (throwOnRead) { throw new Error('read error'); }
    return Object.prototype.hasOwnProperty.call(data, k) ? data[k] : undefined;
  };
  MmkvStub.prototype.set = function (k, v) {
    if (throwOnWrite) { throw new Error('write error'); }
    data[k] = String(v);
  };
  // ... delete, contains, getAllKeys, clearAll

  // Test helpers (not part of the engine interface)
  MmkvStub._setThrowOnWrite = function (v) { throwOnWrite = v; };
  MmkvStub._reset = function () { /* clear data, reset flags */ };

  return MmkvStub;
}

export default createMmkvStub;
```

The stub is injected in the test loader:

```js
// _test/loader.js
import createMmkvStub from './mmkv-stub.js';
const MmkvStub = createMmkvStub();

import Store from 'helper-kv-mmkv';
const store = Store({
  Utils: Utils,
  Debug: Debug,
  MMKV: MmkvStub      // engine class injected; loader constructs the instance
}, {
  NAMESPACE: 'testapp',
  INSTANCE_ID: 'test'
});
```

**Key difference from `memory-store`:** A `memory-store` implements a Superloom store contract (the adapter interface the module calls). An `engine-stub` implements the engine's native API (the interface the module wraps). The module under test treats the stub exactly as it would the real engine - constructing it, calling its methods, and handling its errors.

---

### Pattern 4: `emitter-stub` (a Subscribable Fake)

**File name:** `_test/stubs/[api]-stub.js` or `_test/emitters.js` (one file per API or a shared file, matching the existing `_test/` layout)

**What it is:** A test double for an injected API that exposes subscription methods (`addEventListener`, `addListener`, or a change-event callback). The stub records listeners in a `Set` and exposes a test-side `_emit` method that fires them. It also exposes `_listenerCount` so tests can assert that unsubscribe actually detaches.

**Industry term:** *Spy* with emission control. Unlike a `stub-adapter` that only records calls, an emitter stub lets the test drive the event timeline.

**When to use it:**
- The module receives a platform API through `shared_libs` that exposes subscriptions (`Dimensions.addEventListener`, `AppState.addEventListener`, `NetInfo.addEventListener`)
- The test needs to assert on what happens when the injected value changes, when a state transition fires, or when a listener is detached
- Static stubs (fixed return values) cannot exercise the subscription lifecycle

| Module | File | What it fakes |
|---|---|---|
| `js-rnw-helper-device` | `_test/test-events.js` (inline) | `Dimensions`, `AppState`, `NetInfo`, `SafeArea` subscription surfaces with `_emit` and `_listenerCount` |

**What an emitter-stub looks like:**

```js
// _test/stubs/dimensions-stub.js
function makeDimensionsStub (initial) {
  var current = initial;
  var listeners = new Set();
  return {
    get: function (key) { return current[key]; },
    addEventListener: function (type, fn) {
      listeners.add(fn);
      return { remove: function () { listeners.delete(fn); } };
    },
    _emit: function (next) {
      current = next;
      listeners.forEach(function (fn) { fn(next); });
    },
    _listenerCount: function () { return listeners.size; }
  };
}

export default makeDimensionsStub;
```

The stub is injected in the test loader alongside other `shared_libs` entries:

```js
// _test/loader.js
import makeDimensionsStub from './stubs/dimensions-stub.js';
const dimensionsStub = makeDimensionsStub({ window: { width: 375, height: 812 } });

import Device from 'helper-device';
const device = Device({
  Utils: Utils,
  Debug: Debug,
  Dimensions: dimensionsStub,
  AppState: appStateStub,
  NetInfo: netInfoStub
});
```

**The smart assertions this enables (each pins an exact value):**
1. After `_emit({ window: { width: 375 } })`, the module's getter returns exactly `375`.
2. After calling the module's unsubscribe, `_listenerCount()` returns exactly `0` - proves no leak.
3. A state transition sequence `active -> background -> active` invokes the module's callback exactly `2` times with exact state strings.
4. A stub whose optional slot is absent from `shared_libs` exercises the module's degraded path - assert the exact error envelope or documented fallback value.
5. A listener registered after an emit still receives the next emit (no stale-listener bug).

**Key difference from `stub-adapter`:** A `stub-adapter` records what the module sends out. An `emitter-stub` lets the test push values into the module through the same subscription surface the real API uses. Use `stub-adapter` for outbound calls. Use `emitter-stub` for inbound events.

---

## Config Absorption Contract

Every loader function takes a `config` argument that is merged with module defaults via `Object.assign({}, defaults, config)`. This merge is **public API surface** - it must be tested. Add a `config absorption contract` describe block to every non-exempt module's `test.js`.

### Why this matters

`Lib.Utils.overrideObject(defaults, config)` and `Object.assign({}, defaults, config)` are **not equivalent**: `overrideObject` silently skips strictly-`null` values (keeps the base), while `Object.assign` honors them. Only `js-server-helper-auth` caught the regression because it was the only module that asserted on an explicit `null` override. This section codifies the four promises that every loader must pass, and the minimum test assertions that prove them.

### The four promises

1. **Override wins** - a provided non-default value takes effect.
2. **Omission keeps default** - a key not provided retains its default.
3. **Explicit `null` is honored** - a `null` override of a key with a non-null default actually clears/replaces it.
4. **Shallow merge is intentional** - a partial nested-object override replaces the nested object wholesale (no deep merge).

### The core challenge: CONFIG is private

Every loader captures `CONFIG` in a closure. The returned interface does not expose it. Tests must observe the merge **indirectly** through module behavior. Choose one of the three strategies based on what the module exposes. Strategy numbers match the exemption category numbers. Category 3 has no strategy because it uses a partial block, not a full contract:

| Strategy | When to use | How it works |
|---|---|---|
| **1 - Validation throws** | Module validates CONFIG at load time and throws on bad values (Archetype A: auth, verify, logger, http-gateway) | Override a key with an invalid value. Assert that it throws. Override it with a valid but distinct value. Assert that it does not throw. The throw proves the override reached the effective config. |
| **2 - Behavioral** | Module has a config key whose value changes observable output of a public function without a backend (Archetype B: money, time, crypto, http, instance) | Call the function with a known override → assert the output reflects the override (and the default produces the other behavior). |
| **4 - Integration tier** | Module keys only manifest against a live backend (Archetype C: DB, storage, queue) | Connection keys are already covered implicitly by Docker integration tests. The null-override assertion and any non-connection keys go in the integration suite if the key is observable there, otherwise they are documented as deferred. |

### Decision tree

```
For each module:
  Does the loader validate CONFIG at load time and throw on bad values?
    YES → Strategy 1 (validation throws) for override-wins + null-honored.
  Is there a config key with an observable, backend-free behavioral effect?
    YES → Strategy 2 (behavioral) for at least override-wins.
  Are the only config-driven effects backend-coupled (endpoint/creds/pool)?
    YES → Strategy 4; add null-override to integration suite or document as deferred.
  Always add: factory-independence assertion (cheap, universal).
```

### What to assert (keep it to 3–5 `it` blocks)

- **(a) override-wins** - Pass an override that reverses a validation outcome or observable behavior. Prove that the module uses it.
- **(b) omission-keeps-default** - Omit an optional key with a non-null default. Prove that the module still constructs without error.
- **(c) null-honored** (the 0032 canary) - Pass `null` explicitly for a key that defaults to a non-null object or value. Prove that the module uses `null` as `null` instead of substituting the default. This one assertion would have caught the 0032 regression in every module.
- **(d) shallow-merge** (optional, Archetype A) - Pass a partial nested override. Prove that the module drops sibling keys from the nested default instead of merging them.
- **(e) factory-independence** (optional, universal) - two loader calls with different configs produce independent instances.

Do **not** assert every key. Target the minimum set that catches a merge-semantics regression.

### Finding the null-meaningful key

`null` must be meaningful for the chosen key - i.e., the key has a **non-null default** and `null` is a distinct, observable state. Examples per module:

- `auth`: `JWT` defaults to a plain object. `null` + `ENABLE_JWT: true` must throw.
- `auth`: `LIMITS.by_form_factor_max` (default `null`, not useful for this test), `COOKIE_PREFIX` (default `null`, not useful)
- `logger`: `IP_ENCRYPT_KEY` (default `null` in most configs - confirm the module's own default)
- `verify`: confirm with the module's `.config.js`

If no null-meaningful key exists in a module, document that explicitly in a comment inside the block and skip Promise 3 for that module.

### `validBaseConfig()` helper

Use a `validBaseConfig()` factory helper in every `config absorption contract` block. It must return a **fresh, complete, valid config object on each call**. This prevents tests from sharing references. If the module's test file already has a base-config object, convert it to a function.

```javascript
function validBaseConfig () {
  return {
    Store:       createInMemoryStore(),
    ACTOR_TYPE:  'user',
    TTL_SECONDS: 3600,
    LIMITS:      { total_max: 5, evict_oldest_on_limit: true }
  };
}
```

`CONFIG.Store` is a ready-to-use store object (here the in-memory fixture). The parent receives it directly. It does not call a store factory or pass a separate store-config object.

### Template 1 - Validation-throw (Archetype A)

```javascript
describe('config absorption contract', function () {

  // Sanity anchor: valid baseline must construct cleanly.
  it('constructs with a valid baseline config', function () {
    assert.doesNotThrow(function () { Factory(Lib, validBaseConfig()); });
  });

  // OVERRIDE WINS: override flips a validation outcome → proves it reached CONFIG.
  it('absorbs an override that changes the validation outcome', function () {
    assert.throws(function () {
      Factory(Lib, Object.assign(validBaseConfig(), { TTL_SECONDS: -1 }));
    }, /TTL_SECONDS/);
  });

  // NULL HONORED (0032 canary): key has a non-null default; explicit null must
  // be seen as null. With Object.assign this throws; with the buggy
  // overrideObject it silently keeps the default and does NOT throw here.
  it('honors an explicit null override of a key with a non-null default', function () {
    assert.throws(function () {
      Factory(Lib, Object.assign(validBaseConfig(), { ENABLE_JWT: true, JWT: null }));
    }, /JWT must be a plain object/);
  });

  // SHALLOW MERGE (intentional): partial nested override drops sibling defaults.
  // Encodes the contract so nobody silently converts to deep merge later.
  it('replaces nested objects wholesale (shallow merge is intentional)', function () {
    assert.throws(function () {
      Factory(Lib, Object.assign(validBaseConfig(), {
        ENABLE_JWT: true,
        JWT: { signing_key: 'x'.repeat(32), issuer: 'i', audience: 'a' }
      }));
    }, /access_token_ttl_seconds/);
  });

  // OMISSION KEEPS DEFAULT: removing an optional key with a non-null default
  // must not throw (the default is used).
  it('retains the default when an optional key is omitted', function () {
    const cfg = validBaseConfig();
    delete cfg.LAST_ACTIVE_UPDATE_INTERVAL_SECONDS;
    assert.doesNotThrow(function () { Factory(Lib, cfg); });
  });

});
```

### Template 2 - Behavioral (Archetype B)

```javascript
describe('config absorption contract', function () {

  // OVERRIDE WINS: a non-default config value changes observable output.
  it('absorbs a config override that changes function output', function () {
    const mod = Factory(Lib, Object.assign(validBaseConfig(), { DECIMALS: 4 }));
    assert.equal(mod.format(1.23456), '1.2346');
  });

  // OMISSION KEEPS DEFAULT: omitting an optional key falls back to the default.
  it('retains the default when an optional key is omitted', function () {
    const cfg = validBaseConfig();
    delete cfg.DECIMALS;
    assert.doesNotThrow(function () { Factory(Lib, cfg); });
  });

  // NULL HONORED (0032 canary): if the module has a key with a non-null default,
  // an explicit null override must be observable. Document here if no such key
  // exists: "No null-meaningful key: all defaults are already null or the module
  // has no optional config with a non-null default."

});
```

### Exempt modules

A module is exempt from the `describe('config absorption contract', ...)` block when there is nothing to assert at the unit tier. There are four exemption categories:

**Category 1 - Config argument unused**
The loader accepts `config` for interface uniformity but the parameter is never read by `createInterface`. No public function observes CONFIG.

Examples: `js-helper-utils`, `js-server-helper-crypto`, `js-server-helper-instance`, `js-helper-time`

**Category 2 - Config is empty**
The `.config.js` file defines no keys (`export default {}`). The merge succeeds but there is nothing to override.

Examples: `js-server-helper-instance` (empty config), any future module before its first configurable key is added.

**Category 3 - All defaults are null with no observable null-override**
Every CONFIG key defaults to `null`. An override of `null` looks the same as the default. The only non-null overrides require a backend to observe. If a test can observe a non-null override without a backend, add the override-wins and omission-keeps-default assertions. Otherwise, document the null-honored promise as deferred.

Examples: `js-server-helper-logger` (all defaults null - covered with behavioral IP override-wins only).

**Category 4 - Backend-coupled (Strategy 4 - integration tier)**
Every meaningful CONFIG key (connection strings, table names, bucket names, pool sizes) only has an observable effect during a live backend call. Backends include DynamoDB, MongoDB, MySQL, Postgres, SQLite, S3, and SQS. Unit tests cannot tell whether the override reached CONFIG without the backend.

These modules are fully exempt at the unit tier. Do **not** add an exempt comment to the test file - the policy is documented here. Verification belongs in the module's Docker integration tests.

All modules in Category 4 are exempt at the unit tier. Do not list individual modules.

**When to document exemption in the test file vs here**
When the category does not make the exemption clear, add an in-file comment (`// config absorption contract: exempt - ...`). For example, a module can accept CONFIG but ignore it silently (Category 1/2). The comment tells future developers to check before adding a test block. For Category 4 (backend-coupled), the module's purpose makes the exemption clear. Do not add an in-file comment.

---

## Further Reading

- [Testing Strategy](testing-strategy.md) - directory layout and the simulating-loader pattern
- [Module Testing](module-testing.md) - testing tiers (emulated vs integration) and CI/CD
- [Integration Testing](integration-testing.md) - testing helpers against real cloud services
