#!/usr/bin/env python3
"""15-task entry point with separate public benchmark semantics."""
from pathlib import Path
import csv,os,subprocess,sys
ROOT=Path(__file__).resolve().parent
def main(argv):
 if not argv or argv[0] in ('--help','-h'):
  print("""Embodied HL 15: independent RGB-only reproduction + extension
  python suite.py list                       list all 15, no dependencies
  python suite.py stream [--runtime v1|vision|candidate]     full-length persistent service
  python suite.py eval --split dev --runtime candidate --n 1 --workers 1 --tag smoke
  python suite.py compare RUN_V1 RUN_V2 report-local/pair     paired independent seeding
  python suite.py original fetch|check|eval|audit [args]      external MyJEPA checkout
  python suite.py verify                     offline evidence verification
Use a unique --tag for every eval. For full options append --help after a subcommand.""");return
 cmd,*rest=argv
 if cmd=='list':
  for family,file in [('Original MyJEPA','original-five.csv'),('EnvPool MetaWorld v3','v1-heldout-50.csv')]:
   for row in csv.DictReader((ROOT/'data'/file).open()):print(f"{family:22} {row['task']}")
  return
 scripts={'stream':'envpool_suite/run_fast.py','eval':'envpool_suite/engine.py','compare':'envpool_suite/paired_report.py','original':'original/adapter.py','verify':'tools/verify.py'}
 if cmd not in scripts:raise SystemExit('Unknown command; use --help')
 script=ROOT/scripts[cmd]
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
 subprocess.run([sys.executable,'-B',str(script),*rest],cwd=ROOT,env=env,check=True)
if __name__=='__main__':main(sys.argv[1:])
