import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import cli

class QualityPackageTests(unittest.TestCase):
    def test_quality_evidence(self):
        subprocess.run([sys.executable, str(R / "tools/verify_quality.py")], check=True)

    def test_workspace_materialization_and_aliases(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            target = cli.materialize_quality(work, include_audit_aliases=True)
            freeze = json.loads((target / "FROZEN.json").read_text())
            for actor, expected in freeze["runtime"].items():
                actual = {q.name: cli.sha(q) for q in (target / "runtimes" / actor).iterdir() if q.suffix in (".py", ".json")}
                self.assertEqual(actual, expected)
            self.assertEqual(target, cli.materialize_quality(work, include_audit_aliases=True))
            # Never overwrite a divergent existing workspace policy input.
            p = target / "runtimes/v3/policy.py"
            p.write_text("# conflict\n")
            with self.assertRaises(RuntimeError):
                cli.materialize_quality(work)

    def test_latest_overlay_evidence(self):
        subprocess.run([sys.executable, str(R / "tools/verify_latest.py")], check=True)
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for actor in ("v3", "v1", "v2", "v3"):
                target = cli.materialize_latest(work, actor)
                freeze = json.loads((target / "FROZEN.json").read_text())
                actual = {q.name: cli.sha(q) for q in (target / "runtimes" / actor).iterdir() if q.suffix in (".py", ".json")}
                self.assertEqual(actual, freeze["runtime"][actor])

    def test_terminal_option_evidence(self):
        subprocess.run([sys.executable, str(R / "tools/verify_terminal.py")], check=True)
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for actor in ("reference", "candidate"):
                target = cli.materialize_terminal(work, actor)
                freeze = json.loads((target / "FROZEN.json").read_text())
                actual = {q.name: cli.sha(q) for q in (target / actor).iterdir() if q.suffix in (".py", ".json")}
                self.assertEqual(actual, freeze["actor"][actor])

    def test_original_five_quality_evidence(self):
        subprocess.run([sys.executable, str(R / "tools/verify_original_quality.py")], check=True)

    def test_original_overlay_rejects_unknown_source(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("local_overlay", R / "original/build_local_rgb_overlay.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with self.assertRaises(ValueError):
            mod.transform(b"not the authorized pinned source")

    def test_refuse_unrelated_workspace_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "quality_suite").mkdir()
            (work / "quality_suite/unrelated.txt").write_text("owner file")
            with self.assertRaises(RuntimeError):
                cli.materialize_quality(work)
            self.assertEqual((work / "quality_suite/unrelated.txt").read_text(), "owner file")

if __name__ == "__main__":
    unittest.main()
