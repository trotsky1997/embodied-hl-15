#!/usr/bin/env python3
"""Sustained, matched 500-step cold-vs-persistent benchmark; only preregistered dev roots.
Policy Guarded validates action shape, dtype, finite/range. Evaluator keeps ID checks and SHA.
"""
import argparse, concurrent.futures as cf, hashlib, json, multiprocessing as mp, pathlib, sys, time, random, statistics
import numpy as np
import envpool
TASKS=['Assembly','Disassemble','Basketball','BinPicking','BoxClose','PegInsertSide','StickPush','StickPull','PickPlaceWall','ShelfPlace']
KEYS=['success','last_success','steps','first_success','return_','error','actions_sha256','reset_state_sha256','frame_sha256']

def make_env(task,seeds):
 e=envpool.make_gymnasium('MetaWorld/'+task+'-v3',num_envs=len(seeds),num_threads=1,seed=list(seeds),render_mode='rgb_array',render_width=384,render_height=384)
 assert list(e.config['env_seed'])==list(seeds)
 return e

def reset_and_roll(e,task,seeds,episode,make_policy,n_prior):
 n=len(seeds); ids=np.arange(n,dtype=np.int32); all_mask=(1<<n)-1
 for _ in range(n_prior):e.reset()
 obs,inf=e.reset()
 reset_ids=list(map(int,inf['env_id']));assert sorted(reset_ids)==list(range(n))
 state={j:hashlib.sha256(obs[k].tobytes()).hexdigest() for k,j in enumerate(reset_ids)}
 frames=[[] for _ in seeds]; slot_ids=[np.array([j],np.int32) for j in range(n)]
 def camera(j):
  def image(cam=0):
   x=e.render(env_ids=slot_ids[j],camera_id=int(cam))[0].copy()
   frames[j].append([step,int(cam),hashlib.sha256(x.tobytes()).hexdigest()])
   return x
  return image
 policies=[make_policy(task) for _ in seeds]
 # Both frozen actors use Guarded: its generator validates shape/finite/range/dtype on every yield.
 # No redundant validation in this evaluator; the precondition is explicit and checked.
 assert all(type(p).__name__=='Guarded' for p in policies)
 generators=[p.actions(camera(j)) for j,p in enumerate(policies)]
 dig=[hashlib.sha256() for _ in seeds]
 A=np.zeros((n,4),np.float32)
 total=[0.0]*n;first=[0]*n;last=[False]*n;length=[0]*n;finished=0
 for step in range(500):
  for j,g in enumerate(generators):
   if (finished>>j)&1:A[j].fill(0);continue
   # Guarded already returns contiguous float32; digest exact action bytes submitted.
   A[j]=next(g);dig[j].update(A[j].tobytes())
  _, rewards, term,trunc,info=e.step(A,ids)
  returned=info['env_id'];success=info['success'];seen=0
  assert len(returned)==n
  for idx,j0 in enumerate(returned):
   j=int(j0);assert 0<=j<n
   bit=1<<j;assert not (seen&bit);seen|=bit
   if finished&bit:continue
   total[j]+=float(rewards[idx]);length[j]+=1;last[j]=bool(success[idx])
   if last[j] and not first[j]:first[j]=length[j]
   if term[idx] or trunc[idx]:finished|=bit
  assert seen==all_mask
  if finished==all_mask:break
 return [dict(task=task,seed=seed,reset_index=episode,steps=length[j],success=bool(first[j]),last_success=last[j],first_success=first[j] or None,return_=round(total[j],4),error=policies[j].last_error,actions_sha256=dig[j].hexdigest(),reset_state_sha256=state[j],frame_sha256=frames[j]) for j,seed in enumerate(seeds)]

def stream(job):
 task,seeds,episodes,warm,path=job
 sys.path.insert(0,path);sys.dont_write_bytecode=True
 from dispatch import make_policy
 e=None
 if warm:e=make_env(task,seeds)
 rows=[]
 try:
  for i in range(episodes):
   if not warm:e=make_env(task,seeds)
   try:rows+=reset_and_roll(e,task,seeds,i,make_policy,0 if warm else i)
   finally:
    if not warm:e.close();e=None
 finally:
  if e is not None:e.close()
 return rows

def hashdir(path):
 return {str(p.relative_to(path)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(pathlib.Path(path).glob('*')) if p.is_file()}
def compare(ref,rows):
 ix={(r['task'],r['seed'],r['reset_index']):r for r in ref}
 assert len(ix)==len(ref)==len(rows) and len({(x['task'],x['seed'],x['reset_index']) for x in rows})==len(rows)
 mismatch=[]
 for x in rows:
  key=(x['task'],x['seed'],x['reset_index']);r=ix[key]
  diff=[k for k in KEYS if r[k]!=x[k]]
  if diff:mismatch.append(dict(key=key,fields=diff))
 return mismatch

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--v1',required=True);p.add_argument('--v2',required=True);p.add_argument('--prereg',required=True);p.add_argument('--roots',type=int,default=4);p.add_argument('--resets',type=int,default=8);p.add_argument('--slots',type=int,default=2);p.add_argument('--pilot',nargs='+',type=int,default=[10,12,14,16]);p.add_argument('--chosen-workers',type=int);p.add_argument('--rep',type=int,default=3);p.add_argument('--out',required=True);a=p.parse_args()
 paths={k:str(pathlib.Path(getattr(a,k)).resolve()) for k in ('v1','v2')}; vision=pathlib.Path(paths['v2']).parent/'vision';
 if vision.is_dir():paths['vision']=str(vision)
 hash_before={k:hashdir(v) for k,v in paths.items()}
 roots=json.loads(pathlib.Path(a.prereg).read_text())['dev'][:a.roots];assert len(roots)==a.roots and len(set(roots))==len(roots)
 assert a.roots>=a.slots and a.resets>0
 output=pathlib.Path(a.out); report=dict(runtime_hashes=hash_before,roots=roots,tasks=TASKS,resets=a.resets,pilot=[],replications=[],comparisons=[])
 references={}
 def measurement(policy,warm,workers,slots,tag,detailed=False):
  groups=[roots[i:i+slots] for i in range(0,len(roots),slots)]
  jobs=[(t,ss,a.resets,warm,paths[policy]) for t in TASKS for ss in groups]
  t0=time.perf_counter()
  # Fresh spawned pool for every timing, including 1-worker baseline.
  # Prevents actor-module contamination and counts process creation for every config.
  rows=[]
  with cf.ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn')) as q:
   for rr in q.map(stream,jobs):rows+=rr
  dt=time.perf_counter()-t0;n=len(rows);success=sum(x['success'] for x in rows)
  same_policy_mismatch=compare(references[policy],rows) if policy in references else []
  if policy not in references:references[policy]=rows
  result=dict(tag=tag,policy=policy,warm=warm,workers=workers,slots=slots,jobs=len(jobs),n=n,wall_s=dt,eps_per_s=n/dt,successful_eps_s=success/dt,any=success,final=sum(x['last_success'] for x in rows),mismatches=same_policy_mismatch)
  result['rows']=rows
  assert hash_before=={k:hashdir(v) for k,v in paths.items()},'runtime source mutated'
  print(tag,'eps/s',round(n/dt,2),'success/s',round(success/dt,2),'any/final',result['any'],result['final'],'mismatches',len(same_policy_mismatch),flush=True)
  return result
 if a.chosen_workers is None:
  # Heldout-free worker selection pilot; timed replications are independent of selection.
  for w in a.pilot:
   result=measurement('v2',True,w,a.slots,'pilot-warm-v2-'+str(w));report['pilot'].append(result);output.write_text(json.dumps(report,indent=2)+'\n')
  selected=max(report['pilot'],key=lambda x:x['eps_per_s'])['workers']
 else:selected=a.chosen_workers
 report['selected_workers']=selected
 # Full cold V1 single worker / one slot as serial baseline; matched resource configurations isolate algorithm and warm reuse.
 configs=[('v1',False,1,1,'v1-cold-serial'),('v1',False,selected,a.slots,'v1-cold-matched'),('v1',True,selected,a.slots,'v1-warm-matched'),('v2',False,selected,a.slots,'v2-cold-matched'),('v2',True,selected,a.slots,'v2-warm-matched')]
 if 'vision' in paths:configs.append(('vision',True,selected,a.slots,'vision-warm-matched'))
 for k in range(a.rep):
  order=configs[:];random.Random(10103+k).shuffle(order)
  for pol,warm,w,slots,name in order:
   r=measurement(pol,warm,w,slots,'rep'+str(k+1)+'-'+name);r['config']=name;r['rep']=k+1;report['replications'].append(r);output.write_text(json.dumps(report,indent=2)+'\n')
 # Cross-version differences separately noted; same frozen actor consistency is the primary parity invariant.
 if 'v1'in references and 'v2'in references:
  cross=compare(references['v1'],references['v2']);report['v1_v2_mismatches']=cross
 if 'v1' in references and 'vision' in references:report['v1_vision_mismatches']=compare(references['v1'],references['vision'])
 if a.rep:
  med={name:{'median_eps_per_s':statistics.median(x['eps_per_s'] for x in report['replications'] if x['config']==name),'median_successful_eps_s':statistics.median(x['successful_eps_s'] for x in report['replications'] if x['config']==name),'wall_seconds':[x['wall_s'] for x in report['replications'] if x['config']==name]} for *_,name in configs}
  report['medians']=med
  report['speedup_v2_warm_over_v1_cold_serial']=med['v2-warm-matched']['median_eps_per_s']/med['v1-cold-serial']['median_eps_per_s']
  report['warm_reuse_at_matched_v2']=med['v2-warm-matched']['median_eps_per_s']/med['v2-cold-matched']['median_eps_per_s']
  report['v2_over_v1_warm_matched']=med['v2-warm-matched']['median_eps_per_s']/med['v1-warm-matched']['median_eps_per_s']
  print('MEDIANS',json.dumps({k:report[k] for k in ('medians','speedup_v2_warm_over_v1_cold_serial','warm_reuse_at_matched_v2','v2_over_v1_warm_matched')}),flush=True)
 output.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
