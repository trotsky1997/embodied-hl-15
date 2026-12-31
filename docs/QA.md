# Release checks

- The EnvPool dependency lock was installed into a freshly created CPython 3.13 virtual environment.
- From that environment, a one-development-start-per-task full-horizon smoke ran all ten tasks (5,000 native steps; 9/10 any success). One negative trial is retained. A separate one-episode streaming command completed all 500 steps.
- The adapter fetched a clean MyJEPA checkout at the pinned commit. With its own MuJoCo environment, the external native checks and one test episode for each of the five tasks completed successfully, without tracked source modifications. This smoke is distinct from the 25,000-episode reproduction.
- Standard library tests verify the 15-task registry, frozen source digests, aggregate evidence, exact vision parity, and absence of upstream original-source/model media.
- Figures are original schematics and data charts. They contain no simulated video/audio from the external repository. Run `python tools/plot_sustained.py` to regenerate the throughput SVG.
