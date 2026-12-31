# What the native success signal checks

All entries are evaluated by EnvPool after the policy has committed its action. No positions, distances, labels, rewards or success signals flow into the policy. Evaluate the official flag exactly, rather than adding bespoke stricter tests or estimating success from the screenshot. Lengths are simulator metres. “Target” and “object” denote each task's native sites/objects.

| Task | Native predicate or interpretation |
|---|---|
| Assembly | Nut centre within 0.02 of target in the horizontal plane and below target height. |
| Disassemble | Object height exceeds target height; it is unnecessary to hold it there for official any-step success. |
| Basketball | Distance to hoop target at z=0.30, vertical error weighted ×2, at most 0.08. This is entry into a target region, not a separate test of crossing the hoop from above. |
| BinPicking | Block-to-target 3D distance ≤0.05. |
| BoxClose | Lid-object-to-target distance <0.08. |
| PegInsertSide | Peg-head-to-target distance ≤0.07 after doubling lateral y and vertical z error. Doesn't separately require a specified insertion depth or continued contact. |
| StickPush | The stick meets the environment's grasp condition at the same step as container-to-target distance ≤0.12. |
| StickPull | Stick tip meets the native handle insertion geometry and handle-to-target distance ≤0.12 at the same step. An episode can satisfy this before the dense reward reaches 10. |
| PickPlaceWall | Object-to-target distance ≤0.07. The task has a physical wall; the success flag does not separately require a particular path. |
| ShelfPlace | Object-to-target distance ≤0.07; dense reward has separate shelf-entry shaping. |

Sources: [exact native scoring implementation](https://github.com/sail-sg/envpool/blob/3baecd0ce50c0e9b1664b4a9e291ed0c8e68dd74/envpool/mujoco/metaworld/metaworld_env.h#L1650-L2644) and [task constants](https://github.com/sail-sg/envpool/blob/3baecd0ce50c0e9b1664b4a9e291ed0c8e68dd74/envpool/mujoco/metaworld/tasks.h).
