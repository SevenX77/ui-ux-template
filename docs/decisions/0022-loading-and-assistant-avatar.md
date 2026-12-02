# 0022 Loading indicators and the assistant avatar

Purpose: waiting in the owner's interfaces is shown by motion that stays smooth and belongs to the design system, and an assistant shows by its motion whether it is idle, listening, thinking or working, in every stack.

Status: derived content, reported to the owner on 2026-11-28. Application state: applied; see the record.

## Owner record

2026-11-28, as relayed and translated in the task brief: make several loading animations; of CSS keyframes, SVG animated by CSS or JS, and Canvas drawn by JS, which performs best and which gives the richest effects; use Rive to make a state-machine animation similar to the Grok bot avatar, moving gently while idle and changing to other motions when it starts working; put both into the page, in both stacks.

## Part 1: the three techniques

Measured with one indicator (28px, 3px stroke, 270° arc, one turn per 1.2s), 20 copies, in the pinned Chromium 156.0.8078.4 on this Mac (Intel i7-8850H), five replicates of 10 s each. Design and thresholds were committed before the run: [registration-2.md](../research/0022-loading-techniques/registration-2.md). A first registered run was discarded by its own rule, because its positive control assumed 60 frames per second and this machine drew about 16; [registration.md](../research/0022-loading-techniques/registration.md) and that run's raw numbers are kept, and nothing here cites them. Every figure below is printed by `node summary.mjs results.json`. Both controls passed in all replicates.

| Technique | Main thread, ms per 10 s | Renderer CPU, ms | GPU process CPU, ms | Changed pictures while the main thread is blocked, share of the unblocked count | Busy main thread |
| --- | --- | --- | --- | --- | --- |
| CSS `transform` on an element | 2.9 (2.7–3.2) | 118 | 214 | 125 of 121 | keeps moving |
| CSS `transform` on an `svg` root | 2.9 (2.7–3.3) | 113 | 224 | 132 of 97 | keeps moving |
| CSS on an SVG paint property (`stroke-dashoffset`) | 131 (129–155) | 302 | 385 | 16 of 120 | stops |
| SVG, attribute set by JS each frame | 162 (134–167) | 327 | 409 | 12 of 121 | stops |
| Canvas drawn by JS on the main thread | 138 (127–149) | 324 | 1497 | 11 of 105 | stops |
| Canvas drawn by JS in a worker | 28 (25–36) | 807 | 1998 | 94 of 101 | keeps moving |

Median of five replicates, range in brackets; a still picture costs 0.7 ms of main thread and 27 ms of GPU process CPU. The blocked condition is 200 ms of busy loop every 500 ms; the count covers the second half of each block, where a picture submitted before the block can no longer arrive.

- **Cheapest: CSS keyframes on `transform`, on an HTML element or an `svg` root.** Both take 1/45 to 1/56 of the main-thread time of the three techniques drawn on the main thread; between the two there is no difference beyond the range. It is the compositor's work, so what decides is the property animated, not whether the thing is HTML or SVG.
- **Survives a busy main thread: CSS `transform`, and Canvas in a worker.** Everything that needs the main thread for a frame stops, CSS included when it animates a paint property.
- **Richest: Canvas.** This is a comparison of what each can express, not a measurement. CSS moves, scales and fades whole boxes. SVG adds shapes that draw, bend and morph, tens of them. Canvas draws any picture each frame, hundreds of parts with depth, trails and physics; it pays about 7 times the GPU process CPU of CSS for the same ring, and in a worker it pays the most processor time of all.
- **No conclusion** is drawn between SVG paint, SVG by JS and Canvas on the main thread in main-thread time: their ranges overlap.
- **When to use each.** CSS by default and for anything that must move while the page works. SVG with a paint property when the drawing of a shape is the message and the page is not blocked meanwhile. Canvas when the picture has many independent parts and is drawn in view only. A worker only for a Canvas that must not stop, at about 2.5 times the renderer CPU.
- **Limits.** One machine, about 16 frames per second under a remote-desktop capture, desktop Chromium only. The order and the survival verdicts are the result; absolute milliseconds are this machine's. A display at 60 frames per second raises every per-frame cost in proportion.

## Part 2: loading indicators

1. **Each indicator uses the technique its motion needs.** Serves: smooth at the least cost. Motion made of `transform` and `opacity` is CSS keyframes, because the compositor plays it without the main thread. A shape that draws itself is SVG with an animated `stroke-dashoffset`. A picture of many parts that move independently is Canvas.
2. **Six indicators, one job each.** Serves: an indicator says what kind of wait it is. Ring: one control or one item. Dots: a reply is on its way. Bars: sound or a stream is being processed. Line: the panel under it is refreshing, its content stays. Draw: something is being made. Field: a whole region waits for a result that takes seconds. Ring, dots, bars and line are CSS; draw is SVG; field is Canvas.
3. **They live in section 04 Controls.** Serves: a reader finds feedback controls in one place; that section already states 「按钮、输入、选择、反馈」 (buttons, input, selection, feedback) and holds the progress bar and the skeleton. One card shows the six, a second shows them in use: in a button, in a list row, above a card.
4. **Signal on its recess, two sizes.** Serves: rule 2, one Signal. The moving part is Signal, the track is Recess. 28px, or 16px inside a control, where the indicator takes the control's own text colour. Durations are tokens: `--t-load` 1.2s, `--t-load-draw` 2.4s, `--t-load-field` 4.8s.
5. **Reduced motion shows a still pose.** Serves: rule 10. The animation is removed, not shortened: the handbook's general rule gives an endless animation a duration of .01ms, which would flicker. Every indicator's rest pose is legible, and its accessible name says 加载中 (Loading).
6. **A Canvas loop runs only while its element is in view and its clock is an animation.** Serves: no work for what nobody sees, and one way to pause every endless motion. The element carries an endless CSS animation that changes nothing visible; the drawing loop reads its time. Pausing that animation pauses the drawing, so reduced motion, the parity check and developer tools act on Canvas and CSS motion alike. Out of view, the element shows its first pose and the loop stops.

## Part 3: the assistant avatar

### How a .riv file can be made here without the editor and without an account

- **Rive CLI with RML** (official, [overview](https://rive.app/docs/cli/overview.md), [RML](https://rive.app/docs/runtimes/advanced-topic/rml.md)): ruled out. Its installer ships no build for macOS on Intel, which this machine is (`rive-cli is not shipped for macOS x86_64 yet (Apple Silicon only)`, [install.sh](https://releases.rive.app/cli/install.sh)), and its export for shipping, `--publish`, needs `rive login` and adds a Rive splash screen on the free plan ([getting started](https://rive.app/docs/cli/getting-started.md)).
- **Third-party writers**: `@stevysmith/rive-generator` 0.1.1 (npm, MIT) and `rive-mcp-server` 0.12.0 (npm, licence given only as "SEE LICENSE IN LICENSE") exist; neither is Rive's. Not used: a binary asset's correctness would rest on an unreviewed package.
- **Writing the format directly**: chosen. The file format is published by Rive ([format](https://rive.app/docs/runtimes/advanced-topic/format.md)), and every object and property key is in the generated headers of the MIT-licensed [rive-runtime](https://github.com/rive-app/rive-runtime) (read at commit `aa5f224b`). The layout was checked by decoding files of that repository's test assets. No account, editor, service or splash screen takes part.

### Decisions

7. **The scene is data and the `.riv` is generated.** Serves: the file is owned here and can be changed here. `core/content/assets/assistant/scene.json` states shapes, colours, states and keys; `core/rive.py` writes `core/dist/assistant.riv`; `core/build.py --check` reports a stale file. The consequence is that the design is edited in `scene.json`: a `.riv` cannot be opened in the Rive editor, which needs a `.rev`.
8. **An original orb with two eyes.** Serves: a glance tells the state. Idle: breathes, looks around, blinks. Listening: eyes widen, the head tilts, rings leave the orb. Thinking: eyes look up, three dots circle the orb. Working: eyes narrow to lines that scan below, an arc runs round the orb. A change blends in .35s.
9. **One number input drives it.** Serves: one owner of state. Input `mode` holds the index of the state in `scene.json`; the any-state of the machine goes to that state. Every state keys every channel, so no value stays from the state before; the writer enforces it. Blinking is a second layer, so it goes on in every state.
10. **Theme colours reach the file by data binding.** Serves: rule 1, components read tokens. The file holds a view model of five colours; the page writes them from CSS variables derived from `--signal` and `--on-signal`, at load and on every scheme change.
11. **Rive's official low-level runtime, unmodified, in `core/vendor/rive/`.** Serves: one runtime for every stack. `@rive-app/canvas-advanced-lite` 2.50.0, MIT, published 2026-11-09; `integrity` and SHA-256 in `package.json` there, checked by a test. Low-level, because the avatar's clock must be the one of decision 6 and the high-level package owns its own loop. Lite, because the file holds no text, sound or layout: 859 KB of WebAssembly (353 KB compressed) instead of 2264 KB. In core rather than in `node_modules`, because the HTML build reads core alone.
12. **Every state has a still pose, generated from the same scene.** Serves: the state is readable without motion. `core/dist/assistant.json` holds one SVG per state. It shows while the runtime loads, when the runtime fails, and when motion is reduced, in which case the runtime is not loaded at all.
13. **It lives in section 10 AI.** Serves: AI surfaces are read together. One card holds the avatar and a segmented control for its state; a second card shows the four still poses at list size.
14. **The avatar is drawn on the main thread and accepts what that costs.** Serves: an honest choice by Part 1. It stalls while the main thread is blocked; it therefore never replaces a loading indicator.

### Parity instrument

15. **An element under an endless animation is measured by its layout box.** Serves: the check can wait for a section that contains endless motion. `settle` in `templates/react/parity/check.mjs` compares painted boxes frame by frame and had one exception, the phone tap of `#agents`; the exception now follows its reason, an endless animation on the element or on an ancestor within the section. Styles, structure, text and screenshots are compared as before.

## Acceptance

- C1: `python3 core/build.py --check`, the unit tests, the HTML build and the React build pass.
- C2: React parity on the touched sections, `controls` and `workspace` shows zero computed-style, structure and DOM differences; every other difference is reported against the base.
- C3: in both stacks the six indicators move; with reduced motion none moves and each is legible.
- C4: in both stacks each of the four states is entered by its control, plays a motion of its own and is named; a frame sequence of each is recorded; with reduced motion, and with the runtime blocked, the still pose of the state shows.
- C5: each indicator and the avatar take the theme's colours in Prism, Aurora and one other theme.

## Record

- 2026-11-28: applied in commit `7598097`: six loading indicators (rule 30) and the Rive assistant avatar in core, the HTML handbook and the React template.
- 2026-12-02: `.ld,.asst{content-visibility:auto}` in `core/styles/base.css`, so the browser skips an indicator or avatar out of view, its endless animations included. `templates/react/parity/check.mjs` gains the `assistant-states` check in the `more` section: each avatar control sets `data-mode` and an accessible name that contains the state's tag. `core/tests/test_assistant.py` counts a Rectangle as a keyed component, because the scene keys a rectangle path's width and height (`PARTS` in `core/rive.py`); the test had failed since `7598097`.
- 2026-12-02 verification of commit `13ab92d`.
  - C1: `python3 core/build.py --check` current; 16 unit tests pass; the HTML build and `npm run build` pass.
  - C2: parity run `2026-12-02T21-19-53-359Z` (sections terms, controls, more, values, workspace; full interactions) on Mac Intel: 120/120 section cases, 0 style, 0 structure and 0 meaningful DOM differences, 0 case errors; 48/48 interaction cases with 744/744 own checks, `assistant-states` passing in all 48; 864/864 workspace motion checks. Pixels: terms, controls and values equal; workspace differs in 6 of 24 cases by at most 0.0036% of pixels and a channel difference of 1, as in the base report (0.0045%, 1); more differs in 24 of 24 cases by at most 1.30% of pixels, all inside the avatar's box (about 190 × 216 px at 1440 px wide), which is the live Rive animation captured at different times. Three runs on Mac M2 under a load average of 6 to 11 stopped at `hover-dash` on timer lateness (`hoverSampleLateness` 35 ms); a long-task probe there showed the same lateness with WebAssembly blocked, so the stops came from machine load, not from the avatar.
  - C3: in both stacks the nine `.ld` elements of `#controls` (the six indicators and three in use) run their animations and the canvas field changes between frames; with reduced motion every animation is `none`, the field stays still, each box is non-zero, and each is a `progressbar` named 加载中 or Loading.
  - C4: in both stacks the four controls set `data-mode` idle, listening, thinking and working and the names 助手：空闲, 聆听, 思考 and 工作; the live canvas paints non-empty frames that change 350 ms apart in each state; with reduced motion, and with WebAssembly blocked, each state shows its own 200 × 200 still SVG, with no page errors.
  - C5: in Prism, Aurora and Pure each of the six indicators of `#ldSet` takes the theme's `--signal`; the two 16 px indicators inside controls take the control's text colour, as rule 30 states; on a scheme change the avatar's colours (`--av-body`, `--av-glow`, ...) follow the theme and its frame changes, with no page errors.
