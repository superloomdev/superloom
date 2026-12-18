# Components

> **Language:** JavaScript

The component library is one generic React Native Web library. A component owns its **anatomy** (which parts exist and how they nest) and its **behavior** (state, keyboard, focus, accessibility) and nothing else. The component reads every value it draws from a theme token. The theme picks each discrete shape choice through an enum token. The component implements every value of that enum. The theme carries each glyph as an icon token value. The library ships no colors, no font files and no icon files. A design system is a template package. A new design system requires a new template and zero component changes. The tests prove this continuously by rendering the whole roster under the two shipped templates. This page defines the vocabulary, the roster, the authoring contract, the platform model, the gates, and the accessibility contract.

## On This Page

- [Component Vocabulary](#component-vocabulary)
- [The Roster](#the-roster)
  - [Where vendor knowledge lives](#where-vendor-knowledge-lives)
- [Anatomy, Behavior, Theme](#anatomy-behavior-theme)
  - [Behaviors](#behaviors)
  - [The context seam](#the-context-seam)
- [Theme Token Contract](#theme-token-contract)
  - [Enum tokens](#enum-tokens)
  - [Icon tokens](#icon-tokens)
  - [Contract requests](#contract-requests)
- [Platforms](#platforms)
- [Component Folder](#component-folder)
- [Interaction States](#interaction-states)
- [Geometry and Fidelity](#geometry-and-fidelity)
  - [Spec as token names](#spec-as-token-names)
  - [Measurement against the upstream reference](#measurement-against-the-upstream-reference)
  - [Designed Overhang](#designed-overhang)
  - [The five gate layers](#the-five-gate-layers)
  - [Frame Ownership](#frame-ownership)
  - [Status Surface Triad](#status-surface-triad)
  - [Centered Targets](#centered-targets)
  - [Host-Safe Rendering](#host-safe-rendering)
- [Verification Speeds](#verification-speeds)
- [Native Evidence](#native-evidence)
- [Generated Documentation](#generated-documentation)
- [Accessibility Contract](#accessibility-contract)
  - [No-op props on web](#no-op-props-on-web)
  - [Platform gaps](#platform-gaps)
- [Generic vs App](#generic-vs-app)
- [Peer Dependencies](#peer-dependencies)
- [Further Reading](#further-reading)

---
## Component Vocabulary

The library uses four tiers. Atoms and molecules follow Brad Frost's atomic design taxonomy. Composites extend the hierarchy for components that compose other molecules. Providers are context-only components that render no visual output.

| Tier | Definition | Boundary |
|---|---|---|
| **Atom** | An irreducible primitive wrapping one RN element with token consumption and accessibility behavior | No composition of other library components. No domain knowledge |
| **Molecule** | A composition of atoms with interaction logic | No domain knowledge. Composes atoms only |
| **Composite** | A composition of atoms, molecules and other composites with coordination logic through React Context | No domain knowledge |
| **Provider** | A context-only component that renders no visual output and consumes no tokens | No visual output |

**Organisms and above are not library concepts.** Anything domain-aware (a product card, a cart summary, a checkout form) is an app-side component. There is no `organism/` folder because organisms are app concerns.

A **family** is the unit of specification, showcase entry, screenshot and documentation page. `Tabs`, `Tab`, `TabList`, `TabPanel` and `TabPanels` are five components in one family. If a component only makes sense inside its parent (`TabPanel` inside `Tabs`), the roster flags it `requires_parent`. The family shows, tests, and documents that component. Its sample mounts inside its parent on every host, the native walker included. If sampled alone, a track that should grow along its parent grows along whatever holds it. It grows without bound inside a native scroll view ([pitfall 116](../../../dev/pitfalls.md#_116-a-member-that-requires-its-parent-grew-without-bound-when-sampled-alone-on-native)).

A composite coordinates its children through React Context, never through `React.Children.map` plus `cloneElement`, which breaks when children are wrapped in `React.memo` or `forwardRef`. Contexts are created once per system instance, not inside a factory body, so re-theming does not orphan mounted consumers. `ErrorBoundary` is the one class component in the library, because `componentDidCatch` has no hook equivalent.

---

## The Roster

`data/roster.json` is the library's single list of components. It lists the reference design systems' upstream exports and the library's own additions, one row per component, in build order. The roster is generated as a candidate from the pinned upstream packages' real export lists, then completed by hand. The roster puts exports the library does not build in `excluded`, not in component rows. Each entry names an exclusion rule, such as a release-stage prefix, product-specific UI, a second design system, or a non-UI export. Each rule is one sentence in the roster's `rules`. The roster check requires exactly one row or exclusion for each upstream export. An upstream upgrade cannot add an unclassified export. Every column is mandatory and `scripts/roster-check.js` rejects an empty one:

| Column | Holds |
|---|---|
| `name`, `family`, `tier` | The component, its family and its tier |
| `source` | `{ package, version, export }` - the upstream export this row accounts for, or `local` |
| `description` | One sentence, written when the row is built. A placeholder on a built row fails the check |
| `platform` | `{ support, fallback }` - see [Platforms](#platforms) |
| `enums`, `behaviors` | The enum tokens the component switches on and the behaviors it composes |
| `parent` | The family root a `requires_parent` component is composed inside |
| `reference` | `{ kind: render-web / parse-rn / none, package }` - how the component is measured |
| `carbon_twin` | The upstream component the measurement compares against, or `none` |
| `diff_budget` | Perceptual-diff allowance in percent |
| `flags` | `deferred_gap`, `no_reference`, `web_only`, `requires_parent`, `superloom_decision` - each demands an explanation in `description` |
| `status` | `pending`, `built`, `measured`, `frozen` |

The registry, the showcase, the test harness and the documentation generator all iterate the roster. A component that is not a row does not exist.

### Where vendor knowledge lives

The library is generic. The names of its reference design systems appear in exactly four places. In `data/`, they appear in the roster, the icon table, and their candidate inputs. In `scripts/`, they appear in the roster and icon tooling that reads the pinned upstream packages. In `DECISIONS.md`, they appear in the prose about settled decisions and the library idea. In `_test/`, the measurement oracles import the upstream packages. The purity gate fails on any vendor name in the shipped source. It checks everything in the package's `files` allowlist except `data/roster.json`. Exceptions include a shape only one system has, a deferred anatomy, or a component with no upstream reference. Record each exception once as a roster flag with a note. The generator carries it into the documentation. A component's `notes.md` is vendor-free.

---

## Anatomy, Behavior, Theme

A component is three things kept apart:

| Concern | Lives in | Changes when |
|---|---|---|
| **Behavior** | `behaviors/` - headless hooks with no rendering | An interaction pattern is added or fixed |
| **Anatomy** | the component file - which parts exist, how they nest, which behaviors they compose, which tokens each part reads | A part is added or the nesting changes (a library release) |
| **Appearance** | the theme - every value, every enum choice, every glyph | Never in the library |

### Behaviors

A behavior is a reusable, headless hook: controllable state, press, keyboard, roving tab index, overlay, focus trap, anchored position, disclosure, compound context. A hook that owns state returns its prop getters and one flat `state` object. It publishes the state's keys as data (`useButton.stateKeys`). The tests assert that the rendered state equals the published keys. A declaration names each hook that owns no state. Behaviors import no framework. One composer builds them all from the injected React, React Native, helpers and platform answer. A component composes behaviors by name from its context. It never re-implements one inline. `behaviors/ROBOTS.md` is the compact signature reference an author reads before composing.

### The context seam

The library entry point is `createSystem(shared_libs, config, built, breakpoint, factories)`. `shared_libs` carries the frameworks the host loader imported once (`React`, `ReactNative`, `Svg` for `react-native-svg`) and the helpers (`Utils`, `Debug`, `Themer`). The library imports no framework and shares the host's single instance of each. A test hands in the web builds without a module-resolution hook. `built` is the native projection of a template and its layers. `createSystem` validates the theme against the library's declared requirements and rejects a theme built for the web projection. It builds one component context, calls every factory in `factories` with it, and returns a frozen registry. A factory is `export default function Name (ctx) { return function Name (props) { ... } }` with its spec sheet attached as `Name.spec`.

The context is the only way a component reads the theme. It provides `token`, `color`, `typeStyle`, `metric` (through the spec sheet), `enum` (checked against the contract's value list), and `icon`. It also provides `focusRing`, `pressPresentation`, and `fieldPresentation`. Each reader throws on a token the theme lacks. `pressPresentation` and `fieldPresentation` implement each value of their enums (`feedback.press`, `feedback.field` with `anatomy.label`) once, as style fragments. `focusRing` draws the ring the role grid specifies for a family, gated by `feedback.focus_trigger`. Thus each component that shows focus, press, or a field frame draws the theme's choice the same way. A part a presentation may hide (a state layer, a floating label) stays in the element tree under every value.

The context also carries the frameworks, the behaviors, the platform answer, and the registry. Platform capabilities (navigation, file access, fonts) arrive through host-injected adapters in `shared_libs`. Re-theming calls `createSystem` with a new theme and swaps the registry reference. It never mutates the previous registry.

Consumers that use a bundler (Vite, Metro) import `createSystem` directly. The public barrel exposes named exports and no default export, so a bundler can tree-shake unused components and consumers import an explicit surface.

A host that needs the whole roster imports the named factory map from `./all` and passes it to `createSystem` as `factories`. The map is data, not a second way to build the library. `createSystem` is the only build entry point. The library's CI gate fails if a package entry file declares a default export.

---

## Theme Token Contract

The Themer package owns the token contract (`Themer.getContract()`). The component library requires its tokens from that contract and declares the subset it requires and the subset it supports as exported data. `createSystem` calls `Themer.validateContract` with both lists. One `TypeError` names all missing required tokens. One warning names all unsupported provided tokens. No component source contains a color literal, a numeric size literal, a token name outside the contract, or a fallback from one token to another. A hardcoded fallback would substitute the library's design decisions and make an incomplete theme look complete. The system refuses to build so the theme author sees the gap.

Components read tokens through the context and nothing else. A read of a token the theme lacks throws at render, which makes a headless roster walk a proof that every component's every token exists.

### Enum tokens

Where design systems answer a discrete question differently, the answer is an enum token and the component implements every listed value. The theme picks the value. The component never infers it from any other token. The enum groups are `feedback` and `anatomy`. Feedback controls how the component draws press and field frames and when a focus ring shows. Anatomy controls field label position, switch handle growth, status marker drawing, stretching of dialog actions, centering of tall button labels, and slider handle shape. Enum values are named by what they do (`ripple`, `underline`, `floating`), never by a system. The roster's `enums` column records which enums a component switches on, and the test harness renders every value of each. See [Theming - Anatomy enums](theming.md#anatomy-enums) for the values.

### Icon tokens

Components draw icons by meaning: `close`, `chevron_down`, `warning`. Each semantic name is a token in the contract's `icon` group. The theme supplies its value: SVG path data with a viewBox and optional size variants. Only the `Icon` atom knows how to draw icons. It reads the token and picks the exact size variant if the theme has one. Otherwise it scales the default. It passes the color token as `fill` and renders through `react-native-svg` on every platform. The web build renders a real DOM `<svg>`, and iOS and Android draw natively. The library exports `REQUIRED_ICONS` and validates it at build time exactly like `REQUIRED_TOKENS`. If a theme lacks an icon a roster component uses, the build fails and names every missing icon. **No icon is ever substituted from another set.** A silent fallback passes every zero-console-error gate while the theme draws the wrong glyphs. That is how one design system's icons shipped under another's theme unnoticed. A brand overrides an icon with a layer, like any other token. When a component needs a new semantic name, add it to `data/icons.json` with every template's counterpart at once.

### Contract requests

A component that needs a token the contract lacks does not invent one and does not stop the batch. Queue the request with its token, requesting row, and reason. At the next milestone, apply the queued requests as one contract version bump. Then regenerate and republish every shipped template in dependency order and revalidate every consumer. Never do this mid-batch or one token at a time.

---

## Platforms

Use one file per component by default. React Native Web is the web projection. A component that reads only tokens and behaviors renders identically everywhere. The roster records a platform answer for every row:

| `platform.support` | Meaning |
|---|---|
| `both` | One implementation renders on web, iOS and Android |
| `touch_degraded` | Renders everywhere. On touch, a pointer-only affordance (hover) degrades to press, as the `fallback` says |
| `adapter` | Needs a host capability (file access) through an injected adapter. Without it the component draws nothing and reports |
| `web` / `native` | Exists on one platform class only. On the other it draws nothing and reports nothing. The roster records this |
| `split` | The component genuinely forks - see below |

A component that genuinely forks uses the **three-unit split**: `XWeb`, `XNative`, and a public `X` that is a dispatcher only. Each half declares its platforms as data. A missing half draws nothing. Only a dispatcher may read the platform. A gate fails a `Platform.OS` read anywhere else. Platform APIs arrive through host-injected adapters, never direct imports. The library has no platform-specific dependency of its own.

---

## Component Folder

Every component lives in its own folder, `component/[tier]/[family]/`, with a fixed set of files. The tests and the documentation generator read each file as data. None is decoration.

| File | Holds | Read by |
|---|---|---|
| `[name].js` (and `[name].web.js`, `[name].native.js` for a split) | Anatomy: parts, nesting, behaviors composed, tokens read per part | the system |
| `api.js` | Props with types, defaults and one-line descriptions, as data | unit tests, docs |
| `spec.js` | Geometry as token names per part (height, padding, radius, icon size, target size) and the enums the component switches on | purity gate, measurement, docs |
| `sample.js` | The states row: every state, size and enum value the showcase renders | showcase, screenshots, gates |
| `reference.js` | How to render or parse the upstream twin for measurement. Present when `reference.kind` is not `none` | measurement |
| `notes.md` | Vendor-free prose: composition rules, gotchas, why a part exists | docs (merged into the generated page) |
| `_test/[name].test.js` | Unit and accessibility tests for the component, beside the library's shared gates. Each new assertion gets a row in the fire manifest (`_test/fixtures/assertion-integrity.json`) | `check`, `batch`, fire |

The purity gate runs on every `check`. It rejects literals where a token exists, vendor names in shipped source, platform reads outside a dispatcher, and banned accessibility props. It checks that every token name in `spec.js` is in the contract. It checks that `REQUIRED_TOKENS` and `REQUIRED_ICONS` equal the union of what the components read.

---

## Interaction States

Every interactive component supports the standard interaction-state vocabulary. Some states are persistent (selected, checked, current, expanded, invalid), others transient (hovered, pressed, focused). A component can be in several states at once. The precedence rules are per family and appear in its documentation.

| State | Meaning | Visual treatment |
|---|---|---|
| `enabled` | Default resting state | Base token values |
| `hovered` | Pointer over the component | Hover color tokens (derived by the theme, never by the component) |
| `pressed` | Component is being pressed | `feedback.press` - the theme picks `highlight`, `opacity` or `ripple` |
| `focused` | Keyboard or screen-reader focus | `feedback.focus_trigger` shows the ring on `any` focus or `keyboard` focus only. The family's role-grid cells specify the drawing |
| `disabled` | Non-interactive | Disabled color tokens |
| `loading` | Performing an async action | Non-interactive, `aria-busy`, renders a loading indicator or skeleton |
| `selected` | The active choice in a group | Authored selected token, not a pseudo-state derivation |
| `checked` | Toggle or checkbox is on | Authored checked token |
| `current` | Marks the current page or step | Authored current token |
| `expanded` | Reveals additional content | `aria-expanded` plus a visual indicator |
| `invalid` | Has a validation error | Authored invalid token |

**Selected is not pressed.** A selected tab keeps its selected treatment at rest. Pressed is a transient pointer-down visual. Both can hold at once. A border indicator is not a background fill and is not substituted for one unless the template's design system calls for an indicator border. The `focused` state renders a visible indicator on every platform.

Every state of every component appears in its `sample.js`, so the showcase, the screenshots and the gates see all of them under every template.

---

## Geometry and Fidelity

### Spec as token names

A component's geometry is declared data, not an emergent result of padding and line height. `spec.js` names every geometry value as a token reference. The template supplies the number. A raw number in a component library is one design system's opinion hardcoded, and the purity gate rejects it. Where a design system never specifies a value, the component uses a token from that system's own scale and the roster marks the row `superloom_decision`.

### Measurement against the upstream reference

Fidelity to a reference design system is measured, not transcribed. If `reference.kind` is `render-web`, the harness renders the pinned upstream web component in the same browser. It reads the computed height, paddings, border sides, radius, font size, and icon size. For `parse-rn`, it parses the pinned upstream React Native component's style objects. The library's rendering under the matching template must agree within one point. The perceptual diff of the two screenshots must stay within the row's `diff_budget`. A value read from the upstream's source stylesheet by eye is a transcription: it cannot detect upstream drift and it ratifies whatever the reader believed. Every reference is a pinned published package version recorded in the roster's `source`, and regenerating the measurement is deterministic.

A row flagged `no_reference` (a library addition with no upstream twin) is not measured against anything. It is held to contract validity, the structural and accessibility layers, and its own regression baseline, and its documentation says so. A row flagged `deferred_gap` draws the primary system's shape with another design system's tokens. Its documentation states the gap until the component implements the anatomy.

### Designed Overhang

Some reference parts paint outside the component's own box by design. A list marker hangs before the item's start edge. An overflow icon moves below its trigger. Keep the structural bounds gate and the part's position unchanged. The sample frame reserves the host's required room with a `hang` at the logical start or bottom edge. The library page and the reference page both apply it as padding on the cell body. This puts the hanging part inside the fidelity crop on both sides. A logical start flips under right-to-left, as the reference's `inset-inline-start` does.

### The five gate layers

No human decides whether a render is right. Five machine layers do, in this order, each with a recorded proof that it fires:

| Layer | Asserts |
|---|---|
| 1. Structure | The rendered DOM has the parts `spec.js` declares, with the roles and states the behaviors declare, for every sample under every template |
| 2. Measurement | Geometry agrees with the upstream reference within one point (rows with a reference) |
| 3. Perceptual diff | The screenshot differs from the reference render within `diff_budget` |
| 4. Accessibility tree | The accessibility tree is identical across templates for the same sample - a theme changes appearance, never semantics |
| 5. Regression baseline | Pixel-exact against the frozen baseline in the pinned container, once layers 1-4 have passed and the contact sheet was reviewed |

A baseline is recorded only after layers 1 to 4 pass and the batch's contact sheet has been reviewed. A baseline taken from the first render ratifies whatever that render was, including its defects, and every later comparison confirms the defect. A human report of a wrong render becomes a new automatic check, never a one-off fix.

A contrast failure names a foreground and the stack of surfaces composited behind it. Read the stack before assigning the failure to the component. If the backdrop is the template's own fill under its own link color, the pair is a template defect. Fix the data by choosing a different step for the fill, then regenerate and republish. Do not change the component or add an exception.

### Frame Ownership

A field composite (password, search, number, date, combo box, select) has exactly one frame owner. The wrapper owns the border, the focus ring, the invalid state and the disabled state. The inner text input renders unframed. Nested borders and a user-agent focus outline are defects: when the wrapper owns focus it renders the contract's focus treatment and suppresses the browser default.

The frame shape is `feedback.field`, with values `underline` (bottom border only) and `outline` (four sides). Every square corner reads the contract's zero-radius token. One brand-layer override rounds fields, buttons, tiles, notifications, and menus together. Pill shapes stay on the maximum-radius token. If a component needs a code change to look right under a brand layer, the component hard-coded structure. Fix the component. Never widen the layer.

React Native Web renders a text input as an `<input>` with an intrinsic minimum width. The atom sets `minWidth: 0` so a field can shrink to its wrapper. Composites do not patch this individually.

### Status Surface Triad

Every status surface (inline, toast, actionable, static notification, callout, error state) uses the notification triad for a `kind`. It gets fill from `color.notification_background_[kind]` and its accent (leading border, icon) from `color.support_[kind]`. It gets text from `color.text_primary` and `color.text_secondary`, and uses the inverse set for high contrast. `support_[kind]` is an accent color, never a fill. A `support_*` fill with dark text fails the contrast floor. Whether the marker is a bar plus icon or a plain icon is `anatomy.status_marker`.

### Centered Targets

Every pressable meets a minimum target from the contract's target tokens. It centers its glyph inside the hit region. Apply `alignItems` and `justifyContent` to the pressable, never to the SVG, which rejects flex properties. Every pressable has an accessible name. If the component takes `title` and the caller passes `children` (or the reverse), the button has no name. The structure layer rejects it.

### Host-Safe Rendering

| Rule | Why |
|---|---|
| A measurement that decides what renders is state, never only a ref | Writing a width to a ref triggers no render. The fit count waits for an unrelated layout and the first paint shows every item |
| A cap known before measurement applies before measurement | A `maxVisible`-style limit is data, not a measurement result. The unmeasured paint must not exceed it |
| A zero flex basis belongs to children sharing a row (`flex`). An unflexed root keeps `auto` | On a column host the main axis is vertical, so a zero basis with no growth collapses the root to zero height |
| A hosted layer's space is its host's measured box, zero until measured, never the window | A fixed layer inside a transformed stage resolves against the stage. The window is the wrong box |
| A layer sized from its space does not paint until the space is measured | Otherwise its first paint shows it at another size, and a structural gate can sample that paint |
| A surface that opens with the focus takes it in the commit its items mount | A key pressed between the open and an effect-time focus reaches the trigger and is lost |
| A decorative layer (a scroll fade, a measuring seat) is hidden from assistive technology | The accessibility tree must not change with geometry the template decides |
| If the reference keeps a pointer-only seat out of the tab order, keep it out. Examples include a clear button, a caret, or a tab's close. When focused, it still draws the contract's focus treatment | A component never shows the browser's own focus ring |
| If a focus ring is its own element, mount it at rest with a clear border. Focus paints it. The pressable sets `outlineStyle: 'none'` | A host's focus check reads an element that focus mounts as content, not as the indicator ([pitfall 129](../../../dev/pitfalls.md#_129-a-focus-ring-mounted-on-focus-read-as-content-to-a-host-s-focus-check)) |
| A part's element shape is the same in every form class and template (a header that can scroll is always a scroll container) | A layout wrapper that appears in one form changes the accessibility tree that must be identical everywhere |

---

## Verification Speeds

Verification is affordable because it runs at three speeds, and no speed does another's work:

| Speed | When | Runs |
|---|---|---|
| `check <Name>` | After every edit to one component | Lint on the changed files, the purity gate, this component's unit and accessibility tests |
| `batch` | After every 8-12 components | Run the whole unit suite and build the showcase bundle. Run browser gate layers 1-3 for the batch's families under every template. Include measurement, screenshots, a contact sheet, regenerated documentation with a diff, and a machine-generated defects list. Run the demo host's end-to-end suite against the batch head |
| `verify` | At milestones and before anything reaches `main` | Start from clean installs and run the entire suite. Run the fire runner to show each assertion fails when its behavior is disabled. Include container baselines, the demo's own verification, and the native gate |

This table prevents running the whole roster's browser suite after every component edit. That practice made each fix cost the price of the library, and the loop stalled. Scripts write numeric evidence and generate the defects list from machine output: component, check, expected, actual, location, and screenshot. Never type the evidence or extend the defects list by hand.

The library's own gates render each component in a harness built for measurement. They never render through an application host. A host finds defects a harness cannot. A width written only to a ref does not trigger a re-render after measurement. A zero flex basis can collapse a root on a column host's main axis. A hosted layer can get a size before its host reports a box. A decorative layer can appear to assistive technology. If the host suite has not run for many rows, it reports all the defects at once at the milestone. Run it at every batch close.

---

## Native Evidence

Continuous integration observes iOS and Android on simulators at every milestone. A deep link opens the in-app walker screen in the demo host. The walker renders the whole roster under every template inside an error boundary. It measures every component's layout, records which fonts actually loaded and reports as JSON. The job screenshots every family and uploads everything as artifacts. The walker reports once the layout has stayed quiet after a final confirming commit. That wait has its own limit. At the limit, the walker reports with an `unsettled` list ([pitfall 115](../../../dev/pitfalls.md#_115-a-native-walk-that-never-went-quiet-never-reported)). It lists the cells still moving, their change counts, and the sizes they move between. The gate asserts an empty `unsettled` list. It also asserts zero render errors, zero console errors and every theme-named font loaded. The same tokens produce the same numbers on every platform. Compared with the web run, height must agree within one point. Width must agree within two points on iOS and four on Android. The width allowance covers rounding, not drift. Android lays out each text run at a whole-point width. A row of runs can therefore gain up to one point per run. Report simulator evidence as simulator evidence. Real-device fidelity is a separate, later claim. Until the first simulator run has passed, the library makes no native rendering claim.

Text and field defaults differ by host. The library neutralizes them in the wrapper every text run and input uses, never per component or by a tolerance. React Native on Android adds the font's ascent and descent padding around an explicit line height. It breaks lines with a quality strategy where CSS breaks greedily. It gives a text input vertical padding and top-aligns single-line text. A field set shorter than its intrinsic height grows past its frame. On Android, the wrapper passes `includeFontPadding: false` and `textBreakStrategy: 'simple'`. On Android single-line inputs it also passes `textAlignVertical: 'center'`. For every input on every platform it passes zero `paddingTop` and `paddingBottom`. Each setting is a no-op where the default already matches CSS.

If the template hands a control to the operating system, such as a native switch, the control sits within the drawn component's geometry. The drawn label, strut, row, and state text stay. The operating system control sits at the center of the box the drawn track would occupy. The gate compares its cell like every other cell. If the host lacks the adapter the template asks for, it fails the gate. There is no exemption.

---

## Generated Documentation

At every batch close, the generator builds each family's documentation page from data the components already carry. It reads props from `api.js`, tokens and enums from `spec.js`, and states from `sample.js`. It reads behavior and accessibility from the behaviors' declared data and platforms, provenance, and exceptions from the roster. It merges that data with the family's `notes.md`, which the component's author writes in the same pass. Nobody edits a generated page. Regeneration is deterministic and the batch diff shows exactly what a component change did to its documentation. A roster flag that demands an explanation must be explained, or the batch does not close. The fixed briefing pack contains `docs/authoring.md`, `DECISIONS.md`, `behaviors/ROBOTS.md`, one exemplar folder, the current defects list, and the contact sheet. The author reads the pack, never raw logs or history.

---

## Accessibility Contract

Components meet the accessibility contract through `aria-*` props, which React Native 0.71+ accepts as first-class aliases and React Native Web forwards to the DOM. Components express state and value semantics through `aria-*` props. Do not use the deprecated `accessibilityState` or `accessibilityValue` props. React Native Web does not forward them to the DOM. `role` and `accessibilityLabel` are correct and are used directly (`accessibilityRole` only inside the Android TalkBack set). Behaviors emit these attributes. Components do not hand-write them.

| Requirement | Implementation |
|---|---|
| **Roles** | `role` on every interactive component (the full ARIA vocabulary, mapped on web and native). `accessibilityRole` only for values in the Android TalkBack set, because Android throws at mount on any other value ([pitfall 72](../../../dev/pitfalls.md#_72-an-accessibility-prop-that-worked-everywhere-else-crashed-the-android-release-build)) |
| **Labels** | `accessibilityLabel` on every component lacking a visible text label |
| **State announcement** | `aria-checked`, `aria-expanded`, `aria-disabled`, `aria-selected`, `aria-invalid`, `aria-pressed`, `aria-current` through the `a11y` translator |
| **Value semantics** | `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, `aria-valuetext` through the `a11y` translator |
| **Relationships** | `aria-controls`, `aria-labelledby`, `aria-describedby`, `aria-owns`, `aria-activedescendant` through the `a11y` translator |
| **Focus management** | Overlays that open and close (Modal, Dropdown, Popover) trap focus and restore on close |
| **Hit target** | Minimum 44x44 points on interactive components (iOS HIG), 48x48 dp (Android) |
| **Focus indicator** | Visible focus ring or outline in the `focused` state |

Gate layer 4 asserts the accessibility tree of every sample is identical under every template.

### No-op props on web

The following React Native accessibility props are silent no-ops on web and must not be used. Use the `aria-*` equivalent instead. The purity gate rejects the banned form.

| Prop or API | Web behavior | Use instead |
|---|---|---|
| `accessibilityState` | Not forwarded to the DOM | `aria-checked`, `aria-expanded`, `aria-disabled`, etc. through `a11y.state()` |
| `accessibilityValue` | Not forwarded to the DOM | `aria-valuenow`, `aria-valuemin`, `aria-valuemax` through `a11y.value()` |
| `accessibilityHint` | Emits nothing | `aria-describedby`, pass both |
| `accessibilityElementsHidden`, `importantForAccessibility` | Emit nothing | `aria-hidden` |
| `accessibilityViewIsModal` | Emits nothing | `aria-modal` |
| `AccessibilityInfo.announceForAccessibility` | Literal empty function | `useAnnounce` from `LiveRegionProvider` |
| `AccessibilityInfo.setAccessibilityFocus` | No-op | DOM `ref.focus()` |
| `accessibilityActions` / `onAccessibilityAction` | Unimplemented | `onKeyDown` on web |
| `LayoutAnimation` | No-op | `Animated` with measured height |

### Platform gaps

`aria-*` is the one form that works on web, iOS and Android. Native platforms have gaps: `aria-live` is Android-only on native, `aria-modal` is iOS-only, and native has no table, tabpanel or landmark roles. The library routes every gap through a behavior (such as `useAnnounce` for live regions) rather than leaving it to individual component judgment.

---

## Generic vs App

The library ships the generic roster. An application registers its own components alongside the registry in the app's source, never in the library. Examples include a large-touch point-of-sale button and a marketing hero. An app component that reads tokens uses the same contract and re-themes with the system. A component that opts out of tokens takes raw styles and does not re-theme. The app names it as such. A shape no token can carry (a trapezoid call to action, a cloud-shaped field, a particle effect) belongs to a different component system. That system declares its own token subset. The shape is not an exception inside this system.

---

## Peer Dependencies

The component library declares its runtime dependencies as peer dependencies. The host app provides them.

| Dependency | Why it is a peer |
|---|---|
| `react` | The host owns the React version |
| `react-native` | The host owns the RN version (via Expo SDK) |
| `react-native-svg` | The icon renderer on every platform. The host owns the version alongside `react-native` |
| Superloom modules received through `shared_libs` (the Themer engine and its React extension) | Declared with caret ranges so the runtime contract is complete |

The library never bundles these. The test harness inside the library pins real versions as dev dependencies for isolation, and pins the upstream design system packages it measures against.

---

## Further Reading

- [Theming](theming.md) - The themer that produces the tokens, enums and icons components consume
- [Fonts](fonts.md) - The font contract: theme names families, host loads files
- [Client Loader](client-loader.md) - How the component loader enters the boot chain
- [Client Architecture](client-architecture.md) - Why the library targets React Native Web
- [Client Modules](client-modules.md) - The naming taxonomy for the component library package
- [RN Testing](rn-testing.md) - Application UI acceptance gates
