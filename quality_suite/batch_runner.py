#!/usr/bin/env python3
"""Batched EnvPool 1.4.0 development runner. Frozen policies receive only RGB callback and task."""
import argparse,hashlib,importlib,time,json,sys,pathlib,os
import numpy as np
import envpool
def run_batch(task,seeds,threads,make_policy,*,resolution=384,early=False,check_align=False,reverse_ids=False,group_camera=False):
 n=len(seeds);assert n and len(set(seeds))==n
 e=envpool.make_gymnasium('MetaWorld/'+task+'-v3',num_envs=n,num_threads=min(n,threads),seed=list(seeds),render_mode='rgb_array',render_width=resolution,render_height=resolution)
 assert list(e.config['env_seed'])==list(seeds),('seed mismatch',e.config['env_seed'],seeds)
 ids=np.arange(n,dtype=np.int32); e.reset()
 align=None
 if check_align and n>1:
  def renders(i):return e.render(env_ids=i,camera_id=0)
  fwd=renders(ids); rev=renders(ids[::-1].copy()); solo=np.stack([renders([i])[0] for i in ids])
  def chk(a,b):
   d=np.abs(a.astype(np.int16)-b.astype(np.int16));return int(np.count_nonzero(d)),int(d.max())
  rdelta=chk(fwd,rev[::-1]);sdelta=chk(fwd,solo)
  distinct=len({hashlib.sha256(im.tobytes()).hexdigest() for im in solo})
  assert distinct==n and rdelta[0]<=16*n and rdelta[1]<=10 and sdelta[0]<=16*n and sdelta[1]<=10,(task,distinct,rdelta,sdelta)
  align=dict(distinct=distinct,reverse=rdelta,single=sdelta)
 camera_cache={}
 def camera(slot):
  def rgb(cam=0):
   cam=int(cam)
   # Camera reads in fixed-homing tasks align at common simulation steps.
   # Cache only for this physics step; never serve one slot's pixels to another.
   if group_camera and task!='StickPull':
    if cam not in camera_cache:camera_cache[cam]=e.render(env_ids=ids,camera_id=cam)
    return camera_cache[cam][slot].copy()
   return e.render(env_ids=np.array([slot],dtype=np.int32),camera_id=cam)[0].copy()
  return rgb
 policies=[make_policy(task) for _ in ids]
 generators=[p.actions(camera(i)) for i,p in enumerate(policies)]
 dig=[hashlib.sha256() for _ in ids]
 assert all(type(p).__name__=='Guarded' for p in policies),'Guarded actor required for batched action validation'
 # The frozen Guarded generator validates dtype/finite/shape/range once per action;
 # evaluator avoids duplicate per-slot NumPy reductions while still hashing submitted float32 bytes.
 actions=np.zeros((n,4),np.float32);reward=[0.]*n;win=[False]*n;last=[False]*n;steps=[0]*n;first=[0]*n;finished=0
 all_mask=(1<<n)-1
 ordering=ids[::-1].copy() if reverse_ids else ids
 sim_steps=0; beginning=time.perf_counter()
 try:
  for i in range(500):
   camera_cache.clear()
   for j in range(n):
    if finished&(1<<j):actions[j].fill(0);continue
    actions[j]=next(generators[j]);dig[j].update(actions[j].tobytes())
   _,r,term,trunc,info=e.step(actions[ordering] if reverse_ids else actions,ordering)
   returned=info['env_id'];success=info['success'];seen=0
   assert len(returned)==n
   # Validate exact permutation and route responses via their actual slot IDs.
   for idx,j0 in enumerate(returned):
    j=int(j0);assert 0<=j<n
    bit=1<<j;assert not(seen&bit);seen|=bit
    if finished&bit:continue
    reward[j]+=float(r[idx]);steps[j]+=1;last[j]=bool(success[idx])
    if last[j] and not win[j]:first[j]=steps[j];win[j]=True
    if term[idx] or trunc[idx] or (early and win[j]):finished|=bit
   assert seen==all_mask
   sim_steps+=n
   if finished==all_mask:break
  seconds=time.perf_counter()-beginning
 finally:e.close()
 rows=[dict(task=task,seed=s,steps=int(steps[j]),success=bool(win[j]),last_success=bool(last[j]),first_success=int(first[j]) if first[j] else None,return_=round(float(reward[j]),4),error=policies[j].last_error,actions_sha256=dig[j].hexdigest()) for j,s in enumerate(seeds)]
 return rows,dict(batch=n,threads=min(n,threads),rollout_s=seconds,sim_steps=sim_steps,alignment=align)
def load_dev(path,limit):
 # Read only preregistered dev values. A separate JSON with dev seeds may be used.
 obj=json.loads(pathlib.Path(path).read_text());seeds=obj['dev'];assert len(seeds)==len(set(seeds)) and limit<=len(seeds);return seeds[:limit]
def main():
 p=argparse.ArgumentParser();p.add_argument('--policy-dir',required=True);p.add_argument('--dev-json');p.add_argument('--count',type=int,default=12);p.add_argument('--tasks',nargs='+');p.add_argument('--batches',nargs='+',type=int,default=[1,4,12]);p.add_argument('--threads',type=int,default=3);p.add_argument('--reverse-ids',action='store_true');p.add_argument('--check-align',action='store_true');p.add_argument('--group-camera',action='store_true');p.add_argument('--early',action='store_true');p.add_argument('--compare');p.add_argument('--out',required=True);a=p.parse_args()
 sys.path.insert(0,str(pathlib.Path(a.policy_dir).resolve()));sys.dont_write_bytecode=True
 from dispatch import make_policy
 from tasks import TASKS,DEV
 seeds=load_dev(a.dev_json,a.count) if a.dev_json else DEV[:a.count]; assert len(seeds)==a.count
 tasks=a.tasks or TASKS
 out={'policy_dir':a.policy_dir,'mode':'early-any' if a.early else 'full500','seeds':seeds,'runs':{}}
 for batch in a.batches:
  t0=time.perf_counter();allrows=[];metrics=[]
  for t in tasks:
   for j in range(0,len(seeds),batch):
    rows,m=run_batch(t,seeds[j:j+batch],a.threads,make_policy,early=a.early,check_align=a.check_align,reverse_ids=a.reverse_ids,group_camera=a.group_camera)
    allrows+=rows;metrics.append(m)
  elapsed=time.perf_counter()-t0;out['runs'][str(batch)]=dict(rows=allrows,metrics=metrics,wall_s=elapsed,episodes_per_s=len(allrows)/elapsed,any=sum(x['success'] for x in allrows),last=sum(x['last_success'] for x in allrows))
  print('batch',batch,'elapsed',round(elapsed,3),'eps/s',round(len(allrows)/elapsed,2),'any/last',out['runs'][str(batch)]['any'],out['runs'][str(batch)]['last'],flush=True)
 if a.compare:
  base=json.loads(pathlib.Path(a.compare).read_text());ix={(r['task'],r['seed']):r for r in base}
  for run in out['runs'].values():
   comparisons=[]; fields=['success','last_success','steps','first_success','return_','error','actions_sha256']
   for r in run['rows']:
    b=ix[(r['task'],r['seed'])];diff=[k for k in fields if r[k]!=b[k]]
    if diff:comparisons.append(dict(task=r['task'],seed=r['seed'],diff=diff))
   run['sequential_mismatches']=comparisons
  print('mismatches',[len(v['sequential_mismatches']) for v in out['runs'].values()],flush=True)
 pathlib.Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
