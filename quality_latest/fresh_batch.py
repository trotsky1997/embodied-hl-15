"""Fresh-start paired evaluator, full500 only. Independent seed-list batches and explicit slot routing."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
from pathlib import Path
import sys,json,hashlib,argparse,time,multiprocessing as mp,statistics,platform
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def runtimehash(p):return {f.name:sha(f) for f in sorted(p.iterdir()) if f.suffix in ('.py','.json')}
def init(rt):
 global make_policy,run_batch
 sys.path.insert(0,str(rt));from dispatch import make_policy
 from batch_runner import run_batch
def do(q):
 t,seeds=q
 rows,meta=run_batch(t,seeds,1,make_policy,reverse_ids=True)
 out=[]
 for r in rows:
  assert r['steps']==500
  out.append(dict(task=r['task'],seed=r['seed'],steps=r['steps'],any=r['success'],last=r['last_success'],first=r['first_success'],return_=r['return_'],error=r['error'],actions_sha256=r['actions_sha256']))
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--runtime',choices=['v1','v2','v3'],required=True);p.add_argument('--split',choices=['dev','test'],required=True);p.add_argument('--tag',required=True);p.add_argument('--n',type=int);p.add_argument('--tasks',nargs='+');p.add_argument('--workers',type=int,default=6);p.add_argument('--batch',type=int,default=12);a=p.parse_args()
 assert 1<=a.workers<=10 and 1<=a.batch<=16 and '/' not in a.tag
 prereg=json.loads((ROOT/'PREREGISTERED.json').read_text());rt=ROOT/'runtimes'/a.runtime;h=runtimehash(rt)
 if a.split=='test':
  f=json.loads((ROOT/'FROZEN.json').read_text());assert not a.n and not a.tasks and f['runtime'][a.runtime]==h and f['prereg']==sha(ROOT/'PREREGISTERED.json') and all(sha(ROOT/name)==val for name,val in f['evaluator'].items())
 ss=prereg[a.split][:a.n];ts=(prereg['changed_tasks'] if a.split=='test' and a.runtime=='v2' else a.tasks or prereg['tasks']);assert ts and set(ts)<=set(prereg['tasks']) and len(ss)==len(set(ss))
 out=ROOT/'jobs'/a.tag;out.mkdir(exist_ok=True,parents=True)
 conf=dict(runtime=a.runtime,hashes=h,prereg=sha(ROOT/'PREREGISTERED.json'),split=a.split,workers=a.workers,batch=a.batch,tasks=ts,seeds=ss,platform=platform.platform(),mode='full500')
 mf=out/'manifest.json'
 if mf.exists():assert json.loads(mf.read_text())==conf
 else:mf.write_text(json.dumps(conf,indent=2)+'\n')
 desired={(t,s) for t in ts for s in ss};seen={};rows=out/'rows.jsonl'
 if rows.exists():
  for l in rows.open():
   r=json.loads(l);key=(r['task'],r['seed']);assert key in desired and key not in seen;seen[key]=r
 todo=[]
 for t in ts:
  remain=[s for s in ss if (t,s) not in seen]
  todo.extend((t,remain[i:i+a.batch]) for i in range(0,len(remain),a.batch))
 t0=time.perf_counter();prior=len(seen)
 if todo:
  with mp.get_context('spawn').Pool(a.workers,initializer=init,initargs=(rt,)) as pool,rows.open('a') as file:
   for result in pool.imap_unordered(do,todo,chunksize=1):
    for r in result:
     k=(r['task'],r['seed']);assert k not in seen;seen[k]=r;file.write(json.dumps(r)+'\n')
    file.flush()
    if len(seen)//100 != (len(seen)-len(result))//100:print(a.tag,len(seen),'/',len(desired),flush=True)
 assert set(seen)==desired and runtimehash(rt)==h
 rr=list(seen.values());s=dict(n=len(rr),success=sum(r['any'] for r in rr),final=sum(r['last'] for r in rr),by200=sum(r['first'] is not None and r['first']<=200 for r in rr),errors=sum(bool(r['error']) for r in rr),new_rows=len(rr)-prior,elapsed_wall=time.perf_counter()-t0)
 (out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(a.tag,s,flush=True)
if __name__=='__main__':main()
