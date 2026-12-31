# RGB-only embodied heuristic learning | MetaWorld
    
**99.68% success on 5,000 previously unused episodes.** Uniform random 0.02%; zero action 0.00%. Full native horizon, exact same independent starts for all three.
    
The policy receives only public 384×384 RGB images, the task name and its own commands. It uses calibrated physical geometry, task-specific heuristics, and feedback from development evaluations to edit code; no runtime model, demonstrations, rewards, hidden environment state, or gradient updates. Independent heldout start seeds were registered before tuning. This is ten selected challenging manipulation tasks, not the official MT10 set or globally hardest EnvPool tasks.
    
| Task | RGB Heuristic | Uniform random | Zero action | Final-step success | Median first success (steps) |
|---|---:|---:|---:|---:|---:|
| Assembly | 500/500 | 1/500 | 0/500 | 500/500 | 313.0 |
| Disassemble | 500/500 | 0/500 | 0/500 | 500/500 | 207.0 |
| Basketball | 491/500 | 0/500 | 0/500 | 0/500 | 197 |
| BinPicking | 500/500 | 0/500 | 0/500 | 500/500 | 344.0 |
| BoxClose | 500/500 | 0/500 | 0/500 | 500/500 | 287.0 |
| PegInsertSide | 500/500 | 0/500 | 0/500 | 500/500 | 137.0 |
| StickPush | 500/500 | 0/500 | 0/500 | 500/500 | 340.0 |
| StickPull | 493/500 | 0/500 | 0/500 | 491/500 | 284 |
| PickPlaceWall | 500/500 | 0/500 | 0/500 | 500/500 | 306.0 |
| ShelfPlace | 500/500 | 0/500 | 0/500 | 500/500 | 237.0 |
| **All** | **4,984/5,000** | **1/5,000** | **0/5,000** | **4491/5000** | **285.0** |
    
## Evaluation and limits
    
- EnvPool 1.4.0 / MetaWorld v3.1.2, native 500-step horizon, 500 new independent starts per task. Official success at **any** step is primary; final success and first-success step are separate. 858 of 5000 solved by step 200. Both standard controls use exactly the same seed and scoring protocol.
- Historical pixel-agent scores for this ten-task subset, **not controlled comparisons**: DreamerV3 17.3%, DrQ-v2 48.0% (1M samples), NCRL 61.2% (150k samples plus offline pretraining). [Zhao et al., ICLR 2026, tables 3–4](https://arxiv.org/pdf/2502.19544#page=28). Their MetaWorld V2, 64×64 corner camera, 200-step design and reset/actions differ. These numbers do not establish superiority over neural policies on this experiment.
- Basketball success is scored during the valid ball delivery; the hoop has no bottom support, so final success after drop-through can differ. StickPull must keep the stick physically inserted and move the vessel toward the marked target; some high-x target positions approach the native slide rail and strict 3D tolerance. No forcing joint constraints or relaxing success thresholds.
- Success is a bounded proportion, and 0% baseline has no defined multiplicative ratio. Report absolute task success and task-specific physical outcomes; no artificial ratio against zero.
