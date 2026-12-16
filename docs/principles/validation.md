# Validation

Write validation by hand beside the code it protects. Use plain language constructs, not schema libraries. This differs from the common industry practice.

## On This Page

- [The Position](#the-position)
- [Why Not Schema Libraries](#why-not-schema-libraries)
- [Where Validation Lives](#where-validation-lives)
- [The Two Validation Moments](#the-two-validation-moments)
- [Validator Design Rules](#validator-design-rules)
- [Language Implementations](#language-implementations)

---
## The Position

The rule: **every module and every entity validates its own inputs with hand-written validator functions, kept in a companion file beside the code they protect.**

Hand-written validation uses a few lines of readable conditionals per field. It adds no dependency, schema language, or version churn. The validator is code, so its contract and its behavior do not come from two different sources. Review and test it like other code. The foundation modules provide type-checking primitives. With those primitives, writing a validator takes minutes and gives the framework full control of the contract.

## Why Not Schema Libraries

Schema validation libraries are the standard answer, and the framework declines them with specific reasons:

- **They add a dependency to the hottest path.** Every request goes through validation. The [third-party library policy](third-party-libraries.md) requires an overwhelming case for a dependency this central. Saving the work of writing conditionals is not sufficient.
- **The schema language becomes a second source of truth.** The contract lives partly in the schema definition and partly in the code, in two different idioms. Drift between them is invisible until it fails.
- **Error output needs translation.** Library-generated errors arrive in the library's shape and must be mapped into the framework's [error envelope](error-handling.md) anyway. The translation layer usually exceeds the validators it replaced.
- **Opacity under debugging.** A failing hand-written validator is a readable function a developer steps through. A failing schema is a data structure interpreted by someone else's engine.

The trade is acknowledged: schema libraries offer declarative brevity and shared vocabulary. The framework values ownership, uniform errors, and zero dependencies more.

## Where Validation Lives

Validation is co-located at two levels, and only these two:

| Level | Companion | Protects |
|---|---|---|
| **Module** | The module's validators file | The module's configuration at load, and operation inputs at call time |
| **Entity model** | The entity's validation file | Domain rules for the entity's data, used by controllers before anything else runs |

Nothing validates on behalf of another layer. A controller does not repeat a model check. A service does not repeat a module check. Each contract has one owner and one checkpoint. Everything behind that checkpoint trusts it.

## The Two Validation Moments

**Load-time validation** checks configuration when a module initializes. A violation is a programmer error. The validator throws immediately, as specified in [Error Handling](error-handling.md). The system does not start with an incorrect configuration. This exposes the error in development instead of production.

**Call-time validation** checks operation inputs at the public surface. A violation here is an operational error and returns in the envelope, listing every failed field in one pass rather than stopping at the first. The caller gets the complete correction list in a single round trip.

## Validator Design Rules

- **One validator per public operation** that takes caller input. The validator's name states what it validates.
- **Validators are pure.** They read their input and return a verdict. They do not access state, perform input/output, or change what they check.
- **Validators receive their tools by injection.** The module's loader passes the foundation utilities and the error catalog as parameters. A validator file imports nothing on its own. This makes validators testable in isolation. It also preserves the single-require rule of [Module Design](module-design.md).
- **Collect, then report.** Input validators accumulate all failures and return the full list. Fail-fast is for programmer errors, not user input.
- **Every check maps to a catalog entry.** A validator produces errors from the frozen catalog, never ad hoc objects.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/validation.md`](../languages/js/validation.md) |
