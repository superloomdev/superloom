# Server Architecture

The server side of a Superloom application uses a layered architecture. Thin transport interfaces sit at the edge, with thin controllers behind them. A service layer holds all business logic. The whole system shares a pure model layer. This is Model-View-Controller adapted for APIs, with a dedicated service layer to keep controllers thin. The pattern does not depend on a language.

## On This Page

- [Why This Pattern](#why-this-pattern)
- [The Layers](#the-layers)
- [Request Flow](#request-flow)
- [The One-Shape Rule for Data Transfer](#the-one-shape-rule-for-data-transfer)
- [Layer Dependency Rules](#layer-dependency-rules)
- [Comparison with Alternatives](#comparison-with-alternatives)
- [Language Implementations](#language-implementations)

---
## Why This Pattern

**It is universally understood.** MVC with a service layer is the most widely recognized server structure in the industry. A developer can recognize the structure when joining a project. An AI agent trained on decades of MVC code can generate idiomatic contributions on the first attempt.

**It prevents fat controllers.** Classic MVC gives business logic no dedicated layer. Controllers can accumulate thousands of lines that mix parsing with rules. In this architecture, the service layer holds business logic. Controllers translate and delegate. Services apply the business rules.

**It makes transport a detail.** Business logic sits below the transport boundary. The same services run behind an HTTP server, a serverless function, a webhook handler, a cron job, or a CLI. The services do not branch by transport. This lets an application run in multiple environments without a separate implementation for each one.

## The Layers

| Layer | Does | Does not do |
|---|---|---|
| **Interface** | Converts a transport-specific input (HTTP request, serverless event, webhook payload) into the standardized internal request, and the standardized response back out | Business logic, validation, data access |
| **Controller** | Extracts input, runs model validation, builds the data transfer object, delegates to the service, maps the result to a standard response | Business logic, data access, transport concerns |
| **Model** | Defines data shapes, builders, validation rules, and the domain error catalog. It is pure and does no input/output | Data access, transport, orchestration |
| **Service** | Executes business rules and orchestrates operations across helper modules (database, cache, queue) | Transport concerns, raw request parsing |

Each layer has exactly one job. Anything outside that job belongs in a different layer, and the question "where does this code go" always has one answer.

Controllers are held to a size discipline: an action is a short, uniform sequence (extract, validate, build, delegate, map) of a few dozen lines. A controller growing past that is business logic leaking upward.

## Request Flow

```
Client request
  -> Interface   (transport adapter: standardize the input)
  -> Controller  (extract, validate via model, build DTO, delegate)
  -> Service     (business rules; helper modules via the container)
  <- envelope    { success, data | error }
  <- Interface   (convert the envelope to the transport's response format)
```

The envelope in the middle has the same structure each helper module returns. See [Error Handling](error-handling.md). One envelope shape extends from the deepest module to the interface boundary. This avoids extra translation layers and loss of information.

## The One-Shape Rule for Data Transfer

Data crosses layer boundaries in **data transfer objects** (DTOs), and each entity has exactly **one** canonical DTO builder used for create, update, and read alike. The difference between operations is which fields are populated, not which builder is called.

Three rules carry the discipline:

- **Absent means absent.** A field that was not provided does not appear in the object at all: not as null, not as a placeholder. This preserves the distinction between "not sent" and "set to empty", which matters most on partial updates.
- **Public shapes derive from internal shapes.** The outward-facing version of an entity is produced by filtering the full internal object, never rebuilt from scratch. A subset cannot drift from its superset.
- **Explicit fields over passthrough.** The builder names every field it accepts. The signature documents the shape. A builder that accepts an opaque object hides the contract.

Server-only fields extend the shared base shape by composition. The base model defines the shape that all platforms share. The server model layer adds fields without redefining the base.

## Layer Dependency Rules

Dependencies point strictly downward:

```
Interfaces  ->  Controllers  ->  Models + Services  ->  Helper modules  ->  Wrapped external libraries
```

- A controller never calls another entity's service directly. The service layer handles cross-entity orchestration.
- A model imports nothing from server layers. It is pure and clients can share it.
- No layer above the helper modules imports an external library. See [Third-Party Libraries](third-party-libraries.md).

The rules are mechanical enough to check in review: an import statement that points sideways or upward is wrong regardless of the justification.

## Comparison with Alternatives

| Approach | Strength | Why not chosen |
|---|---|---|
| **MVC + Service (this framework)** | Universal recognition, strict boundaries, AI-friendly | Slightly more files per entity, accepted deliberately |
| Hexagonal / ports-and-adapters | Very clean separation | More overhead than most applications need, and far less training data for AI agents |
| Unstructured serverless functions | Fast start | Duplicated logic across handlers that becomes unmanageable at scale |
| Fat controllers | Fewest files on day one | Business logic mixes with transport and cannot be tested without a transport mock |

## Language Implementations

| Language | Document |
|---|---|
| JavaScript | [`languages/js/server/`](../languages/js/server/server-loader.md) (loader, interfaces, controllers, services, models) and [`languages/js/dto-philosophy.md`](../languages/js/dto-philosophy.md) |
