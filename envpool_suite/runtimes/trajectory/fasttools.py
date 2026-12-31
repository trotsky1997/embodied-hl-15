"""Faster static trajectory variants: RGB only, command history. No environment import."""
import numpy as np
from policy import plan,locate,vision,world
from override_stickpull import cap
TASKS=('StickPush','StickPull','Basketball','BoxClose','PickPlaceWall')
MODE='home'; SPEED=1.; DWELL=.5; RESET=.2
def actions(task,image):
    if task not in TASKS: raise ValueError(task)
    low=np.array([-.5,.35 if task=='StickPull' else .4,.05]);high=np.array([.5,1,.5])
    istool=task.startswith('Stick')
    if MODE=='short':
        pos=np.array([0.,.6,.5])
        for _ in range(30):yield np.array([0.,0.,1.,-1.])
    elif MODE=='home':
        pos=np.array([-.5 if istool else .5,low[1],.5])
        if istool:
            for _ in range(30):yield np.array([0.,0.,1.,-1.])
            for _ in range(55):yield np.array([-1.,-1.,0.,-1.])
        else:
            for _ in range(55):yield np.array([1.,-1.,1.,-1.])
    elif MODE=='direct':
        pos=np.array([0.,.6,RESET])
        for _ in range(5):yield np.array([0.,0.,0.,-1.])
    else:
        raise ValueError(MODE)
    im=image()
    def move(xy,z,grip,dwell=6,speed=None):
        target=np.clip(np.r_[xy,z],low,high);sp=SPEED if speed is None else min(SPEED,speed)
        for _ in range(180):
            d=target-pos
            if max(abs(d))<1e-6: break
            a=np.clip(d/.01,-sp,sp);pos[:]+=.01*a;yield np.r_[a,grip]
        for _ in range(round(dwell*DWELL)):yield np.array([0.,0.,0.,grip])
    if task=='StickPush':
        v=vision(im);stick=next(x for x in v['lightblue'] if x[1]<228);s=world(stick,.025)+[.015,0]
        cp=world(v['teal'][0],.17);vs=[a for a in v['green'] if a[1]>238];g=world(vs[0],.132) if vs else cp+[.11,-.073]
        h=cp+[0,-.095]
        for xy,z,grip,n in [(s,.24,-1,6),(s,.063,-1,12),(s,.063,1,18),(s,.29,1,8),(h+[-.16,-.005],.24,1,6),(h+[-.16,-.005],.159,1,6),(h+[-.04,-.005],.159,1,6),(g,.159,1,6)]:yield from move(xy,z,grip,n)
    elif task=='StickPull':
        s,g,z0,_=locate(task,im);s += [.010,0.]
        for xy,z,grip,n in [(s,.29,-1,5),(s,z0,-1,12),(s,z0,1,20),(s,.35,1,10)]:yield from move(xy,z,grip,n)
        h=cap(image())+[0,-.09]
        for xy,z in [(h+[-.105,0],.20),(h+[-.100,0],.149),(h+[-.025,0],.149),([g[0]-.027,h[1]],.149),(g+[-.027,-.018],.149)]:yield from move(xy,z,1,6)
        for _ in range(4):
            body=cap(image());error=g-(body+[0,-.09]);ex=max(0.,error[0])
            des=np.array([max(pos[0]+min(ex*.8,.02),body[0]-.025),pos[1]+np.clip(error[1]*.55,-.014,.014)])
            if np.linalg.norm(des-pos[:2])<.004:break
            yield from move(des,.149,1,6,.40)
    else:
        for target,grip,wait in plan(task,im,image(4) if task=='PickPlaceWall' else None,image):
            yield from move(target[:2],target[2],grip,wait)
    while True:yield np.array([0.,0.,0.,1.])
