# The upstream five-task benchmark

The five tasks are [HaochenZhao/myjepa](https://github.com/HaochenZhao/myjepa)'s **JEPA letters, cube turn, upright marker, earbuds, and push recovery**. The shared upstream actor and original success checks are unchanged. The reproduction obtained 4,995 / 5,000, 5,000 / 5,000, 4,999 / 5,000, 4,999 / 5,000, and 4,987 / 5,000, respectively. Identical aggregate counts do not imply byte-identical cross-platform trajectories.

The original project is **fetched only when requested**. The wrapper checks the fixed git commit and refuses tracked source edits. Clone its official repository into the ignored external directory or use --checkout PATH for an existing clean pinned clone.

    python3 suite.py original fetch
    python3 -m venv .venv-original
    .venv-original/bin/python -m pip install -r external/myjepa/requirements.txt

On macOS the upstream native sensor needs Apple Command Line Tools and Homebrew libomp. If unavailable, install these prerequisites separately. Our adapter compiles the unchanged external sensor locally and uses a child-only temporary-file shim for a Linux anonymous-fd XML round-trip. It never modifies the checked-out Python or C++ source. On Linux the upstream native environment is used directly; follow its own installation notes.

    .venv-original/bin/python suite.py original check
    .venv-original/bin/python suite.py original eval --split test --episodes-per-task 1 --workers 1

For the complete sampled reproduction, use the original split sizes and integer roots:

    .venv-original/bin/python suite.py original eval --split train --episodes-per-task 500 --workers 8 --root-seed 56582460085020793756343579758426985143
    .venv-original/bin/python suite.py original eval --split test --episodes-per-task 5000 --workers 8 --root-seed 164517766511145820009721750730625900042

Results are saved by the upstream evaluator under its own checkout. To audit, supply the two output directories (paths relative to that checkout or absolute):

    .venv-original/bin/python suite.py original audit --train-run runs/TRAIN-DIR --test-run runs/TEST-DIR

The original code, upstream patches, media, MuJoCo assets and per-episode original trace data are deliberately excluded. We provide original adapter code and independently measured aggregate counts. See [attribution](../THIRD_PARTY.md).
