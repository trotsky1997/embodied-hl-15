"""Runtime RGB only; development sweep over compact trajectory motion/dwell settings."""
import numpy as np
from policy import locate
# Task-local parameters selected on development seeds only.
CONFIG={'Assembly': {'CENTER_HOME': True, 'HOMING': 34, 'SPEED': 0.8, 'APPROACH': 0.18, 'LIFT': 0.35, 'DW': [5, 12, 20, 10, 5, 10, 15, 20]}, 'Disassemble': {'CENTER_HOME': True, 'HOMING': 0, 'SPEED': 1.0, 'APPROACH': 0.18, 'LIFT': 0.24, 'DW': [1, 5, 10, 2, 1, 5, 5, 5]}, 'PegInsertSide': {'CENTER_HOME': True, 'HOMING': 20, 'SPEED': 1.0, 'APPROACH': 0.18, 'LIFT': 0.24, 'DW': [1, 5, 10, 2, 1, 5, 5, 5]}, 'ShelfPlace': {'CENTER_HOME': False, 'HOMING': 55, 'SPEED': 1.0, 'APPROACH': 0.18, 'LIFT': 0.24, 'DW': [1, 5, 10, 2, 1, 5, 5, 5]}, 'BinPicking': {'CENTER_HOME': False, 'HOMING': 55, 'SPEED': 1.0, 'APPROACH': 0.18, 'LIFT': 0.24, 'DW': [1, 5, 10, 2, 1, 5, 5, 5]}}
def actions(task,image):
 c=CONFIG[task]
 HOMING,CENTER_HOME,SPEED,LIFT,APPROACH,DW=(c[k] for k in ("HOMING","CENTER_HOME","SPEED","LIFT","APPROACH","DW"))
 pos=np.array([0. if CENTER_HOME else .5,max(.4,(.4 if task=='Disassemble' else .6)-HOMING*.01) if CENTER_HOME else .4,min(.5,.2+HOMING*.01) if CENTER_HOME else .5])
 lo=np.array([-.5,.4,.07 if task=='BinPicking' else .05]);hi=np.array([.5,1,.5])
 for _ in range(HOMING):yield np.array([0. if CENTER_HOME else 1.,-1.,1.,-1.])
 s,g,z0,z1=locate(task,image())
 if task=='BinPicking':
  s[1]=np.clip(s[1],g[1]-.029,g[1]+.029)
  z0=.07
 way=[]
 def go(xy,z,grip,dwell): way.append((np.r_[xy,z],grip,dwell))
 go(s,APPROACH,-1,DW[0]);go(s,z0,-1,DW[1]);go(s,z0,1,DW[2])
 if task=='Disassemble':
  go(s,.41,1,DW[3])
 elif task=='PegInsertSide':
  go(s,LIFT,1,DW[3]);go(g+[.15,0],.30,1,DW[4]);go(g+[.15,0],z1,1,DW[5]);go(g,z1,1,DW[6])
 elif task=='ShelfPlace':
  go(s,LIFT,1,DW[3]);go(g+[0,-.15],z1+.03,1,DW[4]);go(g,z1,1,DW[5]);go(g,z1,-1,DW[7])
 else:
  go(s,LIFT,1,DW[3]);go(g,LIFT,1,DW[4]);go(g,z1,1,DW[5]);go(g,z1,-1,DW[7])
 for target,grip,dwell in way:
  target=np.clip(target,lo,hi)
  for _ in range(140):
   d=target-pos
   if np.max(np.abs(d))<1e-6:break
   a=np.clip(d/.01,-SPEED,SPEED);pos+=.01*a;yield np.r_[a,grip]
  for _ in range(dwell):yield np.array([0.,0.,0.,grip])
 while True: yield np.array([0.,0.,0.,0 if task=='BinPicking' else (-1 if task=='Assembly' else 1)])
