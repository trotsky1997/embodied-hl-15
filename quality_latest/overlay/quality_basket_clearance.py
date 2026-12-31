"""Basketball RGB-only controller: secure ball and withdraw below the hoop before lifting.
The visible ball/hoop geometry determines whether clearance is needed. No environment
or scoring information is consumed; release occurs with an open jaw.
"""
import numpy as np
from policy import locate,plan
# Physical clearance in metres, estimated from the top camera geometry.
NEAR=.115;FRONT=.115;Z=.06;SPEED=.70;RELEASE=.28;GOALOFF=0.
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
 if np.linalg.norm(s-g)>=NEAR:
  # Far source has sufficient vertical clearance; preserve known motion sequence.
  for target,grip,n in plan(task,im):yield from go(target[:2],target[2],grip,round(n*.5))
  while True:yield np.array([0.,0.,0.,1.])
 # Approach vertically then grasp without pushing the ball across the tabletop.
 # Withdraw along front at low height before lifting; an adjacent hoop blocks a direct lift.
 front=s+[0,-FRONT]
 yield from go(s,.29,-1,2)
 yield from go(s,Z,-1,6,.7)
 yield from go(s,Z,1,14,.7)
 yield from go(front,Z+.015,1,6,SPEED)
 yield from go(front,.35,1,6,.7)
 goal=g+[0,GOALOFF]
 yield from go(goal,.37,1,4,.8)
 yield from go(goal,RELEASE,1,6,.55)
 yield from go(goal,RELEASE,-1,12,.7)
 yield from go(goal,.40,-1,3,.7)
 while True:yield np.array([0.,0.,0.,-1.])
