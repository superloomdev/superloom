# JavaScript Code Formatting and Style

> **Language:** JavaScript

This guide defines the complete JavaScript style for Superloom modules. ESLint enforces most of these rules automatically. All contributors and AI agents follow the remaining conventions. [`AGENTS.md`](https://github.com/superloomdev/superloom/blob/main/AGENTS.md) summarizes this guide.

## On This Page

- [Tooling](#tooling)
  - [General Principles](#general-principles)
- [Source Style](#source-style)
- [Additional Formatting Rules](#additional-formatting-rules)
- [Vertical Spacing (3/2/1 Rule)](#vertical-spacing-3-2-1-rule)
  - [Spacing Reference Table](#spacing-reference-table)
  - [Standard Module Skeleton](#standard-module-skeleton)
- [Section Header Hierarchy](#section-header-hierarchy)
  - [When to Use Level 2 Subsections](#when-to-use-level-2-subsections)
  - [Level 2 Example](#level-2-example)
- [Private Functions Enclosure](#private-functions-enclosure)
- [Section Closing Banners](#section-closing-banners)
- [Variable Declarations](#variable-declarations)
  - [Variable Initialization](#variable-initialization)
- [Naming Conventions](#naming-conventions)
  - [Function Naming](#function-naming)
  - [Module Naming](#module-naming)
  - [Module Terminology (Consistent Across Modules)](#module-terminology-consistent-across-modules)
  - [No Leading Underscore](#no-leading-underscore)
  - [Parameter Naming](#parameter-naming)
  - [Shared ESLint Configuration](#shared-eslint-configuration)
  - [Uniform Factory Signatures](#uniform-factory-signatures)
  - [Public Data Field Naming](#public-data-field-naming)
- [Function Parameter Conventions](#function-parameter-conventions)
- [Multi-line Literals](#multi-line-literals)
- [Return Objects](#return-objects)
- [Control Flow](#control-flow)
- [Data Output](#data-output)
- [Error Handling Disposal](#error-handling-disposal)
- [Performance Logging](#performance-logging)
- [JSDoc Style](#jsdoc-style)
  - [JSDoc Block Conventions](#jsdoc-block-conventions)
  - [Body Indentation](#body-indentation)
  - [Nested Object Params and Returns](#nested-object-params-and-returns)
- [Comment Style](#comment-style)
  - [Voice and Tone](#voice-and-tone)
  - [Inline Step Comments Inside Functions](#inline-step-comments-inside-functions)
  - [Adapter and Driver Lazy-Load Pattern](#adapter-and-driver-lazy-load-pattern)
- [Spelling and Prose Quality](#spelling-and-prose-quality)
- [Dependencies](#dependencies)
- [NPM Aliases in import and Error Prefixes](#npm-aliases-in-import-and-error-prefixes)
  - [NPM Package Aliases](#npm-package-aliases)
  - [Error Message Prefixes](#error-message-prefixes)
- [AWS and Cloud SDK Modules](#aws-and-cloud-sdk-modules)

---
## Tooling

| Tool | Role | Command |
|---|---|---|
| **ESLint v10+** | Lint and auto-fix | `npm run lint`, `npm run lint:fix` |
| **Flat config** | Required by ESLint v10 | Every module ships an `eslint.config.js` |
| **Editor integration** | Auto-fix on save | See [`docs/guide/ide-setup.md`](../../guide/ide-setup.md) |

ESLint catches `no-var`, `prefer-const`, `no-unused-vars`, `no-useless-assignment`, and the formatting rules below. CI runs `npm run lint` on every push - fix locally before pushing.

### General Principles

- **Keep it simple.** Code should be easy to read and understand.
- **Functions over classes.** Prefer plain functions and object literals.
- **Node.js standards.** Follow standard Node.js conventions. Avoid clever tricks.

---

## Source Style

| Rule | Example |
|---|---|
| Single quotes for strings | `'hello'` not `"hello"` |
| 2-space indentation | Spaces, never tabs |
| No trailing commas | `[1, 2, 3]` not `[1, 2, 3,]` |
| No trailing whitespace | Editor must trim |
| Newline at end of file | Required |
| Semicolons | Required at end of every statement |
| Space before function paren | `function (param)` not `function(param)` |
| Space before block | `if (cond) {` not `if (cond){` |
| Space around operators | `a + b` not `a+b`, `x === y` not `x===y` |
| Object brace spacing | `{ key: value }` not `{key:value}` |
| Array bracket spacing | `[1, 2, 3]` not `[ 1, 2, 3 ]` |
| Comma spacing | `[1, 2, 3]` not `[1 ,2 ,3]` |

---

## Additional Formatting Rules

All modules use `"type": "module"` in `package.json`. The rules below apply to every module.

**Rules:**

- The 3/2/1 vertical spacing rule
- Section banners (`Module-Loader START/END`, `createInterface START/END`, `Public Functions START/END`)
- JSDoc blocks and step comments
- The Info header
- Private `_Name` object enclosure
- All naming conventions

**Component factory files** in an ESM module use `export default function (Lib, CONFIG, ERRORS, Parts, Registry, Style) { ... }` with the same internal structure as any factory: `Static Constants START/END`, `Public Functions START/END`, and `Private Functions START/END` sections separated by `///` banners. The `return Name;` at the factory bottom and the `}/////////////////////////// Component Factory END /////////////////////////////` closing banner are unchanged.

---

## Vertical Spacing (3/2/1 Rule)

The vertical spacing follows a strict hierarchy that creates visual structure at three scales:

| Spacing | Purpose |
|---|---|
| **3 blank lines** | Between major module sections (Module-Loader, Module Exports, Public Functions, Private Functions, `createInterface`) |
| **2 blank lines** | Between individual function definitions |
| **1 blank line** | After opening `{`, before closing `}`, between logical blocks inside a function |

### Spacing Reference Table

| Location | Blank lines | Why |
|---|---|---|
| Between `let` declarations at module top | 1 | `let Lib;` → blank → `let CONFIG;` |
| After CONFIG, before Module-Loader header | 2 | Marks the start of the loader section |
| Between major module sections | 3 | Largest visual separator |
| Between function definitions | 2 | Functions are visually distinct units |
| After function opening `{` | 1 | Internal breathing room |
| Before function closing `}` | 1 | Internal breathing room |
| Between logical blocks inside a function | 1 | Groups related statements |
| Before comment headers (`// Initialize`, `// Run query`) | 1 | Sets the comment apart visually |
| After JSDoc, before function body | 1 | Separates docs from code |
| Between `if`/`else` blocks | 1 | Visual branch separation |
| After `return` statement | 1 | Returns are visually isolated |

### Standard Module Skeleton

```javascript
// Info: [Module purpose - 1 line]
// [What it does - 1 line]
// [Pattern indicator - 1 line]


// Shared dependencies (injected by loader; avoids passing Lib everywhere)
let Lib;

// Domain config (injected; constants/enums, not runtime env)
let CONFIG;


/////////////////////////// Module-Loader START ////////////////////////////////
export default function loader (shared_libs, config) {

  // Inject the shared libraries and the config
  Lib = shared_libs;
  CONFIG = config;

  // Return the public interface
  return ModuleName;

};//////////////////////////// Module-Loader END /////////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const ModuleName = {

  /********************************************************************
  Function description.

  @param {Type} name - Description
  @return {Type} - Description
  *********************************************************************/
  functionName: function (params) {

    // Compute the result
    const result = doSomething(params);

    // Return the computed value
    return result;

  }

};////////////////////////////Public Functions END///////////////////////////////
```

In **helper modules**, the loader and the export are **one function** under the `Module-Loader` banner. It is a named `export default function loader (...)`. There is no separate `export` section. Splitting them adds a banner and indirection without adding information. **Application modules** (entity controllers, services, models) keep the separate `export` section shown in [`entity-creation-guide-js.md`](server/entity-creation-guide-js.md). The loader wires `Lib`/`CONFIG`/`ERRORS`. The export returns a module object that the module declares separately.

---

## Section Header Hierarchy

Three levels of section separators signal different granularity. Use them from coarsest to finest.

| Level | Marker | Purpose |
|---|---|---|
| **1** | `/////////////////////////// [Name] START /////////////////////` | Major module sections: `Module-Loader`, `createInterface`, `Public Functions`, `Private Functions` (+ `Module Exports` in application modules) |
| **2** | `// ~~~~~~~~~~~~~~~~~~~~ [Name] ~~~~~~~~~~~~~~~~~~~~` + one-line purpose | Subsections inside a public/private function object, grouped by responsibility |
| **3** | `// [comment]` | Inline comment above a logical block inside a function |

### When to Use Level 2 Subsections

Use Level 2 subsections inside public or private function objects when **either**:

- The module has 5+ exported functions, **or**
- The functions fall into 2+ clear responsibility groups (e.g., `Core Execution`, `Read Helpers`, `Transactions`, `Lifecycle`)

### Level 2 Example

```javascript
const ModuleName = {

  // ~~~~~~~~~~~~~~~~~~~~ Read Helpers ~~~~~~~~~~~~~~~~~~~~
  // Functions that return data without modifying state.

  /********************************************************************
  Function description
  *********************************************************************/
  getRow: function () { /* ... */ },


  /********************************************************************
  Function description
  *********************************************************************/
  getRows: function () { /* ... */ },


  // ~~~~~~~~~~~~~~~~~~~~ Write Helpers ~~~~~~~~~~~~~~~~~~~~
  // Functions that modify state.

  /********************************************************************
  Function description
  *********************************************************************/
  insert: function () { /* ... */ }

};
```

**Subsection rules:**

- Subsection name is a short noun phrase, two to four words, title-cased
- The purpose comment under the marker explains what binds the functions together. Keep it concise. Prefer one line. Use up to 4 lines when the grouping needs a reason, such as dialect quirks, hot-path notes, or security invariants.
- Leave 2 blank lines between the last function of one subsection and the next subsection marker

---

## Private Functions Enclosure

Private helpers inside `createInterface` must always be declared as a `const _Name = { ... }` object literal. Never use bare `Name.method = function(...)` property assignments on the public object.

```javascript
///////////////////////////Private Functions START/////////////////////////////
const _Validators = {

  assertNonEmptyString: function (value, field, fn_name) {
    // ...
  },

  assertEnum: function (value, field, fn_name, allowed) {
    // ...
  }

};///////////////////////////Private Functions END//////////////////////////////
```

**Rules:**

- The private enclosure is named `_Name` where `Name` matches the public object (e.g., `_Auth`, `_Validators`, `_Cookie`, `_RecordShape`)
- All call sites inside the public object use `_Name.method(...)`, not `Name.method(...)`
- The enclosure follows immediately after the `///Private Functions START///` banner
- If a private helper calls another private helper, it uses `_Name.otherHelper(...)` as well

---

## Section Closing Banners

The closing `};` of every named section must be combined on the same line as the `///...END...///` banner. Never place it on a separate line.

The closing `};` combined with the END banner:

```javascript
  };///////////////////////////Public Functions END////////////////////////////////

  };///////////////////////////Private Functions END//////////////////////////////

};/////////////////////////// createInterface END ////////////////////////////////
```

This applies to every section closer: `Public Functions END`, `Private Functions END`, `createInterface END`, `Module-Loader END`, `Module Exports END`.

---

## Variable Declarations

| Declaration | When to use |
|---|---|
| **`const`** | Default. Use it when the binding never changes. For objects and arrays, the contents can change, but the reference stays the same. |
| **`let`** | Use it only when the binding changes. Examples: `let Lib;` for reassignment in a loader and `let count = 0;` for a loop. |
| **`var`** | **Never.** All modern Node.js (>= 14) and browsers support block-scoped `let`/`const`. `var`'s function scoping and hoisting cause subtle bugs |

ESLint enforces this via `no-var` (error) and `prefer-const` (error).

### Variable Initialization

Do not initialize a variable with a placeholder value if it will be reassigned before it is ever read. ESLint v10's `no-useless-assignment` rule flags this.

| Pattern | Verdict |
|---|---|
| `let result;` then `result = calculate();` | ✅ Initializer omitted, assigned before read |
| `let result = '';` then `result = calculate();` | ❌ Empty string is never read - useless assignment |
| `let result = '';` then conditional reassignment in some branches | ✅ Useful when some branches read without reassigning |

---

## Naming Conventions

### Function Naming

Function verbs, return shapes, confusable pairs, and banned verbs are settled in [`function-naming.md`](function-naming.md). That document is the single source of truth for which verb to use and what each verb returns.

The Multi-HTTP-Method Pattern is the one function-naming rule that lives here, because it is a suffix convention rather than a verb choice:

- **Standard pattern:** descriptive verb-noun, no HTTP method suffix - `createUser()`, `deleteFile()`, `sendEmail()`
- **Multi-HTTP-method pattern:** when 2+ functions do the same thing with different HTTP methods, suffix with the method:
  - `generateUploadUrlPut()` - PUT method (simple URL)
  - `generateUploadUrlPost()` - POST method (with form fields)
  - `generateDownloadUrlGet()` - GET method
- **Decision rule:** apply HTTP method suffixes only when 2+ functions exist for the same goal. Single-method functions stay plain
- **Avoid generic wrappers:** prefer `generateUploadUrlPut()` and `generateDownloadUrlGet()` over a `generateUrls()` convenience function

### Module Naming

Use category-based naming so related modules sort and group together:

| Category | Prefix | Examples |
|---|---|---|
| Relational databases | `sql-` | `js-server-helper-sql-mysql`, `js-server-helper-sql-postgres`, `js-server-helper-sql-sqlite` |
| NoSQL databases | `nosql-` | `js-server-helper-nosql-mongodb` |
| AWS NoSQL | `nosql-aws-` | `js-server-helper-nosql-aws-dynamodb` |
| AWS object storage | `storage-aws-` | `js-server-helper-storage-aws-s3`, `js-server-helper-storage-aws-s3-url-signer` |
| AWS message queue | `queue-aws-` | `js-server-helper-queue-aws-sqs` |

**Vendor placement:**

- Vendor name as **infix** for cloud-specific services (`-aws-`, `-gcp-`)
- No vendor prefix for vendor-agnostic modules (`sql-mysql`, `nosql-mongodb`)
- Pattern: `[category]-[vendor]-[service]` for cloud-specific modules

### Module Terminology (Consistent Across Modules)

| Term | Meaning |
|---|---|
| `Lib` | Shared library container injected at loader time |
| `CONFIG` | Entity-specific or module-specific configuration |
| `loader` | Dependency injection function |
| `shared_libs` | Parameter name for the `Lib` argument in `loader` |
| `config_module` | Parameter name for module configuration in `loader` |

### No Leading Underscore

A name never starts with an underscore. A name is anything the code declares: an identifier, a parameter, a property or data key, a page global, a file or a folder. A leading underscore is a second spelling of the same word, and every consumer then has to strip it or compare against it.

| Exception | Definition |
|---|---|
| `_[Name]` | The private enclosure of a module ([Private Functions Enclosure](#private-functions-enclosure)) |
| `_config` | The private configuration key of an entity, passed by the loader to server layers only |
| `_emit`, `_listenerCount` | The test-side members of an event stub ([unit test authoring](unit-test-authoring.md)) |
| `_test` | The test folder of a module |
| A name owned elsewhere | A name the language, the platform or a third party owns (`__dirname`, `__proto__`, a framework's reserved file name, an upstream object's own member) |

Text is not a name. Examples of text are a citation in a comment, a regular expression, a path, and a **name tail**. A name tail is a string that ends a `snake_case` token name. Join it to its base where it appears. A value that code compares, uses as a key, passes on, or returns is a state, not a tail. It takes the plain state word: `hover`, `active`, `focus`, `disabled`, `selected`, and one word for the resting state. One helper adds the tail when it builds the token name. The underscore separates words in a `snake_case` name. It never starts the name. An enforcement gate rejects a leading underscore outside the exceptions. Read each occurrence to decide whether to rename it. Do not use search and replace.

### Parameter Naming

- **No underscore prefix on parameters.** Use an inline `// eslint-disable-line no-unused-vars` comment on the function signature instead of `_param` to suppress ESLint's `no-unused-vars` warning. This rule is now mechanically enforced by the shared config's `args: 'after-used'` setting, which ignores unused params that precede a used one
- **No `void param;` statements.** `void` executes at runtime (as a no-op expression) and is a non-standard workaround. Always use the `eslint-disable-line` approach instead

### Shared ESLint Configuration

`@superloomdev/js-helper-eslint-config` is the single source of truth for all lint rules across every Superloom module. Every module's `eslint.config.js` is a three-line re-export of one of its presets (`base`, `browser`, `app`). Per-module rule overrides are not permitted. If a rule value needs to change, it changes in the shared config package and propagates to all modules on the next install.

The shared config defines three presets:

| Preset | Use case | Key differences from `base` |
|---|---|---|
| `base` | Node.js ESM modules (all helper modules) | Node 24 globals, `sourceType: 'module'` |
| `browser` | Web-facing code that uses browser APIs | Adds browser globals (`document`, `window`, etc.) |
| `app` | Application-tier repos with JSX and browser globals | Layers on `browser` + JSX parsing, `varsIgnorePattern: '^React$'` |

Each preset carries the plugin `superloom` with two rules. `superloom/step-comments` is the step-comment checker ([Mechanical Check](#mechanical-check)). `superloom/utils-primitives` reports a raw test for an empty value ([Validation - Emptiness Checks](validation.md#emptiness-checks)).

Clean parameter name with an inline directive when needed:

```javascript
const createInterface = function (Lib, CONFIG, ERRORS) { // eslint-disable-line no-unused-vars
```

### Uniform Factory Signatures

When a module family (e.g. `parts/`) uses a **uniform factory signature** for consistency so the parent can call all parts identically, some parts will not consume every parameter. This is expected and correct. Do not change the signature to match only what is consumed today.

All parts use the signature `(Lib, CONFIG, ERRORS)`. If a part uses only `Lib`, `eslint-disable-line` suppresses warnings for `CONFIG` and `ERRORS`. The directive is **optional**. Add it only when there is an unused parameter. Remove it when the part uses all parameters.

```javascript
const createInterface = function (Lib, CONFIG, ERRORS) { // eslint-disable-line no-unused-vars
```

Never use `void CONFIG;` or `void ERRORS;` as a workaround for this case.

### Public Data Field Naming

Use `snake_case` for every field in a public return shape and every key in a public options/params object. The rule applies regardless of the driver or SDK naming.

- Vendor wrappers normalize driver fields at the boundary: mysql's `affectedRows` becomes `affected_rows`, S3 metadata becomes `content_type`, SQS returns `message_id`.
- Input parameter keys follow the same rule (`keys_by_table`, not `keysByTable`).
- Driver `camelCase` (`matchedCount`, `deletedCount`) couples consumers to vendor naming and makes backends inconsistent. For the same reason, error strings must not use vendor wording.

---

## Function Parameter Conventions

Use this decision rule for every function signature:

| Situation | Pattern | Name |
|---|---|---|
| 4+ parameters, or any optional parameter, or parameters likely to grow | Single options object | `options` |
| 3 or fewer parameters, all required, all unlikely to change | Positional params | `param1, param2, param3` |

**Never use `args` as a parameter name.** Use `options` for named-property bundles and plain descriptive names for positional params.

7+ fields, use an options object:

```javascript
applyLimits: function (options) {

  // Read the named fields
  options.existing; options.limits.total_max; // etc.

}
```

2 required positional parameters:

```javascript
composeCookieName: function (cookie_prefix, tenant_id) { }
```

**Closed-over dependencies are never in the options object.** If a private helper function accesses `Lib`, `CONFIG`, or `store` from the enclosing closure, do not pass those as fields in the options bundle. Only pass the per-call data the function cannot otherwise reach.

Only pass per-call data that the function cannot reach from its enclosing closure:

```javascript
_Auth.scheduleBackgroundRefresh(instance, record, ttl_seconds, tenant_id);
```

---

## Multi-line Literals

Multi-line layouts keep `git diff` readable when fields are added later.

| Construct | Always multi-line | Single-line acceptable |
|---|---|---|
| **Return objects** | Yes - always multi-line | Never |
| **`package.json`** | Yes - always multi-line | Never |
| **YAML arrays** | Yes - `branches:\n  - main` | Never `branches: [main]` |
| **Nested JSON** | Yes when 2+ items or nested structure | Single-line OK only for `{}` and `[]` |
| **JS object literals in assignments** | Multi-line preferred when fields might grow | Single-line OK if short and stable |

---

## Return Objects

Return statements with objects must always be multi-line. This applies to success returns, error returns, and any `return { ... }` pattern.

```javascript
return {
  success: false,
  items: [],
  count: 0,
  error: { type: 'QUERY_ERROR', message: error.message }
};
```

---

## Control Flow

| Rule | Applies to |
|---|---|
| **Block statements always** | All `if` statements use `{}` braces - no inline `if (cond) doStuff();` |
| **Explicit returns** | Always use the `return` keyword - no implicit returns from arrow functions where return value matters |

---

## Data Output

| Rule | Example |
|---|---|
| **Snake case for output JSON** | `user_agent`, `ip_address`, `created_at` (never `userAgent`) |
| **Named undefined params** | `/* id */ undefined, // ID not yet assigned` when passing positional `undefined` |

---

## Error Handling Disposal

Three categories, three disposal mechanisms. Never mix them. Full rule with rationale and worked examples: [`error-handling.md`](error-handling.md).

---

## Performance Logging

`performanceAuditLog` measures the duration of a unit of work. It has two permitted uses. Use it for all **external service operations** (database, cloud API, HTTP, queue). For **significant in-process work**, use it when the duration is useful. Examples are batch analysis over large datasets, heavy transformations, and algorithm phases.

```javascript
const start_ms = Lib.Utils.getUnixTimeInMilliSeconds();
const response = await cloud_client.send(command);
Lib.Debug.performanceAuditLog('End', 'ServiceName Operation - ' + identifier, start_ms);
```

**Rules:**

- **Built-in instrumentation is part of every driver's contract.** The service-boundary driver helpers (`nosql-*`, `sql-*`, `queue-*`, `storage-*`, `http`) log every roundtrip and every client/connection initialization themselves. This is an architecture assumption stated once, here: callers rely on it, and individual module docs do not restate it
- **The layer that owns the work logs each interval exactly once.** Do not instrument work that a called module performs. That module already logs it. A second audit line around a driver call repeats the interval plus ~1 ms of in-process work. Store adapters and composite/parent modules therefore usually have zero calls. Log only their **own** substantial in-process work, such as a merge, analysis pass, or large transformation. Name the routine after that work, not a delegated call. The sequence of driver lines shows a multi-roundtrip composite operation. Do not add a wrapper line to sum them.
- Use `Lib.Debug.performanceAuditLog(action, routine, reference_time)`. It calculates `elapsed_ms` and includes memory usage. The signature takes **exactly three arguments**. There is no fourth.
- **One call per operation, after it completes, with `action: 'End'`.** Do not emit `'Start'`/`'End'` pairs. The reference time already carries the start. A second line adds no useful information.
- **`reference_time` is the operation's own start time.** Capture a local `start_ms` at operation entry with `Lib.Utils.getUnixTimeInMilliSeconds()`. Then `elapsed_ms` reports the operation's duration. **Never pass `instance['time_ms']`.** This timestamp stays at the request start throughout the request. It would make `elapsed_ms` report request age instead of operation duration. Use `helper-instance` (`Instance.getAge`) for request-level timing, not the audit line.
- Log the performance of client/SDK initialization in the same shape. Import and connection time matter. Capture `init_start_ms` before import and connection. Emit one `'End'` call after both. Do not create the timestamp on the same line as the call. `elapsed_ms` would always be ~0.
- Error logs must include performance data - duration on failure helps diagnose timeouts

---

## JSDoc Style

Every exported function carries a JSDoc block. Document the action, then the parameters, then the return shape.

### JSDoc Block Conventions

- Open with a one-sentence summary stating the action the function performs
- Optional second paragraph for non-obvious behavior, examples, or syntax notes
- `@param` lines list every parameter in signature order with type and one-line purpose
- `@return` (singular, not `@returns`) describes the return shape. For object returns, list the keys inline, not as separate `* @return` sub-fields.

### Body Indentation

Start each JSDoc line (description, `@param`, `@return`, notes, and the closing `*****/`) in the column of the `/*` delimiter. Use relative indentation, not an absolute column. A block at column 0 has all content at column 0. A block nested in an object literal at column 4 has all content at column 4. Leave continuation lines as they are. These are lines in multi-line descriptions that align for readability beyond `/*` col + 4. This matches every reference module (`money.js`, `utils.js`, `debug.js`).

### Nested Object Params and Returns

Use JSDoc dot-notation - one `@param` or `@return` line per nested field. Never use custom `* @param` sub-indentation.

```javascript
/********************************************************************
Validate every key in the options map.

@param {Object} [options] - Map of option names to their rule definitions
@param {Set} options[key].error - Error object for this key
@param {Boolean} [options[key].not_null] - (Optional) Reject null values

@return {Object} - Result data object
@return {String} .name - Name of the item
@return {String[]} .tags - List of associated tags
*********************************************************************/
```

In an indented context, the `/*` and all JSDoc content share the same column. A method inside an object literal is one example:

```javascript
  const Interface = {

    /********************************************************************
    Return the current value.

    @return {String} - The current value
    *********************************************************************/
    getValue: function () {

      // Return the stored value
      return this.value;

    }

  };
```

---

## Comment Style

Write comments as a teammate would explain the line, not as marketing or reference-manual prose.

### Voice and Tone

- **Prescriptive voice:** "Run the query", "Return a service error if the driver call failed", "Build pool on first call"
- **One idea per comment.** Split multi-idea sentences into separate lines or remove the redundant half
- **State the reason** when the code does not make it clear. Skip the comment when the code already states the reason.
- **No vendor-specific examples** in framework-level docs. Use vendor names only in parenthetical clarifications, such as `Serverless function (Lambda, Cloud Function)`.
- **No migration breadcrumbs**, no "legacy" labels, no references to previous codebases - that context belongs in `__dev__/notes/migration-log.md`

### Inline Step Comments Inside Functions

- Every logical block within a function gets a single-line comment explaining what the next 2-5 lines do
- The first logical block after the opening `{` starts with a one-line step comment (`// Build pool on first call`, `// Start performance timeline`, ...)
- Every subsequent block separated by a blank line also gets a one-line comment
- Comments describe **intent**, not syntax: prefer `// Pick the first column of the row` over `// Get keys[0]`
- Inside `try`/`catch`, the `catch` block's first comment explains the **fallback behavior**, not that the try failed
- **No exceptions for short functions.** Even a single-block function with one `await` and one `if` still gets its opening step comment
- Use plain, direct language in comments: `// Return a service error if the driver call failed` not `// Bubble up the error`
- **A loop body is not one block.** The comment above the loop states what the iteration accomplishes. Once the body carries more than two operations, each distinct operation inside it gets its own step comment, separated by a blank line. A body of one or two tight operations stays dense under the loop's own comment. The same holds for the body of an `if`
- **Every `if`, loop, `switch` and `try` starts its own block.** Give it a step comment that states what it decides and what it does. Start a new commented block at the statement after its closing brace.
- **The guard after a call is its own block.** A call and the check of its result are two steps. Put the call under its own comment. Add a blank line. Put the `if` under its own comment (`// Return a service error if the driver call failed`).
- **Every `return` has a step comment directly above it**, in every function, not only I/O functions: bare returns, envelope returns, `return null;` and final returns alike. A `return` inside an `if` body of one or two statements is covered by the `if`'s comment
- **Every statement that opens a block after a blank line gets a comment**, including `const start_ms = ...` timing captures, `performanceAuditLog` calls and the first `Lib.Debug.debug` call in a `catch`
- **A callback is a function, and its body follows each rule.** A function that is passed to `map`, `forEach`, `then` or a hook starts with its own step comment, also when its body is one statement. An arrow function with an expression body has no block and needs no comment
- **Each `else if` has its own step comment as the first line of its body.** The lint style puts `} else if (...) {` on one line, so the comment cannot be above it. A plain `else` with a body of one or two statements is covered by the comment of the `if`
- **Each `break` of a `case` has a step comment directly above it.** The `break` counts as a statement of the case body
- **A directive comment for ESLint is not a step comment.** Put the step comment above the directive

A block that skips its comment because it is "obvious" is the drift these rules catch:

```javascript
const result = await store.deleteExpired(instance);
if (result.success === false) {
  return {
    success: false,
    deleted_count: 0,
    error: ERRORS.SERVICE_UNAVAILABLE
  };
}

return {
  success: true,
  deleted_count: result.deleted_count,
  error: null
};
```

The same body with each step commented:

```javascript
// Delete expired rows in the store
const result = await store.deleteExpired(instance);

// Return a service error if the store call failed
if (result.success === false) {
  return {
    success: false,
    deleted_count: 0,
    error: ERRORS.SERVICE_UNAVAILABLE
  };
}

// Report how many rows were deleted
return {
  success: true,
  deleted_count: result.deleted_count,
  error: null
};
```

The loop's own comment covers the sweep. Each operation inside the loop has its own comment:

```javascript
// Count and remove all handlers
let count = 0;
const ids = Object.keys(state.handlers);

for (let i = 0; i < ids.length; i++) {

  // Read the id of this handler
  const id = ids[i];

  // Clear any pending timer for this handler
  if (state.handlers[id].timeout_id) {
    clearTimeout(state.handlers[id].timeout_id);
  }

  // Remove the handler from the registry
  delete state.handlers[id];

  // Count the removal
  count += 1;
}
```

Collapsing those three operations into an uncommented body is the drift this rule catches. The outer comment reads as though it covers them, so the body escapes review even though it is the part doing the work.

Every block has a step comment, even a short function:

```javascript
removeItem: async function (instance, id) {

  // Delete the row by primary key
  const result = await Lib.DB.write(
    instance,
    'DELETE FROM items WHERE id = ?',
    [id]
  );

  // Return a service error if the driver call failed
  if (result.success === false) {
    Lib.Debug.debug('removeItem failed', { ... });
    return { success: false, error: ERRORS.SERVICE_UNAVAILABLE };
  }

  // Report success
  return { success: true, error: null };

},
```

#### Mandatory Step-Comment Set for I/O Functions

Every public function that performs I/O (database, network, file, queue, external SDK) has a minimum set of step comments. Add a step comment to each of the following blocks that the function contains:

1. **Validate step.** The call into the validators singleton
2. **Init step.** The lazy-init or ensure call (`initIfNot`, `ensureAdapter`, pool build)
3. **Each driver or delegate call.** Every line that crosses into a vendor library or another module
4. **Every success return.** Each `return { success: true, ... }` block
5. **Every error return.** Each `return { success: false, ... }` block, including the catch-block return
6. **Every early-return branch.** Idempotency short-circuits, not-found paths, no-op guards

This set is the audit minimum. Blocks outside the list still follow the rule for every logical block. The set lets a reviewer or gate verify coverage mechanically. Locate the six block kinds. Confirm that each starts with a comment. The gate in the build and audit workflows checks this set and every rule above (see the [workflow archetypes](../../ai/workflow-archetypes.md)). The worked function body in the [factory skeleton](module-structure#helper-module-pattern-factory) shows how.

#### Mechanical Check

[Code Readability](../../principles/code-readability.md#mechanical-enforcement) requires a step-comment checker in every language's lint command. The JavaScript checker is the rule `superloom/step-comments` of the shared ESLint configuration. It runs in `npm run lint` of each module. Each finding has one of these message ids:

| Message id | The finding |
|---|---|
| `firstBlock` | The first statement of a function has no comment above it |
| `block` | A statement after a blank line, or the first statement of a long body, has no comment above it |
| `control` | An `if`, a loop, a `switch` or a `try` has no comment above it |
| `afterControl` | The statement after one of those has no comment above it |
| `returnStep` | A `return` has no comment above it |
| `catchStep` | The first statement of a `catch` body has no comment above it |
| `elseIfStep` | The first statement of an `else if` body has no comment above it |
| `breakStep` | A `break` of a `case` has no comment above it |
| `headerBlank` | The body of a declared or assigned function does not start with a blank line |

"Above" means the line directly above the statement. A short body has one or two statements. Under an `if`, a plain `else`, a loop, a `try` or a `case`, the comment of the statement that holds a short body covers it. A control statement inside such a body still needs its own comment.

The rule proves that a comment is there. It does not judge what the comment says: the build and audit workflows keep that judgment. The rule is an error.

How the rule reads the code:

- A step comment is on a line of its own, directly above its statement. A comment at the end of the line above is not a step comment.
- Braces alone hold no body. The rule reads the statements of a bare block, and of a `case` with braces, as statements of the body around it.
- A comment on the line of the opening brace of a function is not a line of the body.
- A label does not change its statement. A loop with a label is a loop, and its comment is above the label.

The preset leaves out the folder `_test/` at the root of a repository. An application repository can have other test folders, for example `e2e/`. It turns the two rules of the plugin off for these folders in its `eslint.config.js`. Each other rule stays on.

### Adapter and Driver Lazy-Load Pattern

- Third-party drivers, SDKs, and native clients are cached at module scope via a private helper named `ensureAdapter()`
- The first call to any function that needs the external library calls `ensureAdapter()` first
- Use `ensureAdapter` for every multi-instance module that wraps a vendor library (MySQL, Postgres, MongoDB, AWS SDK, ...). Do not invent a new name per module.

---

## Spelling and Prose Quality

These rules apply to **every file** an AI or a human writes. They cover `.js` comments and strings, `.md` documentation, and `package.json` descriptions. They also cover `README.md`, `ROBOTS.md`, workflow files, and commit messages.

| Rule | Correct | Incorrect |
|---|---|---|
| American English (z not s) | `initialize`, `standardize`, `optimize`, `organize`, `centralize`, `authorize`, `specialize`, `catalog` | `initialise`, `standardise`, `optimise`, `organise`, `centralise`, `authorise`, `specialise`, `catalogue` |
| American English (or not our) | `behavior`, `color`, `favor` | `behaviour`, `colour`, `favour` |
| American English (ize not ise) | `optimization`, `organization` | `optimisation`, `organisation` |
| American English (license) | `license` | `licence` |
| No em-dashes | `- description` or `word - word` in all files | `word — word` (Unicode U+2014) in any file type |
| No Unicode arrows in code files | `->` in `.js` comments and strings | `→` is forbidden in `.js` files. `→` IS allowed in `.md` documentation (reduces tokens, improves clarity) |
| No em-dash as list-item separator | `**Term.** Explanation sentence.` | `**Term** — explanation` |

---

## Dependencies

| Rule | Detail |
|---|---|
| **Minimize external deps** | Use built-in Node.js APIs. Add external libraries only when no built-in covers the need. |
| **Wrap all libraries** | All external libraries are wrapped in helper modules. No direct imports in business logic |
| **Reuse `Lib.Utils`** | Before writing a utility (type check, validation, sanitization), check if `Lib.Utils` already provides it |
| **Pin to verified latest** | Verify the current latest version with Context7 MCP and `npm view <pkg> version` before locking a range |
| **Declare `engines.node`** | Every module's `package.json` declares the minimum Node.js version it supports |
| **No `keywords` field** | Omit `keywords` from `package.json` entirely |

Full publishing pipeline: [`publishing.md`](publishing.md). Peer dependency strategy: [`dependencies.md`](dependencies.md).

---

## NPM Aliases in import and Error Prefixes

### NPM Package Aliases

All internal cross-module references use **npm aliases** in `package.json` so source code stays free of the `@superloomdev/` scope. This applies to **both** `_test/package.json` dependencies and the main `package.json` `peerDependencies`.

**Alias derivation rule.** Take the full package short-name and strip only two things:

1. The leading `js-` (the language is obvious - everything in this project is JavaScript).
2. The platform qualifier `server-` or `client-` that follows it (the directory category name (`helper-modules-server`, `helper-modules-client`) already makes the platform obvious).

Everything else stays in the alias - family segments (`sql-`, `nosql-`), cloud-vendor segments (`aws-`), and adapter parents (`auth-store-`, `verify-store-`, `logger-store-`). These segments carry real information and would create collisions or ambiguity if dropped. Module nomenclature itself lives in [`module-classes.md`](module-classes.md).

| Full package name | Alias |
|---|---|
| `js-helper-utils` | `helper-utils` |
| `js-server-helper-sql-sqlite` | `helper-sql-sqlite` |
| `js-server-helper-nosql-aws-dynamodb` | `helper-nosql-aws-dynamodb` |
| `js-server-helper-storage-aws-s3` | `helper-storage-aws-s3` |
| `js-server-helper-auth-store-postgres` | `helper-auth-store-postgres` |
| `js-server-helper-crypto` | `helper-crypto` |
| `js-client-helper-crypto` | `helper-crypto` (same alias) |

Server and client variants of the same module share **one alias** - `package.json` decides which version installs and the calling code never branches on platform.

```json
{
  "peerDependencies": {
    "helper-utils": "npm:@superloomdev/js-helper-utils@^1.0.0",
    "helper-sql-sqlite": "npm:@superloomdev/js-server-helper-sql-sqlite@^1.0.0",
    "helper-crypto": "npm:@superloomdev/js-server-helper-crypto@^1.0.0"
  }
}
```

```javascript
import UtilsFactory from 'helper-utils';
import sqlSqlite from 'helper-sql-sqlite';
import crypto from 'helper-crypto';

Lib.Utils = UtilsFactory();
Lib.SQLite = sqlSqlite(Lib, config);
Lib.Crypto = crypto(Lib, config);
```

### Error Message Prefixes

Error messages start with the **same short name** used in the alias, in square brackets. The derivation rule is identical - strip `js-` and the `server-`/`client-` qualifier, keep every other segment.

```javascript
throw new Error('[helper-money] CONFIG.DEFAULT_CURRENCY_CODE is not a known currency');
throw new TypeError('[helper-auth] verifySession requires options.tenant_id');
throw new Error('[helper-nosql-aws-dynamodb] table_name is required');
```

---

## AWS and Cloud SDK Modules

When writing helper modules that wrap AWS or other cloud SDKs:

| Rule | Detail |
|---|---|
| **3-layer DRY** | Builder (pure, no I/O) → Command Executor (I/O) → Convenience (calls both). Convenience functions internally use `commandBuilder` + `commandExecutor`. Builders are also used by transaction functions |
| **Explicit credentials** | Always pass `KEY` and `SECRET` from CONFIG - never rely on the implicit credential chain inside module code. Loader injects credentials |
| **Descriptive SDK variable names** | Name imports after the service - `S3Client`, `DynamoDB`, `SQSClient` - never `lib`, `sdk`, or single letters |
| **`ensureAdapter()`** | Loads the vendor SDK on first call. Module-scoped, shared across instances because the adapter is stateless |
| **`initIfNot()`** | Builds the per-instance resource (pool, client, connection) on first call. Calls `ensureAdapter()` first |
| **Guard with `Lib.Utils.isNullOrUndefined`** | Both lazy-load helpers guard their cache check with this helper - never inline `if (x !== null) return` |
| **Pure config files** | Config files contain only defaults - no `process.env` reads. Environment values are injected by the test loader or project loader |
| **Reserved keywords** | Cloud services may have reserved words in query/expression languages. Always use aliasing (e.g., expression attribute names) to avoid conflicts with common field names like `name`, `status`, `data`, `type` |
| **Batch API limits** | Cloud APIs impose batch size limits. Handle large batches with recursive chunking - split, process sequentially, combine results |
| **Service-specific options** | Configure marshalling, serialization, and retry behavior appropriate to the cloud service (e.g., removing undefined values, retry config) |

Full module structure templates (Pattern 1 Singleton vs Pattern 2 Factory) live in [`module-structure.md`](module-structure) under "Helper Module Configuration Patterns".
