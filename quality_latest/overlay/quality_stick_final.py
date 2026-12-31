"""Camera-only RGB rod grasp and insertion, with adjustable approach/contact geometry."""
import numpy as np
from policy import locate
from override_stickpull import cap
from tip_geometry import tip
CONFIG=dict(home=55,speed=1.,dwell=.5,srcx=.010,z=.149,insertion=-.025,fx=-.027,fy=-.018,minx=.36,servo=4,sgain=.55,extra=0.,move_yfirst=False,holdx=True,extra_servo=0,retreat=.005,xgain=.2,tipmargin=.011,tipdelta=.012,tipcheck=.39,tipsteps=2)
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
 # Confirm real rod insertion through the aperture. A shallow, visually observed
 # rod end can slip out during settling. Extend it gently along the aperture
 # axis only for physically reachable near-side goals, not past the vessel rail.
 # Cap mesh upper plane is at .33m; perspective correct the previous .31 estimate.
 if g[0]<c['tipcheck']:
  for _ in range(c['tipsteps']):
   h0=cap(image());h=(h0-[0,.5])*((1.5-.33)/(1.5-.31))+[0,.5-.09]
   q=tip(image,h,pos)
   if q is None:break
   depth=q[0]-h[0]
   if depth>=c['tipmargin'] or abs(q[1]-h[1])>.04 or abs(q[2]-.132)>.04:break
   # An already centered rod crossing the aperture does not need seating.
   # Restrict recovery to visibly off-center shallow engagement or a shortfall.
   if abs(q[1]-h[1])<.015 and depth>=-.003:break
   # This translates the rod, not the bottle; avoid pressure toward the rail
   # by limiting travel to a small clearance while the gripper remains left.
   dx=min(c['tipdelta'],max(0,c['tipmargin']-depth))
   if dx<.002:break
   # Conservative placement envelope: assume the vessel could follow ALL
   # commanded rod translation through incidental friction. Do not risk
   # moving the vessel farther from the goal by more than the aperture scale.
   budget=np.sqrt(max(0.,.040**2-(h[1]-g[1])**2))-(h[0]-g[0])
   dx=min(dx,max(0.,budget))
   if dx<.002:break
   target=pos[:2]+[dx,0]
   if target[0]>h[0]-.03:break
   yield from mv(target,z,1,8,.35)
 while True:yield np.array([0.,0.,0.,1.])
