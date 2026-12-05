# HTML template

Purpose: a page without React, such as a plain HTML page or a generated review report, renders the same design system as the React applications, and anyone can open the full handbook offline as one file.

`templates/html/` holds two files; neither is a second implementation of the design. Tokens, styles, behaviour, language support and reference content come from `core/`, and the interactive handbook is generated from `templates/react` ([decision 0027](../../docs/decisions/0027-single-source-react-handbook-and-react-aria-headless-core.md)). See [the architecture](../../docs/ARCHITECTURE.md) for the full boundary.

## Files

- `starter.html`: the smallest page with no React and no build step. It loads `core/dist/studio.css`, `core/behavior/ux.js`, `core/behavior/motion.js`, `core/behavior/forms.js` and `core/i18n/i18n.js`, and shows a theme-pair switch, a language switch, an F4 Tier I inspector card and the motion switch.
- `ui-handbook.html`: the generated single-file handbook. `npm run build:handbook` inside `templates/react` writes it with `vite-plugin-singlefile`; every script, stylesheet and image is inlined and it makes no network request, so it opens from any folder or server. Never edit it by hand.

The retired hand-written handbook sources are kept for reference in [`archive/html-manual-v1/`](../../archive/html-manual-v1/README.md).

## Build the handbook

From the repository root:

```sh
python3 core/build.py
python3 core/build.py --check
cd templates/react
npm install
npm run build:handbook
npm run verify
```

`npm run verify` builds both React outputs and checks the single file in real Chromium; building alone is not proof that the handbook works.

## Wiring a plain HTML project

Use a submodule or another path reference rather than pasting repository files into the project. From the consuming project's root:

```sh
git submodule add https://github.com/SevenX77/ui-ux-template.git vendor/ui-ux-template
```

Constructed page example, with that project root served as the web root:

```html
<!doctype html>
<html lang="en" data-scheme="pure">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Project</title>
  <link rel="stylesheet" href="/vendor/ui-ux-template/core/dist/studio.css">
</head>
<body>
  <main data-scope="project">
    <article class="card" data-cmp>
      <h1>Tasks</h1>
      <button class="btn sm" data-tool>Open</button>
    </article>
  </main>
  <script type="module">
    import {UX} from '/vendor/ui-ux-template/core/behavior/ux.js';
    import {Motion} from '/vendor/ui-ux-template/core/behavior/motion.js';
    Motion.init();
    // Importing the engine installs the shared interaction handling for the declarations above.
  </script>
</body>
</html>
```

`core/dist/studio.css` bundles `core/dist/tokens.css` and every stylesheet of `core/styles/` in the canonical cascade order of `core/build.py` (`STYLE_ORDER`). `data-scheme` selects `pure`, `neon`, `prism`, `aurora`, `paper` or `ember`. The engine reads `data-scope`, `data-cmp` and `data-tool` and owns interaction state; `core/behavior/forms.js` (`Forms.imeSafe`, `Forms.autoResize`, `Forms.commitLater`) and `core/behavior/float.js` (`Float.place`, `Float.open`) give non-React pages the F4 editing helpers and anchored overlays on the `UX.dismiss` Escape stack. Use the declarations as [the architecture](../../docs/ARCHITECTURE.md#binding-to-the-behaviour-engine), [the Foundations](../../core/rules/FOUNDATIONS.md) and [the UI rules](../../core/rules/UI-RULES.md) describe.

Serve the page and the referenced files over HTTP so the browser can load the ES modules; a page opened from `file://` cannot import them. A page that uses shared translations imports `LANG`, `tr` and `useDictionary` from `core/i18n/i18n.js` at the same prefix and passes `core/dist/dictionary.json` to `useDictionary(d)`, as `starter.html` does.
