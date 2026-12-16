# Composition and Adapters

A general unit defines a port, specific units implement it, and a composition root chooses. This pattern appears at every layer of a Superloom system. A feature module defines a storage contract. A store adapter implements it for one backend. A pure module defines a font-loading contract. An extension implements it for one framework.

An application defines navigation. A host adapter implements it for one build target. Ports and Adapters, the Strategy pattern, and the Dependency Inversion Principle give three views of the same pattern.

## On This Page

- [The Shape](#the-shape)
- [The Test That Decides](#the-test-that-decides)
- [The Four Tiers](#the-four-tiers)
- [Choosing a Tier](#choosing-a-tier)
- [When a Port Deserves a Parent Module](#when-a-port-deserves-a-parent-module)
- [The Composition Root](#the-composition-root)
- [Validating the Adapter Set](#validating-the-adapter-set)
- [Naming](#naming)
- [Contract Tests](#contract-tests)
- [The Test Tier Is a Host](#the-test-tier-is-a-host)
- [Anti-Patterns](#anti-patterns)
- [In Other Languages](#in-other-languages)
- [Language Implementations](#language-implementations)

---
## The Shape

Three participants form every composition:

| Participant | Owns | May depend on | Must never |
|---|---|---|---|
| **Port** | The contract: function signatures, return shapes, error semantics | Nothing specific to any adapter | Import or reference any adapter |
| **Adapter** | One implementation of the port for one backend, runtime, framework, or host | The port (if a parent module exists), its own driver or SDK | Import another adapter for the same port |
| **Composition root** | The choice: which adapters to wire, in what order | Configuration, the port, every adapter it chooses | Be a module itself, or be duplicated |

The port is the abstraction. The adapter is the concrete. The composition root is the wire. No participant plays two roles.

A port can be an explicit interface in a typed language or a documented protocol in a dynamic language. It can also be function signatures that a contract test suite enforces. The form varies by language, but the role does not. A port specifies what it needs without naming a provider.

An adapter is complete if it satisfies each function in the port's contract. An adapter that implements only a subset is a defect, not a partial adapter. The adapter either fulfills the entire contract or does not.

The composition root is the only participant that knows the full set of choices. The port knows the contract. The adapter knows one backend. The composition root knows which backend was selected, which framework is in use, and which build target is running. This is why the choice belongs to the composition root and to nothing else.

---

## The Test That Decides

One question separates an ordinary dependency from a port:

> Can the general unit obtain this itself, or must something above it choose?

A port exists only where more than one implementation is genuinely needed. One correct implementation means an ordinary dependency, not a port. A utility library has one correct implementation everywhere, so it is a dependency. Session storage has one per deployment, so it is a port.

A port is justified only if there is a real need for a second implementation. A possible second implementation that will never be built is not sufficient. If only one implementation will ship, the port adds indirection without benefit.

The corollary that makes the test checkable: if a second implementation is neither planned nor plausible, the port is premature. Delete it and use a direct dependency until the second implementation arrives. The cost of extracting a port later is lower than the cost of maintaining an unused abstraction.

---

## The Four Tiers

Every composition in the framework falls into one of five tiers. The first four appear in published modules. The fifth appears in applications.

| Tier | Port defined by | Adapter supplied by | Adapter references the parent | Example shape |
|---|---|---|---|---|
| Driver | A category convention | A published package per external service | No | One wrapper per database engine |
| Store | A feature module | A published package per backend | No | One store per database engine under one feature |
| Transport adapter | A feature module | A published package per runtime | No | One adapter per server runtime under one gateway |
| Extension | A pure parent module | A published package per framework | Yes | One extension per UI framework under one pure core |
| Host adapter | An application's shared source | A file inside each build target | No | One adapter set per build target |

The reference direction (whether the adapter imports the parent or the parent receives the adapter) is an implementation detail, not the classifier. What makes all five the same pattern is that **the general unit never chooses its own adapter.** The composition root chooses, every time.

The extension tier is the only one where the adapter declares the parent as a peer dependency and imports it. Every other tier passes the adapter to the parent at load time, so the parent never knows which adapter is wired. This distinction is structural, not stylistic: an extension consumes its parent's API, so it needs the parent at load time. A store is consumed by its parent, so the parent receives it at load time.

The host adapter tier is the only one where the adapter is not a published package. It lives inside the application's source tree, one set per build target. A mobile build target has its own navigation adapter, its own fonts adapter, and its own icons adapter. A web build target has a different set for the same three ports. The port is defined by the application's shared source, not by a module in a registry.

---

## Choosing a Tier

Five questions, each with one outcome. Answer in order and stop at the first match.

1. **Is the adapter a file inside an application's build target?** If yes, it is a host adapter. Stop.
2. **Does the adapter consume its parent module at load time?** If yes, it is an extension. Stop.
3. **Is the port a data persistence contract owned by a feature module?** If yes, it is a store. Stop.
4. **Is the port a transport or runtime contract owned by a feature module?** If yes, it is a transport adapter. Stop.
5. **Is the port a category convention shared across independent wrappers?** If yes, it is a driver. Stop.

The procedure terminates for every input. No input matches two answers, because each question isolates one property that the others do not share.

Use this order. Test for a host adapter first because that category is the broadest. An adapter inside an application's build target is a host adapter, regardless of what it adapts. Test for an extension second. Its unique structural signal is a back-reference: the adapter imports the parent.

Test for a store adapter third and a transport adapter fourth. A store port governs data persistence. A transport port governs runtime transport. If none of these cases matches, the adapter is a driver. It wraps one external service behind a category convention.

---

## When a Port Deserves a Parent Module

A parent module is justified only if all adapters use identical logic that is worth centralizing. For sessions in Postgres or DynamoDB, the lifecycle, token rotation, and expiry checks are identical. They belong in a parent. Font family resolution and `@font-face` string construction are identical across browser, React Native, and Expo font loading. They also belong in a parent.

The positive case: a feature module that manages session lifecycle calls a store adapter for persistence. The lifecycle logic, the token format, and the expiry rules are the same regardless of backend. Centralizing them in the parent means each store adapter implements only the eight storage methods the parent calls, not the full session semantics.

The negative case: a set of database wrappers that share a calling convention (`getRow`, `write`, `getValue`) but no business logic. There is nothing to centralize. Each wrapper is a driver, and the application wires the one it needs. A parent module here would be an empty shell whose only function is to exist.

If no such logic exists, the adapters stand alone. Their consumers and the composition root enforce the port. A logging wrapper for different output sinks has no shared logic worth a parent. Each sink is a driver. The application wires the driver it needs.

The consequence: extracting a parent module is a decision about shared logic, not about organizing packages. A parent created for organizational reasons, with no shared logic to hold, adds a package, a publish cycle, and a version dependency for nothing. The adapters under it are no easier to use, and the parent's `README.md` has nothing to document.

---

## The Composition Root

The composition root has three responsibilities:

1. **Read configuration.** Environment values enter the system only here. Modules do not read the environment. The composition root reads it once and passes the results as plain data.
2. **Choose adapters.** It selects one adapter per port based on configuration. The selection is deterministic: given the same configuration, the same adapters are wired.
3. **Wire in dependency order.** Foundation modules first, then adapters, then adapter-dependent modules, then the rest. A module that depends on an adapter is never wired before the adapter it depends on.

It has two prohibitions:

- **It is never a module.** A composition root is application code, not a publishable package. A module that chooses adapters for its callers has inverted the dependency direction.
- **It is never duplicated.** One root per application. A second root produces two containers with independent state, which surfaces as a bug that looks like a stale read.

The composition root is the application's boot file. In a server application, it is the loader that builds the dependency container at startup. In a client application, it is the loader that builds the container before the first render. The shape is the same. The timing differs.

---

## Validating the Adapter Set

A composition root validates its adapter set before building anything. A missing or malformed adapter is a programmer error, so it fails immediately rather than surfacing later during use. See [Error Handling](error-handling.md) for the programmer-error category.

An optional adapter is a defect. The reasoning: an optional adapter converts a boot-time failure into a runtime failure at an arbitrary later moment. The first call that touches the missing slot crashes in production with a less helpful message than the boot-time validation would have produced. Making the slot mandatory and failing at boot is always cheaper.

The validation checks two things: presence (is the slot filled?) and shape (does the adapter expose every function the port requires?). A missing slot is a presence failure. An adapter that lacks a function the port calls is a shape failure. Both are programmer errors, both throw at boot, and neither is recoverable at runtime.

The error message names every missing slot in one pass. A host that is missing two adapters gets one error listing both, not two errors on successive boots. One pass, one fix, one restart.

---

## Naming

Three rules bind every tier:

1. **Name ports and slots for what they do, not for a vendor.** A slot that loads fonts is `Fonts`, not `ExpoFont`. A vendor name ties the general unit's source to the vendor even without an import. This defeats the purpose of injection.
2. **An adapter package is named for the specific thing it adapts to.** A Postgres store adapter is `auth-store-postgres`, not `auth-store-default`. The name carries the choice the operator is making.
3. **A vendor name appears in exactly one place: the adapter that wraps that vendor.** The vendor appears in the adapter's package name, its direct dependencies, and nowhere else. The port, the composition root, and every other adapter are vendor-free.

The three rules work together. The first keeps the port free of vendor names. The second makes the adapter's name informative. The third confines the vendor to the adapter. A violation can spread vendor details to other layers. For example, a vendor name in a port slot forces every adapter to reference that vendor.

A generic adapter name also forces consumers to read the source to see what it wraps.

The JavaScript layer's function verb catalog, including the `build` / `create` / `generate` distinction that governs adapter factory naming, lives in [`languages/js/function-naming.md`](../languages/js/function-naming.md).

---

## Contract Tests

Every adapter for one port is validated by one shared suite owned by the port. The suite tests the contract, not the backend. A store adapter's contract test verifies that `createSession` stores and `verifySession` retrieves, not that Postgres handles transactions correctly.

The suite runs against every adapter. An adapter that passes its own tests but fails the contract suite has a contract violation, not a test failure. The contract suite enforces the port's requirements without importing the adapter into the port.

The suite belongs to the port, not to the adapter. The feature module that defines the store contract writes the contract test. The store adapter does not write it. The adapter's own suite covers backend behavior such as connection handling, error mapping, and schema setup. The contract suite checks whether the adapter satisfies the port.

See [Testing](testing.md) for the test-tier structure.

---

## The Test Tier Is a Host

A test suite exercising an application supplies its own adapter set and calls the real composition root. It never re-implements the wiring. The test's adapters are stubs: a navigation adapter that renders text, a fonts adapter that resolves immediately, an icons adapter that returns a placeholder.

The reason from experience: a hand-written test fixture that duplicates a composition root drifts from it. The drift surfaces as a test failure that looks like a product bug, and the investigation costs hours before the real cause is found. Using the real composition root with stub adapters eliminates the entire class.

A stub adapter satisfies the port with minimal behavior. A navigation stub can return a text element. A fonts stub can resolve immediately. An icons stub can return a placeholder glyph. Stubs test the composition root's wiring, the adapter gate, and the dependency order. They do not exercise a real backend.

If the composition root works with stubs, it works with real adapters that satisfy the same port.

---

## Anti-Patterns

| Pattern | Symptom | Correction |
|---|---|---|
| Vendor-named slot | `Lib.ExpoFont` in the container | Rename to `Lib.Fonts` or the capability it provides |
| Optional adapter | `if (shared_libs && shared_libs.X)` guard | Make the slot mandatory. If it is absent, fail at boot |
| General unit imports a specific one | A feature module imports a store adapter | The composition root passes the adapter to the feature |
| Duplicated composition root | Two files that each build a container | Delete one. The root is singular |
| Port with one implementation and no prospect of a second | An interface with one implementor and no planned second | Use a direct dependency. Extract the port when a second implementation arrives |

---

## In Other Languages

The pattern is language-independent. The mechanism each language family uses to express a port varies:

- A nominally typed language expresses a port as an explicit interface or abstract class
- A dynamically typed language expresses a port as a protocol or structural convention documented in prose and validated by a contract test suite
- A language with traits or typeclasses expresses a port as a trait or typeclass that adapters implement

The injection mechanism varies: a container object in some languages, constructor parameters in others, a service locator in others. The mechanism does not change the doctrine. The composition root chooses, the port defines, the adapter implements, regardless of how the language wires them together.

A language layer that implements this doctrine provides the concrete syntax: the function signatures, the container shape, the validation call, the test fixture pattern. The principles here are the contract the language layer answers. See the Language Implementations table below for the JavaScript implementation.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/composition-and-adapters.md`](../languages/js/composition-and-adapters.md) |
