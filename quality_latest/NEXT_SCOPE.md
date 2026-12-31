# Scoped next quality experiment

The completed prior experiment is preserved at the separate frozen release and its final external-only scorecard (official 4,984/5,000, uniform random 1/5,000, zero action 0/5,000). That cohort is now explicitly classified as historical development, not a new test.

The new preregistration uses 64 fresh development seeds plus the 688 previous development/test seeds, and 500 entirely new heldout seeds per task. Only Basketball and StickPull may change. The eight flawless tasks are byte-identical to the previous candidate; static transitive dependency check and full500 fresh development action/return parity are mandatory before freeze.

Basketball physical failure: ball lies directly under hoop, direct vertical lift can collide. Investigate secure grasp then low-height horizontal withdrawal before lifting and placing ball. Open gripper during release; no artificial hold for final success.

StickPull physical failure: most remaining target positions near high-x slide rail and 3D tolerance limit. Do not force physical constraints. One feasible miss involves shallow actual rod aperture insertion; use public multiview RGB to localize physical green rod tip and correct only bounded aperture-axis displacement with the gripper remaining safely left of vessel. No reward, scene state, true goal, success/termination, model, or seed passed to policy.

Primary outcome: original official any-step success on every full 500 native control steps. 500 paired starts x10 tasks. Strong historical comparator and new candidate evaluated across all 10 tasks; previous current actor separately evaluated on exactly two modified tasks. For eight other tasks, identical actor rows explicitly shared, not claimed as a separate simulation. Report all errors and failures. Compare absolute percentages, final success and policy action latency independently. Internal paired failure reduction is a research audit; user-facing tables use named external standard controls only. Stop when no dev-supported physically valid improvement remains.
