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
