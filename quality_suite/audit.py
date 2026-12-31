"""Frozen source RGB-only capture, offline re-execution without simulator or seed table."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil,os
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def capture(out,n):
 import numpy as np,envpool
 from PIL import Image
 prereg=json.loads((ROOT/'PREREGISTERED.json').read_text());fr=json.loads((ROOT/'FROZEN.json').read_text());src=ROOT/'runtimes/v3'
 assert {p.name:sha(p) for p in sorted(src.iterdir()) if p.suffix in ('.py','.json')}==fr['runtime']['v3']
 out.mkdir();shutil.copytree(src,out/'source',ignore=shutil.ignore_patterns('__pycache__'))
 sys.path.insert(0,str(out/'source'));from dispatch import make_policy
 rows=[]
 for t in prereg['tasks']:
  for s in prereg['fresh_dev'][:n]:
   e=envpool.make_gymnasium('MetaWorld/'+t+'-v3',num_envs=1,num_threads=1,seed=s,render_mode='rgb_array',render_width=384,render_height=384);e.reset();p=make_policy(t)
   tape=out/f'{t}-{len(rows):03d}';tape.mkdir();frames=[]
   def rgb(cam=0):
    im=e.render(camera_id=cam)[0].copy();name=f'{len(frames):03d}.png';Image.fromarray(im).save(tape/name)
    frames.append(dict(step=j,camera=cam,name=name,pixels=hashlib.sha256(im.tobytes()).hexdigest()))
    return im
   g=p.actions(rgb);a=hashlib.sha256();first=None;last=False
   for j in range(500):
    v=np.asarray(next(g),dtype=np.float32);a.update(v.tobytes());_,r,d,tr,info=e.step(v.reshape(1,4));last=bool(info['success'][0])
    if last and first is None:first=j+1
   e.close()
   row=dict(task=t,tape=tape.name,frames=frames,actions=a.hexdigest(),first=first,last=last,error=p.last_error);rows.append(row)
 (out/'manifest.json').write_text(json.dumps(dict(runtime=fr['runtime']['v3'],rows=rows),indent=2)+'\n')
 subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve()),'replay',str(out)],check=True)
def replay(out):
 import numpy as np
 from PIL import Image
 data=json.loads((out/'manifest.json').read_text());src=out/'source'
 assert all(sha(src/n)==h for n,h in data['runtime'].items())
 sys.path.insert(0,str(src))
 banned={'envpool','mujoco','gym','gymnasium','metaworld','torch','tensorflow','jax','openai','anthropic','requests','socket'}
 class Guard:
  def find_spec(self,name,path,target=None):
   if name.split('.')[0] in banned:raise RuntimeError('Forbidden: '+name)
 sys.meta_path.insert(0,Guard());from dispatch import make_policy
 rows=[]
 for row in data['rows']:
  tape=out/row['tape'];frames=row['frames'];ims=[]
  for r in frames:
   im=np.array(Image.open(tape/r['name']));assert hashlib.sha256(im.tobytes()).hexdigest()==r['pixels'];ims.append(im)
  def play(blank):
   c=0
   def img(cam=0):
    nonlocal c
    if c>=len(ims) or frames[c]['camera']!=cam or frames[c]['step']!=j:raise ValueError('camera calls diverged')
    k=c;c+=1;return np.zeros_like(ims[k]) if blank else ims[k].copy()
   obj=make_policy(row['task']);g=obj.actions(img);d=hashlib.sha256()
   for j in range(500):d.update(np.asarray(next(g),dtype=np.float32).tobytes())
   return d.hexdigest(),c
  d,c=play(False);assert d==row['actions'] and c==len(ims)
  try:q,c=play(True);altered=q!=d or c!=len(ims)
  except (ValueError,IndexError,StopIteration):altered=True
  rows.append(dict(task=row['task'],reads=len(ims),digest=d,blank_changes=altered))
 assert all(r['blank_changes'] for r in rows)
 res=dict(n=len(rows),frames=sum(r['reads'] for r in rows),steps=500*len(rows),all_match=True,all_blank_change=True,rows=rows)
 (out/'replay.json').write_text(json.dumps(res,indent=2)+'\n');print({k:v for k,v in res.items() if k!='rows'},flush=True)
if __name__=='__main__':
 mode=sys.argv[1];out=Path(sys.argv[2]).resolve()
 if mode=='capture':capture(out,int(sys.argv[3]))
 elif mode=='replay':replay(out)
