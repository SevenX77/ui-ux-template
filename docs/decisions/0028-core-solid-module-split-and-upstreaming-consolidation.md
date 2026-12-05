# 0028 Core SOLID module split and upstreaming consolidation (Core 2.0.0)

Purpose: give every upcoming form, picker, overlay, navigation, feedback, date-time, upload and colour component a clean single-responsibility module owner before parallel waves begin, while absorbing the unmerged Callback/Casting foundations of PR #5 and closing the four light-scheme `--ink2` contrast gaps.

Status: established 2026-12-05 by owner confirmation of the rollout plan and module-split proposal (record 1). Application state: applied in `feat/foundations-v2` (Core `2.0.0`).
Date: 2026-12-05
Module: core
Consolidates: [decision 0023](0023-upstream-callback-and-casting-patterns-and-ui-rules-v013.md) (PR #5 `feat/upstreaming-v1-9`, excluding retired `InlineEdit`). No goal record applies.

## Owner record

1. **2026-12-05**, approving the proposed SOLID sub-module split under `core/` and `templates/react/src/ui/` and confirming Wave 0 kickoff: 「我看了落地plan没问题」 / 「确认」
   Gloss: "I read the rollout plan and it is fine." / "Confirmed."

## Decisions

### D1. Split `core/styles/`, `core/behavior/` and `templates/react/src/ui/` along single-responsibility boundaries

Serves: SOLID SRP/OCP compliance and conflict-free parallel feature branches across Waves 1–2.

| Core module | React binding module | Single responsibility |
| --- | --- | --- |
| `core/styles/base.css` | `ui/behavior.tsx`, `ui/providers.tsx` | Page frame, surfaces, typography, buttons, segmented, badges, tags, loading |
| `core/styles/forms.css`, `core/behavior/forms.js` | `ui/forms.tsx` | F4 Tier I/II/III form & inspector primitives (`InspectorRow`, `Field`, `Form`, inputs, sliders, radios, checkboxes, tag input) |
| `core/styles/overlays.css`, `core/behavior/float.js` | `ui/overlays.tsx`, `ui/pickers.tsx` | Portal collision positioning, `UX.dismiss` stack, focus/roving utilities, tooltips, popovers, menus, dialogs, drawers, select/combobox/listbox |
| `core/styles/nav.css` | `ui/nav.tsx`, `ui/feedback.tsx`, `ui/waiting.tsx` | Tabs, accordion/collapsible, breadcrumbs, pagination, button/toggle groups, toolbar, action bar, scroll area, resizable, tree view, inline alert, progress/meter, empty state, skeletons & status pills |
| `core/styles/advanced.css` | `ui/advanced.tsx` | Date/time segmented fields & pickers, file trigger & drop zone, command palette, colour picker & swatches, data table wrapper |

Wave 0 creates these modular files cleanly wired into `core/build.py` (`core/dist/studio.css`) and `templates/react/src/ui/core.ts` + `index.ts`, with initial foundations styles populated so Waves 1A/1B and 2A/2B work in disjoint files.

### D2. Absorb PR #5 (`feat/upstreaming-v1-9`, `6d9bac1`) foundations without reviving retired `InlineEdit`

Serves: one clean baseline on `origin/main` before Wave 1 starts, retiring stale PR #5.

Absorb from `6d9bac1` onto `origin/main` (`af7f29f`):
1. `--online` token across all six schemes (`#1f9d55` light, `#34c77b` dark).
2. `core/behavior/motion.js` (`auto` / `full` / `lite`) and `UX.LAYER` + `UX.dismiss` unified Escape stack in `core/behavior/ux.js`.
3. CSS foundations: `.skel` shimmer sweeping through `--raise`, `.status-pill`, `.media-box`, `.stage-wait`, portal menu/picker/modal variants, `[data-motion=lite]` glass degradation, `.dt-fixed` table geometry lock, and `.bp-n.two` / `.bp-io` / `.bp-key` / `.cv-scrim` canvas patterns.
4. React bindings: `dismiss.ts`, `presence.ts`, `motion.tsx` (`MotionSwitch`), `waiting.tsx` (`Skeleton`, `MediaBox`, `StageWait`, `StatusPill`), and upgraded `overlays.tsx` (`DialogHost`, `Menu`, `MenuItem`, `SubMenu`, `Picker`).
5. Omit `InlineEdit` (`.ie*`, `inlineEdit.tsx`), keeping `EditForm` (`editForm.tsx`) marked `@deprecated` until downstream Wave 3 migration finishes.

### D3. Close all four light-scheme `--ink2` contrast gaps to `>= 4.5:1`

Serves: Foundation `F5` (readable labels and metadata on both `--app` and `--card` in every scheme without squint or opacity stacking).

Adjust `--ink2` slightly darker in the three light schemes of `core/tokens/themes.json` so WCAG contrast reaches **at least `4.5:1`** on both `--app` and `--card` (preserving each scheme's exact neutral/cool/warm hue character):
- `pure` (`--card: #f6f6f4`): darken `--ink2` from `#7d7d78` to `#6c6c67` (contrast >= 4.7:1 on `--card` and >= 5.2:1 on `--app`).
- `prism` (`--card: #f1f3f8`): darken `--ink2` from `#777a86` to `#636775` (contrast >= 5.0:1 on `--card` and >= 5.6:1 on `--app`).
- `paper` (`--card: #eceae5`): darken `--ink2` from `#77736c` to `#64605a` (contrast >= 5.0:1 on `--card` and >= 5.5:1 on `--app`).

`core/tests/test_derive.py` enforces `>= 4.5:1` for `--ink2` across all six schemes with zero `INK2_GAPS` exemptions, and `core/tests/test_rules_and_css.py` adds automated checks for `core/VERSION == 2.0.0`, `FOUNDATIONS.md`, `UI-RULES v1.0`, module-split CSS files, zero CRLF, and no `opacity` stacked on `--ink2` rules.

## Acceptance

- A1: `core/VERSION` reads `2.0.0`; `python3 core/build.py --check` passes and `core/dist/studio.css` bundles all modular stylesheets cleanly.
- A2: `python3 -m unittest discover -s core/tests` passes completely (including `>= 4.5:1` `--ink2` contrast on all 6 schemes × both `--app` and `--card` with zero gap exemptions).
- A3: `npm run build` and `npm run build:handbook` in `templates/react` pass; real Chromium verification passes `Motion` toggle, `StatusPill` 0px shift, `UX.dismiss` Escape stack, and the new `00 / FOUNDATIONS` section across themes, locales and viewports.
- A4: Once this PR merges, stale PR #5 (`feat/upstreaming-v1-9`) is closed and its local worktree cleaned up.

## Application record

Wave 0 applied these decisions on `feat/foundations-v2` (2026-12-05). Where the implementation departs from the wording above or from the Wave 0 brief, the reason is recorded here:

1. **Cascade order.** `STYLE_ORDER` in `core/build.py` is `base, forms, overlays, nav, scenes, more, sf, data, advanced`. The five existing stylesheets keep the relative order they have always cascaded in (`base, scenes, more, sf, data`), so the split changes no existing rendering; the new modules sit after the frame (`forms`, `overlays`, `nav`) and last (`advanced`). Existing menu, modal and picker rules stay in `base.css` for now; Waves 1–2 move them into their owning modules.
2. **Popover layer.** `UX.LAYER` gains `popover: 35` between `modal` and `menu`, so F2's `menu > popover > modal > drawer` order exists in the engine.
3. **Form helpers.** `core/behavior/forms.js` exports its own `Forms` object (`imeSafe`, `autoResize`, `commitLater`, `COMMIT_MS`) instead of adding methods to `UX`, so `ux.js` stays the single owner of the `UX` object.
4. **Overlay surface.** `overlays.css` uses the existing `--glass` token (no `--glass-hi` token exists) with `blur(22px) saturate(160%)` and elevation `--e4`; it draws no 1px outline, because rule 4 allows no line for that job.
5. **UI rules.** `core/rules/UI-RULES.md` gains rule 39 under `F3` and rule 40 under `F10`, restating Foundations F3 and F10, so every foundation `F1`–`F10` has a heading.
6. **Verification browser.** `templates/react/verify/check.mjs` launches the pinned Chromium with `--disable-gpu`: on an Intel Mac its headless GPU path stalled the handbook's main thread with and without the new section; software compositing renders the same CSS.
7. **InlineEdit omission.** The superseded parts of [decision 0023](0023-upstream-callback-and-casting-patterns-and-ui-rules-v013.md) are struck through in place.
