"""Runtime: static task instruction + one top RGB exposure + self-issued motion history. No sim imports."""
import numpy as np
from collections import deque
def components(m):
 h,w=m.shape; out=[]; m=m.copy()
 for y,x in zip(*np.where(m)):
  if not m[y,x]:continue
  m[y,x]=False;q=[(y,x)];xx=[];yy=[]
  while q:
   j,i=q.pop();yy.append(j);xx.append(i)
   for b,a in ((j-1,i),(j+1,i),(j,i-1),(j,i+1)):
    if 0<=b<h and 0<=a<w and m[b,a]:m[b,a]=False;q.append((b,a))
  if len(xx)>=4:out.append((len(xx),np.mean(xx),np.mean(yy),min(xx),max(xx),min(yy),max(yy)))
 return sorted(out,reverse=True)
def vision(im):
 h,w,_=im.shape;r,g,b=im.astype('int16').transpose(2,0,1);Y,X=np.ogrid[:h,:w];roi=(X>.07*w)&(X<.96*w)&(Y>.085*h)&(Y<.535*h)
 masks={'green':(g-r>65)&(g-b>60),'blue':(b-r>65)&(b-g>60),'red':(r-g>80)&(r-b>80)&(r>185),'pink':(r>210)&(g>70)&(g<205)&(abs(g-b)<13)&(r-g>55),'orange':(r>140)&(g>50)&(g<180)&(r-g>65)&(g-b>45),'white':(r>202)&(g>202)&(b>202)&(abs(r-b)<18),'gray':(abs(r-g)<6)&(abs(g-b)<6)&(r>72)&(r<180),'palegreen':(g>200)&(g-r>40)&(abs(b-r)<25),'lightblue':(b>170)&(b-g>25)&(g-r>18),'teal':(g-r>10)&(abs(b-g)<26)&(g>65)&(g<200)}
 return {k:components(v&roi) for k,v in masks.items()}
def world(c,z):
 # topview position (0,.5,1.5), 45 degree vertical field of view; shape fixed to 384 square.
 f=192/np.tan(np.pi/8);return np.array([(c[1]-191.5)*(1.5-z)/f,.5+(191.5-c[2])*(1.5-z)/f])
def locate(t,im):
 c=vision(im)
 def pick(k,z,select=lambda t:True):
  cs=[v for v in c[k] if select(v)]
  if not cs:raise ValueError('missing '+k)
  return world(cs[0],z)
 if t in ('Assembly','Disassemble'):
  s=pick('green',.025);g=pick('pink',.1);return s,g+[.13,0],.052,.075
 if t=='Basketball':return pick('orange',.032),pick('red',.25,lambda c:c[2]<125),.06,.28
 if t=='BinPicking':return pick('green',.04),pick('blue',.03),.07,.085
 if t=='BoxClose':
  def handle(height):return pick('gray',.09,lambda a:a[3]>70 and a[4]<300 and a[2]>128 and a[4]-a[3]>12 and a[6]-a[5]<height)
  try:s=handle(18)
  except ValueError:
   try:s=handle(26)
   except ValueError:
    # Lid can shift farther forward during homing; its dark-gray handle sits against a white lid.
    r,gg,b=im.astype('int16').transpose(2,0,1);Y,X=np.ogrid[:384,:384]
    mask=(abs(r-gg)<9)&(abs(gg-b)<9)&(r>55)&(r<180)&(X>55)&(X<320)&(Y>128)&(Y<270)
    cs=[v for v in components(mask) if v[4]-v[3]>12 and v[6]-v[5]<30 and v[4]-v[3]<76]
    if not cs:raise ValueError('missing extended handle')
    s=world(cs[0],.09)
  return s,pick('green',.135),.116,.157
 if t=='PegInsertSide':
  r,g,b=im.astype('int16').transpose(2,0,1);y,x=np.ogrid[:384,:384]
  cs=components((r>219)&(g>219)&(b>219)&(x>15)&(x<179)&(y>40)&(y<249))
  box=next((a for a in cs if a[4]-a[3]>40 and a[6]-a[5]>40),None)
  if box is None:raise ValueError('missing white peg housing')
  return pick('palegreen',.03)+[.032,0],world(box,.2)+[.160,0],.062,.177
 if t in ('StickPush','StickPull'):
  src=pick('lightblue',.025,lambda a:a[1]<228)
  vis=[a for a in c['green'] if a[1]>238]
  # If the marker is occluded by the tool, use its visible side of the thermos silhouette.
  goal=world(vis[0],.132 if t=='StickPush' else .02) if vis else pick('teal',.16)+[.11,-.073]
  return src-(np.array([.015,0]) if t=='StickPull' else 0),goal,.055,.14
 if t=='PickPlaceWall':return pick('red',.021,lambda a:a[1]<300),pick('blue',.17),.055,.22
 if t=='ShelfPlace':
  s=pick('blue',.035)
  # front opening lies below roof; front-most edge of first white shelf is visible.
  cs=[a for a in c['white'] if a[2]<127 and a[4]-a[3]>30 and a[1]>30 and a[1]<335]
  if not cs:raise ValueError('missing shelf')
  a=cs[0];v=list(a);v[2]=a[6];g=world(v,.25)+[0,.075];return s,g,.055,.304
 raise ValueError(t)
def stereo_goal(top,side,camera=4):
 f=192/np.tan(np.pi/8)
 a,b,c=((3.5,2.7,1) if camera==3 else (3.9,2.3,.6));ca,cb,cc=np.cos([a,b,c]);sa,sb,sc=np.sin([a,b,c]);rot=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
 x=vision(top)['blue'][0];r,g,b=side.astype('int16').transpose(2,0,1)
 blobs=components((b-r>60)&(b-g>60))
 p0=np.array([0.,.5,1.5]);p1=np.array({4:[.75,.075,.7],3:[.9,0,1.5],2:[1.3,-.2,1.1]}[camera]);u0=np.r_[(x[1]-191.5)/f,(191.5-x[2])/f,-1]
 for y in blobs:
  u1=rot@np.array([(y[1]-191.5)/(192/np.tan(np.pi/(8 if camera==3 else 6))),(191.5-y[2])/(192/np.tan(np.pi/(8 if camera==3 else 6))),-1])
  d=np.linalg.lstsq(np.array([u0,-u1]).T,p1-p0,rcond=None)[0];A=p0+d[0]*u0
  if 0<A[2]<.4 and np.linalg.norm(A-p1-d[1]*u1)<.025:return A
 return None
def plan(t,im,side=None,side_reader=None):
 s,g,z0,z1=locate(t,im);way=[];pt=None
 if t=='PickPlaceWall' and side is not None:
  pt=stereo_goal(im,side)
  if pt is None and side_reader:
   for k in (3,2):
    pt=stereo_goal(im,side_reader(k),k)
    if pt is not None:break
  if pt is not None:g=pt[:2];z1=pt[2]+.037
 def go(xy,z,grip,dwell=5):way.append((np.r_[xy,z],grip,dwell))
 go(s,.29,-1);go(s,z0,-1,12);go(s,z0,1,20);go(s,.35,1,10)
 if t=='Disassemble':go(s,.41,1,12)
 elif t=='PegInsertSide':
  go(g+[.15,0],.30,1);go(g+[.15,0],z1,1);go(g,z1,1,15)
 elif t in ('StickPull','StickPush'):
  # visually locate the thermos body beneath its greenish cylindrical cap.
  v=vision(im);cap=v['teal'][0];body=world(cap,.17);handle=body+[0,-.095]
  go(handle+[-.12,0],.19,1);go(handle+[-.10,0],.157,1);go(handle+[-.027,0],.157,1);go(g+[-.027,0],.157,1,10)
 elif t=='ShelfPlace':
  go(g+[0,-.15],z1+.03,1);go(g,z1,1,14)
 else:
  go(g,.37,1);go(g,z1,1,10)
  if t=='PickPlaceWall' and pt is None:
   # If corner view is occluded, sweep a ray through the visible goal disk.
   c=vision(im)['blue'][0]
   for zz in np.arange(.32,.035,-.025):go(world(c,zz),zz+.037,1,1)
 if t not in ('StickPull','StickPush','Disassemble','PickPlaceWall','PegInsertSide'):go(g,z1,-1,20)
 return way
class Policy:
 def __init__(self,task):
  self.task=task;self.pos=np.array([-.5 if task=='StickPush' else .5,.35 if task=='StickPull' else .4,.5]);self.low=np.array([-.5,self.pos[1],.07 if task=='BinPicking' else .05]);self.high=np.array([.5,1,.5]);self.last_error=None
 def actions(self,image):
  # Lift before homing away from the thermos; a diagonal rightward sweep can drag it.
  if self.task=='StickPush':
   for _ in range(35):yield np.array([0.,0.,1.,-1.])
   for _ in range(65):yield np.array([-1.,-1.,0.,-1.])
  else:
   for _ in range(76):yield np.array([1.,-1.,1.,-1.])
  try:w=plan(self.task,image(),image(4) if self.task=='PickPlaceWall' else None,image)
  except (ValueError,IndexError) as e:self.last_error=str(e);w=[]
  for target,grip,wait in w:
   target=np.clip(target,self.low,self.high)
   for _ in range(130):
    d=target-self.pos
    if np.max(abs(d))<1e-6:break
    a=np.clip(d/.01,-.8,.8);self.pos+=.01*a;yield np.r_[a,grip]
   for _ in range(wait):yield np.array([0.,0.,0.,grip])
  while True:yield np.array([0.,0.,0.,1.])
