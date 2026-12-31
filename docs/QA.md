# Release checks

- The EnvPool dependency lock was installed into a freshly created CPython 3.13 virtual environment.
- From that environment, a one-development-start-per-task full-horizon smoke ran all ten tasks (5,000 native steps; 9/10 any success). One negative trial is retained. A separate one-episode streaming command completed all 500 steps.
- The adapter fetched a clean MyJEPA checkout at the pinned commit. With its own MuJoCo environment, the external native checks and one test episode for each of the five tasks completed successfully, without tracked source modifications. This smoke is distinct from the 25,000-episode reproduction.
- Standard library tests verify the 15-task registry, frozen source digests, aggregate evidence, exact vision parity, and absence of upstream original-source/model media.
- Figures are original schematics and data charts. They contain no simulated video/audio from the external repository. Run `python tools/plot_sustained.py` to regenerate the throughput SVG.

## Installable quality package

- Six stdlib tests pass; the wheel builds to a platform-independent Python wheel, independently installed in a clean CPython 3.13 virtual environment outside the repository.
- Installed CLI lists all fifteen tasks and verifies the prior 5,000 archival episode rows plus 25,000 complete quality/comparator/control rows. Every published runtime digest, fresh-start seed list and external scorecard count is checked.
- Actual quality-controller wheel smoke: two runs of one fresh development start per MetaWorld task, all native 500 steps, 10/10 any success and 9/10 terminal each, no errors. This is a smoke check, not a substitute for the 5,000-episode heldout quality result.
- Actual installed persistent-stream smoke: Assembly, one root, one reset, full 500 steps, success and final success. No speed claim from smoke timing.
- Workspace materialization is idempotent and prevents overwriting modified or unrelated inputs; frozen archive aliases are verified byte-for-byte.
- The GitHub README's actual 15-task simulator presentation is generated from our own local reproduction, not a copy of a supplied upstream video. The history animation uses logged measurements; the manifest in media/PROVENANCE.json records sizes and SHA-256 digests.

## Latest scoped quality overlay

- The package now passes seven stdlib tests and offline verification of 5,000 archival, 25,000 earlier quality, and 21,000 latest actual full-horizon trial records; earlier archive data are not overwritten.
- Overlay contains only four files: two physical control modules, one RGB stereo tip-geometry helper, and the dispatch map. Shared sources and both archived actor aliases reconstruct their exact frozen digests. Eight unchanged tasks match 96/96 independent development action/metric rows byte-for-byte.
- Latest complete independent quality cohort: 4,994/5,000 official any-step success, 4,488/5,000 terminal; exact matched random 1/5,000 and zero action 0/5,000. No policy errors. Actual prior comparison runs for the two modified tasks contain 1,000 episodes; the other 4,000 identical actor rows are shared only for paired audit accounting.
- Independent read-only QA verified the installed wheel's 146 entries, source/data digests, latest overlay reconstruction, package evidence and absence of bundled upstream or generated workspace files.
- New installed default smoke on both changed tasks (Basketball and StickPull), each full native 500 steps: 2/2 any, 1/2 terminal, no errors. This was deliberately one low-priority worker and not a timing claim.

## Optional Basketball terminal mode

- Separate freshly preregistered paired 500-start evaluation: 1,000 actual full native 500-step episodes. Ordinary controller 500/500 any, 0 terminal; optional timed physical drop 500/500 any, 500 terminal, open jaw and observable RGB separation proxy on all, zero errors. No full-suite metric changed.
- Independently verified all runtime/evaluator/source hashes, new test-seed isolation, release action and successful-step traces. The option waits before grasping at the open home jaw and executes a real release followed by gripper retreat. Terminal observed open-success streak 4–5 steps; no claim beyond the episode or durable support.
- The actual short demo replays the first preregistered test seed (not selected for success), with exact matching official action SHA-256, release action 489 and success steps 497–500. The verifier connects the demo provenance to its actual paired raw record.
- Installed wheel optional terminal CLI smoke: one fresh development start, full 500 steps, any success/final/open-jaw/visual separation all true, zero errors. Default full-suite CLI and its 99.88% score remain unchanged.

## Five-workcell latest independent quality evidence

- All 50,000 numeric paired local evaluation rows checked offline: pinned reference 24,985/25,000 and local heuristic 25,000/25,000, same task/seed identities, 15 corrected and zero regressions. Original simulator/non-policy source and compiled binary hash sets equal; source snapshots frozen before tests. Zero observed failures is a finite-sample result.
- The independently authored local-only source-generation helper verifies input and output hashes; reproduces the measured policy byte-for-byte from the pinned authorized external file; refuses any other input and refuses to overwrite output. Representative actual strict-backend development replays 5/5 yielded exact action and complete result parity. The helper alone does not recreate that native backend, and does not distribute the generated external derivative.
- The repo's own portable CLI reconstructed the candidate from the local pinned file to a new QA output path, whose SHA-256 exactly matched the frozen candidate. No external checkout edits or vendored source.
