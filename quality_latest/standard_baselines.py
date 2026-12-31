"""External untrained controls on same frozen fresh-start cohort; evaluator only, no RGB used."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import argparse,hashlib,json,time,multiprocessing as mp,sys
import numpy as np
import envpool
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(q):
 task,seeds,method,batch_index=q;n=len(seeds)
 e=envpool.make_gymnasium('MetaWorld/'+task+'-v3',num_envs=n,num_threads=1,seed=seeds,render_mode='rgb_array',render_width=384,render_height=384)
 assert list(e.config['env_seed'])==seeds
 e.reset();ids=np.arange(n,dtype=np.int32);order=ids[::-1].copy()
 rng=np.random.default_rng(np.random.SeedSequence([5173414,batch_index])) # independent from physics seed values
 a=np.zeros((n,4),np.float32);last=np.zeros(n,bool);win=np.zeros(n,bool);first=np.zeros(n,np.int32);reward=np.zeros(n,dtype=np.float64);steps=np.zeros(n,np.int32);digs=[hashlib.sha256() for _ in ids]
 for t in range(1,501):
  if method=='random':a=rng.uniform(-1,1,(n,4)).astype(np.float32)
  for i in range(n):digs[i].update(a[i].tobytes())
  _,r,term,trunc,info=e.step(a[order],order)
  out=np.asarray(info['env_id'],np.int32);assert np.array_equal(np.sort(out),ids)
  last[out]=info['success'];reward[out]+=r;steps[out]+=1
  first[~win&last]=t;win|=last
  assert not np.any(term) and (t==500 or not np.any(trunc))
 e.close();assert np.all(steps==500)
 return [dict(task=task,seed=s,steps=500,any=bool(win[j]),last=bool(last[j]),first=int(first[j]) if first[j] else None,return_=round(float(reward[j]),4),error=None,actions_sha256=digs[j].hexdigest()) for j,s in enumerate(seeds)]
def main():
 p=argparse.ArgumentParser();p.add_argument('--method',choices=['random','noop'],required=True);p.add_argument('--workers',type=int,default=6);p.add_argument('--batch',type=int,default=24);a=p.parse_args()
 frozen=json.loads((ROOT/'FROZEN.json').read_text());assert sha(ROOT/'PREREGISTERED.json')==frozen['prereg']
 pr=json.loads((ROOT/'PREREGISTERED.json').read_text());ss=pr['test'];ts=pr['tasks'];q=[]
 for t in ts:
  for j in range(0,len(ss),a.batch):q.append((t,ss[j:j+a.batch],a.method,len(q)))
 out=ROOT/'jobs'/('test-standard-'+a.method+'-500');out.mkdir(exist_ok=False)
 (out/'manifest.json').write_text(json.dumps(dict(tasks=ts,seeds=ss,split='test',mode='full500',method=a.method,workers=a.workers,batch=a.batch,prereg=frozen['prereg'],script_sha=sha(Path(__file__)),description='Post-freeze standard comparison only; not used for heuristic tuning.'),indent=2)+'\n')
 rows=[];start=time.perf_counter()
 with mp.get_context('spawn').Pool(a.workers) as pool,(out/'rows.jsonl').open('w') as f:
  for result in pool.imap_unordered(run,q,chunksize=1):
   rows.extend(result)
   for r in result:f.write(json.dumps(r)+'\n')
   f.flush()
   if len(rows)//100!=(len(rows)-len(result))//100:print(a.method,len(rows),flush=True)
 assert len(rows)==len(ts)*len(ss) and len({(r['task'],r['seed']) for r in rows})==len(rows)
 s=dict(n=len(rows),success=sum(r['any'] for r in rows),final=sum(r['last'] for r in rows),elapsed_wall=time.perf_counter()-start)
 (out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(s,flush=True)
if __name__=='__main__':main()
