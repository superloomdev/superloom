# Conventions Registry

> **Language:** JavaScript

A lookup table of settled micro-conventions. One row per settled question, with the answer, evidence, and date settled. A module author scans it in under a minute before inventing a new answer to a solved problem.

## Component Tiers

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 1 | What tiers does the component library use? | Four tiers: `atom/`, `molecule/`, `composite/`, `provider/`. Atoms compose nothing. Molecules compose atoms only. Composites compose atoms, molecules, and other composites. Providers are context-only, render no visual output | `docs/languages/js/client/components.md` - Component Vocabulary |
| 2 | Where do providers register? | A provider has a roster row with `tier: provider`. It registers in the component registry like any other component. It renders no visual output and consumes no tokens. | `docs/languages/js/client/components.md` - Component Vocabulary |
| 3 | What is the exception model? | Roster flags: `deferred_gap`, `no_reference`, `web_only`, `requires_parent`, `superloom_decision`. For each flag, explain the reason in the row's `description`. An upstream export that the library does not build has an `excluded` entry under a named rule, not a row. | `docs/languages/js/client/components.md` - The Roster |

## Accessibility

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 4 | How are state and value semantics expressed? | Through `aria-*` props, never `accessibilityState` or `accessibilityValue`, which React Native Web does not forward to the DOM. `role` and `accessibilityLabel` are correct and are used directly (`accessibilityRole` only inside the Android TalkBack set) | `docs/languages/js/client/components.md` - Accessibility Contract |
| 5 | Where are aria-* props emitted? | Through the `a11y` translator module (`a11y.state()`, `a11y.value()`, `a11y.relation()`, `a11y.position()`). It is the only module in the package allowed to emit accessibility state/value/relation/position props | `component/a11y.js` |
| 6 | What about the deprecated no-op props on web? | `accessibilityHint`, `accessibilityElementsHidden`, `importantForAccessibility`, `accessibilityViewIsModal`, `AccessibilityInfo.announceForAccessibility`, `LayoutAnimation` are all no-ops on web. Use the `aria-*` equivalent instead | `docs/languages/js/client/components.md` - No-op props on web |

## Naming

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 7 | Carbon `Switch` vs React Native `Switch` | Carbon's becomes `ContentSwitcherItem`. React Native's on/off toggle concept becomes `Toggle` | Settled in the component library's own docs |
| 8 | Carbon `ProgressIndicator` vs `ProgressBar` | Carbon's multi-step stepper becomes `ProgressSteps`. The determinate bar becomes `ProgressBar` | Settled in the component library's own docs |
| 9 | Build a Superloom-owned composite identifier string, and read it back | `create[Thing]Id` / `parse[Thing]Id`. `parse` returns an **Object**, never a positional array | `auth.createAuthId`/`parseAuthId`, `contact-phone.createPhoneId`/`parsePhoneId` (D3) |
| 10 | Render **one logical value** into a different notation of that same value, and read it back | `format[Standard]` / `parse[Standard]`. **Always returns a String.** The output carries the same information as the input. Only the notation changes. If the inputs are several independent facts rather than one value plus render modifiers, this is not `format`. See row 20. | All 4 `format*` functions return String (D8b) |
| 11 | Decompose an external format that has no build direction | `disjoin[Thing]` | `utils.disjoinUrl`, `utils.disjoinPathname` (D3) |
| 12 | Verbs never to use for the above | `construct*`, `deconstruct*` | 1 live violation across 65 modules, and it is private (D2) |
| 20 | Assemble **several independent parts** into a new composite artifact | `build[Artifact]`. Returns whatever shape the artifact is: String for a text artifact (`buildQuery`), Object for a structured one (`buildResponseEnvelope`). Distinguished from row 10 by whether the inputs are one value plus render modifiers (`format`) or several independent facts (`build`) | 8 distinct functions, 26 occurrences (D8b) |
| 21 | Does `is*` return a bare Boolean or an envelope | Always a bare Boolean. Bad input throws `TypeError`. An operation that can fail at runtime is `get`, not `is`. See `function-naming.md` - Return Shape by Verb Class. | 15 bare, 8 enveloped |
| 22 | Does `has*` differ from `is*` | `has*` is a pure in-memory existence check returning a bare Boolean, same throw rule as `is*`. An existence check that can fail at runtime is `getRecordExists` with an envelope, not `has*`. See `function-naming.md` - Confusable Pairs | 4 `has*` functions, all touching storage engines, migrated to `getRecordExists*` |
| 23 | Does `get*` return a bare value or an envelope | A bare value when the only possible failure is "not found". An envelope when I/O can fail. See `function-naming.md` - Return Shape by Verb Class. | 41 enveloped, 7 bare (all 7 pure computation or field reads, already correct) |
| 24 | `create*` versus `generate*` | `create*` produces a resource or durable identity. `generate*` produces a fresh derived value with no persistence. `build*` composes several independent parts. See `function-naming.md` - Confusable Pairs. | `createAddress` renamed to `buildAddress` (composes fields, no persistence, no identity) |
| 25 | `delete` / `remove` / `clear` / `cleanup` | `delete` removes from a persistent store. `remove` takes an item out of an in-memory collection. `clear` wipes an entire collection. `cleanup` removes expired or stale items. See `function-naming.md` - Confusable Pairs. | `dropCollection` renamed to `deleteCollection` (same operation as `deleteTable`) |
| 26 | `set` / `update` / `write` | `set` overwrites a slot. `update` mutates part of a record. `write` is the domain-neutral "put a record" verb. Keep domain-specific verbs that express meaning that `write` lacks. See `function-naming.md` - Confusable Pairs. | `addLog` kept (append meaning). The Exceptions record the split. |
| 27 | Config key casing | `SCREAMING_SNAKE_CASE` for all data keys, including nested. `PascalCase` for injected live objects only. See `function-naming.md` - Config Key Casing | 4 patterns unified: PascalCase (kept for live objects), SCREAMING, lowercase, nested-lowercase |
| 28 | `validateCurrencyCode` return shape | `{ valid, reason }`, matching the adapter validator contract. The prior `false \| Array` shape inverted truthiness against every other validator | `money.validateCurrencyCode` |
| 29 | Noun-first function names | Banned. The verb goes first. `commandBuilderForAddRecord` becomes `buildAddRecordCommand`. `commandAddRecord` becomes `runAddRecordCommand`. See `function-naming.md` - Naming Shape Rules. | 12 noun-first `command*` names migrated |
| 30 | `xToY` conversion names | Banned. The direction determines the verb: `format` for rendering to a notation, `parse` for reading back. See `function-naming.md` - Banned Verbs | `helper-time` `xToY` names migrated |
| 31 | Verb-in-the-middle names | Banned. The verb goes first. The object is the parameter. `absenteeKeysCheckObject` becomes `checkAbsenteeKeys`. See `function-naming.md` - Naming Shape Rules. | `utils` verb-in-the-middle names migrated |
| 32 | Error catalog prefix | Every error type string carries the module prefix. `NOT_IMPLEMENTED` becomes `HTTP_GATEWAY_NOT_IMPLEMENTED` | `http-gateway` |
| 33 | `found` versus `exists` in KV envelopes | Unify on `exists`. See `function-naming.md` - Return Shape by Verb Class | `localstorage` and `mmkv` |
| 34 | Banned verbs with zero uses | Do not use `read`, `ensure`, or `transform` in new code. Each has a settled alternative in `function-naming.md` - Banned Verbs. | 0 uses across 65 modules at settlement time. An ESLint rule now enforces this. |
| 35 | `validate` / `assert` / `check` split | Already consistent. `validate*` validates config or contracts. `assert*` throws `TypeError` on programmer error. `check*` implements domain logic. `function-naming.md` documents the existing split. No migration. | Verified consistent across all modules |
| 36 | `Sync` suffix, `instance`/`options` params, `_ModuleName` helpers, `async:yes/no` accuracy | Already 100% consistent. Use `Sync` only when both variants exist. Put `instance` first for I/O. Use `options` for function options and `_ModuleName` for private helpers. `function-naming.md` documents the existing rules. No migration. | Verified consistent across all modules |
| 37 | What is the top isolation boundary called? | `tenant_id`, in every module. Never `scope`, never `org_id`, never `workspace_id`. A single-tenant deployment uses the reserved literal `'system'`, never the empty string. | `auth` partition key and `logger` leading index column |
| 38 | What does `scope` mean? | An OAuth permission set carried in a token, per RFC 6749. **Reserved.** It is never a tenancy or namespace field | `verify` and `logger` both vacated the word |
| 39 | What is a composite-key segment with no domain meaning called? | `namespace`. Used when a key segment groups records but is not the tenant and the module places no constraint on what it holds | `verify.namespace` |
| 40 | What characters may an identifier that reaches a wire format contain? | Any, when the parser reads fixed-width right-anchored segments. Reserve a character only if allowing it would break a correctness property such as prefix-query isolation. Do not reserve it just to simplify parsing. When composite internal keys need a separator, prefer a non-printable control character (`\u001F`, ASCII Unit Separator). It cannot appear in a human-readable identifier. A printable separator would require a constraint on callers. | `auth.parseAuthId` accepts a UUID. Composite keys use `\u001F` as separator, following `distinct-queue-store-dynamodb`. |
| 41 | What are the two identifier parameters of a cache entry? | `namespace` identifies the group. `cache_code` identifies the entry within it. Do not use `key`. It means a flat string in Valkey, a partition plus sort pair in DynamoDB, and `_id` in MongoDB. `namespace` maps to the Valkey key segment, the DynamoDB partition key, and the MongoDB `_id` prefix. `cache_code` maps to the Valkey key suffix, the DynamoDB sort key, and the MongoDB `_id` suffix. | `cache` module and its store adapters |

## Config Keys

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 13 | A duration config key | Always carries a unit suffix, `_MS` or `_SECONDS` | 11 distinct keys with, 4 without (D4) |
| 14 | The local-testing override key for a cloud service | Exactly `ENDPOINT` at the config layer. A prefixed form is an environment variable name, not a config key | 9 occurrences, 0 prefixed (D5) |
| 16 | Inject a driver into a store adapter | Pick `Lib.[Family]` from `shared_libs`. Use a family-generic key when the API is interchangeable (`Lib.SQL`). Otherwise use a backend-specific key (`Lib.MongoDB`). | `module-structure.md` already states the rule. This row makes it findable. |
| 17 | Pass a live object through config | Never. A `lib_*` config key is a deprecated shape | Already doctrine in `module-structure.md` |

## Time and Expiry

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 42 | Compose an absolute expiry timestamp (entry TTL, lock TTL) | From `instance['time']` (unix seconds, captured at request start), never wall clock. Every read inside one request then agrees on what is expired | `cache-store-dynamodb` `setCache`/`setCacheLock`/`isExpired`, `cache` memory-store fake |
| 43 | Measure elapsed duration inside a request (retry loop, poll deadline) | Deltas of `Lib.Utils.getUnixTimeInMilliSeconds()`. `instance['time']` is frozen at request start and cannot measure it | `cache.waitForLockAndFetch`, `nosql-aws-dynamodb-admin.waitForTableActive` |
| 44 | Read the current clock | Through `Lib.Utils.getUnixTimeInMilliSeconds()` or `Lib.Utils.getUnixTime()`. Raw `Date.now()` is not written directly, except where no `Lib` is in scope | `helper-instance` `initialize` - "Set initiation timestamps using Lib.Utils (DRY - not raw Date.now)" |

## Connection Lifecycle

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 45 | Where does teardown for a shared resource live? | `addProcessCleanupRoutine`, and the deployment decides when it runs via `CLOSE_ON_CLEANUP` | `docs/languages/js/server/connection-lifecycle.md` - Three Lifetimes |
| 46 | Where does teardown for a request-owned resource live? | `addInstanceCleanupRoutine`, and it runs every request via `runInstanceCleanup` | `docs/languages/js/server/connection-lifecycle.md` - Three Lifetimes |
| 47 | How does a module choose its runtime profile? | It does not. The entry point supplies `CLOSE_ON_CLEANUP`. The module receives the lifecycle API. | `docs/languages/js/server/connection-lifecycle.md` - Deployment Policy |
| 48 | May the background-routine gate have a timeout? | No. Abandoning in-flight work can lose durable state or leave a state transition incomplete | `docs/languages/js/server/connection-lifecycle.md` - Cleanup Order |

## Testing

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 15 | How to test a module that fronts a cloud service | A local equivalent in Docker, never the real service. `scripts/docker-test.js` starts it as a new compose project on the first free host port. Dummy credentials in the test script, `127.0.0.1:${TEST_PORT:-PORT}:PORT` binding, `tmpfs` for the data | 22 compose files, 0 cloud-credentialed suites (D6) |

## Return Shapes

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 18 | Name the count field an operation returns | The **past participle of that operation's own verb**: `clear` returns `cleared_count`, `remove*` returns `removed_count`, `stopAll` returns `stopped_count`, a delete or cleanup returns `deleted_count` | D8. One outlier recorded in Exceptions |
| 19 | Name a plural payload in an envelope | For the collection it holds: `records`, `keys`, `values`, `results` | D8 |

## Token Contract

| # | Question | Settled answer | Evidence |
|---|---|---|---|
| 48 | Who owns the token contract? | The Themer package (`@superloomdev/js-client-helper-themer`). `Themer.getContract()` lists every token, its group, its tier, and its value type. No component library invents a token name | `docs/languages/js/client/theming.md` - The token contract |
| 49 | How does a component system validate its tokens? | `Themer.validateContract(built, { required, supported })`. Missing required tokens cause a `TypeError`. Supplied tokens that lack support cause warnings. The system exports both lists as data. | `docs/languages/js/client/components.md` - Theme Token Contract |
| 50 | May a theme value carry a unit string? | No. Theme values are unit-free numbers or color strings. The engine attaches units at emit time. `'0.875rem'`, `'2vw'`, and `'70ms'` are invalid. `validateContract` reports `CONTRACT_INVALID_VALUE`. | `docs/languages/js/client/theming.md` - Units and platforms |
| 51 | Is `SCREAMING_SNAKE_CASE` used for theme tokens? | No. `SCREAMING_SNAKE_CASE` is for config keys only. Theme tokens use lowercase dot notation (`color.interactive`, `spacing.spacing_05`). | `docs/languages/js/client/theming.md` - The token contract. See row 27 for config keys. |

## Exceptions

An undocumented exception is a defect. Each is named with its disposition.

| Exception | Row | Disposition |
|---|---|---|
| `SERVER_SELECTION_TIMEOUT` | 13 | Drift, unify on next touch of that module |
| `NETWORK_TIMEOUT` | 13 | Drift, unify on next touch |
| `ADMIN_WAIT_TIMEOUT` | 13 | Drift, unify on next touch |
| `DEFAULT_VISIBILITY_TIMEOUT` | 13 | Drift, unify on next touch |
| `clearIdleHandlers` returns `removed_count` | 18 | Drift, unify on next touch. `cleared_count` is the rule-conformant name |
| `canonicalize` in `contact-email` | 9-12 | Permanent. This is an established term for email normalization. Renaming a published public function has no benefit. |
| `addLog` versus `writeRecord` / `setSession` | 26 | Permanent. `addLog` means append, which `writeLog` does not convey. The "put a record" family has no single verb. Each domain-specific verb reads correctly in its domain. |
| `send` in `email` | new | Permanent. This is an established term for email dispatch. Every email library uses `send`. Not `write` (no persistence) or `run` (not an engine command). |
| `sign` and `verify` verbs | new | Permanent. Cryptographic signing and verification differ from `generate` (no crypto), `build` (no signature), `check` (no crypto), and `validate` (config-time). `sign` returns `{ success, token, error }`. `verify` returns `{ success, data, error }`. Both throw `TypeError` on bad input or a missing secret. |
