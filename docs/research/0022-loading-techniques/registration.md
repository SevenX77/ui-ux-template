# Registration: what does one loading indicator cost in each technique?

Purpose: the loading indicators of decision 0022 use, for each kind of motion, the technique that keeps the interface smooth at the least cost.

Registered and committed before the registered run. Nothing here changes after the commit; a needed change means a new registration.

**Decision under test.** Which technique is the default for an indicator whose motion is a transform or an opacity, and which technique carries motion that those two cannot express. The decision is overturned for the default if CSS transform does not survive a busy main thread or does not have the lowest main-thread time.

**Hypotheses.** (H1) CSS keyframes on `transform`, on an HTML element or on an `svg` root, take the least main-thread time. (H2) They keep moving while the main thread is blocked; CSS on an SVG paint property, SVG moved by JS and Canvas drawn on the main thread do not. (H3) Canvas drawn in a worker keeps moving while the main thread is blocked.

**Arms (one factor: technique).** `css-transform`, `svg-css-transform`, `svg-css-paint` (CSS on `stroke-dashoffset`), `svg-js` (requestAnimationFrame, `transform` attribute), `canvas-js` (requestAnimationFrame on the main thread), `canvas-worker` (OffscreenCanvas). Every arm draws 20 copies of the same 28px, 3px-stroke, 270° arc in `#4d71d7`, one turn per 1.2s, at device scale 2. Forced difference: `css-transform` draws the arc with a masked conic gradient, so its ends are square; the others have round ends.

**Controls.** Negative: `control-static`, the arc without motion; it must show no changed frame. Positive: `control-heavy`, the static arc with 8ms of script per animation frame; its main-thread time must exceed 2000 ms per 10 s. Either failing is a miss: the run is discarded and reported.

**Metrics.** Steady, over 10 s after 1 s of warm-up, from Chrome DevTools Protocol: main-thread task, script, style and layout time (`Performance.getMetrics`); CPU time of the renderer and GPU processes (`SystemInfo.getProcessInfo`), whole processes, so the renderer figure includes the compositor and worker threads. Busy, over 6 s with a timer that blocks the main thread 200 ms every 500 ms: screencast frames are hashed; for each blocked window, the longest time without a changed picture, window edges included; the run's figure is the median over its windows. Unloaded: the same without the block, which gives the resolution of the instrument.

**Replication and order.** Five replicates of every arm, each in a fresh browser context, arms shuffled within each replicate with seed 22. Reported: median and range of the five.

**Thresholds.** Cheaper: every replicate of one arm is below every replicate of the other; otherwise no conclusion. Survives a busy main thread: median still time at most 100 ms. Stalls: at least 130 ms. Between: no conclusion. The bounds lie above the 33–67 ms unloaded resolution and below the 200 ms block seen in qualification.

**Not measured.** Richness of effects is a capability comparison, not a measurement, and is argued from what each technique can draw. Real displays above 60 Hz, phones and Safari or Firefox are outside this run; figures apply to this machine and to relative order.

**Judging.** Every verdict is mechanical; no human or model judges an item. The independent review ordered for decision 0022 serves as the audit.

**Files.** `bench.mjs` (instrument), `summary.mjs` (recomputation), `qualification.json` (live check of every arm, control and metric before this commit, not counted), `results.json` (registered run).
