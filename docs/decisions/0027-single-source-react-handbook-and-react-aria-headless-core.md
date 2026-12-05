# 0027 Single-source React handbook, framework-agnostic CSS/UX core, and React Aria headless kernel

Purpose: adding 36+ rich interactive form, picker, overlay, date-time and upload components proceeds at full speed with bulletproof accessibility and IME behaviour, without paying double implementation tax or 20-minute cross-stack pixel parity tax, while non-React and standalone HTML pages still consume the exact same design system.

Status: established 2026-12-05 by owner confirmation (records 1 and 2). Application state: applied in `feat/foundations-v2`.
Date: 2026-12-05
Module: templates/react
Supersedes in part: [decision 0009](0009-design-core-and-stack-templates.md) decisions 2, 5, 7 and 8 (manual HTML handbook as reference rendering and mandatory HTML-vs-React cross-stack parity; marked in place) and [decision 0017](0017-port-remaining-samples-to-react.md) parity gate. No goal record applies.

## Owner records

1. **2026-12-05**: 「html/和react/ 是我临时想的, 我想的是有些页面可能不是用react架构做的产品, 所以可能需要一套html, 实质需要建两套吗? 最前沿的做法是什么? / 我看了落地plan没问题」
   Gloss: "Splitting into `html/` and `react/` was something I thought of on the spur of the moment, thinking some pages might not be React products so we might need an HTML set. Do we actually need to build two sets? What is the most cutting-edge practice? I read the rollout plan and it is fine."
2. **2026-12-05**, confirming both single-source React with auto-exported single-file HTML handbook and adopting `react-aria-components` as the unstyled accessibility kernel: 「确认」
   Gloss: "Confirmed."

## Decisions

### D1. `core/` remains 100% framework-agnostic and emits a unified CSS bundle `core/dist/studio.css`

Serves: non-React pages (plain HTML, Python-generated review/PoC HTML pages, future Vue/Svelte apps) consume one authoritative visual system with zero React dependency.

- All tokens (`core/tokens/themes.json` -> `core/dist/tokens.css`), modular semantic stylesheets (`core/styles/*.css`), i18n dictionary (`core/dist/dictionary.json`), rules (`core/rules/`), and vanilla DOM interaction engines (`core/behavior/ux.js`, `motion.js`, `loading.js`, `assistant.js`, `forms.js`, `float.js`) remain strictly framework-free.
- `core/build.py` additionally emits `core/dist/studio.css`, concatenating `tokens.css` and the core pattern stylesheets in canonical cascade order, so any standalone HTML or non-React page loads one stylesheet plus `ux.js`.
- `templates/html/starter.html` stays maintained as the minimal zero-React starter referencing `core/dist/studio.css` and `core/behavior/ux.js`.

### D2. `templates/react` is the single interactive source of truth; manual `templates/html/src/` is retired

Serves: eliminating double maintenance of 36+ interactive components and cross-stack pixel drift.

- Manual HTML handbook sources (`templates/html/src/`) are archived under `archive/html-manual-v1/` (preserving git history).
- `templates/react` owns the authoritative interactive component library (`templates/react/src/ui/`) and all handbook reference samples (`templates/react/src/samples/`).
- Standalone offline `templates/html/ui-handbook.html` is generated deterministically from `templates/react` via `npm run build:handbook` using `vite-plugin-singlefile` (inlining scripts, CSS and assets into one self-contained HTML file that opens directly in a browser or publishes via Tailscale).
- Cross-stack HTML-vs-React pixel parity (`npm run parity` comparing two manual implementations) is retired and replaced by **single-source real-Chromium verification** (`npm run verify`) checking light/dark theme pairs, `zh`/`en` locales, `1440px`/`390px` viewports, zero console errors, zero horizontal overflow, contrast compliance, keyboard accessibility, and zero layout shift on the live React handbook and its single-file build.

### D3. Adopt `react-aria-components` as the unstyled accessibility & IME kernel for complex React controls

Serves: rock-solid keyboard navigation, focus trapping, screen-reader semantics, and CJK IME composition safety (preventing `Enter`/`Esc` while composing Chinese characters from firing premature submits or dismissals) without importing any third-party visual styles.

- `templates/react` adds `react-aria-components` (Adobe's MIT/Apache-2.0 unstyled headless primitives) as a dependency.
- Complex interactive React controls (`Select`, `ComboBox`, `Popover`, `Tooltip`, `Dialog`, `Modal`, `Menu`, `Tabs`, `Disclosure`/`Accordion`, `NumberField`, `SearchField`, `Slider`/`RangeSlider`, `RadioGroup`, `CheckboxGroup`, `DateField`/`TimeField`/`DatePicker`, `DropZone`/`FileTrigger`, `ColorPicker`) build on `react-aria-components` primitives styled **100% by `core/styles/*.css` tokens and classes** and coordinated with `core/behavior/ux.js` (`UX.dismiss`, `UX.paint`, `Motion`).
- `react-aria-components` never introduces default colours, radii, borders, shadows, or fonts; `core/` remains the sole owner of all visual values.
- Web Components / Shadow DOM (e.g. Lit / Spectrum Web Components) are explicitly rejected because Shadow DOM fragments global attention dimming (`UX`), layered `UX.dismiss`, CSS custom-property typography inheritance, and idiomatic React controlled state.

## Acceptance

- A1: `core/build.py` produces `core/dist/studio.css` alongside existing `core/dist/*` outputs; `python3 core/build.py --check` passes.
- A2: `templates/html/src/` is moved cleanly to `archive/html-manual-v1/`; `templates/html/starter.html` loads `core/dist/studio.css` and works with zero React dependency.
- A3: `templates/react` declares `react-aria-components` and `vite-plugin-singlefile`; `npm run build` and `npm run build:handbook` both pass, emitting a working single-file `templates/html/ui-handbook.html`.
- A4: Real Chromium verification passes on both the built React handbook and the generated single-file `templates/html/ui-handbook.html` across `prism`/`aurora` and `pure`/`neon`, `zh`/`en`, at `1440px` and `390px`.
