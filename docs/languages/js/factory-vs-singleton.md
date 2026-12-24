# Factory vs Singleton Decision Guide

> **Language:** [JavaScript](module-structure)

The default is factory pattern for testability, with singleton pattern reserved for rare cases. All modules use ESM (`import`, `export default`) with `"type": "module"` in `package.json`.

## Quick Decision Matrix

| Module Characteristic | Use Factory Pattern | Use Singleton Pattern |
|---|---|---|
| **Has external dependencies** (libs, config, adapters) | ✅ **Always** | ❌ Never |
| **Takes configuration parameters** | ✅ **Always** | ❌ Never |
| **Needs different behavior per caller** | ✅ **Always** | ❌ Never |
| **Exposes a React hook** (`use*` calling `useState`, `useRef`, or `useEffect`) | ✅ **Always** | ❌ Never |
| **Pure functions with zero dependencies** | ✅ Preferred | ⚠️ Only if no test isolation needed |
| **Foundation utility library** | ✅ Preferred | ⚠️ Only if truly dependency-free |

**Rule of thumb:** If a module takes any external dependencies (libs, config, adapters), use factory pattern. Only consider singleton for pure utility modules with zero dependencies. All modules use ESM (`import`, `export default`).

---

## Factory Pattern (Default Choice)

### When to Use

Use factory pattern when **any** of these apply:

- Module takes `shared_libs` parameter
- Module takes `config` parameter  
- Module wraps external dependencies (DB, SDK, filesystem)
- Different callers need different configurations
- Module holds per-instance state (connections, pools, clients)
- The module's public interface includes a React hook. Callers cannot share the per-consumer state that the hook binds into rendering. See [React Hook Modules Are Factories](module-structure#react-hook-modules-are-factories)
- Test isolation is required

### Benefits

#### Testability
```javascript
// Each test gets isolated instance
const testInstance1 = createModule({ log_level: 'debug' });
const testInstance2 = createModule({ log_level: 'error' });

// Tests can run in parallel without conflicts
// Mock dependencies can be injected per test
```

#### Configuration Flexibility
```javascript
// Different behavior for different contexts
const devLogger = createDebugModule({ output_format: 'text' });
const prodLogger = createDebugModule({ output_format: 'json' });

// Multi-tenant setups
const tenantAAuth = createAuthModule({ store: tenantAStore });
const tenantBAuth = createAuthModule({ store: tenantBStore });
```

#### Future-Proofing
```javascript
// Easy to add state later without breaking changes
// Easy to add new dependencies without breaking changes
// Easy to evolve API without breaking existing callers
```

### Implementation Pattern

```javascript
import DEFAULT_CONFIG from './[module].config.js';
import ERRORS from './[module].errors.js';
import createValidators from './[module].validators.js';

export default function loader (shared_libs, config) {

  // Build the fixed slots of this instance
  const Lib = { Utils: shared_libs.Utils };
  const CONFIG = Object.assign({}, DEFAULT_CONFIG, config || {});
  const Validators = createValidators(Lib, ERRORS);

  // Validate the merged config at construction time
  Validators.validateConfig(CONFIG);

  // Return the public interface of this instance
  return createInterface(Lib, CONFIG, ERRORS, Validators);

};

const createInterface = function (Lib, CONFIG, ERRORS, Validators) {

  // Return the public functions
  return {
    methodName: function (params) {
      // Functions close over Lib, CONFIG, ERRORS, and Validators
    }
  };

};
```

See [Universal Companion Files](module-structure#universal-companion-files) - the four fixed slots (`Lib`, `CONFIG`, `ERRORS`, `Validators`) are always wired, even when a companion file is empty today.

---

## Singleton Pattern (Rare Exception)

### When to Use

Use singleton pattern only when **all** criteria are met:

- Zero external dependencies (no `shared_libs`, no `config`)
- Pure functions only (no I/O, no side effects)
- Identical behavior for all callers
- No configuration needed
- No test isolation concerns

### Valid Use Cases

#### Foundation Utilities
```javascript
// js-helper-utils - pure utility functions, loader initializes Validators
import createValidators from './utils.validators.js';
let Validators;

export default function loader (shared_libs, config) {

  // Build the validators of the module
  Validators = createValidators(shared_libs);

  // Return the one shared interface
  return Utils;

};

const Utils = {
  isNull: function (arg) {

    // Return true for null only
    return arg === null;

  },

  isString: function (arg) {

    // Return true for a string, also an empty one
    return typeof arg === 'string';

  }

  // ... pure utility functions
};
```

#### Data-Only Modules
```javascript
// error catalogs, config defaults
export default Object.freeze({
  INVALID_INPUT: 'Invalid input provided',
  MISSING_REQUIRED: 'Required field is missing'
});
```

### Implementation Pattern

```javascript
// No loader needed for pure singletons
export default {
  methodName: function (params) {
    // Pure function, no external deps
  }
};
```

---

## Testability Implications

### Factory Pattern Testing

```javascript
describe('MyModule', () => {
  it('handles different configurations', () => {
    const instance1 = createModule({ timeout: 1000 });
    const instance2 = createModule({ timeout: 5000 });
    
    // Each instance has different behavior
    expect(instance1.getTimeout()).toBe(1000);
    expect(instance2.getTimeout()).toBe(5000);
  });
  
  it('accepts mock dependencies', () => {
    const mockLib = { Utils: { isNull: () => false } };
    const instance = createModule(mockLib, {});
    
    // Test with mocked dependencies
  });
});
```

### Singleton Pattern Testing

```javascript
describe('UtilsModule', () => {
  it('works consistently across tests', () => {
    // No configuration needed
    expect(Utils.isNull(null)).toBe(true);
    expect(Utils.isNull('')).toBe(false);
  });
  
  // Note: Cannot test with different configurations
  // Note: Cannot inject mock dependencies
});
```

---

## Migration Guidance

### From Singleton to Factory

**When to migrate:**
- Adding external dependencies
- Adding configuration parameters
- Needing test isolation
- Multiple instance requirements

**Migration steps:**
1. Add loader function with `shared_libs` and `config` parameters
2. Move module logic into `createInterface` function
3. Update all callers to use factory pattern
4. Update tests to create instances per test
5. Version bump (breaking change)

### From Factory to Singleton

**When to consider:**
- Module has zero dependencies
- Module is pure utility functions
- No configuration needed
- Test isolation not required

**Migration steps:**
1. Remove loader function
2. Export functions directly
3. Update all callers to use direct require
4. Update tests accordingly
5. Version bump (breaking change)

---

## Performance Considerations

### Factory Pattern Overhead
- **Memory:** Each instance holds its own closure (minimal overhead)
- **CPU:** Instance creation is fast (microseconds)
- **Benefits:** Far outweighs minimal overhead in most cases

### Singleton Pattern Benefits
- **Memory:** Single instance shared across process
- **CPU:** No instance creation overhead
- **Trade-offs:** Lost testability and flexibility

### Recommendation
Performance differences are negligible compared to testability benefits. Use factory pattern unless module is truly dependency-free.

---

## Real-World Examples

### Correct Factory Usage

```javascript
// js-helper-debug - takes config, needs test isolation
import createDebug from 'helper-debug';
const Debug = createDebug(Lib, {
  log_level: 'info',
  output_format: 'json'
});

// js-helper-time - takes Utils dependency and config
import createTime from 'helper-time';
const Time = createTime(Lib, {
  default_timezone: 'UTC'
});

// js-server-helper-auth - takes a ready-to-use store object
import createAuth from 'helper-auth';
const Auth = createAuth(Lib, {
  Store: postgresStore,
  ACTOR_TYPE: 'user'
});
```

### Correct Singleton Usage

```javascript
// js-helper-utils - singleton loader, returns same Utils object
import createUtils from 'helper-utils';
const Utils = createUtils({}, {});

// error catalog - data only
import Errors from './module.errors.js';
```

---

## Decision Checklist

Before choosing singleton pattern, verify:

- [ ] Module has zero external dependencies
- [ ] Module takes no configuration parameters
- [ ] All functions are pure (no I/O, no side effects)
- [ ] Module exposes no React hook
- [ ] No caller needs different behavior
- [ ] Test isolation is not required
- [ ] Module is truly dependency-free

If any answer is "no", use factory pattern.

---

## Common Pitfalls

### Incorrect Singleton Usage

```javascript
// WRONG: Takes config but uses singleton pattern
let CONFIG;
export default function loader (config) {
  CONFIG = config;  // Last caller wins!
  return singletonInstance;
};

// PROBLEM: Tests interfere with each other
// PROBLEM: Cannot have different configurations
// SOLUTION: Use factory pattern
```

### Missing Test Isolation

```javascript
// WRONG: Global state in singleton
let globalCache = {};
export default {
  get: function(key) { return globalCache[key]; },
  set: function(key, value) { globalCache[key] = value; }
};

// PROBLEM: Tests share cache state
// PROBLEM: Cannot reset state between tests
// SOLUTION: Use factory pattern with per-instance state
```

---

## Further Reading

- [Module Structure (JavaScript)](module-structure) - Implementation patterns and module skeletons
- [Code Formatting](code-formatting) - [Additional Formatting Rules](code-formatting#additional-formatting-rules)
- [Core Helper Modules](catalog-core) - Factory pattern guidance
- [Module Testing](module-testing) - Testing strategies and isolation
