"""RGB-only timed gravity delivery. Wait with ball on table; execute continuous grasp/drop late."""
import numpy as np
from policy import locate
RELEASE_STEP=488
HEIGHT=.39
NEAR=.115
STAGE=.15
DWELL=12
def actions(task,image):
 assert task=='Basketball'
 lo=np.array([-.5,.4,.05]);hi=np.array([.5,1,.5]);home=np.array([.5,.4,.5])
 def path(im):
  # Construct bounded Cartesian commands only from visible geometry and known self-issued path.
  s,g,_,_=locate(task,im);pos=home.copy();aa=[]
  def go(xy,z,grip,n=0,speed=1):
   target=np.clip(np.r_[xy,z],lo,hi)
   for _ in range(150):
    d=target-pos
    if max(abs(d))<1e-6:break
    u=np.clip(d/.01,-speed,speed);pos[:]+=.01*u;aa.append(np.r_[u,grip])
   aa.extend(np.array([0.,0.,0.,grip]) for _ in range(n))
  go(s,.29,-1,2);go(s,.06,-1,6,.7);go(s,.06,1,14,.7)
  if np.linalg.norm(s-g)<NEAR:
   front=s+[0,-.115];go(front,.075,1,6,.7);go(front,.35,1,6,.7)
  else:go(s,.35,1,6,.8)
  go(g+[0,-STAGE],HEIGHT,1,DWELL,.8);go(g,HEIGHT,1,3,.8)
  return aa,pos,g
 t=0
 for _ in range(55):t+=1;yield np.array([1.,-1.,1.,-1.])
 initial,_,_=path(image())
 # The known episode time budget informs waiting, while ball is on table and jaw open.
 # Leave a small coordination margin, recapture before moving and recompute path.
 wait=max(0,RELEASE_STEP-t-len(initial)-70)
 for _ in range(wait):t+=1;yield np.array([0.,0.,0.,-1.])
 aa,pos,g=path(image())
 while t+len(aa)<RELEASE_STEP:t+=1;yield np.array([0.,0.,0.,-1.])
 for a in aa:t+=1;yield a
 for _ in range(7):yield np.array([0.,0.,0.,-1.])
 target=np.clip(np.r_[g,.48],lo,hi)
 for _ in range(150):
  d=target-pos
  if max(abs(d))<1e-6:break
  a=np.clip(d/.01,-.6,.6);pos[:]+=.01*a;yield np.r_[a,-1.]
 while True:yield np.array([0.,0.,0.,-1.])
