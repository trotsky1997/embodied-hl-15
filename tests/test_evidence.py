import subprocess,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class ReportTests(unittest.TestCase):
 def test_records(self):subprocess.run([sys.executable,str(R/'tools/verify.py')],check=True)
 def test_generated_media_provenance(self):subprocess.run([sys.executable,str(R/'tools/verify_media.py')],check=True)
 def test_registry(self):
  p=subprocess.run([sys.executable,str(R/'suite.py'),'list'],capture_output=True,text=True,check=True);assert len(p.stdout.strip().splitlines())==15
 def test_no_upstream_vendoring(self):
  for name in ('camera_cpu.cpp','sensor.cpp','PIPER_LICENSE','five-tasks.mp4'):
   paths=[p for p in R.rglob(name) if '.git' not in p.parts and 'external' not in p.parts and not any(k.startswith('.venv') for k in p.parts)];self.assertFalse(paths)
if __name__=='__main__':unittest.main()
