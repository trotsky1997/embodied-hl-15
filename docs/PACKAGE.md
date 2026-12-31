# Package and reproducibility

## Install

The project is MIT-licensed original software. Third-party simulators and external MyJEPA remain separate dependencies. The base installed CLI is stdlib-only; the simulator extra and pinned requirements are optional.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-envpool-lock.txt
.venv/bin/python -m pip install --no-deps -e .
.venv/bin/embodied-hl verify
.venv/bin/embodied-hl list
```

For a wheel: `python -m pip install build`, `python -m build --wheel`, and `python -m pip install --no-deps dist/*.whl`. The console command works from any directory. The wheel includes all frozen Python policy/evaluator sources, simulator dependency lock, ability to materialize archived execution inputs, and machine-verifiable numeric evidence. It excludes the large presentation videos, locally generated runs, virtual environments and the excluded upstream source/assets.

Simulation requires a supported EnvPool build and renderer. The exact lock was tested on Apple Silicon / CPython 3.13.15 with EnvPool 1.4.0. Linux needs its own supported wheel and headless renderer. The offline verification does not need MuJoCo, EnvPool, GPU, credentials or a network. Separate terminal-study verification checks 1,000 actual paired full500 episodes and frozen source/visual diagnostic data.

## Commands

The latest default actor is the verified scoped overlay (99.88%; earlier 99.68% cohort preserved as an independent archive). Only two task modules and a dispatch mapping are added; all common policy files are reconstructed from immutable existing sources with exact checksums.

Default workdir is `.embodied-hl/` in the shell's current directory. Change it with the global `--workdir` option **before** a subcommand. The CLI installs/copies its immutable frozen inputs to that directory and writes the evaluator outputs there, leaving the installed package untouched. It refuses to overwrite conflicting input files or adopt unrelated directories. Choose a fresh workspace for a different release.

| Command | Purpose |
|---|---|
| `embodied-hl verify` | Offline check of 15 tasks, frozen source hashes, 5,000 archival rows, 25,000 earlier quality/control rows, and 21,000 latest quality/control rows |
| `embodied-hl list` | Registry of all fifteen tasks |
| `embodied-hl eval --split dev --n 1 --workers 1 --tag smoke` | Latest published RGB heuristic; full 500 native steps per selected dev start |
| `embodied-hl eval --split test --workers 4 --tag quality-study` | Exact frozen quality cohort: 500 starts/task × ten tasks; no arbitrary task/split truncation |
| `embodied-hl baselines --method random --workers 4` | Matched standard uniform-random actions on the exact frozen test seeds |
| `embodied-hl baselines --method noop --workers 4` | Matched zero-action control on the exact frozen test seeds |
| `embodied-hl basketball-terminal --split dev --n 1 --tag terminal-smoke` | Separate optional terminal-synchronized physical Basketball drop, keeps main default unchanged |
| `embodied-hl basketball-reference --split test --tag ordinary-study` | Paired ordinary Basketball reference on separate fresh terminal cohort |
| `embodied-hl stream --workers 10` | Distinct archived persistent-renderer throughput protocol; not independent-start quality test |
| `embodied-hl original-overlay INPUT_POLICY.py NEW_OUTPUT.py` | Local-only exact-source reliability overlay generator; does not edit or redistribute upstream; see [local overlay](LOCAL_OVERLAY.md) |
| `embodied-hl original fetch` | Optional external pinned original MyJEPA download; separate licensed terms |
| `embodied-hl original check --python /path/to/venv/bin/python` | Check pinned original in a dedicated virtual environment |
| `embodied-hl original eval --split test --episodes-per-task 5000 --workers 4 --python /path/to/venv/bin/python` | Original five independent reproduction |

The compatibility CLI `python suite.py ...` remains available for the original archival benchmark release. To reproduce the internal frozen comparator data for the latest completed quality experiment, use `embodied-hl audit-reference initial --split test --tag test-v1-500 --workers 4` (all ten tasks) and `embodied-hl audit-reference previous --split test --tag test-v2-500 --workers 4` (two changed tasks; the eight unchanged actors are byte-identical). `embodied-hl archived-quality` evaluates the earlier independent-quality actor and `audit-reference quality|fast` its audit comparators. The earlier snapshots are referenced by verified hashes, not duplicated in the quality release. These are research audit comparators; the outward-facing results use same-protocol standard controls and absolute success counts.

## Directory layout

- `cli.py`: installable console command, workspace isolation, compatibility routing.
- `quality_latest/`: latest **completed** scoped policy overlay, genuine full-horizon evaluator, matched controls, manifests, unchanged-task parity and alias map.
- `quality_suite/`: earlier completed quality benchmark, source base for shared runtime and its independent audit cohort.
- `basketball_terminal_suite/`: optional physical terminal-release overlay, separate fresh paired 500-start protocol and read-only visual separation evaluator.
- `envpool_suite/`: explicitly frozen archival throughput and initial benchmark actors; exact existing benchmark scripts retained for reproducibility.
- `original/`: independent wrapper and platform-compatible launcher for the optional pinned external project, with no upstream code or assets bundled.
- `data/latest-quality-episodes/`: 21,000 actual latest independent-start full500 trials (three 5,000 heuristic/control cohorts, 5,000 initial audit-reference trials and 1,000 previous-actor changed-task audit trials). The 4,000 unchanged actor rows are not claimed as additional executions; 96/96 dev actor parity is stored separately.
- `data/original-quality/`: 50,000 actual fresh paired workcell numeric outcomes (25,000 reference and 25,000 refined RGB), published source digests and scorecard; modified external policy source is not bundled; optional local-only overlay generates its exact verified checksum from authorized pinned input.
- `data/quality-episodes/`: 25,000 earlier separate quality/control trials, retained as reproducible frozen archive.
- `data/episodes/`: earlier 5,000 archival independent-start rows, kept separately.
- `data/latest-quality-external.*`: machine-readable latest outward-facing result table; `data/quality-external.*` preserves the earlier independent scorecard.
- `tools/verify_latest.py`, `tools/verify_quality.py`, `tools/verify.py`, `tests/`: immutable policy/evidence checks, task registry, packaging and safe workspace tests.
- `media/`: actual locally rendered locally generated simulation showcase and measured optimization-history videos, plus earlier original schematics archived separately.
- `docs/` and `licenses/`: methodology, original dependency setup, attribution and third-party notices.

The independent audit of the completed frozen evaluator reports 20/20 offline RGB-only replays, identical action digests and camera exposures with no simulator imports. Black RGB interventions alter every trajectory. The 25,000 earlier and 21,000 latest numeric records are actual simulated trials, not predictions. Latest scoped independent source/RGB tape replay also reproduced all 20 trajectories exactly; eight unchanged actors reproduce 96/96 full-horizon dev action/metric rows. Unverified ongoing work is excluded.

## Dependency provenance and safety

The pinned simulation lock intentionally records the exact measured environment. GitHub currently flags [GHSA-rr9w-vmjp-9cg9 (CVE-2026-137940)](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9), a medium-severity Pillow ImageMath issue, in both requirement files and the simulation extra (one advisory, duplicated manifests). The advisory currently lists no first patched release. The benchmark code does not directly call ImageMath and consumes controlled local simulator RGB; do not expose this environment as an arbitrary untrusted image/expression processing service. When an upstream patched release exists, validate it in a separate environment with full source/score and RGB/action parity checks before proposing a new lock. Do not overwrite this experimental provenance.
