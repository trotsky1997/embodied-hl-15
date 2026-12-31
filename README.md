# Embodied HL 15

**15 RGB embodied control tasks, powered by executable Heuristic Learning policies.** Five INTACT-Zero-inspired workcell scenarios and ten native MetaWorld manipulation tasks. No neural-network runtime, demonstrations, gradient training or runtime LLM calls.

[中文](README.zh-CN.md) · [Results](#measured-results) · [Run the suite](#run-the-suite) · [Protocol](docs/PROTOCOL.md) · [Data](data/) · [Attribution](THIRD_PARTY.md)

![Actual locally rendered 3×5 grid of the fifteen RGB-controlled simulation tasks in motion](media/robotics-15-real.gif)

**Actual simulator footage, rendered locally from the prespecified first heldout starts.** The first row shows the five latest INTACT-Zero-inspired RGB workcell tasks, and nine lower tiles show the ordinary native MetaWorld tasks. The explicitly labeled Basketball tile shows the separate timed-release terminal study (not part of the default 4,994/5,000 aggregate). Every displayed action digest and full applicable result matches its recorded frozen trial; no performance-based substitution. [Watch or download the full 1600×1000, 15-second MP4](media/robotics-15-real.mp4) · [Full-frame preview](media/robotics-15-poster.jpg) · [Verified replay provenance](media/demo-provenance.json).

## Measured results

| Independent benchmark | RGB heuristic | Uniform random | Zero action |
|---|---:|---:|---:|
| Five INTACT-Zero-inspired workcell tasks | **25,000 / 25,000 (100%)** | — | — |
| MetaWorld, ten selected tasks | **4,994 / 5,000 (99.88%)** | **1 / 5,000 (0.02%)** | **0 / 5,000 (0.00%)** |

The five workcell tasks each reached 5,000/5,000: JEPA letter arrangement, bimanual +90° cube-face turn, upright marker insertion, earbud insertion and lid closure, and JEPA block tracking after two pushes. On exactly the same 25,000 new starts, the pinned external reference controller achieved 24,985/25,000 (99.94%); all 15 failures were corrected without regressions. [Five-task paired results and provenance](docs/ORIGINAL-QUALITY.md). Finite observed success is not a general guarantee. The latest ten-task experiment evaluates 500 previously unused independently seeded starts per task, using identical native 500-step episodes and official any-step success for every method in the table. Nine of the ten MetaWorld tasks reached 500/500 on this independent cohort. The families have distinct success criteria and denominators, so their success rates are not pooled.

[Detailed external-baseline results](docs/QUALITY-LATEST.md) · [Machine-readable scorecard](data/latest-quality-external.csv) · [JSON metrics](data/latest-quality-external.json)

| MetaWorld task | Official RGB success | Final-step success |
|---|---:|---:|
| Assembly | 500/500 | 500/500 |
| Disassemble | 500/500 | 500/500 |
| Basketball | 500/500 | 0/500 |
| BinPicking | 500/500 | 500/500 |
| BoxClose | 500/500 | 500/500 |
| PegInsertSide | 500/500 | 500/500 |
| StickPush | 500/500 | 500/500 |
| StickPull | 494/500 | 488/500 |
| PickPlaceWall | 500/500 | 500/500 |
| ShelfPlace | 500/500 | 500/500 |

Any-step goal attainment and terminal-state success are different metrics. The basketball drops through a hoop without bottom support; final stability is not implied by scoring. StickPull has a few targets near its native slide-rail and three-dimensional tolerance boundary. No physics, thresholds or evaluator were changed to increase counts.

## Optional Basketball terminal objective

On a **separate** 500-start paired experiment with the same native 500-step horizon, an optional timed physical release achieves **500/500 any-step and 500/500 final-step success**, versus 500/500 any and 0/500 final for ordinary delivery. The ball is actually released with open jaws on action 489 and the gripper moves away; the observed open-jaw success streak is 4–5 steps through terminal. All 500 satisfy the public RGB separation proxy. This is timed transient delivery, not unsupported stable retention after step 500. The main 99.88% benchmark and its default controller are not changed.

![Actual synchronized physical Basketball delivery and open-jaw ball passage](media/basketball-terminal-demo.gif)

[Watch the real 5.65-second replay](media/basketball-terminal-demo.mp4) · [Verified replay provenance](data/basketball-terminal/demo-evidence.json) · [Terminal Basketball methodology and full paired results](docs/BASKETBALL-TERMINAL.md) · [Raw records](data/basketball-terminal/) · Run `embodied-hl basketball-terminal --split dev --n 1 --tag terminal-smoke` for the optional actor.

## Optimization history

![Recorded development checkpoints and paired success curves, with independent benchmark results shown separately](media/optimization-history.gif)

[Watch the full 30-second optimization history](media/optimization-history.mp4). The curves are based on actual logged first-success steps and measured development checkpoints. Cohorts with different seeds or sample sizes are separate panels; development observations are not heldout evidence. The animation also shows the verified latest independent cohorts, with each comparison confined to its own paired starts and sample sizes.

## System throughput

Same policy, same 320 stream starts and 500 full simulation steps: cold serial evaluation ran at **4.83 successful episodes/s**, while persistent renderer contexts and ten workers achieved **57.06 successful episodes/s (11.82×)**, median of three repetitions. The action streams and 286/320 successful starts were identical. This is parallel evaluation throughput, not single-robot control speed or a 10× accuracy multiplier.

[Throughput protocol and measurements](docs/PROTOCOL.md) · [Measured replicate data](data/throughput-raw-three-repeats.json)

## Run the suite

The default installed command runs the latest completed, frozen **99.88% RGB heuristic**. The original throughput reference implementations remain archived and auditable. A writable workspace holds frozen inputs and generated evaluation logs; no writes to site-packages are needed.

Tested on Apple Silicon, CPython 3.13, EnvPool 1.4.0 and MetaWorld v3. On Linux use a supported EnvPool wheel and working headless rendering backend. No model API, credentials or network connection is needed by the actor.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-envpool-lock.txt
.venv/bin/python -m pip install --no-deps -e .

# Offline verification and task registry
.venv/bin/embodied-hl verify
.venv/bin/embodied-hl list

# Latest quality actor: one fresh development start per task
.venv/bin/embodied-hl eval --split dev --n 1 --workers 1 --tag smoke

# Full published native evaluation (500 fresh held-out starts/task)
.venv/bin/embodied-hl eval --split test --tag quality-study --workers 4

# Reference persistent-renderer throughput, separate workload
.venv/bin/embodied-hl stream
```

Use `--workdir ./my-experiment` before any subcommand to choose a writable workspace. See [package layout and exact reproduction commands](docs/PACKAGE.md). [External setup for the five workcell tasks](docs/ORIGINAL.md) downloads the pinned upstream repository into a writable external checkout; upstream model/source assets and supplied videos are not bundled. The refined five-task local experiment publishes numeric evidence and frozen hashes; its modified external policy file is not redistributed. [Optional local-only verified overlay](docs/LOCAL_OVERLAY.md) reconstructs it from the user’s authorized pinned input; the native backend is a separate dependency. Our local simulation captures are included in this owner-authorized repository. [Release checks](docs/QA.md) · [Frozen latest quality evidence](data/latest-quality-episodes/) · [Original benchmark evidence](data/episodes/)

## Related projects

- [INTACT-Zero](https://roboparty.github.io/INTACT-Zero/) · inspiration for the five RGB workcell tasks.
- [HaochenZhao/myjepa](https://github.com/HaochenZhao/myjepa) · five RGB workcell scenarios; original published result 24,980/25,000.
- [EnvPool](https://github.com/sail-sg/envpool) and [Meta-World](https://github.com/Farama-Foundation/Metaworld) · ten native manipulation simulations.
- [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/) · Heuristic Learning methodology.

## Method and scope

The policy receives public native RGB frames, the task name, and its own command history. Color segmentation, camera calibration, physical geometry, and task-specific motion priors are explicit. Development feedback is used to edit executable rules, following the Heuristic Learning approach. Ground-truth state, rewards, success signals, seed values and the simulator handle stay outside the running actor.

Ten selected manipulation tasks are a comparable challenging subset, not the official MT10 set or an overall difficulty ranking. Published learned benchmark results using other MetaWorld releases, camera resolutions and 200-step horizons are historical context only and not a controlled head-to-head. This is simulation evidence, not a claim about real robots or unseen camera setups.
