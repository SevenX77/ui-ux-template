# Architecture

Purpose: the owner's projects share one calm, film-grade design system across React applications and standalone HTML / non-React pages, without maintaining duplicate interactive implementations.

The governing architecture decisions are [0009](decisions/0009-design-core-and-stack-templates.md), [0026](decisions/0026-studio-design-foundations-and-editing-architecture.md), [0027](decisions/0027-single-source-react-handbook-and-react-aria-headless-core.md) and [0028](decisions/0028-core-solid-module-split-and-upstreaming-consolidation.md).

## Two layers

The **design core** (`core/`) is the 100% framework-agnostic source of tokens, modular semantic styles, vanilla DOM behaviour, i18n, reference content and rules. **`templates/react/`** is the single interactive source of truth for React components and the live handbook, which also compiles the standalone offline **`templates/html/ui-handbook.html`** via `vite-plugin-singlefile`.

```text
core/
  tokens/themes.json              theme definitions and tokens (verified >= 4.5:1 --ink2)
  styles/
    base.css                      frame, surfaces, typography, buttons, segmented, badges, tags, loading
    forms.css                     F4 three-tier reading/editing & inspector form primitives
    overlays.css                  portals, tooltips, popovers, menus, dialogs, drawers, pickers
    nav.css                       tabs, accordions, toolbars, action bars, scroll areas, feedback/waiting
    advanced.css                  date/time, drop zones, command palette, colour picker
    scenes.css more.css sf.css data.css
  behavior/
    ux.js                         shared attention, intent, dimming, lock, indicators, sortable, canvas, dismiss
    motion.js                     adaptive motion level (auto / full / lite)
    forms.js float.js             framework-free form and floating-overlay helpers
    loading.js assistant.js       Canvas loading indicator and Rive assistant avatar
  i18n/i18n.js i18n.json          language mechanism and bilingual dictionary
  content/                        shared reference-sample JSON & assets
  rules/
    FOUNDATIONS.md                first-principles axioms (P1-P4), Foundations (F1-F10) & Agent 6-step playbook
    UI-RULES.md TERMS.md          quantitative rules (v1.0) and vocabulary
  build.py                        generates tokens.css, studio.css, dictionary.json, gallery.json, assistant.*
  dist/
    tokens.css studio.css dictionary.json gallery.json assistant.riv assistant.json
templates/
  react/                          React 18 + TypeScript + Vite + react-aria-components (single interactive source)
    src/ui/                       modular public bindings (forms, pickers, overlays, nav, feedback, waiting, ...)
    src/samples/                  handbook sections starting with 00 / FOUNDATIONS
  html/
    starter.html                  minimal zero-React starter consuming core/dist/studio.css + ux.js
    ui-handbook.html              generated single-file handbook compiled from templates/react
docs/decisions/
references/
archive/
  html-manual-v1/                 retired manual HTML handbook sources (decision 0027)
```

## Dependency direction

Dependencies point strictly one way: `templates/react/` (and any consuming project) reads `core/`; `core/` never depends on React or any template.

- **Non-React / plain HTML / Python-generated report pages** include `core/dist/studio.css` (which bundles `tokens.css` and all `core/styles/*.css` in canonical order) and optionally `core/behavior/ux.js` + `core/behavior/motion.js`.
- **React applications** import public bindings from `templates/react/src/ui/` (which load `core/` stylesheets and bind `core/behavior/ux.js` alongside unstyled `react-aria-components` primitives for keyboard navigation, focus trapping and CJK IME safety).

`core/dist/` outputs are committed with `core/` sources. `python3 core/build.py --check` fails whenever any generated output is stale.

## Binding to the behaviour engine

Every interactive surface uses `core/behavior/ux.js` for intent delay (`150ms`), dimming (`UX.dimOthers`), attention lock (`500ms`), focus, hidden tools (`data-tool`), live-slot sorting (`UX.sortable`), infinite canvas (`UX.canvas`), sliding indicators (`.seg-ind`), and layered Escape dismissal (`UX.dismiss` + `UX.LAYER`). Complex React widgets pair `react-aria-components` with these core CSS classes and `UX.dismiss` without introducing any third-party visual styles.

## Adding a design element

1. Read `core/rules/FOUNDATIONS.md` and run the 6-step derivation (`F3` surface, `F1` attention budget, `F4` editing tier).
2. Define tokens, styles or vanilla behaviour in the owning SRP module under `core/` (`forms`, `overlays`, `nav`, `advanced`, or `base`).
3. Add the React binding in the matching module under `templates/react/src/ui/` (re-exported via `index.ts`) and add its interactive five-state sample to the handbook in `templates/react/src/samples/`.
4. State or update its rule in `core/rules/UI-RULES.md` (and `TERMS.md` if introducing a term).
5. Run the build, unit tests, single-file handbook build and Chromium verification commands below.

## Build and check commands

From the repository root:

```sh
python3 core/build.py
python3 core/build.py --check
python3 -m unittest discover -s core/tests
```

Inside `templates/react`:

```sh
npm install
npx playwright-core install chromium
npm run dev
npm run build
npm run build:handbook
npm run verify
```

`npm run build:handbook` compiles the single-source React handbook via `vite-plugin-singlefile` into standalone `templates/html/ui-handbook.html`. `npm run verify` runs real-Chromium checks across theme pairs, `zh`/`en` locales, `1440px`/`390px` viewports, contrast, keyboard interaction, motion degradation and `0px` layout shift.

## Protected rules and prohibited changes

- **Read core by reference.** Templates and consuming projects import `core/`; never copy `core/` files into templates or make `core/` import a template.
- **Keep design facts in core.** Never define colours, radii, shadows, timings or spacing literals in templates; `react-aria-components` is strictly unstyled.
- **One interactive source of truth.** Never resurrect manual parallel HTML handbook scripts in `templates/html/src/`; regenerate `templates/html/ui-handbook.html` via `npm run build:handbook`.
- **Keep shared agent instructions in `AGENTS.md`.** `CLAUDE.md` imports `AGENTS.md` via `@AGENTS.md`.
