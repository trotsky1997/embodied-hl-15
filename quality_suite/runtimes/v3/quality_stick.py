"""Camera-only RGB rod grasp and insertion, with adjustable approach/contact geometry."""
import numpy as np
from policy import locate
from override_stickpull import cap
CONFIG=dict(home=55,speed=1.,dwell=.5,srcx=.010,z=.149,insertion=-.025,fx=-.027,fy=-.018,minx=.36,servo=4,sgain=.55,extra=0.,move_yfirst=False,holdx=True,extra_servo=0,retreat=.005,xgain=.2)
def actions(task,image):
 assert task=='StickPull'
 c=CONFIG
 pos=np.array([-.5,.35,.5])
 def mv(xy,z,grip,n=6,sp=None):
  target=np.clip(np.r_[xy,z],[-.5,.35,.05],[.5,1,.5]);sp=c['speed'] if sp is None else min(sp,c['speed'])
  for _ in range(150):
   d=target-pos
   if max(abs(d))<1e-6:break
   a=np.clip(d/.01,-sp,sp);pos[:]+=.01*a;yield np.r_[a,grip]
  for _ in range(round(n*c['dwell'])):yield np.array([0.,0.,0.,grip])
 for _ in range(30):yield np.array([0.,0.,1.,-1.])
 for _ in range(c['home']):yield np.array([-1.,-1.,0.,-1.])
 s,g,z0,_=locate(task,image());s+=[c['srcx'],0]
 for xy,zz,grip,n in [(s,.29,-1,5),(s,z0,-1,12),(s,z0,1,20),(s,.35,1,10)]:yield from mv(xy,zz,grip,n)
 h=cap(image())+[0,-.09];z=c['z']
 c=c|dict(minx=.345,holdx=True,retreat=.002,servo=8) if g[0]<.390 else c|dict(minx=.36,holdx=False)
 for xy,zz in [(h+[-.105,0],.20),(h+[-.100,0],z),(h+[c['insertion'],0],z)]:yield from mv(xy,zz,1,6)
 xx=max(g[0]+c['fx'],c['minx'])
 if c['move_yfirst']:
  yield from mv([max(h[0]+c['insertion'],c['minx']),g[1]+c['fy']],z,1,6)
 else:
  yield from mv([xx+c['extra'],h[1]],z,1,6)
 yield from mv([xx,g[1]+c['fy']],z,1,6)
 x_hold=pos[0]
 for _ in range(c['servo']):
  h=cap(image())+[0,-.09];err=g-h
  ex=max(0.,err[0]);des=np.array([(max(x_hold-.015,pos[0]+np.clip(err[0]*c["xgain"],-c["retreat"],.02)) if c["holdx"] else max(pos[0]+min(ex*.8,.02),h[0]-.025)),pos[1]+np.clip(err[1]*c['sgain'],-.014,.014)])
  if np.linalg.norm(des-pos[:2])<.004:break
  yield from mv(des,z,1,6,.4)
 while True:yield np.array([0.,0.,0.,1.])
