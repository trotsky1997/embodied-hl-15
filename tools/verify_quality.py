"""Offline verification of frozen quality policy and 25k actual full-horizon evidence rows."""
from pathlib import Path
import csv
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "quality_suite"
DATA = ROOT / "data"

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def hashes(p: Path) -> dict[str, str]:
    return {f.name: sha(f) for f in sorted(p.iterdir()) if f.is_file() and f.suffix in {".py", ".json"}}

def main() -> None:
    freeze = json.loads((Q / "FROZEN.json").read_text())
    assert sha(Q / "PREREGISTERED.json") == freeze["prereg"]
    for name, digest in freeze["evaluator"].items():
        assert sha(Q / name) == digest, name
    aliases = json.loads((Q / "actor_aliases.json").read_text())
    for actor, expected in freeze["runtime"].items():
        base = ROOT / aliases[actor] if actor in aliases else Q / "runtimes" / actor
        assert hashes(base) == expected, actor

    protocol = json.loads((Q / "PREREGISTERED.json").read_text())
    tasks, seeds = protocol["tasks"], protocol["test"]
    assert len(tasks) == 10 and len(seeds) == len(set(seeds)) == 500
    assert not set(seeds) & set(protocol["dev"])
    keys = {(task, str(seed)) for task in tasks for seed in seeds}
    evidence = json.loads((Q / "EVIDENCE.json").read_text())
    outcomes = {}
    for label, entry in evidence.items():
        path = DATA / "quality-episodes" / f"{label}.csv.gz"
        assert sha(path) == entry["sha256"]
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == entry["rows"] == 5000
        assert {(r["task"], r["seed"]) for r in rows} == keys
        assert len({(r["task"], r["seed"]) for r in rows}) == len(rows)
        assert all(int(r["steps"]) == 500 and len(r["actions_sha256"]) == 64 for r in rows)
        assert all((r["any"] == "True") == bool(r["first"]) and (r["last"] != "True" or r["any"] == "True") for r in rows)
        assert sum(r["any"] == "True" for r in rows) == entry["success"]
        assert sum(r["last"] == "True" for r in rows) == entry["final"]
        assert entry["manifest"]["tasks"] == tasks and entry["manifest"]["seeds"] == seeds
        assert entry["manifest"]["prereg"] == freeze["prereg"]
        actor = entry["manifest"].get("runtime")
        if actor is not None:
            assert entry["manifest"]["hashes"] == freeze["runtime"][actor]
        outcomes[label] = rows
    assert evidence["heuristic"]["success"] == 4984 and evidence["heuristic"]["final"] == 4491
    assert evidence["uniform-random"]["success"] == 1 and evidence["zero-action"]["success"] == 0
    score = json.loads((DATA / "quality-external.json").read_text())["results"]
    for label, method in [("heuristic", "RGB Heuristic"), ("uniform-random", "Uniform random"), ("zero-action", "Zero action")]:
        rows = outcomes[label]
        for task in [*tasks, "ALL"]:
            rr = rows if task == "ALL" else [r for r in rows if r["task"] == task]
            s = score[method][task]
            assert s["n"] == len(rr) and s["success"] == sum(r["any"] == "True" for r in rr)
            assert s["final"] == sum(r["last"] == "True" for r in rr)
            assert s["success_by_200"] == sum(bool(r["first"]) and int(r["first"]) <= 200 for r in rr)
    print("PASS: frozen quality policy, 25,000 paired full-horizon evidence rows, 4,984/5,000 heuristic success, 1/5,000 uniform random, 0/5,000 zero action.")

if __name__ == "__main__":
    main()
