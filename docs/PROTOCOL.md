# Experimental protocol and reproducibility

## Suite design

The external family uses MyJEPA's five original marked workcell tasks, scores, and test distribution. Its counts are reported separately. The second family selects ten demanding **MetaWorld-v3 Sawyer manipulation** tasks with the same action interface and native renderer. Selection spans ring alignment and constrained extraction (Assembly, Disassemble), elevated target or near-wall pickup (Basketball, BinPicking), lid alignment (BoxClose), precise side insertion (PegInsertSide), tool-mediated contact (StickPush, StickPull), and occluded or height-sensitive transport (PickPlaceWall, ShelfPlace). This makes comparisons interpretable. It is not a universal difficulty ranking across all EnvPool environments. See the [native score definitions](SCORECARD.md).

The EnvPool observation boundary is RGB camera frames, static task name and previous actions/step count. No hidden state, seeds, rewards, success, labels, depth or demonstrations are sent into the actor. The visual components are computed from RGB. The fixed camera calibration, colors, object geometry and task-specific movement plans are known priors. The controller is not a generalist robot. The evaluator alone reads native scoring information, and may hash a reset observation to check data routing. The independent 120-episode V1 development replay used 189 actual actor input frames: all 60,000 action steps reproduced without the simulator; replacing images with black changed actions or camera calls on every episode.

## Original extension: 12 development and 50 independent held-out seeds

The executable baseline was revised in response to **development-only** failures: raised homing before tool access, improved hole location, added camera geometry for the wall, changed contact paths and constrained bin grasps. Initial 84/120 → frozen 120/120. [Preselected seeds](../envpool_suite/v1_benchmark/tasks.py). All four evaluated methods used all 50 paired seeds per task and 500 native control steps per episode, even after success. Monte Carlo random controls use independent 4D uniform actions; zeros and initial rules are comparison controls, not trained learning baselines.

    cd envpool_suite/v1_benchmark
    ../../.venv/bin/python run.py test --tag fresh-hl --mode hl
    ../../.venv/bin/python run.py test --tag fresh-random --mode random
    ../../.venv/bin/python run.py test --tag fresh-noop --mode noop
    cd ../v0
    ../../.venv/bin/python run.py test --tag fresh-initial --mode hl

The main outcome (V1: 492/500, initial: 370/500) was any native success within 500 steps. Paired improvement +24.4 percentage points; descriptive 95% seed-block bootstrap interval +22.6 to +26.2 pp. V1 final-step success 429/500; by step 200, 1/500. Basketball's 50/50 any-success and 0/50 final-success show why the distinction matters.

## Optimization: new 24 development and 100 test seeds per task

The independent-seeding protocol and new disjoint seed lists were set before tuning ([preregistration](../envpool_suite/PREREGISTERED.json)). Movement changes and a fallback for an unusually tilted box handle were tested on development data. The source files for V1, exact visual preprocessing, trajectory-only, and combined V2 were frozen before the paired 100-seed test. Development any success 233→236/240; last-step success 207→214/240.

    .venv/bin/python suite.py eval --split test --runtime v1 --workers 8 --mode full --tag paper-v1
    .venv/bin/python suite.py eval --split test --runtime candidate --workers 8 --mode full --tag paper-v2
    .venv/bin/python suite.py compare paper-v1 paper-v2 report-local/new-pair

Default full-horizon metrics are not replaced with an early-stop score. The full-horizon evaluator records first success, final success, return and an action digest. Runtime `vision` preserves 1,000/1,000 reference trajectories; `candidate` trades 11/1,000 anytime successes for a lower median first-success step. The per-task return is informative; no cross-task raw return statistic is claimed. The 95% intervals resample complete seed blocks across the ten specified tasks; they do not describe new task families or cameras.

## Throughput: independently paired persistent streams

An independent-start episode constructs its own simulator from its explicit seed. Persistent streams instead identify an episode by **(task, construction seed, reset index)**. EnvPool's reset(seed=...) ignores replacement seeds; the two protocols must not be interchanged. Warm/cold equivalence was checked with actual reset hashes, input camera hashes, action digests, returns and native success/first/final steps. 120 development episodes and subsequent within-policy checks over 320 stream starts agreed. Native per-slot routing is explicit. A pure vision variant's 320 stream traces also matched V1.

Ten tasks × four root seeds × eight consecutive resets = 320 full episodes (160,000 native steps) per configuration and repetition. Workers own private render contexts and native EnvPools, grouping two slots per task. Pilot worker counts 10/12/14/16 were tested; **10** was selected. Three subsequent randomized-order repetitions compare six configurations. All results count process startup, actor, render, physics and scoring. See [all repeated wall times](../data/throughput-raw-three-repeats.json). No 500-step result is compared to an early-stopped numerator.

    .venv/bin/python envpool_suite/evidence/batch/sustained_bench.py \
      --v1 envpool_suite/runtimes/v1 --v2 envpool_suite/runtimes/candidate \
      --prereg envpool_suite/PREREGISTERED.json --roots 4 --resets 8 --slots 2 \
      --pilot 10 12 14 16 --rep 3 --out artifacts/sustained-rerun.json

Create the output directory first (`mkdir -p artifacts`). The short form `python suite.py stream` runs only the fast configuration, not the entire comparison. The unchanged V1 warm-10 actor reached 57.06 successful episodes/s versus 4.83 for cold serial. The combined candidate reached 58.19 successful episodes/s, at a small cost to success. These are system throughput measurements on one Apple M5 Pro host, not a portable 10× guarantee or single-robot latency speedup. The exact-vision microbenchmark is a separate optimization and is not multiplied into a throughput claim.

## Evidence and platform boundaries

- [5,000 compressed numeric EnvPool episode rows](../data/episodes/) cover four 500-episode methods plus three 1,000-episode methods. Rows include any/final success, first-success step, return and action SHA-256, not embedded footage.
- `python suite.py verify` checks frozen actor hashes and re-derives the headline results using only the Python standard library.
- CPU physics and policy; native 384×384 RGB; CGL/Metal rendering on the tested Mac. Assets and camera drivers may differ elsewhere.
- No benchmark modification, lower-resolution substitution or native warmup patch is enabled. Lower-resolution images changed actions. Experimental changes to graphics startup were kept out of the reported production path.
- Upstream reference videos, meshes, full source, externally authored datasets and raw original-five traces are not included. See [third-party boundaries](../THIRD_PARTY.md).
