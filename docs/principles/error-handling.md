# Error Handling

Error handling is a design contract, not a defensive habit. Every error belongs to one of three categories. Each category has exactly one delivery mechanism. Every public operation reports failure in the same envelope shape. A consumer can handle errors from all modules in the same way. The language layers specify the exact shapes and syntax for this contract.

## On This Page

- [The Three Categories](#the-three-categories)
- [The Throw versus Return Boundary](#the-throw-versus-return-boundary)
- [The Response Envelope](#the-response-envelope)
- [Frozen Error Catalogs](#frozen-error-catalogs)
- [Error Messages](#error-messages)
- [Errors at the Wrapper Boundary](#errors-at-the-wrapper-boundary)
- [Language Implementations](#language-implementations)

---
## The Three Categories

| Category | What it is | Example | Delivery |
|---|---|---|---|
| **Operational error** | An expected failure of the outside world or the input, in a running system behaving correctly | Record not found, code expired, connection refused, invalid user input | **Returned** in the response envelope |
| **Programmer error** | A contract violation by the developer wiring the system | Missing required config key, dependency absent from the container, wrong argument type from a caller inside the codebase | **Thrown** at load or call time, loudly |
| **Unexpected exception** | A defect surfacing at runtime, in the module's own code or an unwrapped path | An undefined property access deep in a handler | **Caught at the boundary**, logged with context, converted to a generic operational error |

The category decides everything downstream: how the error travels, who handles it, and what the message says. Classifying the error is therefore the first design step whenever a failure mode is added.

## The Throw versus Return Boundary

**Return operational errors. Throw programmer errors.** Use this distinction:

- If a correctly built system could hit the failure in production, it is operational. The caller must be able to handle it in normal control flow, so it arrives as data.
- If the failure comes from incorrect system assembly, it is a programmer error. The caller cannot correct it at runtime. Stop immediately and make the failure visible during development, ideally at initialization before any traffic flows.

Module loaders validate configuration eagerly and throw on violations. A misconfigured module must fail deployment, not return errors on each production call. Business operations never throw for foreseeable conditions. Exceptions used as control flow scatter the handling logic and break the uniform envelope.

## The Response Envelope

Every public operation in every module returns the same structured shape: a success flag, the operation's named data fields, and an error slot.

```
{ success: true,  [data fields populated],  error: null }
{ success: false, [data fields as null],    error: { catalog entry } }
```

Rules that keep the envelope trustworthy:

- **All keys, always.** The failure path carries the same keys as the success path, with data fields explicitly null. A consumer destructures the result without guarding against missing keys.
- **One envelope end to end.** The same shape flows from the deepest helper module through services and controllers to the interface boundary. No layer re-wraps or translates it.
- **The error slot carries a catalog entry**, never a bare string and never a raw exception object.

## Frozen Error Catalogs

Every module that can fail operationally ships an error catalog. The catalog lists all its operational errors in one companion file. The module freezes it at load time.

- **Each entry has a stable type identifier**, namespaced by the module, that consumers match on. Matching on message text is never supported.
- **Every entry is reachable.** An error defined but never returned by any code path is removed. The catalog documents reality, not intention.
- **Feature modules own the catalog for their adapter family.** An adapter that implements a feature's storage contract receives the parent catalog by injection. It returns the parent's error types and only the adapter-specific entries it adds. Consumers see one coherent error surface regardless of the backend.
- **Freezing is enforced**, not conventional: the catalog object is made immutable so no code path can alter an error definition at runtime.

## Error Messages

Two audiences, two message disciplines:

- **Operational error messages** are written for the consuming developer handling the failure: plain, specific, stating what happened. They contain no internal file paths and no stack details.
- **Programmer error messages** address the developer who made the wiring mistake. Use a fixed prefix format with the module alias. Name the exact expectation and what the developer must provide instead. A good message gives the fix in one line.

Both follow the writing contract in [Documentation Authoring](documentation-authoring.md): American English, plain sentences, no filler.

## Errors at the Wrapper Boundary

Third-party libraries throw their own exception types with their own shapes. The wrapper module catches these exceptions. It logs the technical detail with context. It returns the framework envelope with an entry from its own catalog. No library exception type crosses a module boundary. This is essential to the wrapper rule in [Third-Party Libraries](third-party-libraries.md). Consumers depend on the wrapper's error contract. Replacing the library cannot change the errors consumers see.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/error-handling.md`](../languages/js/error-handling.md) |
