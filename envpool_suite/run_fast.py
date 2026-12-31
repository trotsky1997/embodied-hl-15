"""Run only the optimized full-500-step sustained worker pool (no baseline reruns)."""
from pathlib import Path
import argparse,concurrent.futures as cf,datetime,hashlib,json,multiprocessing as mp,os,sys,time
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['PYTHONDONTWRITEBYTECODE']='1'
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root/'evidence/batch'))
from sustained_bench import TASKS,stream,hashdir
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--runtime',choices=['v1','vision','candidate'],default='v1');a.add_argument('--workers',type=int,default=10);a.add_argument('--slots',type=int,default=2);a.add_argument('--resets',type=int,default=8);a.add_argument('--root-seeds',nargs='+',type=int,help='construction seeds for deterministic streams, default first four predeclared development roots');a.add_argument('--tasks',nargs='+',choices=TASKS,default=TASKS);a.add_argument('--tag',help='new output name; default timestamp');a=a.parse_args()
 if not 1<=a.workers<=18 or not 1<=a.slots<=16 or a.resets<1:raise SystemExit('workers 1–18, slots 1–16, resets >=1')
 assert len(a.tasks)==len(set(a.tasks))
 seeds=a.root_seeds or json.loads((root/'PREREGISTERED.json').read_text())['dev'][:4]
 assert len(set(seeds))==len(seeds) and all(0<=x<2**31 for x in seeds)
 tag=a.tag or 'stream-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f');assert Path(tag).name==tag and tag not in ('.','..')
 out=root/'jobs'/tag;out.mkdir(exist_ok=False,parents=True);rt=root/'runtimes'/a.runtime;expected=json.loads((root/'FROZEN.json').read_text())['runtime'][a.runtime];assert hashdir(rt)==expected
 groups=[seeds[i:i+a.slots] for i in range(0,len(seeds),a.slots)];jobs=[(t,g,a.resets,True,str(rt)) for t in a.tasks for g in groups]
 manifest={'protocol':'full 500 native steps per reset, persistent renderer; each identity is (task, root seed, reset index)','seeds':seeds,'tasks':a.tasks,'workers':a.workers,'slots':a.slots,'resets_per_root':a.resets,'runtime':a.runtime,'runtime_sha256':expected}
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)); t0=time.perf_counter();rows=[]
 with cf.ProcessPoolExecutor(max_workers=a.workers,mp_context=mp.get_context('spawn')) as pool,(out/'rows.jsonl').open('w') as f:
  for chunk in pool.map(stream,jobs):
   for r in chunk:f.write(json.dumps(r)+'\n')
   f.flush();rows+=chunk
 dt=time.perf_counter()-t0;n=len(rows);k=sum(x['success'] for x in rows)
 assert n==len(a.tasks)*len(seeds)*a.resets and len({(x['task'],x['seed'],x['reset_index']) for x in rows})==n and all(x['steps']==500 for x in rows)
 summary={'runtime':a.runtime,'episodes':n,'native_steps':n*500,'successes':k,'final_successes':sum(x['last_success'] for x in rows),'seconds':dt,'episodes_per_second':n/dt,'successful_episodes_per_second':k/dt,'path':str(out)}
 (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
