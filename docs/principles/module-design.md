# Module Design

A Superloom system uses helper modules. Each is a small, independently published package that owns one capability behind a stable contract. Modules share a common structure. They are classified by dependencies and role. Drivers, adapters, and extensions let modules combine without coupling. Language layers implement the contract with exact file names and loader signatures.

## On This Page

- [The Module Contract](#the-module-contract)
- [Universal Companion Files](#universal-companion-files)
- [Dependency Injection and the Container](#dependency-injection-and-the-container)
- [The Class Taxonomy](#the-class-taxonomy)
- [Composition Patterns](#composition-patterns)
  - [Index Budget](#index-budget)
- [Configuration Discipline](#configuration-discipline)
- [Module Documentation Set](#module-documentation-set)
- [Language Implementations](#language-implementations)

---
## The Module Contract

Every module, regardless of what it does, satisfies the same contract:

1. **One responsibility.** The module owns one capability. Its name states it.
2. **A loader entry point.** The module is initialized by calling its loader with two things: the shared dependency container and a plain configuration object. Nothing else initializes a module.
3. **A fixed public surface.** The loader returns the module's interface: a set of named functions with documented parameters and return shapes. Everything else is private.
4. **A uniform return envelope.** Public operations return a structured result with a success flag, named data, and an error slot. See [Error Handling](error-handling.md). No public operation uses exceptions in the normal course of business.
5. **Self-contained tests.** One command runs the module's own test suite and any service emulators it needs. See [Testing](testing.md).

The contract is what makes modules interchangeable, mockable, and individually publishable. A consumer knows how to initialize, call, and test any module before reading a line of it.

Before you name a module's functions, config keys, or return fields, search the settled conventions registry. See [Before Inventing, Search](engineering-philosophy.md#before-inventing-search). A module never ships a second answer to a question the catalog has settled. The JavaScript layer gives the full function verb catalog in [`languages/js/function-naming.md`](../languages/js/function-naming.md).

## Universal Companion Files

A module is not one file. It is an entry file plus three companions, present even when nearly empty:

| Companion | Holds | Why it always exists |
|---|---|---|
| **Configuration** | Default values for every key the module reads, each with a one-line reason | Defaults are documentation. An empty config file explicitly states that the module takes no configuration |
| **Error catalog** | The module's operational error definitions, frozen against mutation | Consumers match on catalog entries. The catalog is the error contract |
| **Validators** | Configuration and input validation for the module | Hand-written validation beside the module is part of its contract. See [Validation](validation.md) |

Two rules govern the companions:

- **Single-require.** Only the entry file loads the companions. Validators and internal parts receive the error catalog and static data by injection, never by importing them again. One loading point means one initialization order and no hidden coupling.
- **Fixed interface slots.** The module's internal interface constructor receives the container, configuration, error catalog, and validators in fixed positions. Keep unused slots. Uniformity across modules is more important than local minimalism.

## Dependency Injection and the Container

The rule: **a module receives every dependency through its loader, from a shared container assembled once at application start.**

The container holds initialized instances of the foundation modules (utilities, logging), drivers (database, storage, queue clients), and anything else a module declares it needs. A module picks its dependencies from the container by reference. It never constructs its own copies, never imports a sibling module directly, and never receives live objects through configuration keys.

The consequences:

- **Mockability.** A test replaces any dependency by handing the loader a container with a substitute in the right slot.
- **One instance per dependency.** Shared state (connection pools, log levels) lives in exactly one place.
- **Visible wiring.** The application's composition root is one readable file where every module's dependencies are explicit.

A database client is a dependency, like any other driver. It arrives through the container like other dependencies. Configuration carries the connection *values*. The container carries the connected *object*.

## The Class Taxonomy

Modules are classified by what they depend on and what depends on them. The taxonomy determines a module's allowed dependencies, its test strategy, and its documentation set:

| Class | Name | Character |
|---|---|---|
| **A** | Foundation | Pure language with zero dependencies. Usable everywhere, including clients |
| **B** | Extended utility | Depends only on foundation modules. Adds a focused capability |
| **C** | Driver wrapper | Wraps one external service driver (database, cache) behind the module contract |
| **D** | Cloud SDK wrapper | Wraps one cloud vendor SDK. Class C with credentials and vendor emulators |
| **E** | Feature module | A domain capability (auth, verification, logging) orchestrating drivers through adapters |
| **F** | Dependent adapter | Implements a class E module's storage or transport contract for one specific backend |
| **G** | Feature with extensions | A feature module designed to be bound to frameworks by class H extensions |
| **H** | Extension | Binds a class G module to one framework (React, Vue). Imports the parent. The parent never imports it |
| **I** | Framework module | Standalone and framework-bound. Receives its framework by injection. Has no pure parent or extensions |

Higher classes depend on lower classes only. No dependency goes sideways in a class or upward to a higher class. Class A modules are the trust anchors. They meet the highest standard because they form the foundation for all modules.

A parent that publishes extension points is Class G. A framework binding for that parent is Class H. A standalone framework-bound module with neither is Class I. The distinction is whether there is a pure parent. Class G plus H separates framework-free logic from the binding so a second consumer can reuse the pure core. Class I keeps them together because the framework is the only consumer.

## Composition Patterns

Five tiers cover every way modules and applications combine. The full doctrine, including the decision procedure for choosing a tier and the composition root's responsibilities, lives in [Composition and Adapters](composition-and-adapters.md).

**Driver wrapping (classes C and D).** One module wraps one external client and exposes the framework's calling shape. All wrappers for the same category (for example, SQL databases) expose the same surface, making backends hot-swappable at the container level.

**Store adapters (classes E and F).** A feature module defines a storage contract and works against it. Each store adapter implements the contract for one backend. Build and test the feature first against an in-memory reference. Then build the adapters. Validate each with a shared contract suite. The feature owns the error catalog. Adapters receive it by injection.

**Transport adapters (classes E and F).** A feature module defines a runtime contract and works against it. Each transport adapter implements the contract for one server runtime. It follows the store adapter pattern but the port governs the runtime.

**Extensions (classes G and H).** When a capability needs framework-specific bindings, the framework-neutral core is one module and each binding is a separate extension. The extension consumes the core: it imports the parent and receives the framework at load time. The parent knows nothing about its extensions.

**Host adapters (application tier).** An application's shared source defines ports for platform capabilities (navigation, fonts, icons). Each build target supplies its own adapter set, one file per port. The composition root validates the set at boot before building anything.

In every tier, the more general unit never imports the more specific one. Specificity always sits at the edge.

### Index Budget

Treat indexes on high-volume tables as a budget. Justify each index per adapter. A secondary index has a different cost for different adapters. In a wide-column store, a global secondary index holds a full second copy of each item. In a relational store, an index holds key columns and a row pointer. Design a shared store contract for the most expensive adapter. If the contract adds an index, the wide-column adapter pays the full cost for each write.

If a query serves only a fraction of a percent of a table's rows, a dense index pays the full write cost for rare access. A sparse index over marked rows costs less but still incurs a cost for each marked row. Before you propose either index, ask if the event can trigger its own workflow when it occurs. A log is a record, not a queue. Detect the event when it occurs, not in a later scan.

## Configuration Discipline

- **Configuration is plain data.** Values only: strings, numbers, booleans, lists. Never functions, clients, or other live objects.
- **Only keys the code reads.** The module reads every key in the defaults file. Each key has a one-line reason. Remove unused keys instead of keeping them for later.
- **No environment access inside modules.** Modules receive configuration. They never read the environment. Exactly one file per application and one per test suite reads the environment and builds configuration from it.
- **Validated at load.** The module's validators check the merged configuration at initialization. If the configuration violates the contract, fail loudly. See [Error Handling](error-handling.md) on programmer errors.

## Module Documentation Set

Every module ships documentation for two audiences. A human-facing README says what the module is and why it exists. A compact reference (`ROBOTS.md`) gives exact signatures and return shapes for AI agents. Modules with large surfaces add a reference folder with documents by topic. The language layers give the structure, section order, and requirements by class.

**Documentation is part of the module.** Version and publish it with the module. Check its accuracy in review as you would for code.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/module-structure.md`](../languages/js/module-structure.md), [`languages/js/module-classes.md`](../languages/js/module-classes.md), [`languages/js/dependencies.md`](../languages/js/dependencies.md), [`languages/js/module-docs.md`](../languages/js/module-docs.md) |
