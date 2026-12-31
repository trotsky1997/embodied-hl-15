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
 if t=='BoxClose':return pick('gray',.09,lambda a:a[3]>70 and a[4]<300 and a[2]>128 and a[4]-a[3]>12 and a[6]-a[5]<18),pick('green',.135),.116,.157
 if t=='PegInsertSide':return pick('palegreen',.03)+[.032,0],pick('red',.13,lambda a:a[1]<155)+[.13,0],.062,.158
 if t in ('StickPush','StickPull'):return pick('lightblue',.025)-[.02,0],pick('green',.132 if t=='StickPush' else .02,lambda a:a[1]>240),.055,.14
 if t=='PickPlaceWall':return pick('red',.021,lambda a:a[1]<300),pick('blue',.17),.055,.22
 if t=='ShelfPlace':
  s=pick('blue',.035)
  # front opening lies below roof; front-most edge of first white shelf is visible.
  cs=[a for a in c['white'] if a[2]<127 and a[4]-a[3]>30 and a[1]>30 and a[1]<335]
  if not cs:raise ValueError('missing shelf')
  a=cs[0];v=list(a);v[2]=a[6];g=world(v,.25)+[0,.075];return s,g,.055,.304
 raise ValueError(t)
def plan(t,im):
 s,g,z0,z1=locate(t,im);way=[]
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
 if t not in ('StickPull','StickPush','Disassemble','PickPlaceWall'):go(g,z1,-1,20)
 return way
class Policy:
 def __init__(self,task):
  self.task=task;self.pos=np.array([.5,.35 if task=='StickPull' else .4,.5]);self.low=np.array([-.5,self.pos[1],.07 if task=='BinPicking' else .05]);self.high=np.array([.5,1,.5]);self.last_error=None
 def actions(self,image):
  for _ in range(76):yield np.array([1.,-1.,1.,-1.])
  try:w=plan(self.task,image())
  except (ValueError,IndexError) as e:self.last_error=str(e);w=[]
  for target,grip,wait in w:
   target=np.clip(target,self.low,self.high)
   for _ in range(130):
    d=target-self.pos
    if np.max(abs(d))<1e-6:break
    a=np.clip(d/.01,-.8,.8);self.pos+=.01*a;yield np.r_[a,grip]
   for _ in range(wait):yield np.array([0.,0.,0.,grip])
  while True:yield np.array([0.,0.,0.,1.])
