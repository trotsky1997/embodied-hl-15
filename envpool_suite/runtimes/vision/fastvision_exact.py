"""Exact mask semantics, on-demand channels and span labeling for 4-connected regions."""
import numpy as np
def components(m,xoff=0,yoff=0):
    # Detect row spans, union overlapping intervals on adjacent rows. Every pixel
    # contributes exactly once, including edge pixels, no morphology or downsampling here.
    p=np.pad(m.astype(np.int8,copy=False),((0,0),(1,1)))
    ys,xs=np.nonzero(np.diff(p,axis=1))
    starts=xs[0::2];stops=xs[1::2]-1; rows=ys[::2]
    n=len(rows)
    if not n:return []
    parent=list(range(n))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    row_start=0; prev_start=0; prev_end=0; prev_y=-2
    for k in range(n+1):
        if k<n and rows[k]==rows[row_start]:continue
        if rows[row_start]==prev_y+1:
            a=prev_start;b=row_start
            while a<prev_end and b<k:
                if stops[a]<starts[b]:a+=1
                elif stops[b]<starts[a]:b+=1
                else:
                    pa,pb=find(a),find(b)
                    if pa!=pb:parent[pb]=pa
                    if stops[a]<stops[b]:a+=1
                    else:b+=1
        prev_start,prev_end,prev_y=row_start,k,rows[row_start]
        row_start=k
    stats={}
    for i in range(n):
        root=find(i);a,b,y=int(starts[i])+xoff,int(stops[i])+xoff,int(rows[i])+yoff;count=b-a+1;sx=(a+b)*count/2;sy=y*count
        if root not in stats:stats[root]=[count,sx,sy,a,b,y,y]
        else:
            q=stats[root];q[0]+=count;q[1]+=sx;q[2]+=sy;q[3]=min(q[3],a);q[4]=max(q[4],b);q[5]=min(q[5],y);q[6]=max(q[6],y)
    return sorted([(n,sx/n,sy/n,x0,x1,y0,y1) for n,sx,sy,x0,x1,y0,y1 in stats.values() if n>=4],reverse=True)
class Vision:
    def __init__(self,im):
        h,w,_=im.shape
        self.x0=int(np.floor(.07*w))+1;self.x1=int(np.ceil(.96*w))
        self.y0=int(np.floor(.085*h))+1;self.y1=int(np.ceil(.535*h))
        self.r,self.g,self.b=im[self.y0:self.y1,self.x0:self.x1].astype('int16').transpose(2,0,1)
        self.cache={}
    def __getitem__(self,k):
        if k in self.cache:return self.cache[k]
        r,g,b=self.r,self.g,self.b
        if k=='green':m=(g-r>65)&(g-b>60)
        elif k=='blue':m=(b-r>65)&(b-g>60)
        elif k=='red':m=(r-g>80)&(r-b>80)&(r>185)
        elif k=='pink':m=(r>210)&(g>70)&(g<205)&(abs(g-b)<13)&(r-g>55)
        elif k=='orange':m=(r>140)&(g>50)&(g<180)&(r-g>65)&(g-b>45)
        elif k=='white':m=(r>202)&(g>202)&(b>202)&(abs(r-b)<18)
        elif k=='gray':m=(abs(r-g)<6)&(abs(g-b)<6)&(r>72)&(r<180)
        elif k=='palegreen':m=(g>200)&(g-r>40)&(abs(b-r)<25)
        elif k=='lightblue':m=(b>170)&(b-g>25)&(g-r>18)
        elif k=='teal':m=(g-r>10)&(abs(b-g)<26)&(g>65)&(g<200)
        else:raise KeyError(k)
        self.cache[k]=components(m,self.x0,self.y0);return self.cache[k]
def vision(im):return Vision(im)
