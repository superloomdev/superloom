# Validation Approach

> **Language:** JavaScript

Validation is the rule that keeps bad data out of the system. In this framework, every entity validates its own input in its own `[entity].validation.js` module - no third-party library, no decorators, no schema definitions in YAML. This document explains why, how the validation function is shaped, and where it sits in the request flow.

Every validation function follows the same shape:

```javascript
// src/model/[entity]/[entity].validation.js
import CONFIG from './[entity].config.js';
import ERRORS from './[entity].errors.js';

export default function (Lib) {

  // Return the validators of the entity
  return {
    validateCreate: function (name, email) {

      // Collect each error, so the caller gets all of them
      const errors = [];

      // Refuse a name that is empty or not a string
      if (!name || !Lib.Utils.isString(name)) {
        errors.push(ERRORS.NAME_REQUIRED);
      }

      // Refuse a name that is too long
      if (name && name.length > CONFIG.NAME_MAX_LENGTH) {
        errors.push(ERRORS.NAME_TOO_LONG);
      }

      // Refuse an email that is empty or not a string
      if (!email || !Lib.Utils.isString(email)) {
        errors.push(ERRORS.EMAIL_REQUIRED);
      }

      // Return the errors, or false when there is none
      return Lib.Utils.isEmptyArray(errors) ? false : errors;

    }
  };

};
```

- Returns `false` on success (no errors)
- Returns an array of error objects on failure. Each shaped `{ code, message, status }` from `[entity].errors.js`
- The caller checks `if (validation_errors)`. A truthy value means errors exist.

## On This Page

- [Philosophy](#philosophy)
- [How Validation Works](#how-validation-works)
- [Return Convention](#return-convention)
- [Validation Patterns](#validation-patterns)
  - [Simple Entity (e.g., User)](#simple-entity-e-g-user)
  - [Nested Entity (e.g., Survey → Questions → Options)](#nested-entity-e-g-survey-→-questions-→-options)
  - [Type-Dependent Validation](#type-dependent-validation)
  - [Cross-Reference Validation](#cross-reference-validation)
- [Use Utils Type-Check Primitives](#use-utils-type-check-primitives)
  - [Emptiness Checks](#emptiness-checks)
  - [Scope](#scope)
  - [Not a Type Guard: Argument-Shape Dispatch](#not-a-type-guard-argument-shape-dispatch)
  - [Identifier Format and Wire Parsing](#identifier-format-and-wire-parsing)
- [Validation in the Request Flow](#validation-in-the-request-flow)
- [Further Reading](#further-reading)

---
## Philosophy

- All validation lives in the **model layer** (`[entity].validation.js`)
- Validation is **pure** and **IO-free** - it runs unchanged on server and client
- No third-party validation library is used - validation is hand-written against config rules
- This keeps the framework dependency-free and the validation co-located with domain rules

---

## How Validation Works

1. **`[entity].config.js`** defines constraints: lengths, regex, enums, limits
2. **`[entity].validation.js`** checks input against config, returns errors from `[entity].errors.js`
3. **`[entity].errors.js`** provides a stable error catalog: `{ code, message, status }`

---

## Return Convention

- **Success:** `false` (no errors)
- **Failure:** `Error[]` (array of error objects from `[entity].errors.js`, each shaped `{ code, message, status }`)

This convention is consistent across all validation functions. Always check with `if (result)` - truthy means errors exist.

Domain validation errors are **user-facing**: the `message` field is intended to be shown to the end user (e.g. `"Email address format is invalid"`). This is distinct from helper-module errors and from programmer errors. See [`error-handling.md`](error-handling) for the full three-category model and how the controller forwards these errors via `Lib.Functions.errorResponse`.

---

## Validation Patterns

### Simple Entity (e.g., User)
```javascript
// Validate flat fields
SurveyValidation.validateCreate(title, description, questions, rules);
```

### Nested Entity (e.g., Survey → Questions → Options)
```javascript
// Top-level validates survey fields
// Then iterates and validates each question
// Then iterates and validates each option within choice questions
// Then validates cross-reference rules against collected question IDs
```

### Type-Dependent Validation
- Choice questions (`single_choice`, `multi_choice`) MUST have options
- Non-choice questions (`text`, `number`, `scale`, `date`) must NOT have options
- Scale questions validate `constraints.min` and `constraints.max`

### Cross-Reference Validation
- Rules reference `source_question_id` and `target_question_id`
- Both must exist in the survey's question list
- Self-reference (source === target) is not allowed
- Operator and action must be from the allowed enum

---

## Use Utils Type-Check Primitives

Hand-written validation does not mean hand-written type checks. Every other module already injects `helper-utils`, the foundation module that owns the type-check primitives. **Type guards call those primitives. They never repeat the check with a raw `typeof`.**

Correctness comes before consistency. Two primitives are strictly stronger than the `typeof` expressions they replace. The raw form silently accepts a value that the validator must reject:

| Raw check | Utils primitive | Why the primitive is not merely shorter |
|---|---|---|
| `typeof arg !== 'number'` | `!Lib.Utils.isNumber(arg)` | `typeof NaN` is `'number'`, so the raw form accepts `NaN`. `isNumber` rejects it |
| `typeof arg === 'object' && arg !== null` | `Lib.Utils.isObject(arg)` | `typeof null` is `'object'`, so the raw form needs a second clause that is easy to omit |
| `typeof arg !== 'function'` | `!Lib.Utils.isFunction(arg)` | Same predicate. Use it so every type guard in the file reads alike |
| `typeof arg !== 'string'` | `!Lib.Utils.isString(arg)` | Same predicate. Use it for consistency |
| `typeof arg !== 'boolean'` | `!Lib.Utils.isBoolean(arg)` | Same predicate. Use it for consistency |
| `arg == null` | `Lib.Utils.isNullOrUndefined(arg)` | Same predicate. It names the intent instead of relying on loose equality |

Range and sign checks stay inline next to the primitive, because they are domain rules rather than type questions: `if (!Lib.Utils.isNumber(ms) || ms <= 0)`.

### Emptiness Checks

A test for an empty string, an empty array or an empty object also calls a primitive. The raw form hides which kind of value the code expects:

| Raw check | Utils primitive |
|---|---|
| `text === ''`, `text.length === 0` | `Lib.Utils.isEmptyString(text)` |
| `list.length === 0` | `Lib.Utils.isEmptyArray(list)` |
| `list.length > 0`, `list.length !== 0` | `!Lib.Utils.isEmptyArray(list)` |
| `Object.keys(map).length === 0` | `Lib.Utils.isEmptyObject(map)` |

Choose the primitive by the kind of the value. `isEmptyArray` is `false` for a value that is not an array, so it does not replace a `.length` test of a string.

The rule `superloom/utils-primitives` of the shared ESLint configuration reports each raw form in `npm run lint`. A package that has no `Lib.Utils` states that with one directive at the top of the file: `/* eslint-disable superloom/utils-primitives -- <the reason> */`. The foundation module that owns the primitives and the config package use this form.

### Scope

The rule covers **both** validation surfaces of a module, not just the companion file:

- `[module].validators.js` - load-time config assertions and per-call options assertions
- `[module].js` - inline guards inside public functions that return an error envelope rather than throwing

This rule prevents mixed guards in a function: `Lib.Utils.isNullOrUndefined` in one guard and a raw `typeof` in the next. Mixed forms in a module violate consistency. They also violate correctness where the primitives are stronger.

### Not a Type Guard: Argument-Shape Dispatch

Raw `typeof` stays correct where the question is which overload the caller used, not whether a value is valid:

```javascript
start: function (key, options) {

  // Normalize arguments: key is optional
  if (typeof key === 'object' && key !== null) {
    options = key;
    key = 'default';
  }
```

This is dispatch on argument shape. It rejects nothing and produces no error, so no primitive applies. The same rule holds for duck-typing a collaborator from the host (`typeof source.subscribe === 'function'`). That check looks for a capability, not a well-formed input.

### Identifier Format and Wire Parsing

If a parser splits a wire identifier into parts, prefer an unambiguous parse to a constraint on the caller's data. Reserve a character only when allowing it would break correctness, not just to make parsing easier.

The technique is **fixed-width right-anchored parsing**. If the trailing segments have known lengths and character sets, the parser reads from the right. The last `N` characters are the final segment. The `M` characters before that are the middle segment. All remaining characters form the leading segment. The parser needs no delimiter-based `split`. The leading segment can contain any character, even one a naive split would treat as a delimiter.

`auth.parseAuthId` uses this technique. `token_key` is exactly 16 characters from an alphanumeric charset, `token_secret` is exactly 48 from the same charset, and `actor_id` is everything before them. A standard UUID containing hyphens parses correctly because the parser never splits on `-`.

Composite internal keys include DynamoDB sort keys and MongoDB `_id` composites. Their separator is `\u001F` (ASCII Unit Separator), a non-printable control character that cannot appear in a human-readable identifier. This removes the need for a caller-facing constraint on `actor_id` or `tenant_id`. A `begins_with` query on `actor_id + '\u001F'` is safe because `\u001F` cannot appear in `actor_id`. The `helper-distinct-queue-store-dynamodb` module uses `\u001F` as its sort key delimiter for the same reason. As a safeguard, validation still forbids `\u001F` in identifiers, even though normal input methods cannot type it.

---

## Validation in the Request Flow

```
Interface (Express/Lambda)
  → Controller extracts raw input from request
  → Controller calls Model.validation.validateCreate(explicit, params)
  → If errors: Controller returns errorResponse(errors[0])
  → If valid: Controller builds Data object with Model.data.create(explicit, params)
  → Controller delegates to Service with validated Data object
```

- **Controller** is responsible for calling validation
- **Model** owns the validation logic
- **Service** trusts that input is already validated (receives Data objects only)

## Further Reading

- [Error Handling](error-handling) - the three error categories and how validation errors fit
- [Function Naming](function-naming.md) - the `validate` / `assert` / `check` verb split
- [Model Modules](server/model-modules.md) - where `[entity].validation.js` lives and how it loads
- [Entity Creation Guide (JavaScript)](server/entity-creation-guide-js) - end-to-end example including a validation module
