"""RGB-only peg insertion with physical roof geometry and bounded visual correction."""
import numpy as np
from policy import locate,components,world
CONFIG=[.0,-.01,.0]
def actions(task,image):
 assert task=='PegInsertSide'
 pos=np.array([0.,.4,.4]);lo=np.array([-.5,.4,.05]);hi=np.array([.5,1,.5])
 for _ in range(20):yield np.array([0.,-1.,1.,-1.])
 s,g,z0,z1=locate(task,image())
 g+=CONFIG[:2];z1+=CONFIG[2]
 def move(xy,z,grip,dwell=3,sp=1.):
  target=np.clip(np.r_[xy,z],lo,hi)
  for _ in range(140):
   d=target-pos
   if max(abs(d))<1e-6:break
   a=np.clip(d/.01,-sp,sp);pos[:]+=.01*a;yield np.r_[a,grip]
  for _ in range(dwell):yield np.array([0.,0.,0.,grip])
 for xy,z,grip,n in [(s,.18,-1,1),(s,z0,-1,5),(s,z0,1,10),(s,.24,1,2),(g+[.15,0],.30,1,1),(g+[.15,0],z1,1,5),(g,z1,1,5)]:yield from move(xy,z,grip,n)
 while True:yield np.array([0.,0.,0.,1.])
