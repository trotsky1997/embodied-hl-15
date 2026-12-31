# Optional Basketball terminal-synchronized physical delivery

This is a separate task-specific control objective, not a replacement for the full-suite RGB heuristic. It uses 500 new independent paired starts, the same native 500 actual control steps, physics and official success flag. No data from this cohort went into development.

| On the same 500 starts | Any-step goal | Final-step goal | Final-step open jaw | RGB separation proxy at terminal |
|---|---:|---:|---:|---:|
| Ordinary RGB delivery | 500/500 | 0/500 | 0/500 | 0/500 |
| Terminal-synchronized gravity release | **500/500** | **500/500** | **500/500** | **500/500** |

In this finite cohort the terminal success estimate is 100%; Wilson 95% interval 99.24–100%. This is not a guarantee for arbitrary starts. [Independent audit](../data/basketball-terminal/independent-audit.json).

## What is actually happening

The visible ball and hoop determine a bounded motion plan. The gripper waits at home while open and the ball rests on the table. A second RGB observation updates the path; a normal physical grasp is followed by low-height withdrawal if necessary, lifting, approach above the rim, and **open-jaw release on action 489**. The gripper then rises away while gravity carries the unsupported ball through the hoop. No hidden pose, true goal, reward, score or seed enters the actor. No alteration to the physics, success test, time limit or attachment is permitted. The ball is not held or artificially latched inside the goal.

The terminal objective is explicitly **timing-dependent**. In this experiment 493/500 episodes had four consecutive official open-jaw goal-success steps through the last step, and seven had five. The ball cannot be inferred to remain supported after the 500-step horizon. In an earlier-released development diagnostic, the corresponding physical goal intersection lasted 6–7 observed steps before ending. This study measures valid ungrasped delivery aligned to the requested final-step metric, not lasting stability in a bottomless hoop.

## Visual evidence and reproducibility

The evaluator captures public side RGB just before opening the jaw and at step 500, separately from the actor's own two RGB observations. The painted orange ball and cyan finger projected centroid gap increases 17.69–21.51 pixels (median 19.52), with all 500 meeting the declared ≥8px separation proxy and open-jaw terminal metric. Projected RGB separation is observable evidence, not a contact sensor or a ground-truth grasp measurement. Ten independently replayed development examples confirm the physical ball path, open gripper departure, and exact action bytes. No policy saw these extra evaluator observations.

Run a development smoke or the exact paired frozen test in the optional command:

```sh
embodied-hl basketball-terminal --split dev --n 1 --tag terminal-smoke
embodied-hl basketball-terminal --split test --tag terminal-study
embodied-hl basketball-reference --split test --tag ordinary-study
embodied-hl verify
```

- [Machine-readable results](../data/basketball-terminal/scorecard.json)
- [All actual paired episode records](../data/basketball-terminal/)
- [Frozen experiment and source](../basketball_terminal_suite/)

The 99.88% full ten-task benchmark remains independently reported under the default controller (Basketball 500/500 any-step and 0/500 final). This optional study uses separate fresh seeds and a different terminal-specific objective; do not pool it into the main full-suite table.
