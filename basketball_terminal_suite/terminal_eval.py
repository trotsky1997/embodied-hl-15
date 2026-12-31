"""Full native 500-step evaluation; additional read-only RGB diagnostics stay outside actor."""
from pathlib import Path
import argparse,json,hashlib,time,sys,os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['PYTHONDONTWRITEBYTECODE']='1'
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hashes(p):return {f.name:sha(f) for f in sorted(p.iterdir()) if f.is_file() and f.suffix in ('.py','.json')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--actor',choices=['reference','candidate'],required=True);p.add_argument('--split',choices=['dev','test'],required=True);p.add_argument('--tag',required=True);p.add_argument('--n',type=int);a=p.parse_args();assert '/' not in a.tag
 pr=json.loads((ROOT/'PREREGISTERED.json').read_text());rt=ROOT/a.actor;h=hashes(rt)
 if a.split=='test':
  f=json.loads((ROOT/'FROZEN.json').read_text());assert a.n is None and f['prereg']==sha(ROOT/'PREREGISTERED.json') and f['actor'][a.actor]==h and f['evaluator']==sha(Path(__file__))
 seeds=(pr['fresh_dev'] if a.split=='dev' else pr['test'])[:a.n];assert len(seeds)==len(set(seeds))
 sys.path.insert(0,str(rt))
 import numpy as np,envpool
 from dispatch import make_policy
 from policy import components
 def visually(frame):
  R,G,B=frame.astype('int16').transpose(2,0,1)
  orange=components((R>140)&(G>50)&(G<180)&(R-G>65)&(G-B>45));cyan=components((G>140)&(B>140)&(G-R>70)&(B-R>70))
  if not orange or not cyan:return None
  ob,cb=orange[0],cyan[0];o=np.array(ob[1:3]);c=np.array(cb[1:3]);return {'orange':o.tolist(),'cyan':c.tolist(),'gap':float(np.linalg.norm(o-c)),'rgb_sha256':hashlib.sha256(frame.tobytes()).hexdigest()}
 def batch(ss):
  n=len(ss);e=envpool.make_gymnasium('MetaWorld/Basketball-v3',num_envs=n,num_threads=1,seed=list(ss),render_mode='rgb_array',render_width=384,render_height=384);assert list(e.config['env_seed'])==list(ss)
  ids=np.arange(n,dtype=np.int32);rev=ids[::-1].copy();e.reset()
  def rgb(j):return lambda cam=0:e.render(env_ids=np.array([j],np.int32),camera_id=cam)[0].copy()
  ps=[make_policy('Basketball') for _ in ss];gens=[p.actions(rgb(j)) for j,p in enumerate(ps)]
  a=np.zeros((n,4),np.float32);dig=[hashlib.sha256() for _ in ss];ok=[[] for _ in ss];op=[[] for _ in ss];release=[None]*n;last_act=[0]*n;rr=np.zeros(n);count=np.zeros(n,int);before=[None]*n;final_rgb=[None]*n
  for t in range(1,501):
   for j in range(n):
    a[j]=next(gens[j]);dig[j].update(a[j].tobytes())
    if a[j,3]<0 and last_act[j]>0:
     release[j]=t
     before[j]=visually(e.render(env_ids=np.array([j],np.int32),camera_id=4)[0])
    last_act[j]=a[j,3]
   _,reward,term,trunc,info=e.step(a[rev],rev);returned=info['env_id'];assert sorted(returned.tolist())==ids.tolist()
   for k,j0 in enumerate(returned):
    j=int(j0);rr[j]+=float(reward[k]);count[j]+=1
    if info['success'][k]:
     ok[j].append(t)
     if a[j,3]<0:op[j].append(t)
  for j in range(n):
   final_rgb[j]=visually(e.render(env_ids=np.array([j],np.int32),camera_id=4)[0])
  assert np.all(count==500);e.close();rows=[]
  for j,s in enumerate(ss):
   end=0
   for t in reversed(op[j]):
    if t==500-end:end+=1
    else:break
   delta=final_rgb[j]['gap']-before[j]['gap'] if final_rgb[j] and before[j] else None
   # RGB separation is a visualization proxy, not a contact-sensor or hidden-state claim.
   rows.append(dict(task='Basketball',seed=s,steps=500,any=bool(ok[j]),final=500 in ok[j],first=min(ok[j]) if ok[j] else None,return_=round(rr[j],4),open_any=bool(op[j]),open_final=500 in op[j],release=release[j],success_steps=ok[j],open_steps=op[j],terminal_open_streak=end,rgb_pre_release=before[j],rgb_final=final_rgb[j],rgb_gap_change_pixels=delta,rgb_separation_proxy=bool(delta is not None and delta>=8 and 500 in op[j]),error=ps[j].last_error,actions_sha256=dig[j].hexdigest()))
  return rows
 out=ROOT/'jobs'/a.tag;out.mkdir(exist_ok=True,parents=True);conf={'actor':a.actor,'split':a.split,'seeds':seeds,'runtime_sha':h,'prereg_sha':sha(ROOT/'PREREGISTERED.json'),'evaluator':sha(Path(__file__)),'score':'native any/final full500; post-open success streak; evaluator-only side RGB projected ball/jaw separation proxy >=8px, not ground-truth contact'}
 m=out/'manifest.json'
 if m.exists():assert json.loads(m.read_text())==conf
 else:m.write_text(json.dumps(conf,indent=2)+'\n')
 file=out/'rows.jsonl';rows={}
 if file.exists():
  for line in file.open():
   r=json.loads(line);assert r['seed'] not in rows and r['seed'] in seeds;rows[r['seed']]=r
 missing=[s for s in seeds if s not in rows];start=time.perf_counter()
 with file.open('a') as f:
  for j in range(0,len(missing),12):
   for r in batch(missing[j:j+12]):
    assert r['seed'] not in rows;rows[r['seed']]=r;f.write(json.dumps(r)+'\n')
   f.flush()
   if j%60==0 or j+12>=len(missing):print(a.tag,len(rows),'/',len(seeds),flush=True)
 assert set(rows)==set(seeds) and hashes(rt)==h
 rr=list(rows.values());res=dict(n=len(rr),any=sum(r['any'] for r in rr),final=sum(r['final'] for r in rr),open_final=sum(r['open_final'] for r in rr),three_step_open_terminal=sum(r['terminal_open_streak']>=3 for r in rr),visual_separation_proxy=sum(r['rgb_separation_proxy'] for r in rr),visual_gap_missing=sum(r['rgb_gap_change_pixels'] is None for r in rr),errors=sum(bool(r['error']) for r in rr),elapsed_wall=time.perf_counter()-start)
 (out/'summary.json').write_text(json.dumps(res,indent=2)+'\n');print(res,flush=True)
if __name__=='__main__':main()
