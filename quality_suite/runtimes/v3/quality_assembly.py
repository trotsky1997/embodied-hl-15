"""Visual alignment of nut bore above the peg, using RGB geometry and command history."""
import numpy as np
from policy import locate,vision,world
def actions(task,image):
 assert task=='Assembly'
 pos=np.array([.5,.4,.5]);lo=np.array([-.5,.4,.05]);hi=np.array([.5,1,.5])
 for _ in range(76):yield np.array([1.,-1.,1.,-1.])
 s,g,z0,z1=locate(task,image())
 def go(xy,z,grip,dwell=5,speed=.8):
  target=np.clip(np.r_[xy,z],lo,hi)
  for _ in range(140):
   d=target-pos
   if np.max(abs(d))<1e-6:break
   a=np.clip(d/.01,-speed,speed);pos[:]+=.01*a;yield np.r_[a,grip]
  for _ in range(dwell):yield np.array([0.,0.,0.,grip])
 yield from go(s,.29,-1)
 yield from go(s,z0,-1,12)
 yield from go(s,z0,1,20)
 yield from go(s,.35,1,10)
 yield from go(g,.18,1,8)
 peg=g-[.13,0]
 # Held round nut appears as compact white ring at known approximate height.
 for _ in range(2):
  im=image()
  candidates=[c for c in vision(im)['white'] if 18<c[4]-c[3]<70 and 17<c[6]-c[5]<70 and .65<(c[4]-c[3])/(c[6]-c[5])<1.5]
  if not candidates:break
  def cen(c):
   q=list(c);q[1]=(c[3]+c[4])/2;q[2]=(c[5]+c[6])/2
   return world(q,pos[2]-.033)
  q=min(candidates,key=lambda c:np.linalg.norm(cen(c)-peg))
  err=peg-cen(q)
  if np.linalg.norm(err)<.003:break
  if np.linalg.norm(err)>.06:break
  yield from go(pos[:2]+np.clip(err,-.022,.022),pos[2],1,6,.45)
 yield from go(pos[:2],z1,1,12,.30)
 yield from go(pos[:2],z1,-1,20)
 yield from go(pos[:2],.17,-1,5)
 while True:yield np.array([0.,0.,0.,-1.])
