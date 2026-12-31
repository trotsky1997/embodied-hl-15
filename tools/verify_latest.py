"""Validate latest scoped quality overlay, actual independent-start controls and shared actor scope."""
from pathlib import Path
import csv
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "quality_latest"
DATA = ROOT / "data"

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def hashes(p: Path) -> dict[str, str]:
    return {f.name: sha(f) for f in sorted(p.iterdir()) if f.is_file() and f.suffix in {".py", ".json"}}

def read_rows(p: Path):
    with gzip.open(p, "rt", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def main() -> None:
    freeze = json.loads((Q / "FROZEN.json").read_text())
    protocol = json.loads((Q / "PREREGISTERED.json").read_text())
    assert sha(Q / "PREREGISTERED.json") == freeze["prereg"]
    for name, digest in freeze["evaluator"].items():
        assert sha(Q / name) == digest, name
    aliases = json.loads((Q / "actor_aliases.json").read_text())
    assert hashes(ROOT / aliases["v1"]) == freeze["runtime"]["v1"]
    assert hashes(ROOT / aliases["v2"]) == freeze["runtime"]["v2"]
    composed = hashes(ROOT / aliases["v3_base"]) | hashes(ROOT / aliases["v3_overlay"])
    assert composed == freeze["runtime"]["v3"]
    assert set(hashes(ROOT / aliases["v3_overlay"])) == {"enabled_overrides.json", "quality_basket_clearance.py", "quality_stick_final.py", "tip_geometry.py"}
    tasks, seeds, changed = protocol["tasks"], protocol["test"], protocol["changed_tasks"]
    assert len(tasks) == 10 and len(seeds) == len(set(seeds)) == 500 and set(changed) == {"Basketball", "StickPull"}
    assert not set(seeds) & set(protocol["dev"])
    previous = json.loads((ROOT / "quality_suite/PREREGISTERED.json").read_text())
    assert not set(seeds) & (set(previous["dev"]) | set(previous["test"]))
    evidence = json.loads((Q / "EVIDENCE.json").read_text())
    outcomes = {}
    for label, entry in evidence["official"].items():
        path = DATA / "latest-quality-episodes" / f"{label}.csv.gz"
        assert sha(path) == entry["sha256"]
        rows = read_rows(path)
        scope = changed if label == "audit-reference-previous-changed-only" else tasks
        assert {(r["task"], r["seed"]) for r in rows} == {(t, str(s)) for t in scope for s in seeds}
        assert len(rows) == len(scope)*500 == entry["rows"]
        assert all(int(r["steps"]) == 500 and len(r["actions_sha256"]) == 64 for r in rows)
        assert all((r["any"] == "True") == bool(r["first"]) and (r["last"] != "True" or r["any"] == "True") for r in rows)
        assert sum(r["any"] == "True" for r in rows) == entry["success"]
        assert sum(r["last"] == "True" for r in rows) == entry["final"]
        m = entry["manifest"]
        assert m["tasks"] == scope and m["seeds"] == seeds and m["prereg"] == freeze["prereg"] and m["split"] == "test" and m["mode"] == "full500"
        if m.get("runtime"):
            assert m["hashes"] == freeze["runtime"][m["runtime"]]
        else:
            assert m["script_sha"] == sha(Q / "standard_baselines.py")
        outcomes[label] = rows
    assert sum(len(r) for r in outcomes.values()) == 21000
    assert evidence["official"]["heuristic"]["success"] == 4994
    assert evidence["official"]["heuristic"]["final"] == 4488
    assert evidence["official"]["audit-reference-initial"]["success"] == 4917
    parity = {}
    for label, entry in evidence["unchanged_dev"].items():
        path = DATA / "latest-quality-episodes" / f"{label}.csv.gz"
        assert sha(path) == entry["sha256"]
        rows = read_rows(path)
        assert len(rows) == 96
        parity[label] = rows
    assert parity["unchanged-previous-dev"] == parity["unchanged-heuristic-dev"]
    assert json.loads((Q / "unchanged-parity.json").read_text())["exact"]
    result = json.loads((DATA / "latest-quality-external.json").read_text())["results"]
    for label, method in [("heuristic", "RGB Heuristic"), ("uniform-random", "Uniform random"), ("zero-action", "Zero action")]:
        rows = outcomes[label]
        for t in [*tasks, "ALL"]:
            rr = rows if t == "ALL" else [r for r in rows if r["task"] == t]
            s = result[method][t]
            assert s["n"] == len(rr) and s["success"] == sum(r["any"] == "True" for r in rr)
            assert s["final"] == sum(r["last"] == "True" for r in rr)
    print(f"PASS: latest scoped overlay, 21,000 actual full native episodes, 96/96 unchanged dev actor parity; 4,994/5,000 heuristic, {evidence['official']['uniform-random']['success']}/5,000 uniform random, {evidence['official']['zero-action']['success']}/5,000 zero action.")

if __name__ == "__main__":
    main()
