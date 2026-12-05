# Studio Design Foundations

Purpose: give every human designer and coding agent a first-principles specification—from cognitive axioms to concrete decision tables—so that any interface built on this design system, even a brand-new surface with no existing component or handbook sample, looks, feels and behaves like one calm, film-grade AI creative studio.

Status: authoritative v1.0 (established 2026-12-05 by [decision 0026](../../docs/decisions/0026-studio-design-foundations-and-editing-architecture.md)). Quantitative rules live in [UI-RULES.md](UI-RULES.md); shared vocabulary lives in [TERMS.md](TERMS.md); runtime tokens and styles live in `core/tokens/` and `core/styles/`.

---

## 0. Product Ontology: Spatial AI Creative Studio

This design system does not serve generic enterprise CRUD dashboards or marketing landing pages. It serves **Spatial AI Creative Workbenches** (Story Forge, Callback, Casting Studio and future story-production tools) spanning one continuous pipeline:

`Script Ingestion & Standard Reader -> Story Spine (Act / Beat / Scene) -> Infinite Spatial Canvas -> Role Profile & Matching / 3D Sculpt -> Look & Continuity Adaptation -> Audition Sides & Takes -> Storyboard, Monitor & Multi-Track Timeline`

All stages share one persistent cross-layer companion: the **always-in-front Copilot & Skill Blueprint orchestration layer**.

The central design tension of this product class is: **underlying domain data is deeply multi-dimensional (hundreds of roles, bipolar appearance scales, script quotes, AI guardrails, multi-model jobs), yet the creator's viewport must stay quiet, immediate and unobstructed so creative judgment stays in flow.**

---

## 1. Core Principles (First-Principles Axioms)

These four axioms are both the generative origin of every foundation below and the veto criteria for validating any UI decision.

### P1. Content Sovereignty & Calm Instruments
- **Theoretical basis**: Gestalt Figure-Ground separation, Michel Beaudouin-Lafon's *Instrumental Interaction* (separating **Domain Objects** from **Interaction Instruments**), and Mark Weiser's *Calm Technology*.
- **Operative law**: Media (portraits, look photos, audition videos, monitors, script prose, canvas nodes) is the sole Figure; chrome, toolbars, inputs and navigation are Instruments that recede to a minimal **Core** at rest, appear after `150ms` pointer intent or keyboard focus (with equal touch affordance), and vanish when the creator enters focused viewing (lights-off cinema mode).
- **Veto**: Any control, gradient or badge that obscures a face, crops a monitor frame, or crowds a resting canvas with idle buttons violates P1.

### P2. Signal-to-Noise & Zero-Ornament Hierarchy
- **Theoretical basis**: Edward Tufte's *Data-Ink Ratio*, John Sweller's *Cognitive Load Theory* (minimizing extraneous load), and Adobe Spectrum 2's *Attention Hierarchy*.
- **Operative law**: When everything shouts, nothing is heard. Separate regions by neutral surface luminance steps (`--ground` -> `--app` -> `--card` -> `--sunk`) and restrained elevation (`--e1`–`--e4`), never by habitual borders. Draw a line only for four closed jobs: keyboard focus, active/invalid input, drop target, or same-surface divider—never two lines for one job. Show each fact once per screen; omit boilerplate AI disclaimers.
- **Veto**: Decorative borders, multiple `--signal` buttons competing in one region, secondary tags overpowering primary values, or repeated facts on one viewport violate P2.

### P3. Spatial Constancy & Direct Physics
- **Theoretical basis**: Jens Rasmussen's *Ecological Interface Design*, human spatial memory constancy, Zero Cumulative Layout Shift (Zero CLS), and Apple *Fluid Interfaces*.
- **Operative law**: World coordinates on a canvas and shot order on a timeline change only by the user's direct manipulation—never when a panel opens, a window resizes, or data refreshes. Hover previews, tab switches, ticking counters, loading skeletons and validation messages never shift surrounding geometry. Motion animates compositor properties (`transform`, `opacity`), yields immediately to mid-flight clicks, never blocks native passive scrolling, and degrades smoothly to `lite` when frame smoothness drops.
- **Veto**: Any hover layout jump, modal height jump across tabs, squeezed canvas nodes, blocking wheel listener, or mode-switch card explosion violates P3.

### P4. Mixed-Initiative Human-AI Co-Creation
- **Theoretical basis**: Eric Horvitz's *Principles of Mixed-Initiative User Interfaces*.
- **Operative law**: AI outputs are transparent, editable proposals—not opaque black boxes and not rigid forms. The creator always keeps two cooperative channels: (1) an always-in-front Copilot bar (`z-index` above drawers, modals and blueprints) supporting `@` ontology mentions, and (2) structured inspector panels that surface AI values cleanly, tuck provenance into tooltips/popovers, allow low-friction manual override with one-click `Restore AI value`, and report every long-running job honestly with elapsed/expected time while keeping prior results visible (stale-while-revalidate).
- **Veto**: Blocking Copilot behind a modal, blanking existing results during re-runs, hiding job failures on canvas cards instead of the task monitor, or forcing heavy Save ceremonies for simple parameter tweaks violates P4.

---

## 2. Ten Foundations (`F1–F10`)

### F1. Attention Hierarchy (`L0–L4`)
Every element on screen occupies exactly one attention tier:

| Tier | Role | Visual budget | Examples |
| --- | --- | --- | --- |
| **L0 · Stage Media** | Creative artifact under judgment | Native colour, full-bleed or aspect-locked, zero obstruction | Portraits, look photos, audition clips, monitor, script text |
| **L1 · Primary Signal & Value** | Current focus, region's single CTA, primary data value | At most **one** `--signal` fill per region; `--ink` (`>= 10:1`) for values & headings | Primary button, role name, selected indicator, field value |
| **L2 · Structure & Metadata** | Scan anchors, field names, secondary actions, category tags | `--ink2` (`>= 4.5:1`, **never stacked with reduced opacity**); `--sel` secondary fill | Field labels, group headings, secondary buttons, muted tags |
| **L3 · Receding Instruments** | Quiet triggers & placeholders | `--ink3` (placeholders, grips, disabled only); borderless icon-only triggers (`--ink2` -> `--ink`); `data-tool` hidden at rest | Modal close `✕`, clear `×`, empty `—`, hover actor bar |
| **L4 · Provenance & Diagnostics** | AI reasoning quotes, secondary guardrails, raw errors, dev tools | Collapsed, tooltip, anchored popover, task monitor, or `DEV`-gated | Script quotes, `须有 / 忌` guardrails, raw error codes, UI registry overlay |

### F2. App Frame & Five-Layer Z-Axis Topology
All studio applications share one coherent spatial stack:
1. **World Layer**: Infinite pannable/zoomable canvas (`UX.canvas`), screenplay stage, or film monitor & timeline.
2. **Spine & Rail Chrome**: Top-center collapsible narrative filter strip (`Act / Beat / Scene`), left minimal vertical toolbar (language, theme pair, default surface host, settings), and top-bar status/task capsules.
3. **Business Inspector Surfaces**: Switchable `Resizable Right Drawer (340px–78vw) <-> Spacious Fixed-Height Modal (1080px) <-> Fullscreen Stage` for domain objects (role, drama, actor library), synced to URL; fixed-host modals (`640px` compact or `1080px` wide) for configuration/import/reading surfaces.
4. **Transient Portals**: Frosted-glass menus, popovers, tooltips, hover cards and alert dialogs rendered at portal level (never clipped by `overflow: hidden`) and registered on one `UX.dismiss` Escape stack (`menu > popover > modal > drawer`).
5. **Always-in-Front Co-Creation Layer**: Persistent bottom `#copilot-host` (`z-index` above all drawers, modals and blueprint routes) and `#toasts`; every modal and fullscreen surface reserves bottom clearance above the resting Copilot bar.

### F3. Surface Allocation & One-Fact-One-Home
Place every piece of information in the single surface matching its cognitive scale—never repeat the same fact twice on one screen:
- **Canvas Card**: Identity, live visual/portrait state, compact status dot only. Zero dense action rows, zero inline error walls.
- **Side Drawer**: Contextual inspection and parameter tuning performed *while watching the canvas*.
- **Spacious Fixed-Height Modal / Fullscreen Stage**: Long-form reading exceeding one screen (standard `680px`-measure screenplay reader), multi-role comparison, full task logs, or deep multi-tab work.
- **Anchored Popover / Menu**: Transient choices, secondary constraint editing (`须有 / 忌`), or contextual help (`?`).
- **Task Capsule & Task Monitor**: All background run progress, sub-steps, LLM call traces, failure messages and retries.

### F4. Three-Tier Reading & Editing Architecture
Choose the editing interaction strictly by the **domain nature of the datum**—never force one global editing shell (such as batch-expanding every card via a single Edit pencil) onto incompatible data types:

1. **Tier I — Direct Inspector Controls (Zero Mode Switch, Zero Save Button)**
   - *Applies to*: Bounded discrete enums, booleans, bipolar scales, numeric ranges, unit numbers, swatches (e.g., drama settings, sex, age range, height/skin tier, appearance bipolar axes, temperament degrees, inference parameters).
   - *Behaviour*: Compact aligned `InspectorRow` (`--ink2` fixed label column | quiet recessed `--sunk` control: `Select`, `Segmented`, `RangeSlider`, `BipolarSlider`, `NumberField`, `Switch`, `ColorSwatch`). Read state and control state share identical geometry (`0px` shift). Changing a value commits immediately with debounce and optimistic UI; values overridden from AI output display a quiet override marker and hover `Restore AI` action.
2. **Tier II — Progressive Prose & Scoped Popover Refinement (Zero Card Explosion)**
   - *Applies to*: Natural-language descriptions (biography, facial prose, look item text) and second-order AI guardrails attached to an attribute (`须有` must-have / `忌` must-avoid notes, generation prompts).
   - *Behaviour*:
     - *First-order prose*: Renders as clean readable text at rest; clicking that item (or its subtle hover pencil) turns **only that single item** in place into a width-matched auto-resizing `Textarea` (`1.5px --signal-ink` inner focus line, same typography, blur or `Cmd/Ctrl+Enter` saves, `Esc` reverts). Sibling rows do not move.
     - *Second-order guardrails (`须有 / 忌`)*: Never expand into stacked card textareas. Render as a single quiet summary/indicator under the primary control and open an anchored frosted `Popover` editor on click; outside click or `Esc` commits/closes cleanly.
     - *Media-prompt dual cards*: Media fills the frame; `Prompt` sits as a top-left overlay toggle (on by default when no media exists, off once generated).
3. **Tier III — Transactional Commit Form (`Form` + `Field`)**
   - *Applies to*: Creating/importing new resources, binding credentials (API keys), billing/account security, or multi-field atomic submissions with cross-field validation.
   - *Behaviour*: Standard `<Form>` + `<Field>` stack with reserved/smooth validation slots (`aria-invalid` / `aria-describedby`), dirty-close guard, first-error auto-focus, and explicit footer `Cancel` / primary `Submit`.

### F5. Color, Surfaces & Line Jobs
- **Three paired schemes**: Pure/Neon, Prism/Aurora, Paper/Ember. Components read semantic tokens only—never hardcode hex values or build accent pickers.
- **Neutral base, three exceptions**: Only Signal (max 1 per region), Volume (max 1 per screen) and Pattern/data categories carry colour; media keeps its own native colour.
- **Two-layer surface nesting**: Maximum `--app -> --card`, with `--sunk` for recessed controls and `--glass` exclusively for floating overlays (opaque `--raise` inside modals or under `data-motion="lite"`).
- **Verified contrast**: `--ink` reaches `>= 10:1` and `--ink2` reaches `>= 4.5:1` on both `--app` and `--card` in all six schemes (enforced by unit tests).
- **Radius tiers**: Control `9px`, card `16px`, panel `22px`, capsule `999px`, joined `0px`.

### F6. Typography & Bilingual Rhythm
- Chinese sets `--y: 1.3`, line-height `1.65`, tracking `+.012em`, headings `600`, natural-case `11px` labels; English sets `--y: 1`, line-height `1.45`, headings `680` (`-.022em`), tracked uppercase labels.
- Language switching cross-fades while pinning the first visible element (`0px` perceived jump).
- All numbers, timers, percentages, badges and table metrics use `tabular-nums`. Role names, titles and key labels wrap at word boundaries—never truncate essential names into `SUMMER KELL...`. Screenplay readers use the standard `680px` Story Forge measure.

### F7. Layout, Density & Give-Way Physics
- Base body `13px`, card padding `12px/14px`, card gap `10px`, section gap `44px`; 12-column Bento grids vary spans by priority.
- Give-way follows causal relation: **Push** when both surfaces are read together, **Overlay** when temporary (add scroll clearance), **Retire** when mutually exclusive. On an infinite canvas, side panels always **Overlay** and only the camera view zooms out to clear them.
- Scroll containers apply a `20px` `mask-image` edge fade **only when measured content actually overflows**; remove the mask once content fits or reaches the edge.

### F8. Behavior, Timing & Adaptive Motion
- One engine (`core/behavior/ux.js`) owns intent delay (`150ms`), attention lock (`500ms` between whole-surface claims only), dimming (`UX.dimOthers`), single sliding indicator (`.seg-ind`, `.3s cubic-bezier(.16,1,.3,1)`), live-slot sorting (`UX.sortable`), infinite canvas (`UX.canvas`), and layered Escape dismissal (`UX.dismiss`).
- Complex React widgets inherit WAI-ARIA keyboard navigation, focus trapping and CJK IME safety from `react-aria-components`, styled 100% by `core/styles/*.css`.
- Motion supports `auto` / `full` / `lite` (`core/behavior/motion.js`) and honours `prefers-reduced-motion`. Every scroll container uses native passive scrolling with `overscroll-behavior: contain` on outermost modal scroll containers only.

### F9. Five States & Async Honesty
Every data view explicitly covers five states:
1. **Initial loading**: Scope-matched placeholder (`.stage-wait` for route/project switch, shimmer `.skel` for known layouts, `.media-box` for aspect-locked media). Unloaded counts show `—`, never `0/0`.
2. **Empty guidance**: Cause + clear next action.
3. **Normal (plus stress)**: Tested with long text, high item counts, and narrow `390px` viewports.
4. **Degraded**: Partial failure shown via `InlineAlert` or quiet indicator while working regions stay usable; streams allow a reconnect grace window.
5. **Named error with retry**: Plain-language operation name and cause + actionable retry; slow model runs show elapsed and expected duration and survive view remounts. Re-reads use `AbortController` + stale-while-revalidate.

### F10. Design Data & Executable Registry
Tokens (`core/tokens/themes.json`), dictionaries (`core/i18n/i18n.json`), layout bounds, wait durations, vocabularies and application UI registries (`ui-registry.json`) are schema-validated data files—never hardcoded literals. Runtime code never reads `docs/decisions/*.md`.

---

## 3. Agent 6-Step Generative Playbook (When No Template Exists)

Before writing markup or styles for any new frontend feature without a pre-existing template, execute these six steps in order and record steps 2–4 as a brief derivation note in the design or brief:

1. **Extract Ontology & Primary Decision**: Name the core creative object and the user's primary judgment. Strip internal backend IDs, redundant counts and boilerplate copy.
2. **Assign Host Surface & Give-Way (`F2`/`F3`/`F7`)**: Map the feature to Canvas Card, Switchable Inspector (Drawer/Modal), Wide Modal, Popover, or Task Monitor, and declare how adjacent regions yield at both `1440px` and `390px`.
3. **Allocate `L0–L4` Attention Budget (`F1`)**: Designate the single `L0` focal artifact, at most one `L1` `--signal` action per region, `L2` `--ink2` labels, `L3` receding instruments, and `L4` folded/popover provenance.
4. **Map Every Editable Field to `F4` Tiers**:
   - 2–4 short mutually exclusive options -> `Segmented`
   - 5+ or grouped single-choice enum -> borderless recessed `Select` (`Combobox` if searchable/multi/12+)
   - Options with explanatory subtitles -> `RadioGroup` / `RadioCard`
   - Continuous scale / bipolar axis / min-max range -> `Slider` / `BipolarSlider` / `RangeSlider`
   - Exact numeric value with unit -> `NumberField` (`tabular-nums`)
   - Instant boolean preference -> `Switch`; multi-select set -> `CheckboxGroup` or `TagInput`
   - First-order narrative text -> Tier II calm prose + single-item auto-resize `Textarea`
   - Second-order AI constraint/note -> Tier II single-line summary + anchored frosted `Popover`
   - Entity creation / upload / secret binding -> Tier III `<Form>` + `<Field>` + `DropZone`
5. **Lock Five-State Geometry (`F9`)**: Specify initial skeleton/media-box geometry, `AbortController` stale-while-revalidate refresh, and `tabular-nums`/`min-width` locks so state changes cause `0px` shift.
6. **Pass the 12-Item Pre-Delivery Veto Gate**:

### Pre-Delivery Veto Gate (Any "Yes" = Reject & Redesign)
1. Is any border drawn outside the four allowed jobs (focus, active/invalid input, drop target, same-colour divider), or are two lines drawn for one job?
2. Do two or more `--signal` filled buttons compete in the same region?
3. Does any control, gradient or badge obstruct a portrait face or primary media subject?
4. Does hovering, switching tabs, validating, or starting an edit explode card height or shift sibling geometry?
5. Are discrete enums, ranges or switches trapped behind a batch `Edit -> scroll -> Save` form instead of Tier I direct inspector controls?
6. Do secondary tags overpower `--ink` primary values, or does `--ink2` stack reduced opacity and wash out?
7. Is any role name, drama title or key heading blindly truncated with `...` instead of wrapping cleanly?
8. Does the same fact appear twice on one screen, or does copy include boilerplate filler?
9. Does any hidden hover tool still intercept pointer hits, or become unreachable on a `390px` touch screen?
10. Can any menu, tooltip or popover be clipped by `overflow: hidden`, or does one `Esc` dismiss the host modal underneath?
11. Does any scroll container attach a non-passive wheel/touch listener, or apply a fade mask when content does not overflow?
12. Does any combination of light/dark theme, `zh`/`en` locale, or `1440px`/`390px` viewport fail contrast or overflow horizontally?
