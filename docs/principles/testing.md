# Testing

Tests are part of the module contract. Each module has its own test suite. One command runs it, including any service emulators it needs. These suites prove that a later project can depend on pre-tested modules. This document gives the testing rules. The language layers specify runners, naming syntax, and emulator wiring.

## On This Page

- [Doctrine](#doctrine)
- [The Test Tiers](#the-test-tiers)
- [Self-Contained Suites](#self-contained-suites)
- [Test Structure and Naming](#test-structure-and-naming)
- [Containment](#containment)
- [The Environment Boundary](#the-environment-boundary)
- [What Gets Tested](#what-gets-tested)
- [Language Implementations](#language-implementations)

---
## Doctrine

- **Native tooling over frameworks.** Use the language's built-in test runner and assertion library. A test framework adds a dependency to every module. The built-in runner adds none.
- **Tests ship with the module.** The suite lives inside the module directory and travels with it. There is no central test tree that can drift from the code it covers.
- **One command, from zero.** Installing dependencies and running the suite from a clean checkout is the whole procedure. Suites that need manual service startup, seeded state, or tribal knowledge are defects.
- **Tests are code.** The formatting, naming, and readability rules of [Code Readability](code-readability.md) apply to test files without discount.

## The Test Tiers

| Tier | Runs against | When |
|---|---|---|
| **1 - Unit** | Pure logic, in process, no services | Every run, every module |
| **2 - Emulated service** | Local emulators (containers) for the module's backing services | Every run, for service-dependent modules |
| **3 - Integration** | Real cloud services in an isolated sandbox account | On demand, before releases that touch vendor behavior |

Tier 2 is central to the framework. It gives service-dependent modules real protocol behavior at no cloud cost, both in CI and on developer machines. Tier 3 is necessary because emulators approximate the real service. Some vendor behaviors, such as throttling, consistency, and auth edge cases, only appear against the real service.

Adapter families add a **contract suite**. This shared suite tests the feature module's storage contract against each adapter and against the in-memory reference implementation. The reference implementation defines correct behavior. Every backend must match it.

## Self-Contained Suites

The suite owns the full service lifecycle for a service-dependent module. The test command starts fresh emulators and waits for readiness. It then runs the tests and tears down the services completely. Three rules protect this lifecycle:

- **Fresh state per run.** Each run starts with service state that no earlier run touched. The suite starts a new service instance, or it destroys the leftover state first. Tests that pass only on warm state are broken tests.
- **Never start services manually before the suite.** The suite assumes it owns the services. A manually started container interferes with teardown and can cause confusing failures.
- **Remove only what the suite started.** The suite keeps a record of each service instance that it starts, and its cleanup reads that record. A cleanup that selects by a name, an age or a folder can remove the work of another person. The suite never removes an instance that has no record.

## Test Structure and Naming

- **One description block per public function.** The suite's table of contents is the module's API surface. A missing block shows a coverage gap.
- **Behavioral names.** Every test reads as `should [expected behavior] when [condition]`. The name states the contract being verified, so a failure report is meaningful without opening the file.
- **Arrange, act, assert.** Each test body has the three phases in order, with visible separation. Test one behavior per test. If a test asserts two behaviors, make two tests.
- **Assertions pin exact values.** An assertion states the one exact outcome the contract requires. Do not use a range or a disjunction that multiple behaviors could satisfy. An assertion that accepts correct and incorrect behavior masks the defect. If you cannot know the exact value in advance, fix the nondeterministic setup, not the assertion. Use ranges only for genuinely nondeterministic quantities such as durations or timestamps. Keep the range as tight as the nondeterminism allows.
- **Assertion operands are primitives or plain data.** Do not pass a live object such as a DOM node, a rendered instance, an event, or a style object. Compare identity or a property. Assert the Boolean or the value. When an assertion fails, the library formats both operands. A live object can form a graph with no practical end. Formatting it can use memory without bound instead of producing a message.

  The test host enforces the rule so reviewers need not remember it. See the [pitfalls journal](../dev/pitfalls.md), entries 99 and 107.
- **A failure message is bounded.** A failing assertion prints a message of known maximum size. A set comparison prints the first few missing and extra members and both counts. It never prints the full sets.
- **One variable per comparison.** For inputs that the reference does not have, use their base values. Switch off any rule that applies on top of the reference, such as an adaptive layer or platform variant. Prove that rule with its own gate ([pitfall 121](../dev/pitfalls.md#_121-a-comparison-with-the-adaptive-layer-switched-on-reported-the-library-s-own-rule-as-an-upstream-difference)).
- **A gate's census covers every naming form.** Before you trust a gate's count, prove that its file pattern matches a known file of each naming form it governs ([pitfall 123](../dev/pitfalls.md#_123-a-geometry-gate-skipped-every-file-of-one-naming-form)).
- **One example domain per module.** All tests, documentation examples, and fixtures within a module use the same domain example. Mixed example domains are noise.

## Containment

A test, a build or a browser run can allocate memory without bound, and no written rule stops a process. Every such run is started through a guard that watches the whole process tree and stops it.

- **The command starts the guard.** Each repository has the guard. The command that a repository documents for a test, a build or a browser run starts the guard itself. Thus no person and no agent can leave the guard out ([pitfall 107](../dev/pitfalls.md#_107-a-written-lesson-stood-in-for-a-mechanism-and-a-killed-test-counted-as-a-failing-test)). A repository gets the guard with its first such command.
- **The measure is footprint.** The guard reads the resident, compressed, and swapped memory together for each process. Resident size alone does not measure memory use. An operating system under pressure moves pages out of resident memory as fast as the process allocates them.
- **The system has a floor.** The guard also stops the run when the operating system reports critical memory pressure, whatever the per-process numbers say.
- **A long run starts on normal pressure.** Before a run of many minutes, read the operating system's own pressure level, not its free-memory figure. When the level is not normal, find the process that holds the memory by footprint, compressed memory included, and name it. A process that belongs to other work is reported to its owner, never stopped by the run ([pitfall 118](../dev/pitfalls.md#_118-memory-pressure-stayed-at-warning-while-half-of-memory-was-free)).
- **Limit the piece, not the job.** A single test has a time limit of a minute or two. If a test gets stuck, end it and report it as failed. Continue the run. A job of many pieces, such as a full suite, native build, or device walk, keeps a long limit. Time does not replace the memory ceiling. A runaway process can take all memory before any useful time limit.
- **A setup failure is never a result.** A run that fails before its first test (an install, a build, a checksum) proves nothing about the code under test. Read its first error line, fix the setup and run again ([pitfall 122](../dev/pitfalls.md#_122-a-same-version-package-replacement-failed-every-ci-install-in-seconds)).
- **A kill is never a result.** A run the guard or the system killed proves nothing about the code under test. It is reported as broken, never as passed and never as a failing test.

## The Environment Boundary

Only the test loader reads the environment. The loader builds the dependency container and configuration for the suite, as an application's composition root does. See [Module Design](module-design.md). Test files get everything from the loader. They do not access the environment. This mirrors production wiring and keeps secrets handling in one place. A reviewer can read one file to audit the suite's requirements.

## What Gets Tested

- **Every public function**, on its success path and every catalog error path it can return. The [error catalog](error-handling.md) doubles as a coverage checklist: an entry no test produces is either untested or unreachable, and both are findings.
- **Every validator**, with passing input, each failing field, and the collected multi-failure case. See [Validation](validation.md).
- **The envelope shape itself.** Failure-path tests assert that all envelope keys are present with data fields null, not merely that success is false.
- **Not the dependencies.** A module's suite tests the module. Test an injected driver's behavior in the driver's own suite. Use a mock or emulator here.

---

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/testing-strategy.md`](../languages/js/testing-strategy.md), [`languages/js/unit-test-authoring.md`](../languages/js/unit-test-authoring.md), [`languages/js/module-testing.md`](../languages/js/module-testing.md), [`languages/js/integration-testing.md`](../languages/js/integration-testing.md) |
