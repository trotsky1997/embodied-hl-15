# Five RGB workcell tasks · latest independent quality study

Five INTACT-Zero-inspired workcell tasks were evaluated on a new independent set of 5,000 starts per task. The native task success tests, simulator, inverse-kinematics and servo limits were unchanged. A pinned external reference controller and the refined RGB heuristic ran on **exactly the same 25,000 starts**.

| Workcell task | Pinned local reference | Refined RGB heuristic |
|---|---:|---:|
| JEPA letter arrangement | 4,994/5,000 | **5,000/5,000** |
| Bimanual +90° cube-face turn | 5,000/5,000 | **5,000/5,000** |
| Upright marker insertion | 5,000/5,000 | **5,000/5,000** |
| Earbuds insertion and lid closure | 4,998/5,000 | **5,000/5,000** |
| JEPA block tracking after two pushes | 4,993/5,000 | **5,000/5,000** |
| All five | **24,985/25,000 (99.94%)** | **25,000/25,000 (100%)** |

All 15 reference failures were corrected with zero paired regressions. Exact paired McNemar p = 0.000061; paired bootstrap 95% absolute success improvement +0.032 to +0.092 percentage points. Zero observed failures in this finite sample gives a one-sided exact 95% upper failure bound of 0.01198%. An empirical finite failure-reduction ratio is undefined with a zero denominator; the conservative joint 95% lower bound is 2.276×. No claim of confidence-certified tenfold reduction or perfection on every possible start.

## Physical policy refinements

- RGB-based arm assignment avoids difficult crossing configurations beyond calibrated base reach.
- Calibrated rotation branch selection respects feasible joint limits; no clipping or extension of physics constraints.
- Failed RGB grasp observations trigger a bounded retry with adjusted command timing, under the same native limits and scoring.

No neural runtime, hidden-state/reward policy input, external policy demos, new physical resources or privileged evaluation signals. Both independently evaluated actors use the exact same frozen seeds; non-policy source and binary hashes match. Task-specific native scoring differs from MetaWorld; do not pool these proportions. Recorded end-of-rollout simulation time is not a native first-success latency or wall-throughput claim.

## Evidence and source boundary

[Machine-readable scorecard](../data/original-quality/scorecard.json) · [Per-task CSV](../data/original-quality/scorecard.csv) · [50,000 actual paired numeric episode records](../data/original-quality/).

The optional external adapter described in [Original setup](ORIGINAL.md) obtains the pinned original dependency locally. The newly evaluated external-controller refinements were developed and executed in a separate authorized local copy. The repository publishes their verified numeric evidence, preregistration and exact source digests; it does **not** vend the modified external policy file or grant an MIT license to that external source. The standard pinned-original CLI remains reproducible. A separately authored [local-only deterministic overlay helper](LOCAL_OVERLAY.md) reconstructs the exact measured policy digest from an authorized pinned source file. It was verified byte-for-byte against the frozen candidate and replayed 5/5 representative development tasks in the same strict local backend; it does not distribute the generated derivative or recreate the native backend by itself. [Attributions](../THIRD_PARTY.md).
