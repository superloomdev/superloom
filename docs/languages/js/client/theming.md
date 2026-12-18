# Theming

> **Language:** JavaScript

The theming system takes a template and a stack of layered values, derives a complete theme through the token contract, and emits platform-ready tokens. The pipeline is pure JavaScript: no CSS variables, no build-time magic, no framework dependency. React bindings arrive through an extension module with a transform seam that keeps app-specific logic in the app. This page documents the architecture, the module and extension split, runtime re-theming, and server-driven theming.

## On This Page

- [The token contract](#the-token-contract)
- [Two tiers](#two-tiers)
- [Themes, templates, layers, profiles](#themes-templates-layers-profiles)
- [Component systems consume the contract](#component-systems-consume-the-contract)
- [Units and platforms](#units-and-platforms)
- [Font role tokens](#font-role-tokens)
- [Themes from a server](#themes-from-a-server)
- [The default template and the subset rule](#the-default-template-and-the-subset-rule)
  - [Generated artifact provenance](#generated-artifact-provenance)
- [Motion](#motion)
- [Anatomy enums](#anatomy-enums)
- [Icons](#icons)
- [The role grid](#the-role-grid)
- [What is not a token, and why](#what-is-not-a-token-and-why)
- [The Cascade: Layers, Not Modes](#the-cascade-layers-not-modes)
- [Resolve Then Emit](#resolve-then-emit)
- [Module, Extension, App](#module-extension-app)
- [Runtime Re-Theming](#runtime-re-theming)
- [Emission Options](#emission-options)
- [Contextual UI Layers](#contextual-ui-layers)
- [Further Reading](#further-reading)

---
## The token contract

A theme in Superloom is a set of named values. The names come from one place: the **token contract**, published by the Themer package and read through `Themer.getContract()`. The contract lists every token Superloom knows, its group, its tier, and its value type. It contains no values.

Nothing else defines a token name. A component system imports the contract and declares which tokens it requires. A theme supplies values for contract tokens. A server that sends a theme sends values for contract tokens. The names are fixed above every component system. The same theme works with any Superloom component system. A new component system needs no new names.

The contract's vocabulary comes from the IBM Carbon Design System v11 token set. The contract converts these names to snake_case and omits Carbon's web-only concepts. It makes two additions: font role tokens and structure knobs. Superloom invents no token name. If a design system needs a token the contract lacks, extend the contract through a governed change and increment its version. A token name local to a component library is a violation.

---

## Two tiers

| Tier | What | Examples | If missing from a theme |
|---|---|---|---|
| value | colors, spacing, sizes, type sets, font roles, icons | `color.interactive`, `spacing.spacing_05`, `type.body01`, `font.family.sans`, `icon.close` | an error at component system build time when the library requires it |
| structure | things design systems normally hardcode: corner radius, border width, focus ring, motion, press feedback, anatomy choices, shadow recipes, breakpoints | `shape.radius_04`, `border.width_01`, `focus.width`, `motion.duration_fast_01`, `feedback.press`, `anatomy.label`, `shadow.level_01`, `breakpoint.md` | falls back to the default template's value |

A reference theme sets structure knobs to its design system's canonical values (Carbon: radius 0, highlight press feedback). A brand layer may override any knob. "Carbon anatomy with soft corners" is one structure token in a layer, and it is not pure Carbon, which is allowed and explicit.

Geometry that cannot be a number (a trapezoid call to action, a cloud-shaped field) is not a token. It is a different component system.

The template supplies geometry tokens (sizes, spacing, radius, border widths). Switching the template changes geometry with no component edit. A component reads `size.size_medium` and the template decides whether that is 40 (Carbon) or another value. A geometry oracle applies to one design system, never to others. The Carbon oracle validates Carbon defaults. A custom template needs no oracle. Its only check is contract validity: the token exists and resolves.

---

## Themes, templates, layers, profiles

- A **theme** is a file of values for the contract: `{ polarity, scales, tokens, meta }`. Values are canonical and unit-free (see Units and platforms).
- A **template** is a complete theme used as the base of a derivation. Every reference theme is a template.
- A **layer** is a sparse theme: only the tokens that differ. A brand is a layer. A dark mode is a layer or a different template.
- A **profile** is a named, versioned set of reference templates with identity: `{ id, contract_version, reference, schemes }`. `js-client-helper-themer-template-carbon` is a profile with four schemes. Two templates ship, `carbon` and `default`. Behavior values such as a floating label, a ripple and a growing switch handle are enum values that any template or brand layer may pin.
- The **default template** is Superloom's own complete, neutral theme, shipped as `js-client-helper-themer-template-default`. Every contract key has a value in it, derived through the engine's rules and generators wherever possible. A reference theme package completes each scheme from it at generation time. The package lists the keys it took in `from_default`. Each published scheme is complete and the source of every value is visible. The default template is the seed of Superloom's own signature design system, which will be built as a template alone.

**Exactly one template package per design system.** Light and dark schemes live inside the template as schemes. A design system never spreads across several packages. **A template is theme plus icons.** The template data carries every value, enum choice, and glyph a component system needs. An application that installs one template has a complete design system. Only fonts stay outside. They are binary files that each platform loads through its own loader. The theme names the family and the host installs the font package (see [Fonts](fonts.md)).

The engine derives with `buildTheme(template, layers, 'native')`. A token absent from every layer takes the template's value. That is the only runtime fallback. Completion from the default template happens in data, before publication, never inside a component.

Replacing the template changes the visual system. Adding a layer adjusts it. An application exposes both operations and never rebuilds the template when a layer changes.

---

## Component systems consume the contract

A component system is a library whose components read tokens through the component context and nothing else. It never contains a color literal, never reads a token by a name outside the contract, and never falls back from one token to another.

At build time the system calls `Themer.validateContract(built, { required, supported })`:

- If the theme lacks a required token, one `TypeError` names all missing tokens. The system refuses to build.
- If the theme has tokens the system does not support, one warning lists all such tokens. The build continues.

Both lists are data the library exports, so a theme can be checked against a component system without rendering. Under strict mode (`STRICT_TOKENS`) an unknown utility name throws at render, which makes a headless roster walk a proof that every component's every token exists.

A component system fixes anatomy and behavior. It defines which parts a component has, how they nest, and how they respond to input and assistive technology. It also defines how surfaces nest. Everything else is a token.

---

## Units and platforms

Resolve produces canonical, unit-free values. Numbers express pixels at `scales.base_font_size`, milliseconds for durations, or plain integers for weights. Colors are lowercase hex or `rgba()` strings. Curves use one of three shapes. A bezier has four numbers, a spring has stiffness, damping, and mass, and segments list beziers in order with split points. A viewport-relative length is `{ viewport: true, vw }`. Emit projects the values for each platform. Web writes `rem`, `vw`, and `cubic-bezier()`. Native writes numbers and objects. The component system turns `vw` into pixels using the window width. A React Native Web component system always requests the `native` projection, including in the browser. React Native Web turns numbers into CSS itself.

A theme therefore never contains a unit string. `'0.875rem'`, `'2vw'`, `'70ms'`, and a CSS font stack are all invalid values. `validateContract` reports them as `CONTRACT_INVALID_VALUE`, and repositories gate them in CI. No token has two hand-authored values for two platforms. The engine or component system projects every platform difference from one canonical value.

Shadows are lists of layers, each `{ x, y, blur, spread, color, inset? }`. Both platforms receive the whole list. Web receives a CSS `box-shadow` value. Native receives React Native's `boxShadow` style prop (New Architecture, React Native 0.76 or later). Nothing is dropped and nothing is approximated.

---

## Font role tokens

A type set names a font **role** (`sans`, `serif`, `mono`), not a family. `font.family.<role>` maps the role to a family name the host has registered with the font module. The engine passes the role through untranslated. The component system resolves the role to a family through `font.family.*`. The font module resolves the family to the platform's registered name. A theme sent as JSON can therefore switch a brand's typeface by changing one string.

---

## Themes from a server

A theme or a layer is plain JSON in the contract vocabulary. A server stores it, validates it with the same `validateContract` (the Themer package has no React or DOM dependency), and sends it. The client adds it to its layer stack. The server never sends derivation rules, code, or font files. It sends values for names both sides already agree on.

---

## The default template and the subset rule

Superloom is its own token system. Its vocabulary was seeded from Carbon's names and is extended with generic keys of its own. A design system is a **subset**: a reference theme defines the keys its design system has a concept for and nothing else.

Completeness comes from the default template. `js-client-helper-themer-template-default` is one neutral theme in which every contract key has a value. Colors use `rampStep` rules over a neutral gray ramp. Type sets come from `stepPairIncrement` and spacing from `miniUnit`. Every structure knob has an identity default (radius named by its value, state-layer opacities 0, tint 0, one shadow level). Every anatomy enum holds the plainest value. The icon group carries a complete open-source set. A reference theme package's generator completes each scheme from the default and records the keys it took in `from_default`. Two assertions prove a reference theme complete. The parity oracle checks that the theme reproduces every value its design system defines exactly at the Superloom key. The other assertion checks that every key the design system does not define is in `from_default`.

This is not a fallback. A fallback is a value a component substitutes at render time when the theme is silent, which hides an incomplete theme. The default template is a published theme. The substitution happens in data before publication. `from_default` and `stats.source.default` say exactly where it happened. A component system still requires its `REQUIRED_TOKENS`. If a hand-written theme lacks one, the component system still refuses to build it. The system may report keys it reads from `from_default` at debug level. This lets an author see what the design system left to Superloom.

### Generated artifact provenance

A generated reference theme package (e.g., Carbon) completes its schemes from the default template at generation time. The default template can be republished at the same version with corrected values. Unless the reference package regenerates, it keeps stale values for every key it completed from the old default. A consumer clean install fetches the corrected default and stale generated package side by side. Nothing detects the mismatch.

Generated packages prevent this by recording source provenance in their metadata: the default package version, the default distribution shasum, and the generator schema revision. A generator check compares the installed default shasum against the registry shasum and refuses to write on mismatch. A generated-artifact test regenerates into a temporary directory and byte-compares every committed data file against the regeneration output. After a same-version default republish, every shipped downstream generated package is regenerated and republished at the same version, and every consumer lockfile is refreshed. Generated icon values carry the same provenance: the upstream icon package name and version, and a regenerate-and-diff test.

Template updates follow one procedure, contract first. Define the contract before writing any component. If component work needs a token the contract lacks, queue it as a contract request. Never invent the token locally. At a milestone, apply the queued requests as one contract version bump. Regenerate and republish every shipped template in dependency order (engine, default, then each shipped reference template). Revalidate every consumer. If measurement finds a wrong template *value*, follow the same path: fix the template, regenerate, and republish.

---

## Motion

Motion has two halves. Curves and timings are data tokens. Durations use milliseconds. Curves have three kinds: a **bezier** (`[x1, y1, x2, y2]`), a **spring** (`{ spring: true, stiffness, damping, mass }`), and **segments**. The segments shape is `{ segments: true, curves: [[t, [x1, y1, x2, y2]], ...] }`, an ordered list of beziers with split points. Every curve in Carbon is one of the three. Both platforms render all three. React Native uses `Easing.bezier`, `Animated.spring`, and a sequenced bezier list. The web uses `cubic-bezier()` and `linear()`.

Choreography is the component system: what animates, in which order, and which part moves. The component library implements the three curve interpreters once, in `parts/motion.js`, and every component animates through them. A new curve value is a theme edit. A new curve kind is a new interpreter, which is a component release plus a contract version.

The core Themer defines and validates motion token shapes (durations, bezier arrays, spring objects, segments). It does not interpret them into platform API calls. That interpretation lives in the component system: `parts/motion.js` converts tokens to `Easing.bezier`, `Animated.spring` parameters, and sequenced bezier lists. A platform may provide a native animation, such as React Native's `Modal` `animationType`. The component system should still drive the animation through motion tokens instead of relying on a platform default. This keeps the animation theme-driven and consistent across design systems.

Where design systems differ on a discrete behavior, an enum token names the choice. The component system implements every listed value. `feedback.press` selects `highlight`, `opacity`, or `ripple`. Highlight swaps to hover and active colors. Opacity paints a state layer at `state.*` opacities. A ripple spreads radially from the touch point. `feedback.focus_trigger` selects `any` or `keyboard`: draw a focus ring at every focus or only at keyboard focus. The ring's width, offset, and color are role-grid cells.

Stacking magnitudes are structure tokens. The `stacking.*` group (contract version 3) names the five ordered surfaces: `dropdown`, `modal`, `header`, `overlay`, and `floating`. Each template supplies the numbers its design system publishes, such as Carbon's z-index utility map. If the system orders by elevation instead, use the default template's value. Which surface a component occupies stays in the component library, not in a token.

---

## Anatomy enums

Two design systems can draw the same component with different shapes. The choice is an enum token in the `anatomy` group (contract version 4, structure tier). The component implements every value. The template picks one. A brand layer may pick another. Enum values are named by what they do, never by a system.

| Token | Values | Decides |
|---|---|---|
| `anatomy.label` | `above`, `floating` | whether a field label sits above the field or floats into its border |
| `anatomy.switch_handle` | `fixed`, `grows` | whether a switch handle keeps its size or grows when on |
| `anatomy.status_marker` | `bar_icon`, `plain` | whether a status surface shows a leading bar plus icon or a plain icon |
| `anatomy.dialog_actions` | `stretched`, `trailing` | whether dialog action buttons stretch across the footer or sit trailing |
| `anatomy.slider_handle` | `round`, `bar` | whether a slider handle is a disc or a bar |
| `anatomy.button_label` | `top`, `center` | whether a button taller than the default height keeps its label where the default height puts it or centers it |

A layout choice for only some component sizes or kinds is an anatomy choice, even when only one reference states it. If a component hard-codes one system's rule, it draws that rule under every template.

The `feedback` group (`press`, `field`, `focus_trigger`) is the older enum group and follows the same rule. An enum decides structure or behavior. An icon role decides which drawing a part shows (see Icons). A role-grid cell decides how a part looks in each state (see The role grid). An anatomy neither system has an answer for takes the plainest value in the default template. If no listed value can express a shape, it is a new value. It requires a component release and a contract version. Record it as a contract request until the next bump.

---

## Icons

Icons are the third piece of a theme, after values and enums. The `icon` group (contract version 4, value tier, type `icon`) holds one token per semantic name. Examples include `icon.close`, `icon.chevron_down`, and `icon.warning`. Each value is SVG path data:

```text
{ icon: true, viewBox: '0 0 32 32', paths: [{ d, fillRule? }], sizes?: { '16': { viewBox, paths }, '20': { viewBox, paths }, '24': { viewBox, paths } } }
```

The `icon: true` marker follows the engine's convention for object-valued literals (`shadow: true`, `spring: true`, `viewport: true`, `segments: true`). The marker tells the resolver that the object is a value, not a rule. Icons contain paths only, with no other SVG elements or colors. The component system passes its color token as the fill. If the upstream set publishes size-tuned variants, `sizes` holds them. Each has its own `viewBox` because small glyphs often use a separate grid. A 16-pixel icon uses the set's own 16-pixel glyph, not a shrunk 32. The validator checks the shape, a non-empty `d`, and a well-formed `viewBox`. Emit passes the value through unchanged on every platform.

A template's generator produces icon values once from a pinned upstream icon package, at generation time and never at runtime. The generator owns the conversion rules. It keeps `path` elements and converts `circle` and `rect` to equivalent paths. It drops foreign-object fallbacks and transparent helper paths. A test asserts that no mapped icon needed anything the generator dropped. Redistributed icon sets carry their license in the template package's `NOTICE`. The mapping from semantic names to upstream glyphs is the one hand-authored table. It sits beside the component library's roster. Every template supplies every name in the mapping. If a set lacks a name, record that fact. Never draw the glyph silently from another set.

A brand overrides icons the way it overrides any token. A sparse layer with five `icon.*` values changes five glyphs and leaves the rest to the template. A theme sent from a server carries its icons as the same JSON, validated by the same `validateContract`.

Some icon names are roles rather than glyphs. `icon.dropdown_indicator` names a select's trailing indicator. `icon.invalid` names the invalid marker of a field or a selection control. `icon.checked_indicator` and `icon.mixed_indicator` name a checkbox's marks. A component asks for the role. Each template answers with the drawing its own design system uses there. For example, one system's select draws a 10 x 5 triangle and its checkbox draws a check from two rectangles. If the reference component draws its own shape instead of an icon-set glyph, the template carries that drawing for the role. The generator converts it to path data and records it in the template's icon provenance. The role is exact without changing the plain glyph of the same shape that other components use.

---

## The role grid

A component family declares role tokens for each part and state it draws. There is one token per property: color, width, space, type set, and elevation. The grid covers the `field` family (text input, select, and later field-like components) and each `button` kind. It also covers the `selection` family (checkbox, later radio and switch). The contract publishes it as `getContract().grid`. A component reads only the cells for its current state. Each design system's differences are template data, never branches in a component. A ring can sit inside the edge or 2px outside it. An outline can darken on hover and thicken on focus. One system can draw a hover fill that another does not. A filled button can gain elevation on hover.

- A cell exists where a reference system's own component tokens or styles name that part, state and property, or where two references measurably differ. A state no reference distinguishes reads its rest value, resolved by the template at generation time.
- The grid defines a cell at family level. A member cell (`text_input_container_hover`, `select_outline_disabled`, `select_indicator_focus`) exists only if a reference gives one member a value different from its family's value. Every other template answers that cell with the family's value.
- Every template answers every cell. A neutral or reference-shaped template aliases each cell to the semantic token the part draws in. A template generated from a design system's component token files fills each cell from those files. It never completes a cell from another template.
- If a design system specifies a role at an opacity, the color stays translucent (`rgba`) and exact over any backdrop. Examples include a disabled label at 38% and a disabled outline at 12%. For a hover or pressed fill of an opaque container, flatten the state layer over that container. If the reference draws its hover layer under its pressed layer, the pressed state stacks both.
- `feedback.focus_trigger` (`any` | `keyboard`) decides whether a ring shows on every focus or only on keyboard focus. A field shows its focus state on any focus under every system.

The template audit (`auditRoles`) reads every button label over its own fill in each state that shows it. It composites translucent color over the page first. It keeps each enabled cell distinct from its disabled one. If a reference itself draws a value below the minimum, the template tests list it as an exception and assert that it remains reproducible.

---

## What is not a token, and why

A concept that is not a plain data token has exactly one of three causes.

- **Platform:** React Native cannot render it on iOS or Android at the supported floor (variable-font axes, backdrop blur). Only this cause permits an exception. Record each exception in the plan's exception register with owner approval. Revisit it at every floor change.
- **Web-only form:** The concept exists everywhere but arrives in a web-shaped unit (`rem`, `vw`, media queries, font stacks). The engine or the component system projects it. It is never an exception.
- **Anatomy:** A number cannot carry structural behavior such as choreography, a component's surface in the stacking order, ripple spread, grid layout, or focus movement. Structural behavior lives in the component system. If design systems differ, a generic enum selects it. The stacking magnitudes themselves are `stacking.*` tokens.

---

## The Cascade: Layers, Not Modes

The engine resolves a theme from a stack of layers, not from a base-and-variant pair. Each layer is a sparse object with a name, a polarity (`light` or `dark`), a set of token overrides, and optional scale overrides.

```text
Layer 0 (base)     - complete fallback, every seed present
Layer 1 (variant)  - partial override, only what differs
Layer 2 (accent)   - partial override, only the accent color
  |
  v  buildTheme(template, [layer0, layer1, layer2], platform)
{ color, dimension, font, ... }  (flat emitted token map)
```

Layers merge in order: later layers win on conflict. This replaces the older base-plus-variant merge with a general cascade that handles any number of overlays. A dark mode is a layer, a tenant brand is a layer, an accent swap is a layer.

The engine caches derived results by a composite key: the per-instance state identity, the template identity, the serialized layers array, and the normalized emission options. Passing a fresh array with equal content is a cache hit only when the template identity and emission options also match. Templates are immutable inputs. Changing template metadata creates a new template identity and invalidates the cache. The extension is prop-driven: it re-derives when the `template` or `layers` prop reference changes. An `update_layers` override API remains available for imperative use, but the primary flow is props in, derived theme out.

---

## Resolve Then Emit

The engine splits the work into two stages:

1. **Resolve** produces canonical, unit-free values. A spacing token is the number `16`, not `'1rem'` and not `16`-with-an-implied-unit. Color ramps are computed, contrast pairs are selected, type sets are resolved to objects with absolute line heights.

2. **Emit** projects those values onto one platform. Web wants `'1rem'` and a `box-shadow` string. React Native wants `16` and a style object.

One derivation produces two projections. There is no second theme to keep in step. One table holds the platform differences instead of scattering them through the token values.

---

## Module, Extension, App

The extension module owns the generic React plumbing. The app owns everything that is specific to its vocabulary, fonts, or component library. The seam between them is the `transform` prop on `ThemeProvider`.

| | Engine | Extension | App |
|---|---|---|---|
| What it is | Pure JS token engine | React bindings | Host code |
| Knows about | Templates, layers, tokens | React context, hooks, state | Token bridging, fonts, components |
| Does not know about | React, any vocabulary | Any specific vocabulary, fonts, components | The engine internals |
| Exports | `buildTheme`, `getCacheStats`, `clearCache` | `ThemeProvider`, `useTheme`, `useTokens`, `useThemeController`, `ThemeContext` | App-shaped hooks and provider |

The `transform` function runs inside the extension's `useMemo`, so it recomputes only when inputs change. It receives the engine's built result and the current layers, and returns an object whose fields are merged into the context value. In this function the app maps the engine's flat token map to its own vocabulary (`{ Color, Dimension, Font }`). It validates font families against the font core registry and builds the themed component library.

The extension's `useThemeController()` returns the full context value, including everything the transform added. The app wraps this with its own hook that shapes the API for consumers.

---

## Runtime Re-Theming

The extension's `ThemeProvider` is prop-driven. If the `template` or `layers` prop reference changes, the provider derives a new theme through the engine and re-renders the entire subtree. The app wrapper owns profile, scheme, and brand selection state, derives the template and layers from that state, and passes them as props. An `update_layers` override API remains available in the extension context for imperative use, but the primary flow is prop-driven.

Each app shape mounts its own `ThemeProvider` with its own base and variant layers. Switching shapes re-themes the entire subtree. This is the mechanism for per-tenant branding, dark mode, and live accent changes.

---

## Emission Options

The engine's `emit` stage accepts an optional fourth argument: a normalized options object that selects platform-specific behavior without coupling the engine to any platform's API. Omitted options normalize to legacy defaults and produce output identical to the existing three-argument call.

Options that affect output join the cache key alongside the resolved-object identity, template identity, and platform string. Two calls with semantically equivalent options (one omitted, one explicitly defaulted) share a cache entry. Changing template metadata creates a new template identity and a new cache entry.

The host selects a supported mode. The pure engine does not inspect React Native or the OS. Unsupported capabilities are reported through loss metadata, not silently dropped.

---

## Contextual UI Layers

A **contextual UI layer** is distinct from a cascade layer. Cascade layers are theme overrides merged during resolution. Contextual UI layers are surface selection: background, field, border, and interaction tokens chosen based on nesting depth.

Carbon uses a base layer plus layer-01, layer-02, and layer-03. A component library maps its provider numbering to these surface levels. The provider is a context carrier, not a visual wrapper: it stores a level and descendants read it to select the correct surface token set.

Contextual layers, cast shadows, and overlay stacking are separate concepts. A contextual layer selects a background color. A cast shadow is a visual effect. Overlay stacking and backdrop are z-order and dimming. None implies the others.

---

## Further Reading

- [Fonts](fonts.md) - The font contract: theme names families, host loads files
- [Components](components.md) - How components consume theme tokens
- [Client Loader](client-loader.md) - How the themer and extension enter the `Lib` container
- Themer module `README.md` - Installation and quick start
- Themer module `docs/api.md` - Full API reference
- Themer module `docs/template.md` - Template authoring reference
- Themer module `docs/schemas.md` - Layer and template schema validation
- Themer module `docs/philosophy.md` - Design philosophy
- Themer extension `README.md` - Extension quick start and transform seam
- Themer extension `docs/api.md` - ThemeProvider, hooks, context reference
- Themer extension `docs/philosophy.md` - Extension pattern rationale
