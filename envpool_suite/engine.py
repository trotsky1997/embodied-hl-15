"""Portable one-env-per-seed evaluator. Child workers are independent; no slot ambiguity."""
from pathlib import Path
import argparse,json,os,time,hashlib,sys,statistics,platform,contextlib
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['PYTHONDONTWRITEBYTECODE']='1'
ROOT=Path(__file__).resolve().parent
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def hashdir(base):return {p.name:digest(p) for p in sorted(base.iterdir()) if p.suffix in ('.py','.json')}
def init(runtime,width,filter_name,task_widths):
 global np,envpool,make_policy,WIDTH,FILTER,W,Image
 import numpy as np
 import envpool
 from PIL import Image
 sys.path.insert(0,str(runtime))
 from dispatch import make_policy
 WIDTH,FILTER,W=width,filter_name,task_widths
def one(q):
 task,seed,mode=q;t0=time.perf_counter();width=W.get(task,WIDTH)
 e=envpool.make_gymnasium('MetaWorld/'+task+'-v3',num_envs=1,num_threads=1,seed=seed,render_mode='rgb_array',render_width=width,render_height=width);e.reset()
 renders=0;px=0;tr=0.;treset=time.perf_counter()
 def image(camera=0):
  nonlocal renders,px,tr
  b=time.perf_counter();im=e.render(camera_id=int(camera))[0];renders+=1;px+=width*width
  if width!=384:im=np.asarray(Image.fromarray(im).resize((384,384),{'nearest':Image.Resampling.NEAREST,'bilinear':Image.Resampling.BILINEAR}[FILTER]))
  else:im=im.copy()
  tr+=time.perf_counter()-b;return im
 p=make_policy(task);gen=p.actions(image);first=None;R=0.;A=hashlib.sha256();last=False
 for j in range(1,501):
  a=np.ascontiguousarray(next(gen),dtype=np.float32);A.update(a.tobytes());_,r,d,trunc,info=e.step(a.reshape(1,4));last=bool(info['success'][0]);R+=float(r[0])
  if last and first is None:first=j
  if (mode=='first' and last) or d[0] or trunc[0]:break
 t1=time.perf_counter();return dict(task=task,seed=seed,mode=mode,any=first is not None,last=last,first=first,steps=j,return_=R,actions_sha256=A.hexdigest(),error=p.last_error,width=width,render_count=renders,input_pixels=px,render_wall=tr,reset_wall=treset-t0,episode_wall=t1-t0)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--split',choices=['dev','test'],default='dev');ap.add_argument('--runtime',default='v1');ap.add_argument('--tag',required=True);ap.add_argument('--workers',type=int,default=1);ap.add_argument('--mode',choices=['full','first'],default='full');ap.add_argument('--width',type=int,default=384);ap.add_argument('--task-widths',default='{}');ap.add_argument('--filter',choices=['nearest','bilinear'],default='bilinear');ap.add_argument('--n',type=int);ap.add_argument('--tasks',nargs='+');a=ap.parse_args()
 assert 1<=a.workers<=18 and 16<=a.width<=384 and '/' not in a.tag
 prereg=json.loads((ROOT/'PREREGISTERED.json').read_text());runtime=(ROOT/'runtimes'/a.runtime).resolve();assert runtime.parent==ROOT/'runtimes' and runtime.is_dir()
 h=hashdir(runtime)
 if a.split=='test':
  gate=json.loads((ROOT/'FROZEN.json').read_text());assert gate['runtime'][a.runtime]==h and digest(ROOT/'PREREGISTERED.json')==gate['preregistered'] and digest(Path(__file__))==gate['engine']
  assert a.workers in gate['workers'] and a.mode in ('full','first') and [a.width,a.filter,json.loads(a.task_widths)] in gate['views'] and a.tasks is None and a.n is None
 ts=a.tasks or prereg['tasks'];ss=prereg[a.split][:a.n];assert set(ts)<=set(prereg['tasks']) and len(ts)==len(set(ts))
 out=ROOT/'jobs'/a.tag;out.mkdir(exist_ok=False,parents=True)
 common=dict(vars(a),runtime_sha256=h,preregistered_sha256=digest(ROOT/'PREREGISTERED.json'),tasks=ts,seeds=ss,python=platform.python_version(),platform=platform.platform(),started_unix=time.time());(out/'manifest.json').write_text(json.dumps(common,indent=2))
 q=[(t,s,a.mode) for t in ts for s in ss];t0=time.perf_counter();rows=[];params=(str(runtime),a.width,a.filter,json.loads(a.task_widths))
 if a.workers==1:
  init(*params);pool=contextlib.nullcontext();mapper=lambda _:map(one,q)
 else:
  import multiprocessing as mp
  pool=mp.get_context('spawn').Pool(processes=a.workers,initializer=init,initargs=params);mapper=lambda p:p.imap_unordered(one,q,chunksize=1)
 with pool as p,(out/'rows.jsonl').open('w') as f:
  for v in mapper(p):f.write(json.dumps(v)+'\n');f.flush();rows.append(v)
 elapsed=time.perf_counter()-t0
 assert len(rows)==len(q) and {(x['task'],x['seed']) for x in rows}=={(t,s) for t,s,_ in q}
 if a.mode=='full':assert all(x['steps']==500 for x in rows)
 summary={'elapsed_wall':elapsed,'n':len(q),'episodes_per_sec':len(q)/elapsed,'successful_per_sec':sum(x['any'] for x in rows)/elapsed,'sum_steps':sum(x['steps'] for x in rows),'success':sum(x['any'] for x in rows),'final_success':sum(x['last'] for x in rows) if a.mode=='full' else None,'median_first_success_on_successes':statistics.median([x['first'] for x in rows if x['any']]) if any(x['any'] for x in rows) else None,'mean_steps_censor_501':statistics.mean(x['first'] or 501 for x in rows),'errors':sum(bool(x['error']) for x in rows),'raw_wall_includes':'pool startup, per-worker imports, env allocation/reset, all policy/render/physics/scoring, incremental JSONL writes and pool shutdown; excludes Python front-end process startup before benchmark timer.'};(out/'summary.json').write_text(json.dumps(summary,indent=2));print(a.tag,summary,flush=True)
if __name__=='__main__':main()
