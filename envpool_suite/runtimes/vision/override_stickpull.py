"""No sim import or score access. Measure colored tool, goal, container; grasp, insert and pull."""
import numpy as np
from policy import locate, vision, world,components
SRCX=.010; SRCY=0.; INX=-.025; Z=.149; FX=-.027; FY=-.018; SPEED=.65; MODE='xy'; SERVO=True; SGAIN=.8
def cap(im):
    # The cap is a bright nearly circular patch above the colored thermos body.
    r,g,b=im.astype('int16').transpose(2,0,1); yy,xx=np.ogrid[:384,:384]
    cand=components((r>227)&(g>227)&(b>227)&(xx>180)&(xx<376)&(yy>65)&(yy<201))
    cs=[v for v in cand if v[4]-v[3]>=7 and v[6]-v[5]>=7 and .65<(v[4]-v[3])/(v[6]-v[5]+1e-4)<1.45 and 40<v[0]<800]
    if cs:return world(cs[0],.31)
    return world(vision(im)['teal'][0],.17)
def actions(task,image):
    if task!='StickPull':raise ValueError(task)
    pos=np.array([-.5,.35,.5])
    def go(xy,z,grip,n=5,speed=.8):
        target=np.clip(np.r_[xy,z],[-.5,.35,.05],[.5,1,.5])
        for _ in range(130):
            d=target-pos
            if np.max(abs(d))<1e-6:break
            a=np.clip(d/.01,-speed,speed);pos[:]+=.01*a;yield np.r_[a,grip]
        for _ in range(n):yield np.array([0.,0.,0.,grip])
    for _ in range(35):yield np.array([0.,0.,1.,-1.])
    for _ in range(75):yield np.array([-1.,-1.,0.,-1.])
    s,g,z0,_=locate(task,image());s+=np.array([SRCX,SRCY])
    for xy,z,grip,n in [(s,.29,-1,5),(s,z0,-1,12),(s,z0,1,20),(s,.35,1,10)]:yield from go(xy,z,grip,n)
    handle=cap(image())+[0,-.09]
    for xy,z in [(handle+[-.105,0],.20),(handle+[-.100,0],Z),(handle+[INX,0],Z)]:yield from go(xy,z,1,6,.65)
    if MODE=='xy':yield from go([g[0]+FX,handle[1]],Z,1,8,SPEED)
    if MODE=='yx':yield from go([handle[0]+INX,g[1]+FY],Z,1,8,SPEED)
    yield from go(g+[FX,FY],Z,1,12,SPEED)
    if SERVO:
        for _ in range(4):
            body=cap(image()); error=g-(body+[0,-.09])
            # A rod inserted along x can transmit forward pressure, not tensile force.
            # Reversing x to chase the reference withdraws the rod from the handle.
            ex=max(0.,error[0])
            desired=np.array([max(pos[0]+min(ex*.8,.02),body[0]-.025),pos[1]+np.clip(error[1]*.55,-.014,.014)])
            if np.linalg.norm(desired-pos[:2])<.004:break
            yield from go(desired,Z,1,6,.40)
    while True:yield np.array([0.,0.,0.,1.])
