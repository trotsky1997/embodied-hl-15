"""Physically clear a basketball from beneath hoop before lifting via frontal grasp."""
import numpy as np
from policy import locate,plan,vision,world
SIDE=-.12;BACK=.04;PUSH=.10;Z=.07;GRIP=-1.;NEAR=.076
def actions(task,image):
 assert task=='Basketball'
 pos=np.array([.5,.4,.5]);lo=np.array([-.5,.4,.05]);hi=np.array([.5,1,.5])
 def go(xy,z,grip,n=0,speed=1):
  target=np.clip(np.r_[xy,z],lo,hi)
  for _ in range(150):
   d=target-pos
   if max(abs(d))<1e-6:break
   a=np.clip(d/.01,-speed,speed);pos[:]+=.01*a;yield np.r_[a,grip]
  for _ in range(n):yield np.array([0.,0.,0.,grip])
 for _ in range(55):yield np.array([1.,-1.,1.,-1.])
 im=image();s,g,_,_=locate(task,im)
 if np.linalg.norm(s-g)<NEAR:
  back=s+[0,BACK];approach=back+[SIDE,0]
  yield from go(approach,.15,GRIP,2)
  yield from go(approach,Z,GRIP,2,.65)
  yield from go(back,Z,GRIP,3,.55)
  yield from go(back+[0,-PUSH],Z,GRIP,4,.45)
  yield from go(pos[:2]+[SIDE,-.04],.12,-1,2,.7)
  yield from go(pos[:2],.36,-1,5)
  im=image()
 for target,grip,n in plan(task,im):yield from go(target[:2],target[2],grip,round(n*.5))
 while True:yield np.array([0.,0.,0.,1.])
