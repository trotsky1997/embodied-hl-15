"""Opt-in external MyJEPA adapter. No MyJEPA source, assets or rollouts are bundled."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys
PIN='e95d4ab2b841a7b1eec80c48d42be0c1657407fc'
URL='https://github.com/HaochenZhao/myjepa.git'
ROOT=Path(__file__).resolve().parents[1]
def head(p):return subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
def fetch(p):
 if p.exists():
  if not (p/'.git').is_dir() or head(p)!=PIN:raise SystemExit('Existing path is not the pinned checkout; use a new directory.')
  return
 p.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['git','clone','--no-checkout',URL,str(p)],check=True)
 subprocess.run(['git','-C',str(p),'checkout','--detach',PIN],check=True)
 assert head(p)==PIN
def sensor_macos(p):
 # Build the external project's unmodified C entry point into its local cache.
 omp=Path(subprocess.check_output(['brew','--prefix','libomp'],text=True).strip())
 if not (omp/'include'/'omp.h').exists():raise SystemExit('Install libomp first (brew install libomp), then retry.')
 source=p/'rgb'/'sensor.cpp';key=hashlib.sha256(source.read_bytes()+(p/'camera_cpu.cpp').read_bytes()).hexdigest()[:16];dst=source.with_name('sensor-'+key+'.so')
 if not dst.exists():
  subprocess.run(['clang++','-O3','-std=c++17','-Xpreprocessor','-fopenmp','-fPIC','-shared',str(source),'-I'+str(omp/'include'),'-L'+str(omp/'lib'),'-Wl,-rpath,'+str(omp/'lib'),'-lomp','-o',str(dst)],check=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('action',choices=['fetch','check','eval','audit']);ap.add_argument('--checkout',type=Path,default=ROOT/'external/myjepa');ap.add_argument('--python',default=sys.executable,help='interpreter from a dedicated MyJEPA virtualenv')
 ap.add_argument('--split',choices=['train','test'],default='test');ap.add_argument('--episodes-per-task',type=int,default=1);ap.add_argument('--workers',type=int,default=1);ap.add_argument('--root-seed',type=int);ap.add_argument('--train-run');ap.add_argument('--test-run');a=ap.parse_args()
 p=a.checkout.expanduser().resolve()
 if a.action=='fetch':fetch(p);print('Pinned external checkout:',p);return
 if not p.is_dir() or head(p)!=PIN:raise SystemExit('Run suite.py original fetch first, or pass a checkout at the pinned commit.')
 # Refuse tracked local edits: the published compatibility layer needs none.
 if subprocess.run(['git','-C',str(p),'diff','--quiet','HEAD','--']).returncode:raise SystemExit('The external checkout has tracked edits. Use a clean pinned checkout.')
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
 if sys.platform=='darwin':
  sensor_macos(p);env['EMBODIED_HL_MAC_COMPAT']='1';env['PYTHONPATH']=os.pathsep.join([str(ROOT/'original/compat'),str(p)]+([env['PYTHONPATH']] if env.get('PYTHONPATH') else []))
 elif sys.platform!='linux':raise SystemExit('Use Linux or macOS for the native original benchmark; Windows is unverified.')
 target=shutil.which(a.python) or str(Path(a.python).expanduser().resolve())
 if a.action=='check':args=['-m','rgb.check']
 elif a.action=='eval':
  if a.episodes_per_task<1 or a.workers<1:ap.error('positive counts required')
  args=['-m','rgb.evaluate',a.split,'-n',str(a.episodes_per_task),'-j',str(a.workers)]
  if a.root_seed is not None:args+=['--root',str(a.root_seed)]
 else:
  if not a.train_run or not a.test_run:ap.error('audit needs --train-run and --test-run')
  args=['-m','rgb.audit',a.train_run,a.test_run]
 subprocess.run([target,*args],cwd=p,env=env,check=True)
if __name__=='__main__':main()
