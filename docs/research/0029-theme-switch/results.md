# Theme-switch benchmark: before and after decision 0029

Purpose: show, on the machine where the owner saw the defects, whether decision 0029 removes the Chrome 158 crash and makes theme switching faster and smoother on the full handbook.

This is an observational before-and-after measurement, not a registered experiment: it chose no design between arms. Its figures support the acceptance of [decision 0029](../../decisions/0029-crash-safe-single-pass-theme-switching.md).

## Method

- **Machine.** Mac Intel (i7-8850H, macOS 14), 2026-12-05.
- **Browsers.** Two were used:
  - Chrome 158.0.8127.108, headless with its default GPU path (`c158-*.json`);
  - Playwright's pinned Chromium 156.0.8078.4 with `--disable-gpu`, the build `verify/check.mjs` uses (`pinned-*.json`).
- **Builds.** `base` is the React `dist/` built from `feat/foundations-v2` at `a30713c`, before this change. `new` is the `dist/` built with decision 0029.
- **Order and repeats.** Arms were interleaved, base then new, twice per browser.
- **Instrument.** `templates/react/verify/theme-bench.mjs` loads the 17-section handbook at 1440 × 1080. It clicks the theme dots of the bar at their real coordinates, 5 rounds × 6 schemes = 30 switches per run. Inside the page it records:
  - **Settled frame:** from `pointerdown` to the second animation frame after `<html data-scheme>` changes.
  - **Input to commit:** from `pointerdown` to the scheme change.
  - **Reveal end:** from `pointerdown` until every `::view-transition` animation has ended.
  - **Reveal frame rate and longest frame gap:** measured from the change to the reveal end.
  - **CSS transitions:** the number running one frame after the change.
- **Stress pass.** 20 clicks at 250, 120 and 50 ms gaps, recording renderer crashes and whether the final scheme equals the last click.

Headless frames on this machine are slow even when the page is idle: about 11 frames in 700 ms, with an idle main thread of about 56 ms per 2 s. Frame-rate figures therefore compare the arms with each other, not with a 60 Hz display.

## Results

Median of the two runs' medians; each run's median and p95 are in the JSON files.

| Chrome 158 (GPU) | base | new |
| --- | --- | --- |
| Click to settled frame | 407 ms | 333 ms |
| Input to commit | 324 ms | 256 ms |
| Reveal end | 1093 ms | 722 ms |
| Reveal frame rate | 11 fps | 25 fps |
| Longest frame gap in the reveal | 185 ms | 130 ms |
| CSS transitions one frame after the change | 432 | 3 |
| 20 clicks at 250 ms | renderer crash, both runs | final = last click |
| 20 clicks at 120 and 50 ms | not reached | final = last click |

| Pinned Chromium 156 (`--disable-gpu`) | base | new |
| --- | --- | --- |
| Click to settled frame | 386 and 281 ms | 374 and 381 ms |
| Reveal end | 1011 ms | 758 ms |
| Reveal frame rate | 15 fps | 21 fps |
| Longest frame gap in the reveal | 179 ms | 87 ms |
| CSS transitions one frame after the change | 430 | 3 |
| Last click wins at 250 / 120 / 50 ms | yes / one run in two / no | yes / yes / yes |

## Reading

- **Crash.** The crash reproduces only in Chrome 158. It occurs in every base run and in no new run.
- **Smoothness.** The new build halves the frame gaps during the reveal and doubles its frame rate in both browsers. The reveal also ends about 370 ms sooner in Chrome 158, of which 280 ms comes from the shorter 340 ms duration.
- **Click to settled frame.** It improves by about 18 percent in Chrome 158. In the pinned software-rendering build, base varied between runs and no difference is established.
- **Remaining cost.** Each switch still needs one full style recalculation of the 7302-node page, about 70 to 110 ms, and a click on the page costs about 46 ms of style work before the theme code runs.
- **Further gains.** Skipping off-screen sections with `content-visibility` measured about 225 ms to the settled frame. It was not applied, for the reasons in decision 0029, fact 4 and D7.
