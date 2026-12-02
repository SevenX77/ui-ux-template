# 0023 Upstream Callback and Casting Studio patterns and UI rules v0.13

Purpose: Bring every reusable design token, behaviour primitive, CSS pattern, React UI binding, and interface rule proven across Callback (`callback-casting`) and Casting Studio (`casting-front:casting-studio`), together with the owner's 2026-12-02 frontend and UI engineering standards, back into `ui-ux-template` Core `1.9.0` and `UI-RULES v0.13` so every project consumes one authoritative design system without page-by-page reinvention, layout bounce, or washed-out ink.

Status: established 2026-12-02. Application state: applied in `feat/upstreaming-v1-9` (branched from `loading-and-bot` `7598097`, Core `1.8.0`).
Date: 2026-12-02
Module: core (with stack template bindings in `templates/html` and `templates/react`)
Owner-intent content: established by the owner's 2026-12-02 directions confirming the distilled frontend and UI principles and instructing that `ui-ux-template` be updated first with the components, features, and rules evolved in Callback and Casting Studio (records 1 and 2). Derived content: exact token hex values, CSS class surfaces, behaviour APIs, React bindings, and automated contrast/parity checks. No goal record applies.

## Owner records

1. 2026-12-02: 「要梳理和写一下前端和UI的规范 / 我想到的: 1. ui/ux仓库的组件模版, 要用要看啊, 规范要读啊 2. 所有调用API的地方, 都要有loading和skeleton占位, 防止bounce闪烁 / 你根据这一路的UI优化下来,你能总结出哪些原则 / 根据你的认知, 优秀的UI/ux和前端设计应该满足哪些基本要求和原则」 (gloss: "Organize and write down frontend and UI standards. What I thought of: 1. Use and inspect the component templates in the ui/ux repository, and read its rules. 2. Everywhere an API is called must have loading and skeleton placeholders to prevent bounce and flicker. From all the UI optimizations along the way, what principles can you distill? Based on your understanding, what basic requirements and principles should excellent UI/UX and frontend design satisfy?")
2. 2026-12-02: 「1. 确认, 符合预期 / 2. 应该先把UI/ux仓库先按照你今天写的这些更新优化一轮, 很多功能、组件、规则在callback和当前casting都有更新过,但是没有回归沉淀到ui/ux模版」 (gloss: "1. Confirmed, matches expectations. 2. We should update and optimize the ui/ux repository first according to what you wrote today; many features, components, and rules were updated in Callback and the current Casting product, yet never upstreamed back into the ui/ux template.")

## Decisions

### D1. UI rules v0.13 (Rules 32 to 37)

Serves: records 1 and 2. Extends `core/rules/UI-RULES.md` from `v0.12` (rules 1–31) to `v0.13` (rules 1–37):

1. **Rule 32 — Three-tier ink hierarchy and two-layer surface nesting**: Primary readable prose, values, URLs, selectors, and interactive chips use `--ink` (`>= 10:1` target contrast on `--app` and `--card`); slot labels, metadata, table headers, and static tags use `--ink2` (`>= 4.0:1`, never stacked with reduced `opacity`); `--ink3` is reserved strictly for input `::placeholder`, decorative drag grips, and unavailable `.na` or idle states. Containers nest at most `--app -> --card`, reserving `--sunk` for recessed inputs or code wells inside a card.
2. **Rule 33 — Every async read and stream holds its box (zero bounce / zero CLS)**: Initial reads match the scope of the wait: whole-route or whole-project loads show `.stage-wait` (never a partial card pretending the page is ready), known layouts show shimmer `.skel` sweeping `--sunk -> --raise`, and media holds aspect ratio inside `.media-box`. Re-reads, filter changes, manual probes, and background polls retain prior data on screen (`stale-while-revalidate` with `aria-busy` or `.ld-line`, never collapsing height or flashing a blank spinner), show `—` rather than a false `0/0` for unloaded counts, and grant transient stream reconnects (`EventSource` `CONNECTING`) a `1.5s` grace window before reporting offline.
3. **Rule 34 — Dynamic numbers, timers, and status pills lock their geometry**: Ticking durations, percentages, token totals, millisecond probes, and bilingual status pills use `font-variant-numeric: tabular-nums`, `transition: none` on text and size, fixed `min-width`, and `table-layout: fixed` with `scrollbar-gutter: stable` so 1-second ticks and state transitions produce `0px` shift. Live connection status uses `--online` on `.dotc.on`.
4. **Rule 35 — Spatial clearance, unfocused collapse, and one Escape stack**: Modals stop clear of any persistent dock via `--dock-clear`; wide modals lock a fixed height so switching tabs never bounces; full-bleed canvases pass under floating chrome through frosted edge scrims (`.cv-scrim`); temporary bars collapse on pointer leave (never sticky `:focus-within`); and `UX.dismiss` closes open layers one at a time from front to back.
5. **Rule 36 — User-centric zoning, breathable rhythm, and dev-control gating**: Master views pair one compact summary strip with one fixed-layout data table and inline row expansion (`16–22px` pane padding, `12–16px` section rhythm, embedded search icons `.input-search`, single-line scrollable selector bars `.code-bar`). Backend internals, raw payloads, and simulated test triggers stay behind a developer-mode gate as subtle ghost controls or closed disclosures.
6. **Rule 37 — Five-state completeness and binary Auto/Lite measured motion**: Every data surface explicitly defines initial loading, empty guidance, normal (including long-text and high-count stress), degraded, and named-error-with-retry states. `Motion` offers one binary Auto/Performance switch; under `[data-motion=lite]`, frosted glass resolves to opaque `--raise` with `backdrop-filter: none`, and endless decorative animations stand still.

### D2. Core tokens and styles (`core/VERSION` `1.9.0`)

Serves: D1 and upstreaming proven Callback and Casting Studio styling back into `core/`.

1. **Version and tokens**: Bump `core/VERSION` to `1.9.0`. Add `"online": "#1f9d55"` on the three light schemes (`pure`, `prism`, `paper`) and `"online": "#34c77b"` on the three dark schemes (`neon`, `aurora`, `ember`) in `core/tokens/themes.json`, validated by `core/tests/test_derive.py` alongside WCAG contrast assertions for `--ink` (`>= 10:1`) and `--ink2` (`>= 4.0:1`) on `app` and `card` across all six schemes.
2. **Skeleton visibility and waiting boxes**: Update `.skel` in `core/styles/scenes.css` to sweep `linear-gradient(90deg, var(--sunk), var(--raise), var(--sunk))` so shimmer remains visible in `Prism`. Add `.dotc.on`, `.dotc.bad`, `.dotc.wait`, `.status-pill`, `.media-box` (`.wait`, `.media-skel`, `.media-empty`), `.stage-wait`, `.ie` (short & multiline in-place edit), `[data-motion=lite]`, portal menu & picker classes (`.menu.pop.fixed`, `.menu-scroll`, `.mi`, `.menu-sub-host`, `.menu-sub`, `.picker`), modal variants (`.scrim.docked`, `.scrim.out`, `.scrim-wide`, `.scrim-full`, `.modal-split`, `.modal-nav`, `.modal-nav-i`, `.modal-pane`, `.modal-main`, `.input-search`, `.code-bar`, `.side-grip`), compact task-queue capsule (`.tq-pill`, `.tq-row`), and fixed-layout data table helpers (`.dt.dt-fixed`, `.dt-scroll`) across `core/styles/base.css` and `core/styles/data.css`, without altering computed styles of any existing handbook selector.
3. **Function/skill blueprint and frosted canvas edge scrims**: Upstream `.bp-n.two` (`.by-code`, `.by-agent`, `.by-make`, `.aside`, `.plan`, `.na`), `.bp-g.row`, `.bp-io`, `.bp-svg` planned/unavailable lines, `.bp-key`, `.bp.wide`, `.bp.full`, `.bp-head`, and `.cv-scrim` (`.top`, `.bottom`) into `core/styles/scenes.css`.

### D3. Core behaviour (`core/behavior/ux.js` and `core/behavior/motion.js`)

Serves: single-owner interaction engine across HTML and React.

1. **Extended `UX.canvas`**: Upstream `data-pan`, `{ min, initial: 'fit' | 'top', focusTarget, wheelZoom, steady, bounds }`, `dots: 7` dot-grid spacing doubling on zoom-out, stage scroll compensation, panel `ResizeObserver` re-settling, and `destroy()` cleanup via `AbortController`.
2. **Single Escape stack (`UX.LAYER`, `UX.dismiss`)**: Provide `UX.LAYER = Object.freeze({ drawer: 10, panel: 20, modal: 30, menu: 40, chat: 50 })` and `UX.dismiss(layer, close)` ignoring IME composition (`event.isComposing`) and open `.mention-menu:not([hidden])`.
3. **Measured motion level (`core/behavior/motion.js`)**: Provide stack-neutral `Motion` (`init`, `get`, `set('auto' | 'lite')`, `subscribe`, `measure`), setting `data-motion` (`full` / `lite`) on `document.documentElement` and clearing any stored rough finding immediately on explicit `Motion.set('auto')`. Inline it in `templates/html/src/build.py`.

### D4. React UI binding (`templates/react/src/ui/`)

Serves: direct template consumption in React projects without reinventing overlays, dismissal, or waiting primitives.

1. Keep every existing export in `templates/react/src/ui/index.ts` backwards-compatible and add: `usePresence`, `LAYER`, `useDismiss`, `useMotion`, `MotionSwitch`, `InlineEdit`, `Skeleton`, `MediaBox`, `StageWait`, `StatusPill`, all six `Loading` kinds (`ring`, `dots`, `bars`, `line`, `draw`, `field`), `DialogHost`, `Menu`, `MenuItem`, `SubMenu`, and `Picker`.

### D5. Shared handbook specimens and parity

Serves: `AGENTS.md` rules 2, 4, and 6 — every design addition lives in `core/` first with a working specimen in both HTML and React reading shared JSON in `core/content/`.

1. Update `core/content/terms.json`, `core/content/values.json`, and `core/i18n/i18n.json`.
2. Add a zero-bounce waiting, status pill, in-place edit, and binary motion switch specimen to `#controls` (`controls.json`, `01-found.html`, `app1.js`, `found.tsx`), and a `.bp-key` blueprint shape legend strip to `#canvas` (`canvas.json`, `02-work.html`, `app2.js`, `canvas.tsx`).

## Acceptance

1. `python3 core/build.py --check`, `python3 -m unittest discover -s core/tests`, `python3 -I templates/html/src/build.py`, and `npm run build` in `templates/react` pass with zero errors and zero CRLF line endings.
2. Targeted HTML/React parity (`node parity/check.mjs --sections terms,schemes,controls,canvas,table,values --static-only`) reports `0` `styleMismatches`, `0` `meaningfulDOMMismatches`, and `0` `caseErrors` across all 6 schemes × 2 languages × 2 viewports.
3. Headless Chromium functional verification confirms: `Motion.set('lite')` toggles `data-motion="lite"` with `backdrop-filter: none` and `Motion.set('auto')` restores `full`; `UX.dismiss` closes stacked layers one Escape press at a time; `.status-pill` produces `0px` horizontal/width shift across value updates.

## Verification record

Observed on 2026-12-02 in `.worktrees/feat-upstreaming-v1-9` (branch `feat/upstreaming-v1-9`, based on `loading-and-bot` `7598097`, Core `1.8.0`), on macOS with Playwright's own Chromium (decision 0018).

1. **Core build.** `python3 core/build.py` wrote `tokens.css`, `dictionary.json`, `gallery.json`, `assistant.json` and `assistant.riv`; `python3 core/build.py --check` printed `core/dist is current`. `core/dist/tokens.css` carries `--online:#1f9d55` for `pure`, `prism`, `paper` and `--online:#34c77b` for `neon`, `aurora`, `ember`.
2. **Unit tests.** `python3 -m unittest discover -s core/tests` ran 26 tests: 25 pass and 1 fails. The failure is `test_assistant.AssistantTests.test_references_point_at_components` (`AssertionError: 7 not found in {2, 3, 47}`). It is pre-existing: the same test fails identically on an unmodified export of `7598097` (16 tests, 1 failure), and this decision does not touch the assistant avatar. It is left for decision 0022's owner and recorded here as an open defect. All new tests pass: `InkAndOnlineTests` (3) in `core/tests/test_derive.py` and the 7 tests of `core/tests/test_rules_and_css.py` (version `1.9.0`, `UI-RULES v0.13` rules 32–37, zero CRLF across `core/`, `templates/html/src/`, `templates/react/src/` and this decision, `.skel` sweeping through `--raise`, `--online` emitted for all six schemes, no `color:var(--ink3)` on `.menu .mi`, `.modal-nav-i`, `.status-pill`, `.tag` or `.picker`, and the lite-motion glass and blur rules).
3. **Ink contrast (rule 32).** `--ink` reaches at least 14.14:1 on `--app` and `--card` in every scheme. `--ink2` reaches 4.0:1 in all three dark schemes but not on four light-scheme surfaces: Pure on card 3.82, Prism on app 3.99, Prism on card 3.69, Paper on card 3.92. These existing hex values were not changed, because raising them changes every label of the handbook and belongs to its own decision; `InkAndOnlineTests.INK2_GAPS` pins the measured ratios so the gap can neither widen nor close unnoticed. Rule 32's 4.0:1 target is therefore unmet on those four surfaces, and correcting them is open.
4. **HTML build.** `python3 -I templates/html/src/build.py` wrote `templates/html/ui-handbook.html` (9,360,273 characters), inlining `core/behavior/motion.js` after `ux.js`.
5. **React build.** `npm ci` then `npm run build` (`tsc --noEmit && vite build`) passed. The first type check failed because `UX.canvas`'s destructured `bounds:given` had no default and TypeScript inferred it as required; `bounds:given=null` in `core/behavior/ux.js` fixed it with identical behaviour.
6. **Targeted parity.** `node parity/check.mjs --sections terms,schemes,controls,canvas,table,values --static-only`, run `2026-12-02T20-13-31-385Z` (19 min 09 s): `sectionCases` 144/144, `styleMismatches` 0, `structureMismatches` 0, `meaningfulDOMMismatches` 0, `caseErrors` 0, `staticChecksPass` true. `requiredAutomatedChecksPass` is false because static-only runs no interaction checks. Unmasked screenshots differed in 28 pairs (21 after nearest-neighbour sampling): canvas 24, schemes 2, controls 1, table 1. Canvas already differed in all 24 pairs in the committed full-matrix report (max 0.1776%, channel delta 65), and the run's maxima were canvas 0.2413%, controls 0.2511%, table 0.2463%, schemes 0.3370%. Pixel equality is not an acceptance criterion here. The partial run's `templates/react/parity/report.md` was restored with `git checkout`, so the tracked full-matrix report is unchanged.
7. **Headless Chromium functional checks.** A one-off Playwright script (kept outside the repository) loaded the built HTML handbook (`file://…/ui-handbook.html`) and the built React handbook (`templates/react/dist` served locally) in Prism and Neon at 1440×1000 with `reducedMotion: no-preference`. All four runs passed with no page errors:
   - **Motion.** Initially `data-motion="full"` and `.bar-in` `backdrop-filter: blur(22px) saturate(1.1)`. Clicking `#mtSwitch` gave `data-motion="lite"`, `aria-checked="false"`, `backdrop-filter: none`, and opaque glass (Prism `rgba(255, 255, 255, 0.86)` became `rgb(255, 255, 255)`; Neon `rgba(26, 26, 30, 0.88)` became `rgb(43, 43, 48)`, which is `--raise`). Clicking again restored `full` and the blur.
   - **Status pill.** Clicking `#wtProbe` four times showed `RPC 12 ms`, `148`, `3`, `1024`, then `12` again; the maximum change of `.status-pill`'s `x` and `width` was 0px.
   - **Dismissal stack.** With `drawer`, `modal` and `menu` registered through `UX.dismiss`, successive Escape presses closed `menu`, then `modal`, then `drawer`; a fourth press closed nothing more.
   - **In-place edit.** Clicking `#wtEdit` made it editable with class `on` at the same `x`, `y` and height; typing then Escape restored `城市夜景` (gloss: "City at night") and removed `on`.

Implementation notes beyond D1–D5: the HTML handbook's `#scrim` and the React `ModalHost` now close on Escape through `UX.dismiss` at `UX.LAYER.modal` instead of their own Escape listeners, so every layer shares one stack (rule 35); `templates/react/src/ui/loading.tsx` already rendered all six indicators and needed no change; the `#canvas` legend is static markup in `02-work.html`, so `templates/html/src/app2.js` needed no change.
