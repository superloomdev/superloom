# Server Service Modules

`server-service` modules contain **all server-side business logic and orchestration**. They are where use cases are implemented - what happens when a controller invokes an action. Services are the brain of the application.

## On This Page

- [Purpose](#purpose)
- [Design Principles](#design-principles)
- [Naming Convention](#naming-convention)
- [Typical Files](#typical-files)
  - [Typical Function Names](#typical-function-names)
  - [Per-Function Responsibilities](#per-function-responsibilities)
- [Module Initialization Pattern](#module-initialization-pattern)
- [Boundary Rules](#boundary-rules)
  - [Services may be used by](#services-may-be-used-by)
  - [Services must NOT](#services-must-not)
  - [Services may](#services-may)
- [Further Reading](#further-reading)

---
## Purpose

- Contain **all server-side application and business logic**
- Orchestrate use cases by coordinating between models, server helpers, and other services
- Receive validated DTOs from controllers and return structured envelopes (`{ success, data }` or `{ success, error }`)
- Act as the **brain** of the application - they decide *what happens* when a controller invokes an action

Domain-Driven Design often calls this layer "Application Service" or "Use Case." We use the simpler name `Service` and the directory `src/server/service/`.

---

## Design Principles

| Principle | Detail |
|---|---|
| **All business rules and orchestration here** | Nowhere else |
| **Receives `(instance, dto)` from controllers** | Execution context first and validated data second. Never pass raw request data |
| **Interacts with infrastructure only through `Lib`** | DBs, queues, cloud APIs are reached via injected helper modules |
| **Stateless per request** | No hidden global state |
| **Returns structured envelopes** | `{ success, data }` on success, `{ success, error }` on failure |
| **Transport-agnostic** | Must not know about HTTP, Lambda, Express, or any specific transport |

---

## Naming Convention

| Element | Convention |
|---|---|
| Module directory name | `[entity-name]` (singular) |
| Main file name | `[entity-name].service.js` |
| Location | `src/server/service/` |

For example, the user service lives at `src/server/service/user.service.js`.

---

## Typical Files

| File | Purpose |
|---|---|
| `[entity].service.js` | All service functions for the entity. Each function represents a complete use case or workflow |
| `index.js` | (Optional) public export surface if the service is split into multiple files |

### Typical Function Names

- `createUser(data)` - create a new user
- `getUserById(id)` - fetch user by ID
- `updateUserProfile(data)` - update profile data
- `deleteUser(id)` - soft-delete a user

### Per-Function Responsibilities

| Step | Detail |
|---|---|
| **Execute business rules and policies** | The decisions that make this entity what it is |
| **Coordinate between multiple helpers and models** | DB writes, cache updates, downstream calls |
| **Handle transactional logic** | Multi-step operations that must succeed or fail together |
| **Translate helper-module errors into domain errors** | Mandatory - see [Error Handling](../error-handling) |
| **Return a structured result** | `{ success: true, data: ... }` or `{ success: false, error: ... }` |

---

## Module Initialization Pattern

Services receive `Lib` and `Config` via the loader. They use `Lib` to access helpers and other loaded modules. They use `Config` for environment-specific behavior.

```javascript
// src/server/service/user.service.js

let Lib;
let Config;

const loader = function (shared_libs, config) {

  // Keep the container and the config for the functions of this module
  Lib = shared_libs;
  Config = config;

};

const UserService = {

  createUser: async function (instance, data) {

    // Business rule: check if email already exists
    const existing = await Lib.DB.queryRecords(instance, 'users', { email: data.email });

    // Return a domain error if the email is taken
    if (!Lib.Utils.isEmptyArray(existing)) {
      return { success: false, error: Lib.User.errors.EMAIL_ALREADY_EXISTS };
    }

    // Create record
    const record = await Lib.DB.addRecord(instance, 'users', data);

    // Return structured result
    return { success: true, data: record };

  }

};

export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return UserService;

};
```

---

## Boundary Rules

### Services may be used by

- `server-controller` only

### Services must NOT

- Be called directly by interfaces (must go through controller)
- Access raw request/response objects
- Know about HTTP status codes or transport concerns
- Import client-side code or client helpers

### Services may

- Receive the request instance as the first argument and pass it unchanged to helper modules
- Use `catalog-core` (via `Lib`)
- Use `catalog-server` (via `Lib`)
- Use `base-model` and `server-model` (via `Lib`)
- Call other services (via `Lib`)

---

## Further Reading

- [Server Controller Modules](server-controller-modules.md) - the layer that calls services
- [Server Common](server-common.md) - bootstrap, config, and the `Lib` container
- [Server Loader](server-loader.md) - how `Lib` is built and entities are registered
- [Error Handling](../error-handling) - the mandatory translation rule (helper envelope -> domain error)
- [Model Modules](model-modules.md) - the model APIs services consume
