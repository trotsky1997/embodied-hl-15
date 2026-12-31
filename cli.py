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
    "eval": ("quality_suite", "fresh_batch.py"),
    "baselines": ("quality_suite", "standard_baselines.py"),
    "audit-reference": ("quality_suite", "fresh_batch.py"),
    "stream": ("envpool_suite", "run_fast.py"),
    "legacy-eval": ("envpool_suite", "engine.py"),
    "compare": ("envpool_suite", "paired_report.py"),
    "original": ("original", "adapter.py"),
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
    p.add_argument("command", choices=["list", "verify", "eval", "baselines", "audit-reference", "stream", "legacy-eval", "compare", "original"], nargs="?")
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
        return
    work = a.workdir.expanduser().resolve()
    family, script = COMMANDS[a.command]
    args = list(a.arguments)
    if a.command in {"eval", "baselines", "audit-reference"}:
        target = materialize_quality(work, include_audit_aliases=(a.command == "audit-reference"))
        if a.command == "eval":
            if any(arg == "--runtime" or arg.startswith("--runtime=") for arg in args):
                p.error("eval always uses the latest published RGB heuristic; use legacy-eval for the archival controller")
            args = ["--runtime", "v3", *args]
        elif a.command == "audit-reference":
            if not args or args[0] not in {"quality", "fast"}:
                p.error("audit-reference quality|fast [evaluator arguments]")
            actor, *args = args
            if any(x == "--runtime" or x.startswith("--runtime=") for x in args):
                p.error("do not specify --runtime; choose quality or fast")
            args = ["--runtime", {"quality":"v1","fast":"v2"}[actor], *args]
    else:
        target = work / family
        materialize_tree(PACKAGE_ROOT / family, target)
    try:
        run_python(target / script, args)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None

if __name__ == "__main__":
    main()
