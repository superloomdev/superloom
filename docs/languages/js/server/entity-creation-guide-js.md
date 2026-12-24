# Entity Creation Guide

> **Language:** [JavaScript](entity-creation-guide-js)
>
> **When to read this.** Actually building an entity, or migrating a legacy one. File-by-file templates, full model/server/controller/service contracts. For the 15-minute overview first, read [`Creating Entities (JavaScript)`](../../../guide/creating-entities-js.md) and come back here when you start writing files.

Complete walkthrough for creating a new domain entity in a Superloom project, from base model through server extensions to controller and service.

## On This Page

- [Overview](#overview)
- [Phase 1 - Base Model Creation](#phase-1-base-model-creation)
  - [Step 1: Create Directory Structure](#step-1-create-directory-structure)
  - [Step 2: Create Config Module](#step-2-create-config-module)
  - [Step 3: Create Errors Module](#step-3-create-errors-module)
  - [Step 4: Create Data Module](#step-4-create-data-module)
  - [Step 5: Create Process Module](#step-5-create-process-module)
  - [Step 6: Create Validation Module](#step-6-create-validation-module)
  - [Step 7: Create Index Module](#step-7-create-index-module)
  - [Step 8: Update Package Index](#step-8-update-package-index)
- [Phase 2 - Server Extensions (Optional)](#phase-2-server-extensions-optional)
  - [Step 1: Create Server Model Directory](#step-1-create-server-model-directory)
  - [Step 2: Create Server Data Module](#step-2-create-server-data-module)
  - [Step 3: Create Server Index Module](#step-3-create-server-index-module)
  - [Step 4: Update Server Package Index](#step-4-update-server-package-index)
- [Phase 3 - Service and Controller](#phase-3-service-and-controller)
  - [Step 1: Create Service Module](#step-1-create-service-module)
  - [Step 2: Create Controller Module](#step-2-create-controller-module)
- [Phase 4 - Update Server Loader](#phase-4-update-server-loader)
- [Checklist](#checklist)
  - [Base Model](#base-model)
  - [Server Extensions (if needed)](#server-extensions-if-needed)
  - [Server Layers](#server-layers)
  - [Testing](#testing)
- [Key Principles Summary](#key-principles-summary)

---
## Overview

Creating a new entity involves building across multiple layers:

```
model/[entity]/                          # Base model (pure, IO-free, shared)
  index.js                               #   Package entry point (exports constructor)
  [entity].config.js                     #   Domain constants
  [entity].data.js                       #   Entity builders + DTOs
  [entity].errors.js                     #   Error catalog
  [entity].process.js                    #   Pure business logic
  [entity].validation.js                 #   Validation rules

model-server/[entity]/                   # Server extensions (optional)
  index.js                               #   Package entry point
  [entity].data.js                       #   Server-only data methods
  [entity].process.js                    #   Server-only business logic
  ...

server/service/[entity].service.js       # Business logic, orchestration
server/controller/[entity].controller.js # Thin adapters
```

---

## Phase 1 - Base Model Creation

### Step 1: Create Directory Structure

```bash
mkdir -p src/model/[entity]
mkdir -p src/model/[entity]/_test
```

### Step 2: Create Config Module

**File:** `src/model/[entity]/[entity].config.js`

```javascript
// Info: Domain constants and rules for [Entity] entity
// Pattern: Plain object export (no loader needed)

export default {

  // Entity-specific limits
  MAX_NAME_LENGTH: 100,
  MIN_NAME_LENGTH: 2,

  // Status values
  STATUS_ACTIVE: 'active',
  STATUS_INACTIVE: 'inactive',

  // Regex patterns
  NAME_PATTERN: /^[a-zA-Z0-9\s-_]+$/

};
```

### Step 3: Create Errors Module

**File:** `src/model/[entity]/[entity].errors.js`

```javascript
// Info: Error catalog for [Entity] entity
// Pattern: Plain object export (no loader needed)

export default {

  NAME_REQUIRED: {
    code: 'ENTITY_NAME_REQUIRED',
    message: 'Name is required',
    status: 400
  },

  NAME_INVALID: {
    code: 'ENTITY_NAME_INVALID',
    message: 'Name contains invalid characters',
    status: 400
  },

  NOT_FOUND: {
    code: 'ENTITY_NOT_FOUND',
    message: 'Entity not found',
    status: 404
  }

};
```

### Step 4: Create Data Module

**File:** `src/model/[entity]/[entity].data.js`

```javascript
// Info: [Entity] Data Module - Canonical entity constructors and DTOs
// Pattern: Standard Module Structure
// Dependencies: Lib.Utils, CONFIG

let Lib;
let CONFIG;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + CONFIG for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - domain config for this module
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config) {

    // Keep the container and the config for the functions of this module
    Lib = shared_libs;
    CONFIG = config;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return EntityData;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityData = {

  /********************************************************************
  Create a complete [Entity] data object

  @param {String} name - Entity name
  @param {Object} options - Additional options

  @return {Object} - Complete entity data
  *********************************************************************/
  create: function (name, options) {

    // Read the time one time, so both timestamps are equal
    const now = Date.now();

    // Return the complete entity
    return {
      id: options.id || null,  /* assigned by database */
      name: name,
      status: options.status || CONFIG.STATUS_ACTIVE,
      created_at: now,
      updated_at: now
    };

  },


  /********************************************************************
  Create a partial update shape

  @param {Object} fields - Fields to update

  @return {Object} - Update data object
  *********************************************************************/
  createUpdate: function (fields) {

    // Start with no field
    const update = {};

    // Take the name when it is given
    if (fields.name !== undefined) {
      update.name = fields.name;
    }

    // Take the status when it is given
    if (fields.status !== undefined) {
      update.status = fields.status;
    }

    // Stamp the time of the update
    update.updated_at = Date.now();

    // Return the partial update
    return update;

  },


  /********************************************************************
  Convert to public output (strips server-only fields)

  @param {Object} entity - Full entity data

  @return {Object} - Public-safe data
  *********************************************************************/
  toPublic: function (entity) {

    // Return only the fields that a client can see
    return {
      id: entity.id,
      name: entity.name,
      status: entity.status,
      created_at: entity.created_at
    };

  },


  /********************************************************************
  Convert to summary output (minimal list view)

  @param {Object} entity - Full entity data

  @return {Object} - Summary data
  *********************************************************************/
  toSummary: function (entity) {

    // Return only the fields of a list row
    return {
      id: entity.id,
      name: entity.name,
      status: entity.status
    };

  }

};///////////////////////////Public Functions END///////////////////////////////
```

### Step 5: Create Process Module

**File:** `src/model/[entity]/[entity].process.js`

```javascript
// Info: [Entity] Process Module - Pure business logic
// Pattern: Standard Module Structure
// Dependencies: Lib.Utils, CONFIG

let Lib;
let CONFIG;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + CONFIG for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - domain config for this module
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config) {

    // Keep the container and the config for the functions of this module
    Lib = shared_libs;
    CONFIG = config;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return EntityProcess;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityProcess = {

  /********************************************************************
  Check if entity is active

  @param {Object} entity - Entity data

  @return {Boolean} - True if active
  *********************************************************************/
  isActive: function (entity) {

    // Return true for the active status
    return entity.status === CONFIG.STATUS_ACTIVE;

  },


  /********************************************************************
  Calculate days since creation

  @param {Object} entity - Entity data

  @return {Number} - Days since created_at
  *********************************************************************/
  getAgeInDays: function (entity) {

    // Calculate the time since creation in milliseconds
    const now = Date.now();
    const created = entity.created_at;
    const diff = now - created;

    // Return the full days
    return Math.floor(diff / (1000 * 60 * 60 * 24));

  }

};///////////////////////////Public Functions END///////////////////////////////
```

### Step 6: Create Validation Module

**File:** `src/model/[entity]/[entity].validation.js`

```javascript
// Info: [Entity] Validation Module - Input validation
// Pattern: Standard Module Structure
// Dependencies: Lib.Utils, CONFIG, ERRORS

let Lib;
let CONFIG;
let ERRORS;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + CONFIG + ERRORS for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - domain config for this module
  @param {Object} errors - error catalog for this module
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config, errors) {

    // Keep the container, the config and the error catalog for the functions of this module
    Lib = shared_libs;
    CONFIG = config;
    ERRORS = errors;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config, errors) {

  // Inject the dependencies
  loader(shared_libs, config, errors);

  // Return the public functions
  return EntityValidation;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityValidation = {

  /********************************************************************
  Validate name field

  @param {String} name - Name to validate

  @return {Object|null} - Error object or null if valid
  *********************************************************************/
  validateName: function (name) {

    // Refuse an empty name
    if (!name) {
      return ERRORS.NAME_REQUIRED;
    }

    // Refuse a name that is too short
    if (name.length < CONFIG.MIN_NAME_LENGTH) {
      return {
        ...ERRORS.NAME_INVALID,
        message: `Name must be at least ${CONFIG.MIN_NAME_LENGTH} characters`
      };
    }

    // Refuse a name with characters that are not permitted
    if (!CONFIG.NAME_PATTERN.test(name)) {
      return ERRORS.NAME_INVALID;
    }

    // Return null for a valid name
    return null;

  },


  /********************************************************************
  Validate complete create input

  @param {Object} input - Full input data

  @return {Object} - { is_valid, errors[] }
  *********************************************************************/
  validateCreate: function (input) {

    // Collect each error, so the caller gets all of them
    const errors = [];

    // Validate the name
    const nameError = this.validateName(input.name);

    // Keep the error of the name
    if (nameError) {
      errors.push(nameError);
    }

    // Return the result with its errors
    return {
      is_valid: Lib.Utils.isEmptyArray(errors),
      errors: errors
    };

  }

};///////////////////////////Public Functions END///////////////////////////////
```

### Step 7: Create Index Module

**File:** `src/model/[entity]/index.js`

```javascript
// Info: Public export surface for [Entity] base model module
// Dependencies: none (or list if any: Contact, User, etc.)
// Standard pattern: Loader receives Lib and Config Override, returns { data, errors, process, validation, _config }

import entityConfig from './[entity].config.js';
import EntityErrors from './[entity].errors.js';
import buildEntityData from './[entity].data.js';
import buildEntityProcess from './[entity].process.js';
import buildEntityValidation from './[entity].validation.js';


///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config_override) {

  // Merge domain config with env overrides
  const EntityConfig = Object.assign(
    {},
    entityConfig,
    config_override || {}
  );

  // Load Error Catalog (independent, not attached to config)
  // EntityErrors imported at top level

  // Load sub-modules with merged module-specific config
  const EntityData = buildEntityData(shared_libs, EntityConfig);
  const EntityProcess = buildEntityProcess(shared_libs, EntityConfig);
  const EntityValidation = buildEntityValidation(shared_libs, EntityConfig, EntityErrors);


  // Return Public APIs as object { data, errors, process, validation, _config }
  // Note: _config is private, for loader use only (passed to server layers)
  return {
    data: EntityData,
    errors: EntityErrors,
    process: EntityProcess,
    validation: EntityValidation,
    _config: EntityConfig
  };

};//////////////////////////// Module Exports END //////////////////////////////
```

### Step 8: Update Package Index

**File:** `src/model/index.js`

Add the new entity to the exports:

```javascript
// Info: Public export surface for the model package
// Each entity module is exported as a named property

import Contact from './contact/index.js';
import User from './user/index.js';
import Survey from './survey/index.js';
import [Entity] from './[entity]/index.js';  // Add here

export default {
  Contact,
  User,
  Survey,
  [Entity]  // Add here
};
```

---

## Phase 2 - Server Extensions (Optional)

Only needed if entity has server-only fields or logic.

### Step 1: Create Server Model Directory

```bash
mkdir -p src/model-server/[entity]
```

### Step 2: Create Server Data Module

**File:** `src/model-server/[entity]/[entity].data.js`

```javascript
// Info: [Entity] Server Data Module - Server-only extensions
// Pattern: Standard Module Structure
// Dependencies: Lib (can reference Lib.[Entity] for base methods)

let Lib;
let CONFIG;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + CONFIG for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - domain config for this module
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config) {

    // Keep the container and the config for the functions of this module
    Lib = shared_libs;
    CONFIG = config;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return EntityServerData;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityServerData = {

  /********************************************************************
  Add server-only fields to base entity

  @param {Object} base_entity - Entity from base model
  @param {String} created_by - User ID who created
  @param {String} organization_id - Organization ID

  @return {Object} - Entity with server fields added
  *********************************************************************/
  addServerFields: function (base_entity, created_by, organization_id) {

    // Return the base entity with the server fields
    return {
      ...base_entity,
      created_by: created_by,
      organization_id: organization_id,
      internal_notes: null,
      version: 1
    };

  }

};///////////////////////////Public Functions END///////////////////////////////
```

### Step 3: Create Server Index Module

**File:** `src/model-server/[entity]/index.js`

```javascript
// Info: Server-only model extensions for [Entity] entity
// Dependencies: [Entity] base (may reference Lib.[Entity] via loader)
// Standard pattern: Loader receives Lib and Config Override, returns { data, errors, process, validation, _config }

import entityConfig from './[entity].config.js';
import EntityErrors from './[entity].errors.js';
import buildEntityData from './[entity].data.js';
import buildEntityProcess from './[entity].process.js';
import buildEntityValidation from './[entity].validation.js';


///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config_module) {

  // Merge domain config with env overrides
  const EntityConfig = Object.assign(
    {},
    entityConfig,
    config_module || {}
  );

  // Load Error Catalog (independent, not attached to config)
  // EntityErrors imported at top level

  // Load sub-modules with merged module-specific config
  const EntityData = buildEntityData(shared_libs, EntityConfig);
  const EntityProcess = buildEntityProcess(shared_libs, EntityConfig);
  const EntityValidation = buildEntityValidation(shared_libs, EntityConfig, EntityErrors);


  // Return Public APIs as object { data, errors, process, validation, _config }
  // Note: _config is private, for loader use only (passed to server layers)
  return {
    data: EntityData,
    errors: EntityErrors,
    process: EntityProcess,
    validation: EntityValidation,
    _config: EntityConfig
  };

};//////////////////////////// Module Exports END //////////////////////////////
```

### Step 4: Update Server Package Index

**File:** `src/model-server/index.js`

```javascript
// Info: Server-side model extensions package

import Survey from './survey/index.js';
import [Entity] from './[entity]/index.js';  // Add here

export default {
  Survey,
  [Entity]  // Add here
};
```

---

## Phase 3 - Service and Controller

### Step 1: Create Service Module

**File:** `src/server/service/[entity].service.js`

```javascript
// Info: [Entity] Service Module - Business logic and orchestration
// Pattern: Standard Module Structure
// Dependencies: Lib, Config (receives entity config from loader)

let Lib;
let Config;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + Config for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - entity config from model
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config) {

    // Keep the container and the config for the functions of this module
    Lib = shared_libs;
    Config = config;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return EntityService;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityService = {

  /********************************************************************
  Create a new entity

  @param {Object} instance - Request execution context
  @param {Object} data - Create data

  @return {Object} - { success, data } or { success, error }
  *********************************************************************/
  createEntity: async function (instance, data) { // eslint-disable-line no-unused-vars

    // Validate via model
    const validation = Lib.[Entity].validation.validateCreate(data);

    // Return the first error of an invalid input
    if (!validation.is_valid) {
      return { success: false, error: validation.errors[0] };
    }

    // Build data object via model
    const entity_data = Lib.[Entity].data.create(data.name, {
      status: data.status
    });

    // Return (in real implementation, save to DB here)
    return { success: true, data: entity_data };

  }

};///////////////////////////Public Functions END///////////////////////////////
```

### Step 2: Create Controller Module

**File:** `src/server/controller/[entity].controller.js`

```javascript
// Info: [Entity] Controller Module - Thin adapter
// Pattern: Standard Module Structure
// Dependencies: Lib, Config

let Lib;
let Config;


/////////////////////////// Module-Loader START ////////////////////////////////

  /********************************************************************
  Loader: inject Lib + Config for this module.

  @param {Object} shared_libs - loaded libraries + models (Lib)
  @param {Object} config - entity config from model
  @return {void}
  *********************************************************************/
  const loader = function (shared_libs, config) {

    // Keep the container and the config for the functions of this module
    Lib = shared_libs;
    Config = config;

  };

//////////////////////////// Module-Loader END /////////////////////////////////



///////////////////////////// Module Exports START /////////////////////////////
export default function (shared_libs, config) {

  // Inject the dependencies
  loader(shared_libs, config);

  // Return the public functions
  return EntityController;

};//////////////////////////// Module Exports END //////////////////////////////



////////////////////////////Public Functions START//////////////////////////////
const EntityController = {

  /********************************************************************
  Handle create request

  @param {Object} instance - Request execution context
  @param {Object} request - Standardized request { body, auth, meta }

  @return {Object} - Standardized response { success, status, data, error }
  *********************************************************************/
  create: async function (instance, request) {

    // Read the fields of the request
    const { name, status } = request.body;

    // Delegate to service
    const result = await Lib.[Entity].service.createEntity(instance, {
      name: name,
      status: status
    });

    // Return an error response if the service call failed
    if (!result.success) {
      return Lib.Functions.errorResponse(result.error, result.error.status || 400);
    }

    // Transform output
    const public_data = Lib.[Entity].data.toPublic(result.data);

    // Return the created entity
    return Lib.Functions.successResponse(public_data, 201);

  }

};///////////////////////////Public Functions END///////////////////////////////
```

---

## Phase 4 - Update Server Loader

**File:** `src/server/common/loader.js`

Add to entity namespaces section:

```javascript
  // Top of loader.js (static imports):
  // import Models from '../../model/index.js';
  // import ModelsExtended from '../../model-server/index.js';
  // import build[Entity]Service from '../service/[entity].service.js';
  // import build[Entity]Controller from '../controller/[entity].controller.js';

  // ==================== ENTITY NAMESPACES START ====================== //

  // ... existing entities ...

  // [Entity]: Depends on [list dependencies]. Used by [list dependents]
  // Loads: { data, errors, process, validation, _config }
  const [Entity]Model = Models.[Entity](Lib, {});
  Lib.[Entity] = {
    data: [Entity]Model.data,
    errors: [Entity]Model.errors,
    process: [Entity]Model.process,
    validation: [Entity]Model.validation
  };

  // If entity has server extensions:
  const [Entity]ModelExtended = ModelsExtended.[Entity](Lib, {});
  Lib.[Entity] = { /* extended merges into base, key-by-key */
    data: { ...Lib.[Entity].data, ...[Entity]ModelExtended.data },
    errors: { ...Lib.[Entity].errors, ...[Entity]ModelExtended.errors },
    process: { ...Lib.[Entity].process, ...[Entity]ModelExtended.process },
    validation: { ...Lib.[Entity].validation, ...[Entity]ModelExtended.validation }
  };
  const [Entity]Config = { ...[Entity]Model._config, ...[Entity]ModelExtended._config };
  Lib.[Entity].service = build[Entity]Service(Lib, [Entity]Config);
  Lib.[Entity].controller = build[Entity]Controller(Lib, [Entity]Config);

  // If no server extensions:
  // Lib.[Entity].service = build[Entity]Service(Lib, [Entity]Model._config);
  // Lib.[Entity].controller = build[Entity]Controller(Lib, [Entity]Model._config);
```

---

## Checklist

### Base Model
- [ ] Config file created with domain constants
- [ ] Errors file created with error catalog
- [ ] Data file created with builders and DTOs
- [ ] Process file created with pure business logic
- [ ] Validation file created with validation rules
- [ ] Index file created following exact pattern
- [ ] Package index updated to export new entity

### Server Extensions (if needed)
- [ ] Server data file created with server-only methods
- [ ] Server index file created following exact pattern
- [ ] Server package index updated

### Server Layers
- [ ] Service file created with business logic (`src/server/service/[entity].service.js`)
- [ ] Controller file created with adapter logic (`src/server/controller/[entity].controller.js`)
- [ ] Loader updated with new entity (registers `Lib.[Entity].service` and `Lib.[Entity].controller`)

### Testing
- [ ] Model tests created in `_test/test.js`
- [ ] All tests passing: `node --test`

---

## Key Principles Summary

| Aspect | Rule |
|--------|------|
| **Package Index** | Returns `{ Entity: fn, ... }` - non-executed constructors |
| **Entity Execution** | `Models.Entity(Lib, {})` - called individually in loader |
| **Dependencies** | List them in the header comment. Execute them in dependency order |
| **Config Privacy** | `_config` stays in loader scope, never on `Lib.Entity` |
| **Extended Pattern** | Base → Lib → Extended → Merge → Config Merge → Service/Controller |
| **File Structure** | Follow exact 3-line header, spacing, and section patterns |
| **Module Format** | All files use identical structure: header → loader → exports → public functions |
