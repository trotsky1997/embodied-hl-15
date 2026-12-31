"""StickPush specialist: RGB segmentation, calibrated open-loop tool grasp and contact path. API: actions(task,image)."""
import numpy as np
from policy import vision,world
PARAM=dict(grip_x=.015, grip_h=.063, approach_h=.24, contact_h=.159, cross_y=-.005, push_x=.0, push_y=.0, cap_h=.17, handle_dy=-.095, speed=.7, lift=.29)
def actions(task,image):
 assert task=='StickPush'
 p=PARAM
 pos=np.array([-.5,.4,.5])
 def move(xy,z,grip,dwell=6,speed=None):
  target=np.clip(np.r_[xy,z],[-.5,.4,.05],[.5,1,.5])
  sp=p['speed'] if speed is None else speed
  for _ in range(200):
   d=target-pos
   if max(abs(d))<.00001:break
   a=np.clip(d/.01,-sp,sp);pos[:]+=.01*a;yield np.r_[a,grip]
  for _ in range(dwell):yield np.array([0.,0.,0.,grip])
 for _ in range(35):yield np.array([0.,0.,1.,-1.])
 for _ in range(65):yield np.array([-1.,-1.,0.,-1.])
 v=vision(image()); stick=next(x for x in v['lightblue'] if x[1]<228);s=world(stick,.025)+[p['grip_x'],0]
 cap=world(v['teal'][0],p['cap_h']);vs=[a for a in v['green'] if a[1]>238]
 goal=world(vs[0],.132) if vs else cap+[.11,-.073]
 h=cap+[0,p['handle_dy']]
 yield from move(s,.24,-1)
 yield from move(s,p['grip_h'],-1,12)
 yield from move(s,p['grip_h'],1,18)
 yield from move(s,p['lift'],1,8)
 yield from move(h+[-.16,p['cross_y']],p['approach_h'],1)
 yield from move(h+[-.16,p['cross_y']],p['contact_h'],1)
 yield from move(h+[-.04,p['cross_y']],p['contact_h'],1)
 yield from move(goal+[p['push_x'],p['push_y']],p['contact_h'],1)
 while True:yield np.array([0,0,0,1.])
