# Registration 2: what does one loading indicator cost in each technique?

Purpose: the loading indicators of decision 0022 use, for each kind of motion, the technique that keeps the interface smooth at the least cost.

Registered and committed before its run. It repeats registration 1 (decision under test, hypotheses, arms, replication, order, what is not measured, judging) with the changes below.

**Why a second registration.** The run of registration 1 is discarded by its own rule: `control-heavy` took 1276 to 1428 ms per 10 s, below the required 2000 ms. The required figure assumed 60 frames per second; on this machine, whose display is being captured by a remote-desktop server, the browser drew 16 to 23 frames per second in separate probes, so 8 ms per frame cannot reach 2000 ms. The control was mis-specified; the instrument counted correctly. A second defect: the fixed still-time thresholds of registration 1 lay too close to the unloaded resolution, which rose from 33-67 ms in qualification to 50-117 ms. During that run builds and unit tests of this repository also ran for about 25 s. `results-1-discarded.json`, `bench-1.mjs` and `qualification.json` are kept; no figure of them is cited.

**Controls.** Negative: `control-static` shows no changed frame after the first picture. Positive: `control-heavy` counts its own frames; its script time is at least 0.9 × 8 ms × frames in every replicate, and its main-thread time is above every replicate of every arm. Either failing is a miss.

**Thresholds.** Cheaper: as in registration 1. Busy main thread: the deciding metric is the number of changed pictures in the second half (100 ms) of the blocked windows, over all windows and replicates of the arm, divided by the same count in its unloaded windows. At least 0.7 survives, at most 0.3 stalls, between is no conclusion. A picture submitted before the block can still arrive in the first half; none can in the second, and the division removes the machine's frame rate. The longest still time is reported as a description only.

**Conditions.** Nothing else of this repository is built, tested or photographed while the run lasts. The frame rate of the machine is taken as it is; main-thread time is reported per 10 s, so an arm's figure is for the frames the machine drew.

**Files.** `bench.mjs`, `summary.mjs`, `qualification-2.json` (live check, not counted), `results.json`.
