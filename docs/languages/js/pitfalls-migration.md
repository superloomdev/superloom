# Migration Pitfalls

> **Language:** JavaScript

Use this checklist when **migrating an existing helper module** to current standards. Use it also when CI fails on a newly migrated module. Each entry gives a problem and its fix.

## On This Page

- [Function Naming Issues](#function-naming-issues)
  - [Generic name doesn't distinguish multiple HTTP methods](#generic-name-doesn-t-distinguish-multiple-http-methods)
  - [Convenience function combines multiple operations](#convenience-function-combines-multiple-operations)
  - [HTTP method suffix used when only one method exists](#http-method-suffix-used-when-only-one-method-exists)
- [Module Naming Issues](#module-naming-issues)
  - [Inconsistent naming across similar services](#inconsistent-naming-across-similar-services)
  - [Vendor placement wrong](#vendor-placement-wrong)
- [Module Structure Issues](#module-structure-issues)
  - [Private functions defined before public functions](#private-functions-defined-before-public-functions)
  - [Formatting drift after a refactor pass](#formatting-drift-after-a-refactor-pass)
  - [Verification scoped to the fix list instead of the class skeleton](#verification-scoped-to-the-fix-list-instead-of-the-class-skeleton)
  - [Step-comment drift on fresh module creation](#step-comment-drift-on-fresh-module-creation)
  - [Patching when complete rewrite is needed](#patching-when-complete-rewrite-is-needed)
  - [Orphaned root artifacts carried over during repo extraction](#orphaned-root-artifacts-carried-over-during-repo-extraction)
  - [Module not added to CI/CD workflow](#module-not-added-to-ci-cd-workflow)
  - [Missing test loader file](#missing-test-loader-file)
- [Version Management Issues](#version-management-issues)
  - [Wrong version for migrated modules](#wrong-version-for-migrated-modules)
- [CI/CD Detection Issues](#ci-cd-detection-issues)
  - [Regex pattern doesn't match module directory](#regex-pattern-doesn-t-match-module-directory)
- [Documentation Synchronization Issues](#documentation-synchronization-issues)
  - [Function rename not propagated everywhere](#function-rename-not-propagated-everywhere)
- [Testing Issues](#testing-issues)
  - [Service-dependent tests fail without credentials](#service-dependent-tests-fail-without-credentials)
- [Cross-Reference Issues](#cross-reference-issues)
  - [Old terminology remains after migration](#old-terminology-remains-after-migration)
- [Signature Drift Issues](#signature-drift-issues)
  - [Underscore-prefixed createInterface slots instead of canonical names](#underscore-prefixed-createinterface-slots-instead-of-canonical-names)
  - [JSDoc blocks left at old indentation after nesting-depth change](#jsdoc-blocks-left-at-old-indentation-after-nesting-depth-change)
- [Performance Logging Issues](#performance-logging-issues)
  - [`performanceAuditLog` reference_time is a constant, not the operation start](#performanceauditlog-reference-time-is-a-constant-not-the-operation-start)
  - [Duplicate audit lines from layered performance logging](#duplicate-audit-lines-from-layered-performance-logging)
- [Audit Tooling Issues](#audit-tooling-issues)
  - [Broken regex pattern reported a clean pass that hid stale references](#broken-regex-pattern-reported-a-clean-pass-that-hid-stale-references)
- [ESM Migration Issues](#esm-migration-issues)
  - [`scripts/` files left as CJS inside a `"type": "module"` package throw at startup](#scripts-files-left-as-cjs-inside-a-type-module-package-throw-at-startup)
  - [CJS import of an ESM package returns a module namespace object, not the default export](#cjs-import-of-an-esm-package-returns-a-module-namespace-object-not-the-default-export)
- [Generated Artifact Issues](#generated-artifact-issues)
  - [Generated profile retains stale values completed from a defective base artifact](#generated-profile-retains-stale-values-completed-from-a-defective-base-artifact)
- [Prevention Checklist](#prevention-checklist)
- [Further Reading](#further-reading)

---
## Function Naming Issues

The full verb catalog, return shapes, confusable pairs, and banned verbs are settled in [`function-naming.md`](function-naming.md). The pitfalls below cover the specific failure modes that motivated those rules.

### Generic name doesn't distinguish multiple HTTP methods

**Symptom:** `generateUploadUrl()` exists but the API has both PUT and POST upload variants.

**Fix:** Apply the Multi-HTTP-Method Pattern. Use HTTP method suffixes when 2+ functions share a goal but use different methods:

| Functions | Naming |
|---|---|
| Multiple HTTP methods for same goal | `generateUploadUrlPut()`, `generateUploadUrlPost()` |
| Single method | `createUser()`, `deleteFile()` (no suffix) |

### Convenience function combines multiple operations

**Symptom:** `generateUrls()` returns both upload and download URLs.

**Fix:** Split into separate functions. Call `generateUploadUrlPut()` and `generateDownloadUrlGet()` separately. Two specific functions beat one generic wrapper.

### HTTP method suffix used when only one method exists

**Symptom:** `createUserPost()` even though only POST is supported.

**Fix:** Apply the suffix pattern only when multiple HTTP methods exist for the same goal. Single-method functions stay plain.

---

## Module Naming Issues

### Inconsistent naming across similar services

**Symptom:** `js-server-helper-mysql` and `js-server-helper-aws-dynamodb` do not follow the same pattern.

**Fix:** Use category-based naming. See [`code-formatting.md`](code-formatting.md#module-naming) for the full table:

| Category | Prefix | Example |
|---|---|---|
| Relational databases | `sql-` | `js-server-helper-sql-mysql` |
| NoSQL databases | `nosql-` | `js-server-helper-nosql-mongodb` |
| AWS NoSQL | `nosql-aws-` | `js-server-helper-nosql-aws-dynamodb` |
| AWS object storage | `storage-aws-` | `js-server-helper-storage-aws-s3` |

### Vendor placement wrong

**Symptom:** `aws-sql-mysql` instead of `sql-mysql`.

**Fix:** Vendor name is an **infix** for cloud-specific services, not a prefix.

| Module type | Pattern | Example |
|---|---|---|
| Generic services | `[category]-[service]` | `sql-mysql`, `nosql-mongodb` |
| Cloud-specific services | `[category]-[vendor]-[service]` | `nosql-aws-dynamodb`, `storage-aws-s3` |

---

## Module Structure Issues

### Private functions defined before public functions

**Symptom:** Helper module follows factory pattern but `_ModuleName` (private) appears before `ModuleName` (public) inside `createInterface`.

**Root cause:** Misunderstanding the createInterface pattern.

**Fix:** Public functions come **first**, private functions come **after** within `createInterface`. Public functions reference private via `_ModuleName.functionName()`. Both share the same closure scope (`Lib`, `CONFIG`, `state`).

See [`module-structure.md`](module-structure#helper-module-pattern-factory) for the canonical structure.

### Formatting drift after a refactor pass

**Symptom:** After a rename, block restructure, or function move, the file has correct logic but incorrect formatting. Inline step comments are missing, stale, or still name old terms. The vertical spacing around changed blocks is incorrect.

**Root cause:** The edit tools apply changes surgically, one block at a time. Each edit focuses on the structural change. Comment coverage of new/moved blocks, spacing around modified sections, and stale wording in nearby comments are not re-evaluated during the logic pass. They only surface on a dedicated formatting read.

**Fix:** Any refactor that touches 3+ functions or renames variables/parameters requires a mandatory two-pass check before the task is complete:

- **Pass 1 (Logic):** Make all structural changes. Run `npm run lint`.
- **Pass 2 (Formatting):** Re-read the full file top-to-bottom. Verify for every function and section:
  - (a) Step comment on every logical block
  - (b) Correct 3/2/1 vertical spacing
  - (c) No stale comment text referencing old names
  - (d) Consistent banner widths
  - (e) **No single-line `return { ... }` objects.** All object returns must be multi-line (see [Return Objects](code-formatting.md#return-objects))
  - (f) **Private helpers in `_Name` enclosure.** Do not use bare `Name.method = function(...)` assignments. All private helpers live inside `const _Name = { ... }`. See [Private Functions Enclosure](code-formatting.md#private-functions-enclosure).
  - (g) **`};` combined with END banner.** No standalone `};` line before `///...END...///` banners (see [Section Closing Banners](code-formatting.md#section-closing-banners))
  - Run `npm run lint` again.

### Verification scoped to the fix list instead of the class skeleton

**Symptom:** A module passes unification but still differs from the standard structure. The fix list is complete, lint and tests pass, and the sweeps are clean. A loader can still lack step comments. A validators loader can take `(Lib)` instead of `(Lib, ERRORS)`. An adapter can use inline `ERRORS` and config validation instead of companion files. The `http-gateway` loader shipped without step comments. Every check verified the fix list, which did not say "add step comments". The audit that produced it predated the check.

**Cause:** The verification pass checked whether all fixes on the list were done. It did not check whether the file matched the canonical skeleton. An audit captures one point in time. The skeleton in [`module-structure.md`](module-structure) is the current standard. Repeating a list-scoped check never finds gaps the audit missed.

**Fix:** Include a **skeleton conformance diff** in the final verification pass. Open the matching class section of `module-structure.md` beside the module's entry file. For Class A/B, use the factory skeleton. For Class F, use Storage Adapter Skeleton or Adapter Skeleton. Compare the structure element by element. The comparison covers info banner shape, loader statement groups and step comments, companion-file wiring, `createInterface` slots, section banners, and function bodies. The worked body sets the standard for comment density. Check structural conformance separately from the fix list, lint, and sweeps. None of those three catches a missing step comment.

### Step-comment drift on fresh module creation

**Symptom:** A new module passes lint, tests, sweeps, and the skeleton conformance diff. Its function bodies have almost no step comments, which violates [Inline Step Comments Inside Functions](code-formatting.md#comment-style). Writing the missing comments can expose logic bugs. A block whose intent is hard to state honestly often does the wrong thing.

**Cause:** The rule existed but no gate measured function bodies. The skeleton conformance diff covered only loader statement groups and their comments. Skeleton function bodies were stubs and offered no baseline. Lint and tests do not check comments. A migration inherits comment density from the version that a human refined, but a new module has no prior version. Rules read during re-grounding can disappear at summarization checkpoints in long sessions. Enforce these properties at check time, not generation time.

**Fix:** Three enforcement layers, each generic across module classes and shapes:

- The [Mandatory Step-Comment Set for I/O Functions](code-formatting.md#comment-style) enumerates the block kinds a gate can check mechanically.
- The factory skeleton in [`module-structure.md`](module-structure#helper-module-pattern-factory) carries a worked function body whose step comments are normative, so the skeleton conformance diff covers bodies, not just loaders.
- The build and audit workflow archetypes ([`workflow-archetypes.md`](../../ai/workflow-archetypes.md)) include a step-comment conformance gate in their verify phases, so every recompiled workflow inherits the check.

This came up while creating a NoSQL admin module. The comment pass also found a created-vs-skipped classification bug that a weak disjunction assertion had masked. See the exact-value assertion rule in [`testing.md`](../../principles/testing.md).

### Patching when complete rewrite is needed

**Symptom:** Trying to use targeted edits to transform a singleton-pattern module into a factory-pattern module.

**Root cause:** The structural changes are too extensive for incremental edits.

**Fix:** When module architecture changes completely:

- Delete the old file and write a new one from scratch
- Use the [reference implementations](module-structure#reference-implementations) as a template
- Copy the structure exactly, then adapt the content
- Do not try to preserve the old code structure when the pattern changes

### Orphaned root artifacts carried over during repo extraction

**Symptom:** The modules repository root has a `package.json`, a `package-lock.json`, and a `node_modules/` directory. The manifest declares a root `lint` script without a matching root `eslint.config.js`. The script has been broken since the initial commit.

**Root cause:** During a repo extraction or restructure, the generic "every repo gets a root package.json" habit was applied instead of the framework's layout. Nothing consumed it: CI lints per module with `working-directory` set, and every module carries its own `package.json` and `eslint.config.js`. No audit dimension checked the repository root, so the orphan survived undetected.

**Fix:** The modules repository root has no `package.json`, lockfile, or `node_modules/`. Modules are self-contained. Repo-wide tooling belongs in CI job definitions, not a root package. After an extraction or restructure, compare the new root with the root-content rule in [`org-structure.md`](../../dev/org-structure.md). Delete anything the rule does not name.

### Module not added to CI/CD workflow

**Symptom:** New or renamed module completely missing from `ci-publish-helper-modules.yml`.

**Root cause:** Forgetting to add test and publish jobs after module creation.

**Fix:** Verify CI/CD coverage on every migration:

```bash
# Replace <module-suffix> with your suffix (e.g., nosql-mongodb)
grep "MODULE: js-server-helper-<module-suffix>" .github/workflows/ci-publish-helper-modules.yml
grep "test-<module-suffix>:" .github/workflows/ci-publish-helper-modules.yml
grep "publish-<module-suffix>:" .github/workflows/ci-publish-helper-modules.yml
```

Each new service-dependent module needs **both** a `test-*` and a `publish-*` job. Copy the structure from a similar existing module and update all paths, job names, service containers, and conditions.

### Missing test loader file

**Symptom:** Tests have no `loader.js` and require manual `Lib` setup in every test file.

**Root cause:** Forgetting that all service-dependent and DI-using modules need a test loader.

**Fix:** Every helper module that uses dependency injection needs `_test/loader.js`. The loader is the **only** file allowed to read `process.env`.

```javascript
export default function loader () {
  // Step 1: Load config from environment (process.env ONLY here)
  const Config = { /* ... */ };
  const config_module = { /* ... */ };

  // Step 2: Load peer dependencies
  const Utils = (await import('@your-org/js-helper-utils')).default();
  const Debug = (await import('@your-org/js-helper-debug')).default(Lib, config_debug);
  const Instance = (await import('@your-org/js-server-helper-instance')).default;

  // Step 3: Create module instance - import by `_test/package.json` alias,
  // not relative source path. Aliases keep loader code identical between
  // local-source and published-package contexts.
  const Module = (await import('helper-[module-name]')).default({ Utils, Debug, Instance }, config_module);

  // Step 4: Return Lib container and Config
  return { Lib: { Utils, Debug, Instance, Module }, Config };
}
```

---

## Version Management Issues

### Wrong version for migrated modules

**Symptom:** Publishing a migrated module as `2.0.0` instead of `1.0.0`.

**Fix:** Start all migrated modules at `1.0.0`. Use `git reset --hard <base-commit>` for clean migration history if needed. Only **existing already-published** modules use semantic versioning for breaking changes.

---

## CI/CD Detection Issues

### Regex pattern doesn't match module directory

**Symptom:** Pattern `src/helper-modules-\w+/js-[\w-]+` misses `helper-modules-server`.

**Root cause:** `\w+` only matches word characters - not hyphens.

**Fix:** Use a hyphen-inclusive pattern:

```bash
# Correct pattern - includes hyphens in directory names
src/helper-modules-[\w-]+/js-[\w-]+

# Test it
echo "path" | grep -oP 'src/helper-modules-[\w-]+/js-[\w-]+'
```

---

## Documentation Synchronization Issues

### Function rename not propagated everywhere

**Symptom:** Function name updated in main file but not in tests, docs, or CI workflow.

**Fix:** Update **all** affected files in the same change (atomic update):

| File | What to update |
|---|---|
| Main module file | Function definitions |
| JSDoc comments | Function descriptions |
| `README.md` | API table and usage examples |
| `ROBOTS.md` | Function list |
| `_test/test.js` | All function calls |
| Migration log (`__dev__/notes/migration-log.md`) | Before/after mapping |
| `.github/workflows/ci-publish-helper-modules.yml` | Module references |

---

## Testing Issues

### Service-dependent tests fail without credentials

**Symptom:** Tests expect AWS credentials but the CI environment has none.

**Fix:** Design tests for both local Docker emulators and real cloud services. The same test code runs both - only the configuration differs:

- **Emulated:** dummy credentials, `[SERVICE]_ENDPOINT` set to `http://localhost:NNNN`
- **Integration:** real credentials, no endpoint override

Mock `Utils` and `Debug` only when truly needed. Prefer the test loader with real injected dependencies for fidelity. Test error handling alongside successful operations.

---

## Cross-Reference Issues

### Old terminology remains after migration

**Symptom:** Old function names still referenced in documentation after a rename.

**Fix:** Verify cross-reference integrity using `git grep` (which respects `.gitignore` and skips `__dev__/`):

```bash
# Search tracked files for old terminology
git grep "[old-term]"

# Target specific paths
git grep "[old-term]" -- 'docs/**' 'AGENTS.md' '.devin/**' 'src/**/*.md'

# Fix all matches in the same change (atomic update)
```

When renaming an entire module, also check **other modules' README and ROBOTS** files for API comparison statements (`compatible with X module`) - those are the easiest to miss.

**Common cross-reference locations:**

- API comparison statements ("compatible with X module")
- Import / require examples in documentation
- CI/CD workflow examples
- Architecture pattern examples
- Loader pattern examples
- Function reference implementations

---

## Signature Drift Issues

### Underscore-prefixed createInterface slots instead of canonical names

**Symptom:** After a unification pass, `createInterface` reads `function (Lib, _CONFIG, _ERRORS, _Validators)`. The underscore prefix silences ESLint's `no-unused-vars` through `argsIgnorePattern: '^_'`. It breaks the grep-identical fixed-slots signature that [Module Structure](module-structure) mandates.

**Cause:** The module's `createInterface` does not use every fixed slot. ESLint flags unused trailing parameters. The agent uses the underscore escape that the lint config appears to allow, without checking the skeleton. Module Structure already said "Unused fixed slots are kept, not removed". Keep canonical names. Suppress the warning with `// eslint-disable-line no-unused-vars` on the `createInterface` line. Skeleton conformance greps checked step comments and companion wiring, but not parameter names. The gap was enforcement, not documentation.

**Fix:** Restore canonical names `(Lib, CONFIG, ERRORS, Validators)`, add `// eslint-disable-line no-unused-vars` on the signature line, and fix the JSDoc `@param` names to match. A grep for `createInterface = function \(.*_(CONFIG|ERRORS|Validators)` catches this violation.

**Lesson:** A lint suppression mechanism that is *permitted* by the ESLint config is not automatically *permitted* by the skeleton. When lint and skeleton appear to conflict, the skeleton doc decides - and it usually already has (search it before inventing a workaround).

### JSDoc blocks left at old indentation after nesting-depth change

**Symptom:** After a singleton-to-factory restructure, JSDoc `/***` blocks inside `createInterface` sit at 2 spaces. The function declarations they document sit at 4 spaces. One example was `js-server-helper-storage-aws-s3-url-signer` after unification. Lint passes. No gate catches the misalignment.

**Cause:** The restructure moves code one level deeper. The editor runs `eslint --fix` to correct indentation. ESLint's `indent` rule fixes **code only**, not comment indentation. Comments keep their old column. The sweeps check patterns. The skeleton diff checks element presence, not whitespace. The two-pass checklist did not name this checkpoint. None caught the problem.

**Fix:** Re-indent every comment block (JSDoc and single-line) to the exact column of the next non-comment line. Detect with: for each `/***` line, compare its leading-space count against the following declaration line - any mismatch is a violation.

**Lesson:** `eslint --fix` is not a full indentation authority - comments are outside its jurisdiction. Any pass that changes nesting depth (singleton-to-factory especially) must be followed by an explicit comment-indentation check. Never treat "lint 0" as proof the file is correctly indented.

---

## Performance Logging Issues

### `performanceAuditLog` reference_time is a constant, not the operation start

**Symptom:** `elapsed_ms` in audit logs grows across the request instead of reporting each operation's duration. A 5 ms queue send that runs 200 ms into the request logs `elapsed_ms: 200`. In the worst case, `Init-Start`/`Init-End` calls pass a fresh timestamp as `reference_time`. Then `elapsed_ms` is always ~0 and the line provides no useful timing.

**Cause:** The [Performance Logging](code-formatting.md#performance-logging) rules contradicted each other. The Phase 0 standards freeze added this rule: "one call per operation, `action: 'End'`, the reference time carries the start". That implies a local `start_ms` captured at operation entry. An old bullet said "prefer `instance['time_ms']` over `time_start`". The `helper-instance` module sets `instance['time_ms']` at request start and never updates it. That timestamp cannot give the start of an individual operation. The debug module's `docs/api.md` showed a canonical `'Start'`/`'End'` pair that passed `instance.time_ms` in both calls. Unification preserved the wrong reference time in six modules. No sweep, lint, or skeleton check examines `performanceAuditLog` arguments.

**Fix:** In every operation, capture `const start_ms = Lib.Utils.getUnixTimeInMilliSeconds();` at entry and pass it as the third argument to the single `performanceAuditLog('End', routine, start_ms)` call. For client/SDK initialization, capture `init_start_ms` before the import/connect work and emit one `'End'` call after it. Never pass `instance['time_ms']` and never pass a timestamp created on the same line as the call.

**Lesson:** If a standards freeze adds a rule to a section, check every existing bullet against it. A contradictory standard spreads the wrong rule to every module unified against it. Lint, tests, and structural sweeps do not catch a plausible but incorrect argument. Add a separate grep for rules about which value to pass.

### Duplicate audit lines from layered performance logging

**Symptom:** One logical operation emits stacked, near-identical `[AUDIT]` lines. A `DistinctQueue.enqueue()` on MongoDB logged three: `DistinctQueue enqueue` (composite module), `DistinctQueue mongodb writeRecord - [collection]` (store adapter), and `MongoDB writeRecord` (driver). The adapter and driver intervals differ by ~1 ms of in-process mapping - the middle line carries no information the other two do not.

**Cause:** The [Performance Logging](code-formatting.md#performance-logging) rule said "every external service operation must log performance". It did not name the owner. Unification treated the adapter's `writeRecord` as an external service operation. It added `performanceAuditLog` to every adapter method and the composite module's public functions. The driver already logs each roundtrip and client or connection initialization. Other store adapters (`logger-store-*`, `verify-store-*`, `auth-store-*`) and their parents do not log performance. The distinct-queue family logged the work at three layers.

**Fix:** The layer that performs the work logs each interval exactly once. Every driver (`nosql-*`, `sql-*`, `queue-*`, `storage-*`, `http`) logs roundtrips and client or connection initialization as part of its contract. Callers rely on this. Remove `performanceAuditLog` from non-driver sites that wrap delegated I/O. Remove the unused local `start_ms` captures. Non-drivers keep calls only to measure their **own** substantial in-process work, such as batch analysis or heavy transformation. The routine name describes the work. A sequence of driver lines gives the timeline for a composite operation with multiple roundtrips. Do not add a wrapper summary line.

**Lesson:** If a rule names an action but not its owner, multiple layers can apply it. This happened with "log performance". Define ownership, not a ban by location. `performanceAuditLog` can time in-process work too. Distinguish "your own work" from "delegated work" instead of allowing only certain module classes. Add a placement grep for ownership rules. Structural sweeps check how the call is written, not whether the measured interval belongs to the module.

---

## Audit Tooling Issues

### Broken regex pattern reported a clean pass that hid stale references

**Symptom:** A post-rename audit sweep for stale `setLock`/`releaseLock` references reported "(clean)" across the entire module. Five stale references were actually present in `cache.config.js` and `THOUGHTS.md`. The sweep used `git grep -nwE "\b(setLock|releaseLock)\b"`.

**Cause:** In POSIX Extended Regular Expressions (`-E`), `\b` is not a word-boundary escape - it matches a literal backspace character, not a zero-width word boundary. The pattern matched nothing in every file. The sweep script used `|| echo "(clean)"` as a fallback, so an empty result from a broken pattern was indistinguishable from a genuine zero-match. The agent trusted the empty output without first proving the pattern could match a known-bad string.

**Fix:** Use `[[:<:]]` and `[[:>:]]` for word boundaries in POSIX ERE. Or use `-P` (PCRE), where `\b` works as expected. Verify the pattern against a known match before trusting an empty result. Put a stale reference in a scratch file. Confirm the match. Delete the scratch file. Run the check on the real input. Governing protocol section 2.5 requires proof that each check fires before an empty result counts. Here the proof applies to the audit tool, not the code under audit.

**Lesson:** A broken regex and a genuine zero-match produce identical output. The `|| echo "(clean)"` fallback masks the difference. If a sweep reports zero findings, first prove the check could have found a violation. Match the pattern against known-bad input instead of relying on empty output.

---

## ESM Migration Issues

### `scripts/` files left as CJS inside a `"type": "module"` package throw at startup

**Symptom:** A module moves to ESM: `package.json` sets `"type": "module"` and the source files use `import`/`export`. But `scripts/generate.js` or `scripts/build-data.js` still uses CJS syntax. Running the script throws `ReferenceError: require is not defined` or `SyntaxError: Cannot use import statement outside a module` before any code executes.

**Cause:** `"type": "module"` in `package.json` applies to **every** `.js` file in the package, including `scripts/`. The parser treats a CJS script inside an ESM package as ESM and fails at the first CJS syntax. The conversion covered source and test files. It missed `scripts/` because the published tarball excludes it.

**Fix:** Convert every file in `scripts/` to ESM in the same change as the module conversion. Files in `scripts/` follow the package's module type. If conversion is not possible, for example for a third-party tool wrapper, rename the file to `.cjs`. Node then parses it as CJS despite the package-level `"type": "module"`.

### CJS import of an ESM package returns a module namespace object, not the default export

**Symptom:** A test loader wraps a peer dependency import in `try/catch` to handle optional dependencies. After migrating the peer dependency to ESM, the `try/catch` silently swallows a `TypeError` and the dependency is set to `null`. Tests pass against the `null` value (they skip the dependent tests) instead of failing loudly on the missing dependency.

**Cause:** The CJS import function of an ESM package returns a module namespace object, not the default export. Calling that object throws `TypeError: ... is not a function`. The loader catches the `TypeError` in `try/catch` and sets the dependency to `null`. It treats an incorrect call to an installed package as a missing package. The failure is silent because the `catch` block expects `MODULE_NOT_FOUND`, not `TypeError`.

**Fix:** Never wrap a required peer dependency import in `try/catch`. A missing dependency is a setup error and must fail loudly. In a CJS-to-ESM test loader migration, replace the CJS import function with `await import()`. Access `.default` for the default export. Verify that no import remains inside `try/catch`. A missing peer dependency must produce `ERR_MODULE_NOT_FOUND` at load time, not a silent `null`.

---

## Generated Artifact Issues

### Generated profile retains stale values completed from a defective base artifact

**Symptom:** A republished base template replaces step-based type sets with explicit `font_size` and `line_height_px`. Clean installs get the new base. A generated downstream profile such as Carbon still has the old step-based values for contract keys it copied from the base without explicit mappings. The browser renders a `caption02` token at 42px/60px instead of 14px/18px. This produces a 300px banner and a 762px page. Presence-only E2E tests pass because the text is present and the interaction works.

**Cause:** The generator filled unmapped contract keys by copying the base template values. The base was later republished with corrections, but the generated package was not regenerated. Its committed data files still have the old step-based shapes. A clean install fetches the corrected base and the stale generated package. Nothing detects the mismatch because the generated package does not record the source base version and shasum.

**Fix:** Generated packages record source provenance (base package version, base distribution shasum, generator schema revision) in their metadata. A generator check compares the installed base shasum against the registry shasum and refuses to write on mismatch. A generated-artifact test regenerates into a temporary directory and byte-compares every committed data file. After a same-version base republish, every downstream generated package is regenerated and republished at the same version, and every consumer lockfile is refreshed. Contract keys with no explicit semantic mapping use the documented completion table, not blind copies of old base values.

---

## Prevention Checklist

Before completing any migration:

- [ ] Function names use the [Multi-HTTP-Method Pattern](#function-naming-issues) when applicable
- [ ] Function names begin with a verb from the [function-naming.md](function-naming.md) catalog
- [ ] Every logical block within a function has a single-line comment explaining intent
- [ ] Module name follows the category-based strategy (`sql-`, `nosql-`, `nosql-aws-`, `storage-aws-`, `queue-aws-`)
- [ ] Vendor name is an infix for cloud-specific services (not a prefix)
- [ ] Version is `1.0.0` for new and migrated modules
- [ ] CI/CD detection regex includes hyphens (`[\w-]+`)
- [ ] All documentation files updated consistently
- [ ] Tests work in both emulated and integration tiers
- [ ] No old terminology remains in any tracked file (`git grep` is empty)
- [ ] Migration log entry added with complete before/after mapping (`__dev__/notes/migration-log.md`)
- [ ] **Module structure follows the createInterface pattern** (private AFTER public)
- [ ] **`_test/loader.js` exists** for all server helper modules and any DI-using module
- [ ] **Module added to CI/CD workflow** (both `test-*` and `publish-*` jobs for service-dependent modules)
- [ ] **CI/CD paths use the new module directory name**
- [ ] **Documentation cross-references use new module names**
- [ ] **`exports` map present and `"main"` removed** - every module uses `"type": "module"` with an `"exports"` map. The legacy `"main"` field is not used. See [Publishing](publishing.md#the-exports-map)
- [ ] **Two-pass check done after any refactor** touching 3+ functions or renaming variables. Check logic first. Then check step comments, 3/2/1 spacing, stale comment text, banner widths, and multi-line return objects. Check that private helpers are in `_Name`, `};` shares the END banner, and JSDoc indentation matches the declaration.
- [ ] **Comment indentation matches code** after any nesting-depth change. Align every JSDoc `/***` block and single-line comment with the next non-comment line. `eslint --fix` does NOT fix comment indentation. Check manually or use the leading-space comparison in [JSDoc blocks left at old indentation](#jsdoc-blocks-left-at-old-indentation-after-nesting-depth-change).
- [ ] **Every `performanceAuditLog` interval is logged once, by the owner of the work.** Drivers (`nosql-*`, `sql-*`, `queue-*`, `storage-*`, `http`) log their own roundtrips and client init as part of their contract. Non-drivers never log delegated I/O again. They log only their own substantial in-process work. See [Duplicate audit lines from layered performance logging](#duplicate-audit-lines-from-layered-performance-logging).
- [ ] **Skeleton conformance diff done.** Compare each element of the module's entry file with its class skeleton in `module-structure.md`. Check loader statement groups and step comments, companion-file wiring, `createInterface` slots, and banners. A fix list, lint, and sweeps do not replace the diff.
- [ ] **Every `performanceAuditLog` call passes a local `start_ms`** captured at operation entry as `reference_time`. Never pass `instance['time_ms']`, the request-start constant. Never create the timestamp on the same line as the call. See [Performance Logging Issues](#performance-logging-issues).
- [ ] **Step-comment conformance checked on every function body.** Each public I/O function carries the [Mandatory Step-Comment Set](code-formatting.md#comment-style): validate, init, driver calls, success returns, error returns, and early-return branches. This gate is separate from the skeleton conformance diff. Apply it to new modules as well as migrations. See [Step-comment drift on fresh module creation](#step-comment-drift-on-fresh-module-creation).
- [ ] **`eslint.config.js` is the canonical three-line re-export** of `@superloomdev/js-helper-eslint-config` - no per-module rule overrides, no standalone config. See [Shared ESLint Configuration](code-formatting.md#shared-eslint-configuration)
- [ ] **Grep patterns proven against a known-bad input** before trusting an empty result. Use `[[:<:]]`/`[[:>:]]` for word boundaries in POSIX ERE (`-E`), or `-P` (PCRE) with `\b`. A broken pattern and a genuine zero-match produce identical output. See [Broken regex pattern reported a clean pass](#broken-regex-pattern-reported-a-clean-pass-that-hid-stale-references).
- [ ] **Generated packages record base provenance** (version, shasum, schema revision) and a generator check refuses to write on installed/registry shasum mismatch. After a same-version base republish, regenerate every downstream generated package and refresh consumer lockfiles. See [Generated profile retains stale values](#generated-profile-retains-stale-values-completed-from-a-defective-base-artifact)

## Further Reading

- [Module Structure (JavaScript)](module-structure) - the factory pattern every helper module follows
- [Module Testing](module-testing.md) - testing tiers, badges, and CI/CD setup
- [Code Formatting](code-formatting.md) - naming, comments, and the conventions enforced by ESLint
