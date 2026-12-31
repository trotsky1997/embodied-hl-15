"""RGB shelf geometry and stable physical release; open gripper retracts after placement."""
import numpy as np
from policy import locate,vision,world
def actions(task,image):
    if task!='ShelfPlace':raise ValueError(task)
    lo=np.array([-.5,.4,.05]);hi=np.array([.5,1,.5]);pos=np.array([.5,.4,.5])
    def move(xy,z,grip,dwell=6,speed=.8):
        target=np.clip(np.r_[xy,z],lo,hi)
        for _ in range(150):
            d=target-pos
            if max(abs(d))<1e-6:break
            a=np.clip(d/.01,-speed,speed);pos[:]+=.01*a;yield np.r_[a,grip]
        for _ in range(dwell):yield np.array([0.,0.,0.,grip])
    for _ in range(55):yield np.array([1.,-1.,1.,-1.])
    im=image();s,g,_,_=locate(task,im)
    # The lower visible shelf face spans ~70px; the higher roof spans ~130px.
    # Only use RGB silhouette and known camera calibration; choose lower face.
    blobs=[a for a in vision(im)['white'] if a[0]>300 and 45<a[4]-a[3]<100 and a[2]<145]
    if blobs:
        c=max(blobs,key=lambda a:a[6]);q=list(c);q[1]=(q[3]+q[4])/2;q[2]=q[6];g=world(q,.25)+[0,.105]
    yield from move(s,.18,-1,3,1.)
    yield from move(s,.055,-1,8,.65)
    yield from move(s,.055,1,12,.65)
    yield from move(s,.32,1,7,.8)
    target=g+[0,.025];zh=.36
    yield from move(target+[0,-.14],zh+.035,1,5,.8)
    yield from move(target+[0,-.06],zh,1,3,.6)
    yield from move(target,zh,1,7,.45)
    yield from move(target,zh,-1,12,.55)
    yield from move(target+[0,-.16],zh,-1,6,.55)
    while True:yield np.array([0.,0.,0.,-1.])
