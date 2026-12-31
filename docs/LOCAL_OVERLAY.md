# Local RGB reliability policy overlay

This tool contains new author-written logic and deterministic source-location/AST transformations; it contains no vendored upstream policy, original file or surrounding code from the upstream project. It derives original arithmetic and source pieces only from a user-provided exact local file. Input and output SHA-256 are verified before writing. It refuses existing output paths and does not edit the input checkout.

Pinned upstream: https://github.com/HaochenZhao/myjepa at commit e95d4ab2b841a7b1eec80c48d42be0c1657407fc. The original input `rgb/policy.py` SHA256 must be eac70d855c96e0fdb0126d4ca84841c74f158287ad896e0e31900e9ffad78f33. An exact previously optimized local snapshot of the policy is also accepted (SHA256 e118e4e06841f7efc2e504a612e23e2122dfed8efd58830e7fb2407eb0b1638e). Any other source hash fails closed. A true upstream checkout must also be at the pinned git commit. The expected generated SHA256 is 60b97ac1739194446c842f384bda7ed696ac3a90c08a1df87618840ca38e62f1.

Example, using a separately authorized local checkout:

```sh
python3 build_local_rgb_overlay.py /path/to/myjepa/rgb/policy.py /path/to/isolated-running-copy/rgb/generated-policy.py
```

This generates a new standalone file only; to use it for an experiment, select it as the RGB policy in the user's own isolated working copy, preserving the original. The upstream project is not relicensed by this helper and any generated derivative stays local unless independently authorized. The helper alone does not install/reconstruct the optimized native simulator backend; the full reported 25,000-case paired experiment used both identical frozen native backend copies, not a fresh unmodified upstream simulator. Do not represent the optional overlay as a turnkey replacement of the complete frozen experiment.

Verification: generated source from the exact upstream checkout was byte-for-byte identical to the preregistered successful candidate policy. Both accepted input variants produce this same output. Unknown source rejected. Generated policy was actually run in an isolated copy of the strict benchmark backend, replaying the first development case per task, and all 5/5 full result dictionaries (including actions hash) matched the frozen candidate's development run exactly. No held-out evaluation repeated. The public method/result note can describe the separate source composition and protocol. The locally stored frozen technical package and raw benchmark records remain untouched.
