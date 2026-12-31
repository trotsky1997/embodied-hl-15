# Embodied HL 15

**Fifteen simulated manipulation tasks, controlled from RGB by executable Python rules.** A reproduction of [MyJEPA](https://github.com/HaochenZhao/myjepa) sits beside a new ten-task [EnvPool](https://github.com/sail-sg/envpool) extension. The actor runs without neural networks, training demonstrations, gradient descent, or runtime LLM calls.

[中文](README.zh-CN.md) · [Run the suite](#run-the-suite) · [Results](#what-reproduced) · [Protocol](docs/PROTOCOL.md) · [Data](data/) · [Attribution](THIRD_PARTY.md)

![Animated original schematic of the five MyJEPA tasks and ten MetaWorld-v3 tasks, with measured success counts](media/results.gif)

*Original schematics, not simulator footage. [Static, full-size scoreboard](media/results.png) · [The upstream author's MyJEPA demonstration](https://github.com/HaochenZhao/myjepa#myjepa).*

## What reproduced

| Experiment | Result | What was tested |
|---|---:|---|
| MyJEPA: five original workcell tasks | **24,980 / 25,000 (99.92%)** | Frozen upstream actor; 5,000 test episodes per task. All five success counts match the author's report. |
| EnvPool: ten MetaWorld-v3 tasks | **492 / 500 (98.4%)** | First optimized ruleset (V1); 50 held-out seeds per task; native success at least once in 500 steps. |
| Throughput with unchanged V1 actions | **4.83 → 57.06 successful episodes/s (11.82×)** | Same 320 stream starts, full 500 steps, cold serial versus warm 10-worker scheduling; three repetitions. |

These are **different measurements**. The two task families have distinct success definitions and trial counts. There is no pooled “15-task success rate.” The throughput result is system-level parallel evaluation, not an 11.82× improvement in a single robot's reaction time.

### Speed without changing the robot

![Successful episodes per second for the original cold serial configuration, matched workers, and two optimized actor options](media/throughput.svg)

The default keeps the original V1 policy. Splitting seed streams across workers and keeping render contexts alive raises throughput without changing the actions, camera frames, scores or first-success steps on the paired 320-episode stream test.

| Full-horizon configuration | Any success / 320 | Successful episodes/s |
|---|---:|---:|
| V1 actor · cold serial | 286 | 4.83 |
| V1 actor · cold, 10 workers | 286 | 29.42 |
| **V1 actor · warm, 10 workers (default)** | **286** | **57.06** |
| Exact visual preprocessing · warm, 10 workers | 286 | 53.73 |
| Faster motion · warm, 10 workers | 281 | 58.19 |

The maximum was **12.05×** over cold serial. With both systems already warm and using ten workers, changing from V1 to faster motion improved successful throughput only **1.02×**. The scheduler accounts for most of the gain. [Animated performance panel](media/performance.gif) · [Replicate-level table](data/throughput-raw-three-repeats.json) · [Cold/stream comparisons](data/timing-cold-and-stream.csv).

### The faster motion policy has a measurable cost

A **new** paired test used 100 unseen starting seeds per task, separate from the 50-seed V1 reproduction.

| Same 1,000 starts | Original V1 | Faster motion |
|---|---:|---:|
| Reached the native goal within 500 steps | **979** | **968** |
| Still successful at the last step | 854 | 859 |
| Reached the goal within 200 steps | 0 | **447** |
| Median first-success step, successful episodes | 301 | **203** |

The faster controller reached goals in **32.6% fewer steps by the success-only median (301/203 = 1.48×)**, while overall anytime success fell 1.1 percentage points (paired seed-block bootstrap 95% interval: −1.8 to −0.5 pp). StickPull accounted for most of the drop: 85/100 → 76/100. The separate exact-vision branch retains V1 motion: **1,000/1,000 action digests and scores matched**. [Per-task results](data/v2-paired-heldout-100.csv) · [Exact-vision audit](data/vision-parity.json).

## Run the suite

Tested on Apple Silicon with CPython 3.13, EnvPool 1.4.0 and MetaWorld v3. On Linux use a supported EnvPool wheel and working headless rendering backend; cross-platform timing parity is unverified. No credentials, hosted model API, or API keys are required by the controllers.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-envpool-lock.txt

# Original V1 behavior, persistent renderer, complete 500-step episodes
.venv/bin/python suite.py stream

# A single-process smoke test: one development start on each of the ten tasks
.venv/bin/python suite.py eval --split dev --runtime candidate --n 1 --workers 1 --tag smoke

# Verify published evidence without a simulator or third-party packages
python3 suite.py verify
```

Choose `--runtime candidate` for shorter motion plans, `--runtime vision` for the exact visual optimization, or leave the default `v1` for unchanged actions. Stream jobs save manifests and per-episode rows under `envpool_suite/jobs/`. Use a new tag for a repeat. `python3 suite.py list` lists the 15 tasks without installing simulator packages.

**Original five:** [External setup and evaluation](docs/ORIGINAL.md). These use the pinned upstream source and a separate environment. The original MyJEPA code, model assets and videos are **not vendored** in this repository.

[Release checks](docs/QA.md) · [Native five-task setup](docs/ORIGINAL.md)

## What the actor sees

At runtime the policy gets the task instruction, requested native 384×384 RGB frames, and its own command history. Color components, fixed camera calibration and task-specific plans are explicit priors. Most tasks locate once before executing waypoints; wall targets use multiple views and StickPull re-observes the tool. Ground-truth state, rewards, success signals and test seeds stay outside the actor. The standalone evaluator may hash reset data solely to audit stream identity.

[Heuristic Learning](https://trinkle23897.github.io/beating-neural-nets/) meant changing executable rules after development failures. The first ten-task baseline achieved **84/120** development successes; geometry and contact revisions reached **120/120**, then were frozen before testing. On the original 500 held-out starts: initial rules 370/500, V1 492/500, random 0/500, no-op 0/500. [Selection and limitations](docs/PROTOCOL.md) · [Per-task scorecard](docs/SCORECARD.md) · [Compressed episode evidence](data/episodes/).

**Boundaries:** these ten are a demanding, comparable subset of the MetaWorld-v3 family, not a global ranking across EnvPool. The original V1 succeeds only **1/500 by step 200** on its first test set. Published learned agents using different cameras, horizons or benchmark revisions are not a controlled comparison. Physics and the policy run on CPU; the macOS EnvPool RGB renderer can use hardware-accelerated CGL/Metal. This is simulation evidence, not a hardware-robot result.
