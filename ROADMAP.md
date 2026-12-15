# Superloom Roadmap

This file holds what Superloom plans to add, and the event that starts each item. It has no dates. An item starts when its trigger occurs.

## How This File Works

- Each item has a title, a `Trigger` line and a short text.
- The text holds the design notes that are settled and the questions that are open.
- When the work of an item ships, the item leaves this file. The docs and the module catalog then hold it.
- A product that is built on Superloom does not use this file. It records its proposed features in its own feature ledger.

## Server Modules

### Push notification module

**Trigger:** An application needs push notifications.

The `helper-push` module routes notifications. Auth owns each session row and attaches or detaches its push token.
A deleted or expired session stops routing without cleanup across modules.
If the provider revokes a token, `helper-push` removes it through the public auth API.

For users who are not logged in, keep a separate device registry outside the session store.
At login, bind the device to the session through auth, then remove the device registry row.

Auth never sends push notifications or imports `helper-push`. Retries, provider feedback, certificates and provider SDKs stay outside auth.
The push module reads session data only through the public auth API.
See also the notification dispatch module.

### SMS sending module

**Trigger:** An application needs to send SMS messages.

Follow the email pattern: a Class E module with Class F transport adapters.
The `helper-sms` module owns the message model and the `adapter.send(instance, message)` contract.
The first adapter can be `helper-sms-adapter-twilio` for the Twilio REST API or `helper-sms-adapter-aws-sns` for AWS SNS SMS.
Use the catalog verb `send`. Classify messages as transactional or promotional, as the email module does.

### Notification dispatch module

**Trigger:** An application needs to send notifications through more than one channel.

The Class E module `helper-notification` owns the recipient, message, channel preference and priority.
It dispatches through channel adapters with the contract `adapter.send(instance, notification)`.
Each adapter wraps the existing email, SMS or push module. The dispatch module coordinates these modules. It does not replace them.

### Email transport adapters

**Trigger:** An application needs an email provider other than SMTP.

The email module defines `adapter.send(instance, message)` and ships `helper-email-adapter-smtp` with Nodemailer.
Add each new transport as a Class F package when an application needs it:

- `helper-email-adapter-aws-ses`: use the AWS SES client API, not SMTP.
- `helper-email-adapter-sendgrid`: use the SendGrid client or REST API.
- `helper-email-adapter-mailgun`: use `mailgun.js`.
- `helper-email-adapter-postmark`: use `postmark`.
- `helper-email-adapter-resend`: use `resend` through its API only. Do not add an SMTP fallback.

### Identity family

**Trigger:** An application needs actor records, credentials or access control beyond the session lifecycle.

- `helper-actor` owns actor and credential records in one store. Actor fields are `tenant_id`, `actor_id`, `actor_type`, `status`, `created_at`, `updated_at` and `traits`.
  Credential fields are `tenant_id`, `actor_id`, `method`, `issuer`, `subject`, `secret_hash`, `verified_at`, `created_at` and `last_used_at`.
  Each login method gets a row unique on `(tenant_id, method, issuer, subject)`. A new route adds a `method` value, not a schema change.
  `helper-verify` confirms the code. The actor module then stamps `verified_at` on the credential and owns that state.
  Each actor type has its own instance and store adapter.
- `helper-grant` stores tuples with `tenant_id`, `subject_type`, `subject_id`, `relation`, `object_type`, `object_id`, `created_at` and `expires_at`.
  The object sets the authority boundary. There is no `scope_id` column.
  One shape handles roles, group membership, record sharing and time-limited access.
  Resolve direct tuples and one level of group membership only, rather than a Zanzibar-style graph. Index by subject and by object.
- `helper-policy` is pure, Class A or B, with no store, adapters, I/O or async work.
  It takes resolved grants and a policy model. It returns allow or deny with a reason.
  It must run on the client. The server computes the decision set and sends it with the record.
  The catalog names `checkPermission` and `checkAccess` apply.
- `helper-federation` will handle OIDC and SAML logins with one adapter per provider.
  The credential fields already reserve `method: oidc` and the provider as `issuer`.
- `helper-throttle` limits requests by address or identifier to prevent one-time code abuse.
  It uses the key-value and cache families.

**Role model:** Application code passes built-in roles, resources, actions and permissions to `helper-policy` as data.
Rows in `helper-grant` assign a role to an actor for an object.
When tenants need custom roles, rows in `helper-grant` hold those definitions too.
Stored permissions can add to built-in roles but never override them.

**Open questions:**

- Does an injected schema validate actor `traits`, or are they opaque?
- Does `helper-actor` own invitations, or does `status: invited` with a `helper-verify` token suffice?
- Does `helper-grant` expand group membership, or return raw tuples for `helper-policy` to expand?

**Order:** The vocabulary, identifier format and password hashing are done.
Add the logger `request_id` and tenant-wide index first. Next, build `helper-policy` in isolation.
Then build `helper-actor` with five stores, followed by `helper-grant` with five stores.
Build `helper-throttle` before `helper-federation`.

## Client Modules

### Analytics helper and internationalization helper

**Trigger:** A consumer of the app template needs analytics or internationalization.

The analytics helper provides `trackEvent` and `identifyUser`.
The internationalization helper connects i18next and provides context for right-to-left layout.
Follow the `react`, `rw`, `rn` and `rnw` taxonomy in the [client module guide](docs/languages/js/client/client-modules.md).

### Wrapper modules for specialized widgets

**Trigger:** An application needs a complex widget that the framework would not build itself.

Evaluate established libraries for charts, rich-text editors, calendars and date pickers as needed.
The generic component library remains first-party code.
Each wrapper exposes a Superloom API over the third-party implementation and documents how its tokens map.

### Electron desktop wrap

**Trigger:** An application needs a desktop build, such as a point-of-sale app on desktop hardware.

Electron wraps the RNW app template's web build as a single-page app.
Do not add React Native for macOS or Windows.

## Component Library and Demo Client

### Regression baselines for the component library

**Trigger:** The component library has launched.

The release gate requires all checks to pass on the final commit.
Decide whether fidelity, measurement and perceptual checks against live upstream are enough for regression testing.
The alternative is a measurement script, an `oracle-carbon.json` fixture and pixel-exact baselines from a pinned Linux container.
Those three artifacts do not exist yet. They would make regression checks independent of upstream.

### Bundle size of the demo client

**Trigger:** The demo gets its first screen with a fixed component list. The Expo SDK requirement is already met.

The showcase registers the whole roster and cannot benefit from tree shaking.
Build a screen with a fixed list and measure the change in the app bundle, not just the library bundle.

The demo uses an Expo SDK newer than 52, where Metro tree shaking first appeared as experimental.
Evaluate `EXPO_UNSTABLE_TREE_SHAKING=1` and `EXPO_UNSTABLE_METRO_OPTIMIZE_GRAPH=1` on production bundles only.
Verify `experimentalImportSupport`, which Expo enables by default from SDK 54.

## Helper-Module Maintenance

### Retire the two styler packages

**Trigger:** The next helper-module maintenance pass, or before server delivery claims coverage of the full catalog.

The `helper-themer` and `helper-themer-ext-react` pipeline replaces `helper-styler` and `helper-styler-ext-react`.
The server architecture counts 71 packages without the styler modules.
Mark both modules as deprecated in their READMEs, remove them from the client catalog and follow the module retirement workflow.
The published versions stay on the registry so existing consumers can still install them.

### One ESLint preset for all modules

**Trigger:** The next ESLint config maintenance task.

The module migration to ESM is complete, so the separate `esm` preset is no longer needed.
Move its rules into `base`, migrate its consumers to `{ base }` and remove `esm`.
Do this with the peer-dependency rule and the step-comment checker in one plan. Publish the config package first.
Publish each affected module once.

### Peer-dependency rule in the shared ESLint config

**Trigger:** The next ESLint config maintenance task.

Use `no-restricted-syntax` to cover `.length === 0`, `.length > 0`, `.length !== 0`, `=== ''` and `!== ''`.
Also cover `Object.keys(...).length` comparisons against zero.
The existing CI gates cover only the repositories that drifted. Verify the rule across the full helper-module catalog.
Do this with the preset merge and the step-comment checker in one plan. Publish the config package first.
Publish each affected module once.
