"""RGB green rod-tip multiview localization, using fixed public camera calibration."""
import numpy as np
from policy import components
from itertools import combinations,product
def camera(cam):
 a,b,c=((3.5,2.7,1) if cam==3 else (3.9,2.3,.6));ca,cb,cc=np.cos([a,b,c]);sa,sb,sc=np.sin([a,b,c]);rot=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
 p=np.array({4:[.75,.075,.7],3:[.9,0,1.5],2:[1.3,-.2,1.1]}[cam]);f=192/np.tan(np.pi/(8 if cam==3 else 6))
 return p,rot,f
def rays(im,cam):
 p,R,f=camera(cam);r,g,b=im.astype('int16').transpose(2,0,1)
 ans=[]
 for a in components((g-r>60)&(g-b>60)):
  if not 4<=a[0]<=300:continue
  u=R@np.array([(a[1]-191.5)/f,(191.5-a[2])/f,-1.]);u/=np.linalg.norm(u)
  ans.append((p,u,a))
 return ans
def points(ims):
 out=[]
 for i,j in combinations(ims,2):
  for (p,u,a),(q,v,b) in product(rays(ims[i],i),rays(ims[j],j)):
   z=np.linalg.lstsq(np.array([u,-v]).T,q-p,rcond=None)[0];x=p+z[0]*u;y=q+z[1]*v;d=np.linalg.norm(x-y)
   if np.min(z)>0 and d<.045:
    out.append(((x+y)/2,d,(i,j),(a[1:3],b[1:3])))
 return sorted(out,key=lambda q:q[1])
def tip(image,h,pos):
 # Same green sphere appears as goal at table height; geometry excludes it.
 ims={k:image(k) for k in (2,3,4)}
 candidates=[(x,d) for x,d,*_ in points(ims) if .065<x[2]<.22 and abs(x[1]-h[1])<.08 and abs(x[0]-h[0])<.14]
 if not candidates:return None
 return min(candidates,key=lambda z:z[1]+.20*np.linalg.norm(z[0]-np.r_[h,.132]))[0]
