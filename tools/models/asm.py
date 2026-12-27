import sys, re, math, numpy as np
sys.path.insert(0,'/home/claude/acx')
from ac3d import parse, walk
FG='/home/claude/fg/'
def rotm(h=0,p=0,r=0):
    h,p,r=[math.radians(a) for a in (h,p,r)]
    Rz=np.array([[math.cos(h),-math.sin(h),0],[math.sin(h),math.cos(h),0],[0,0,1]])
    Ry=np.array([[math.cos(p),0,math.sin(p)],[0,1,0],[-math.sin(p),0,math.cos(p)]])
    Rx=np.array([[1,0,0],[0,math.cos(r),-math.sin(r)],[0,math.sin(r),math.cos(r)]])
    return Rz@Ry@Rx
def T(x=0,y=0,z=0,h=0,p=0,r=0):
    M=np.eye(4); M[:3,:3]=rotm(h,p,r); M[:3,3]=[x,y,z]; return M
def load(path,M=None,tag=""):
    """returns list of (name, verts[N,3] in OUR frame (+X nose,+Y up,+Z right), tris[M,3], tag)"""
    if M is None: M=np.eye(4)
    root,mats=parse(FG+path); out=[]
    for o,wv in walk(root):
        if wv is None or not o.surfs: continue
        fg=np.c_[wv[:,0],-wv[:,2],wv[:,1]]            # AC -> FG (x aft, y right, z up)
        fg=fg@M[:3,:3].T+M[:3,3]
        P=np.c_[-fg[:,0],fg[:,2],fg[:,1]]              # FG -> ours
        tris=[]
        for f,m,refs in o.surfs:
            if (f&15)!=0 or len(refs)<3: continue
            ids=[r[0] for r in refs]
            for k in range(1,len(ids)-1): tris.append((ids[0],ids[k],ids[k+1]))
        if not tris: continue
        out.append((o.name,P,np.array(tris,dtype=np.int64),tag+":"+o.path))
    return out
