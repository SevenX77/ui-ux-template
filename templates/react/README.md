# React template

Purpose: React applications get the design core as ready components, and the one interactive handbook every stack is checked against is written once, here.

React 18, TypeScript, Vite and `react-aria-components` render the design core. This directory is the single interactive source of truth ([decision 0027](../../docs/decisions/0027-single-source-react-handbook-and-react-aria-headless-core.md)): it owns rendering, application state and every handbook sample, and it also generates the offline single-file handbook `templates/html/ui-handbook.html`. Tokens, stylesheets, the interaction engine, dictionary, assets and sample content remain in `../../core`. `react-aria-components` supplies only keyboard, focus and IME behaviour; every visual value comes from `core/styles/`. Do not copy core files into a project or add design values here.

## Run

```sh
cd templates/react
npm install
npm run dev -- --port 5179 --strictPort --host 127.0.0.1
npm run build
npm run build:handbook
npm run verify
npm run preview
```

Open `/` for the handbook and `/starter.html` for the smallest page. `build:handbook` writes `../html/ui-handbook.html` with `vite-plugin-singlefile` (`vite.handbook.config.ts`). `dev`, `build` and `build:handbook` first check that `core/dist` is current. If it is stale, run `python3 core/build.py` from the repository root, then review the generated changes.

The starter has one light/dark theme-pair switch and one scope with two cards. `templates/html/starter.html` is the plain HTML equivalent.

## Use from another project

Keep a path reference, for example a git submodule:

```sh
git submodule add https://github.com/SevenX77/ui-ux-template.git vendor/ui-ux-template
npm install react@18 react-dom@18
```

Import the public binding from the referenced source, not copied files. For a project whose component is `src/App.tsx`:

```tsx
import {
  UIProvider, Scope, Component, useThemeActions, useLanguage,
} from '../vendor/ui-ux-template/templates/react/src/ui';

function Page() {
  const {togglePair} = useThemeActions();
  const {t} = useLanguage();
  return <Scope name="project">
    <Component className="card">
      <button className="btn" onClick={togglePair}>{t('主题')}</button>
    </Component>
  </Scope>;
}

export default function App() {
  return <UIProvider><Page /></UIProvider>;
}
```

Configure the consuming Vite project so `@core` resolves to `vendor/ui-ux-template/core`. Allow that repository path in `server.fs.allow`. Its TypeScript configuration must also map `@core/*` to that core path, enable JSON imports and allow the JavaScript core modules. Use this template's `vite.config.ts` and `tsconfig.json` as the reference. Run the referenced `core/build.py --check` before your own dev/build commands.

Importing `src/ui` loads the generated tokens, every core stylesheet in the `STYLE_ORDER` of `core/build.py` and the asset URL variables. `UIProvider` installs theme pairs and Chinese-source-string translation through the core dictionary. `useTheme()` returns the current scheme with the theme list and actions; a component that only changes the theme reads the stable `setScheme` and `togglePair` from `useThemeActions()`, so a theme change does not re-render it (decision 0029). The public entry also exports `Segmented`, `Tool`, `useSortable`, `useIntent`, `useIndicators`, `toast`, `openModal`, `closeModal`, `ModalHost`, `ToastHost`, `Loading` (`kind`, `small`), `AssistantAvatar` (`mode`, `label`), `AssistantStill`, the waiting boxes (`Skeleton`, `MediaBox`, `StageWait`, `StatusPill`), `Motion`/`useMotion`/`MotionSwitch`, `LAYER`/`useDismiss`, and the F4 editing bindings of `src/ui/forms.tsx`: `InspectorRow`, `useAiValue`, `commitStatus` and `UnitNumber` (Tier I), `ProseEdit` and `GuardFold` (Tier II). Tier III forms use `react-aria-components` `Form`, `TextField`, `Label`, `Input`, `Text` and `FieldError` with the core `.frm`/`.fld` classes, as the `#foundations` sample shows. `EditForm` and `EditRow` are deprecated (decision 0026) and stay exported only until consumers migrate. Mount the hosts if your project uses those overlays.

`Segmented` renders its own first `.seg-ind`. It accepts either `options`/`value`/`onChange`, or native div props with button children. The core engine, not React code, moves the indicator.

`useSortable(ref, options, dependencies)` binds the one core sorter. With `commit(order)`, the engine restores React's original DOM before returning an array of `{zone, items}`. Convert the element identities to your model IDs and update state. `on()` can update live preview counts during a drag. The hook cleans up when its effect unmounts.

Chinese source strings go through `useLanguage().t()`. Do not maintain a second English dictionary. New design or behavior belongs in core first. Follow `core/rules/FOUNDATIONS.md`, `core/rules/UI-RULES.md` and decisions 0026 to 0028.

## Reference samples

The handbook opens with `#foundations` (00 / FOUNDATIONS: the axioms, the L0–L4 attention ladder, the app frame, an interactive comparison of the F4 three editing tiers and the veto gate), followed by `#terms`, `#schemes`, `#shape`, `#controls`, `#workspace`, `#dash`, `#canvas`, `#maps`, `#agents`, `#more`, `#work`, `#table`, `#gallery`, `#daily`, `#values` and `#refs`. Page chrome (`.bar`, `.rail`, `.pnav`) navigates within React; the phone view embeds this same page, in the dev server, in `dist/` and in the single-file handbook alike.

## Verify

Install the Chromium build that matches `playwright-core` once per machine (decision 0018), then run the verification:

```sh
npx playwright-core install chromium
npm run verify
```

`npm run verify` builds `dist/` and the single-file handbook, then `verify/check.mjs` loads both in real Chromium: `dist/` over a local HTTP server and `templates/html/ui-handbook.html` from `file://`. It checks zero console and page errors, the `ui-template-version` meta, that the single file makes no network request, no horizontal overflow and a visible `#foundations` across all six schemes, `zh`/`en` and 1440/390 widths, rendered `--ink2` contrast, the F4 tier interactions with 0px shifts, status-pill steadiness, the motion switch, the `UX.dismiss` Escape order and the phone preview. Screenshots go to `verify/out/`, which is gitignored. The cross-stack HTML-versus-React parity comparison is retired with the manual HTML handbook (decision 0027); the scripts under `parity/` remain as the pinned-browser helper and as records.
