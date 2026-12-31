"""Evaluator owns sim state and reward; policies do not receive them."""
import argparse,hashlib,json,time,sys,platform,pathlib
import envpool,numpy as np
from PIL import Image
from tasks import TASKS,DEV,TEST
from dispatch import make_policy
def run(task,seed,mode,trace=None,tape_dir=None):
 e=envpool.make_gymnasium('MetaWorld/'+task+'-v3',num_envs=1,num_threads=1,seed=seed,render_mode='rgb_array',render_width=384,render_height=384)
 e.reset()
 records=[]
 if tape_dir:tape_dir.mkdir(parents=True,exist_ok=False)
 def raw(camera=0):return e.render(camera_id=camera)[0].copy()
 def rgb(camera=0):
  frame=raw(camera)
  if tape_dir:
   name=f'{len(records):04d}.png'; Image.fromarray(frame).save(tape_dir/name)
   records.append(dict(step=i,camera=int(camera),file=name))
  return frame
 rng=np.random.default_rng(seed+7853);p=make_policy(task);gen=p.actions(rgb);wins=[];rs=[];metric=[];frames=[];dig=hashlib.sha256()
 for i in range(500):
  a=next(gen) if mode=='hl' else rng.uniform(-1,1,4) if mode=='random' else np.zeros(4)
  a=np.asarray(a,np.float32);dig.update(a.tobytes());_,r,term,trunc,info=e.step(a[None,:])
  wins.append(bool(info['success'][0]));rs.append(float(r[0]));metric.append([float(info[k][0]) for k in ('near_object','grasp_success','obj_to_target')])
  if trace and i in (75,140,170,190,210,235,260,280,310,340,370,400,450,499):frames.append((i,raw(),raw(4)))
  if term[0] or trunc[0]:break
 if tape_dir:(tape_dir/'tape.json').write_text(json.dumps(dict(task=task,seed=seed,steps=len(rs),actions_sha256=dig.hexdigest(),frames=records),indent=2))
 if trace:
  sheet=Image.new('RGB',(len(frames)*192,384))
  for j,(idx,im,side) in enumerate(frames):
   for y,a in [(0,im),(192,side)]:sheet.paste(Image.fromarray(a).resize((192,192)),(192*j,y))
  sheet.save(trace)
 return dict(task=task,seed=seed,mode=mode,success=any(wins),last_success=wins[-1],steps=len(rs),first_success=(wins.index(True)+1 if any(wins) else None),return_=round(sum(rs),4),near=max(v[0] for v in metric),grasp=max(v[1] for v in metric),min_dist=round(min(v[2] for v in metric),5),error=p.last_error,actions_sha256=dig.hexdigest())
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('split',choices=['dev','test']);ap.add_argument('--mode',choices=['hl','random','noop'],default='hl');ap.add_argument('--tasks',nargs='+',default=TASKS);ap.add_argument('--n',type=int);ap.add_argument('--trace',action='store_true');ap.add_argument('--tapes',action='store_true');ap.add_argument('--tag',required=True);args=ap.parse_args()
 seeds=(DEV if args.split=='dev' else TEST)[:args.n];out=pathlib.Path('runs')/args.tag;out.mkdir(parents=True,exist_ok=False)
 policy=pathlib.Path('policy.py').read_bytes();(out/'policy.py').write_bytes(policy);(out/'manifest.json').write_text(json.dumps({'tasks':args.tasks,'seeds':seeds,'mode':args.mode,'envpool':envpool.__version__,'platform':platform.platform(),'policy_sha256':hashlib.sha256(policy).hexdigest()},indent=2))
 import shutil
 from datetime import datetime,timezone
 src=out/'source';src.mkdir()
 files=[*map(pathlib.Path,['policy.py','dispatch.py','run.py','tasks.py'])]
 active=pathlib.Path('enabled_overrides.json')
 if active.exists():files+=[active,*[pathlib.Path(v+'.py') for v in set(json.loads(active.read_text()).values())]]
 hashes={}
 for f in files:shutil.copy2(f,src/f.name);hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 mp=out/'manifest.json';m=json.loads(mp.read_text());m.update(dict(split=args.split,metric='any official success within original 500 steps; final success also retained',started_utc=datetime.now(timezone.utc).isoformat(),source_sha256=hashes));mp.write_text(json.dumps(m,indent=2))
 with (out/'rows.jsonl').open('w') as f:
  for t in args.tasks:
   for seed in seeds:
    v=run(t,seed,args.mode,(out/(t+'.jpg')) if args.trace and seed==seeds[0] else None,(out/'tapes'/t) if args.tapes and seed==seeds[0] else None);f.write(json.dumps(v)+'\n');f.flush();print(t,seed,v['success'],v['return_'],v['grasp'],v['min_dist'],v['error'],flush=True)
