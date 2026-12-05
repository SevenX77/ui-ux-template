# 0029 Crash-safe, single-pass theme switching

Purpose: switching themes, however fast the clicks come, never crashes the browser, always ends on the theme clicked last, and feels immediate on the full handbook, including on an Intel Mac.

Status: established 2026-12-05 as the Wave 0 hotfix on `feat/foundations-v2` (PR #12). Application state: applied in `feat/foundations-v2`; PR #12 stays open for owner re-verification.
Date: 2026-12-05
Module: core/behavior/ux.js
Related: rule 20 of `core/rules/UI-RULES.md`; [decision 0027](0027-single-source-react-handbook-and-react-aria-headless-core.md) (single-source handbook). No goal record applies.

## Provenance

The owner reported two defects on PR #12: rapid double clicks on the theme dots crash Chrome (`Aw, Snap! Error code: 5`), and theme switching stutters on the 17-section handbook, most visibly on an Intel Mac and on large screens. The hotfix brief of 2026-12-05 records the Crashpad stack (`ViewTransition::ProcessCurrentState -> LocalFrameView::RunPrePaintLifecyclePhase -> PrePaintTreeWalk -> SIGTRAP`) and a controlled proof of concept on Chrome 158.

## Facts observed on 2026-12-05 (Mac Intel, i7-8850H, Chrome 158.0.8127.108)

1. **Crash.** Before this change, `core/behavior/ux.js` called `skipTransition()` on the running view transition at every `pointerdown` during a page transition. With the theme reveal (a `clip-path` animation on `::view-transition-new(root)`) still running, Chrome 158 crashed the renderer: `verify/theme-bench.mjs` crashed it on the first 20-click run at 250 ms gaps. Finishing the `::view-transition*` animations instead, and never starting a second view transition while one runs, gives zero crashes at 250, 120 and 50 ms gaps.
2. **Lost clicks.** Before this change, clicks at 50 ms gaps ended on an earlier theme than the one clicked last: a replayed click looked up its element only after earlier replays had run, so it could land on a moved or covered element, and a click arriving between replays overtook the queue.
3. **Work per switch.** One theme change restyles all 7302 nodes of the handbook (about 70 to 110 ms of style recalculation on this machine) and, before this change, started 432 colour, background and shadow CSS transitions that restyled their elements on every frame of the reveal. A trace showed a further full recalculation forced by the sliding-indicator observer of `ux.js`.
4. **`content-visibility` on `.sec`.** Skipping off-screen sections cut the time from click to settled frame by about 45 percent, but it is not safe on the shared `.sec` primitive: `#workspace` holds the full-viewport `.sf-lights` and `#canvas` the full-screen `.bp.full`, both `position:fixed`, which paint containment would trap inside their section; non-portaled popovers near a section edge would be clipped; and after a theme change each section scrolled into view started about 125 colour transitions from its stale style.

## Decisions

### D1. A page transition ends by finishing its animations, never by `skipTransition()`

Serves: no crash. On `pointerdown` during a page transition, `ux.js` calls `finish()` on every animation whose `pseudoElement` starts with `::view-transition`; the transition then resolves `finished` by itself. Nothing in `core/` or the templates calls `skipTransition()`; `core/tests/test_rules_and_css.py` guards this.

### D2. One page transition at a time

Serves: no crash and no overlap. `UX.transition(fn)` runs `fn` at once, with no view transition, when the View Transitions API is missing, a transition is already running, `<html data-motion=lite>` is set, or the system asks for reduced motion. It then returns a settled stand-in whose `ready` rejects quietly and whose `finished` and `updateCallbackDone` resolve, so callers that chain `ready.then(...)` or `finished.finally(...)` behave the same either way.

### D3. Clicks made during transitions are replayed in order, and the last one wins

Serves: no lost click. A trusted click swallowed by a transition, or made while earlier replays are still queued, joins one queue. When no transition runs, every queued click not yet aimed is resolved with `elementFromPoint` against the page as it then stands, which is what the user saw; the queue is then replayed in order, finishing the animations of any transition a replay starts before the next replay. In the React binding, a view transition's update applies the latest requested theme, not the one requested when that transition started.

### D4. A theme change starts no colour transitions, and the selection still moves

Serves: smoothness without losing motion that rule 19 requires. `UX.retheme(fn)` adds `ux-retheme` to `<html>` while `fn` applies the theme. Under that class, `core/styles/base.css` turns transitions off on every element except the elements that move with a selection: the sliding `.seg-ind` indicators and the `.th` theme cards, which widen when current. The class stays until the page transition has finished and two more frames have passed. The one style recalculation its removal causes therefore runs after the reveal, while the page is still. Hover, focus and every other transition run as before at all other times.

An alternative was measured and rejected: run `fn`, then call `finish()` on each new colour transition. It kept all geometry transitions. But creating and finishing 432 transitions inside the update made the click-to-settled frame about 55 ms slower than before this change, while the class version made it about 75 ms faster ([benchmark record](../research/0029-theme-switch/results.md)).

### D5. The reveal lasts 340 ms

Serves: immediacy. `chrome.themeTransition.duration` in `core/content/chrome.json` goes from 620 to 340 ms; the circular reveal and its easing stay.

### D6. Canvas listeners repaint after the snapshot, and only theme readers re-render

Serves: smoothness. The React `ThemeProvider` dispatches `schemechange` on the next animation frame, so Rive and canvas repaints do not run inside the view transition's update. A new `ThemeActionsContext` (`useThemeActions()`) carries the stable `setScheme` and `togglePair`; components that only change the theme, such as the `More` section, read it and no longer re-render when the theme changes. `useTheme()` keeps its shape.

### D7. `content-visibility` is not applied to `.sec`

Serves: correctness of a shared primitive over a measured speed gain (fact 4). A later change may apply it to a dedicated opt-in class once every overlay inside a section is portaled and stale-style transitions are suppressed on first render; it needs its own decision.

## Acceptance

1. `node verify/check.mjs` (through `npm run verify`) passes, including, for the React `dist/` build and the single-file `templates/html/ui-handbook.html`: one theme click that leaves no colour transition running while the bar's indicator still slides; 13 real-coordinate clicks across all six schemes at 250, 120 and 50 ms gaps; the same with language clicks mixed in, where the click after a language click aims at the re-centred bar once the language has applied, as a person sees it; and the same under `data-motion=lite`, each with no renderer crash, no console or page error, and the final scheme and language equal to the last click. The rapid pass also runs in the installed stable Chrome when present and reports `SKIP` otherwise.
2. `python3 -m unittest discover -s core/tests` passes, including the guard that no source calls `.skipTransition(`.
3. `node verify/theme-bench.mjs` shows zero crashes and the last click winning on Chrome 158, and the before and after figures in [the benchmark record](../research/0029-theme-switch/results.md).
