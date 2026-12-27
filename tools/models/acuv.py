import sys, os, re, math, numpy as np
sys.path.insert(0,'/home/claude/acx')
from ac3d import parse, walk
from asm import T
S3='/home/claude/src3d/'
import mapbox_earcut as _ec
def tri(Q):
    """多边形三角化。舱窗、舱门周围是凹多边形，扇形切分会把洞盖住，要用耳切法"""
    n=len(Q)
    if n==3: return [(0,1,2)]
    R=np.roll(Q,-1,0); N=np.array([((Q[:,1]-R[:,1])*(Q[:,2]+R[:,2])).sum(),((Q[:,2]-R[:,2])*(Q[:,0]+R[:,0])).sum(),((Q[:,0]-R[:,0])*(Q[:,1]+R[:,1])).sum()]); l=np.linalg.norm(N)
    fan=[(0,k,k+1) for k in range(1,n-1)]
    if l<1e-12: return fan
    N/=l; e1=R-Q; e2=np.roll(e1,-1,0); cr=np.cross(e1,e2)@N
    if n==4:
        if (cr>-1e-12).all(): return fan
        k=int(np.argmin(cr)); k=(k+1)%4                      # 凹四边形：从凹点切
        return [(k,(k+1)%4,(k+2)%4),(k,(k+2)%4,(k+3)%4)]
    if (cr>-1e-9*l).all(): return fan
    a=np.array([1.,0,0]) if abs(N[0])<.8 else np.array([0,1.,0]); u=np.cross(N,a); u/=np.linalg.norm(u); v=np.cross(N,u); p=np.c_[Q@u,Q@v]
    r=_ec.triangulate_float64(p,np.array([n],np.uint32)).reshape(-1,3)
    if len(r)==0: return fan
    out=[]
    for a,b,c in r.tolist():
        if np.cross(Q[b]-Q[a],Q[c]-Q[a])@N<0: b,c=c,b
        out.append((a,b,c))
    return out
def load(path, M=None):
    """每个物体：dict(name, V[N,3], F[M,3], UV[M,3,2], tex, mat, crease)；坐标：+X 机头 +Y 上 +Z 右翼"""
    if M is None: M=np.eye(4)
    full=path if path.startswith('/') else S3+path
    root,mats=parse(full); out=[]; d=os.path.dirname(full)
    for o,wv in walk(root):
        if wv is None or not o.surfs: continue
        fg=np.c_[wv[:,0],-wv[:,2],wv[:,1]]; fg=fg@M[:3,:3].T+M[:3,3]
        P=np.c_[-fg[:,0],fg[:,2],fg[:,1]]
        F=[];UV=[];MT=[];TW=[]
        for f,m,refs in o.surfs:
            if (f&15)!=0 or len(refs)<3: continue
            for a,b,c in tri(P[[r[0] for r in refs]]):
                F.append((refs[a][0],refs[b][0],refs[c][0])); UV.append((refs[a][1:],refs[b][1:],refs[c][1:])); MT.append(m); TW.append((f>>4)&3)
        if not F: continue
        tex=os.path.join(d,o.tex) if o.tex else ''
        out.append(dict(name=o.name,V=P,F=np.array(F),UV=np.array(UV,float),tex=os.path.normpath(tex) if tex else '',mat=np.array(MT),mats=mats,crease=o.crease,path=o.path,two=np.array(TW)))
    return out
