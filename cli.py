"""Portable entry point for frozen quality and evaluation-throughput benchmarks."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_WORKDIR = Path(".embodied-hl")
ACTOR_ALIASES = {"v1": "envpool_suite/runtimes/v1", "v2": "envpool_suite/runtimes/candidate"}
COMMANDS = {
    "eval": ("quality_latest", "fresh_batch.py"),
    "baselines": ("quality_latest", "standard_baselines.py"),
    "audit-reference": ("quality_latest", "fresh_batch.py"),
    "archived-quality": ("quality_suite", "fresh_batch.py"),
    "stream": ("envpool_suite", "run_fast.py"),
    "legacy-eval": ("envpool_suite", "engine.py"),
    "compare": ("envpool_suite", "paired_report.py"),
    "original": ("original", "adapter.py"),
    "original-overlay": ("original", "build_local_rgb_overlay.py"),
}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def files_under(root: Path):
    """Only source/config resources, never copy user caches or evaluation outputs."""
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_file() and all(part not in {"jobs", "runs", "external", "__pycache__"} for part in rel.parts) and path.suffix in {".py", ".json", ".txt", ".csv", ".md", ".sh"}:
            yield rel, path

def materialize_tree(source: Path, target: Path) -> None:
    """Copy immutable packaged inputs once. Protect modified or unrelated workspace files."""
    if not source.is_dir():
        raise RuntimeError(f"Missing packaged resources: {source.name}")
    target.mkdir(parents=True, exist_ok=True)
    marker = target / ".embodied-hl-inputs"
    expected = {str(rel): sha(path) for rel, path in files_under(source)}
    if marker.exists():
        recorded = json.loads(marker.read_text())
        if recorded != expected:
            raise RuntimeError(f"Workspace inputs belong to a different release: {target}. Choose a new --workdir.")
    elif any(target.iterdir()):
        raise RuntimeError(f"Refusing to adopt nonempty existing directory: {target}. Choose a new --workdir.")
    for rel, path in files_under(source):
        dst = target / rel
        if dst.exists():
            if not dst.is_file() or sha(dst) != expected[str(rel)]:
                raise RuntimeError(f"Modified or conflicting frozen input: {dst}. Choose a fresh --workdir.")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dst)
    if not marker.exists():
        marker.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n")

def materialize_quality(workdir: Path, include_audit_aliases: bool = False) -> Path:
    target = workdir / "quality_suite"
    materialize_tree(PACKAGE_ROOT / "quality_suite", target)
    if include_audit_aliases:
        for actor, rel in ACTOR_ALIASES.items():
            materialize_tree(PACKAGE_ROOT / rel, target / "runtimes" / actor)
    return target

def materialize_actor(sources: dict[str, Path], expected: dict[str, str], target: Path) -> None:
    """Build one exact frozen actor from immutable base files plus an explicit overlay."""
    if set(sources) != set(expected):
        raise RuntimeError("Incomplete frozen actor source manifest")
    target.mkdir(parents=True, exist_ok=True)
    marker = target / ".embodied-hl-inputs"
    if marker.exists():
        if json.loads(marker.read_text()) != expected:
            raise RuntimeError(f"Actor workspace belongs to another checkpoint: {target}")
    elif any(target.iterdir()):
        raise RuntimeError(f"Refusing to adopt nonempty actor directory: {target}")
    for name, source in sources.items():
        if sha(source) != expected[name]:
            raise RuntimeError(f"Frozen actor source hash mismatch: {name}")
        dest = target / name
        if dest.exists():
            if not dest.is_file() or sha(dest) != expected[name]:
                raise RuntimeError(f"Modified immutable actor input: {dest}")
        else:
            shutil.copyfile(source, dest)
    actual = {f.name: sha(f) for f in target.iterdir() if f.is_file() and f.suffix in {".py", ".json"}}
    if actual != expected:
        raise RuntimeError(f"Unexpected actor source files: {target}")
    if not marker.exists():
        marker.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n")

def latest_actor_sources(actor: str) -> dict[str, Path]:
    """No duplicated shared runtime: initial/previous are prior archives, latest overlays them."""
    latest = PACKAGE_ROOT / "quality_latest"
    aliases = json.loads((latest / "actor_aliases.json").read_text())
    if actor in {"v1", "v2"}:
        base = PACKAGE_ROOT / aliases[actor]
        return {f.name: f for f in base.iterdir() if f.is_file() and f.suffix in {".py", ".json"}}
    if actor != "v3":
        raise ValueError(actor)
    base = PACKAGE_ROOT / aliases["v3_base"]
    overlay = PACKAGE_ROOT / aliases["v3_overlay"]
    files = {f.name: f for f in base.iterdir() if f.is_file() and f.suffix in {".py", ".json"}}
    files.update({f.name: f for f in overlay.iterdir() if f.is_file() and f.suffix in {".py", ".json"}})
    return files

def materialize_latest(workdir: Path, actor: str = "v3") -> Path:
    source = PACKAGE_ROOT / "quality_latest"
    target = workdir / "quality_latest"
    materialize_tree(source, target)
    expected = json.loads((source / "FROZEN.json").read_text())["runtime"][actor]
    materialize_actor(latest_actor_sources(actor), expected, target / "runtimes" / actor)
    return target

def materialize_terminal(workdir: Path, actor: str = "candidate") -> Path:
    source = PACKAGE_ROOT / "basketball_terminal_suite"
    target = workdir / "basketball_terminal_suite"
    materialize_tree(source, target)
    expected = json.loads((source / "FROZEN.json").read_text())["actor"][actor]
    files = latest_actor_sources("v3")
    if actor == "candidate":
        files.update({p.name: p for p in (source / "overlay").iterdir() if p.is_file() and p.suffix in {".py", ".json"}})
    materialize_actor(files, expected, target / actor)
    return target

def run_python(path: Path, arguments: list[str]) -> None:
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, "-B", str(path), *arguments], env=env, check=True)

def registry() -> None:
    for family, file in (("Original MyJEPA", "original-five.csv"),
                         ("EnvPool MetaWorld v3", "v1-heldout-50.csv")):
        with (PACKAGE_ROOT / "data" / file).open() as data:
            for row in csv.DictReader(data):
                print(f"{family:22} {row['task']}")

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="embodied-hl",
        description="RGB-only embodied heuristic learning: exact quality checkpoints and reference throughput.",
        epilog="Use --workdir before the subcommand to keep all simulation inputs and outputs in a writable directory. Append --help to a subcommand for evaluator arguments.")
    p.add_argument("--workdir", type=Path, default=DEFAULT_WORKDIR)
    p.add_argument("command", choices=["list", "verify", "eval", "baselines", "audit-reference", "archived-quality", "basketball-terminal", "basketball-reference", "stream", "legacy-eval", "compare", "original", "original-overlay"], nargs="?")
    p.add_argument("arguments", nargs=argparse.REMAINDER)
    return p

def main(argv: list[str] | None = None) -> None:
    p = parser()
    a = p.parse_args(argv)
    if not a.command:
        p.print_help()
        return
    if a.command == "list":
        registry()
        return
    if a.command == "verify":
        if a.arguments:
            p.error("verify takes no extra arguments")
        run_python(PACKAGE_ROOT / "tools/verify.py", [])
        run_python(PACKAGE_ROOT / "tools/verify_quality.py", [])
        run_python(PACKAGE_ROOT / "tools/verify_latest.py", [])
        if (PACKAGE_ROOT / "tools/verify_terminal.py").is_file():
            run_python(PACKAGE_ROOT / "tools/verify_terminal.py", [])
        if (PACKAGE_ROOT / "tools/verify_original_quality.py").is_file():
            run_python(PACKAGE_ROOT / "tools/verify_original_quality.py", [])
        return
    work = a.workdir.expanduser().resolve()
    args = list(a.arguments)
    if a.command in {"basketball-terminal", "basketball-reference"}:
        if not (PACKAGE_ROOT / "basketball_terminal_suite/EVIDENCE.json").is_file():
            p.error("terminal study is not yet a published validated result")
        actor = "candidate" if a.command == "basketball-terminal" else "reference"
        if any(x == "--actor" or x.startswith("--actor=") for x in args):
            p.error("the named terminal command selects its frozen actor")
        target = materialize_terminal(work, actor)
        run_python(target / "terminal_eval.py", ["--actor", actor, *args])
        return
    family, script = COMMANDS[a.command]
    if a.command in {"eval", "baselines", "archived-quality", "audit-reference"}:
        if a.command == "audit-reference":
            if not args or args[0] not in {"initial", "previous", "quality", "fast"}:
                p.error("audit-reference initial|previous|quality|fast [evaluator arguments]")
            reference, *args = args
            if any(x == "--runtime" or x.startswith("--runtime=") for x in args):
                p.error("choose a named audit-reference, do not supply --runtime")
            actor = {"initial": "v1", "previous": "v2", "quality": "v1", "fast": "v2"}[reference]
            target = materialize_latest(work, actor) if reference in {"initial", "previous"} else materialize_quality(work, include_audit_aliases=True)
            args = ["--runtime", actor, *args]
        else:
            target = materialize_quality(work) if a.command == "archived-quality" else materialize_latest(work)
            if a.command != "baselines":
                if any(arg == "--runtime" or arg.startswith("--runtime=") for arg in args):
                    p.error("eval uses the published quality heuristic; do not supply --runtime")
                args = ["--runtime", "v3", *args]
    else:
        target = work / family
        materialize_tree(PACKAGE_ROOT / family, target)
    try:
        run_python(target / script, args)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None

if __name__ == "__main__":
    main()
