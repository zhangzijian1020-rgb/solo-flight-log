"""把 FlightGear 的开源机型整理成网站用的高清网格（v2）。
坐标：米，+X 机头，+Y 上，+Z 右翼；原点在机身长度中点、机身轴线高度。
每个顶点：位置 int16×3、法线 int8×3、部件号 uint8、贴图坐标 uint16×2、涂装坐标 int16×2、环境遮蔽 uint8。"""
import sys, os, re, math, json, gzip, struct, numpy as np
sys.path.insert(0,'/home/claude/acx2'); sys.path.insert(0,'/home/claude/acx')
from acuv import load, T
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
BODY,WING,HSTAB,FIN,COWL,METAL,FAN,PYLON,WINGLET,GLASS,DARK,LIP=range(12)
PN="BODY WING HSTAB FIN COWL METAL FAN PYLON WINGLET GLASS DARK LIP".split()
I=np.eye(4)
OUT='/home/claude/acx2/models/'
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
# ---------------- 三角形汤：P[M,3,3] N[M,3,3] U[M,3,2] part[M] tex[M] ----------------
def smooth_normals(P,ang=38,weld=2e-3):
    """按位置焊接，夹角小于 ang 的相邻面共用法线（面积 × 角度加权）"""
    M=len(P); q=np.round(P.reshape(-1,3)/weld).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.reshape(-1)
    fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(fn,axis=1); fu=nrm(fn)
    a=np.zeros((M,3))
    for k in range(3):
        e1=nrm(P[:,(k+1)%3]-P[:,k]); e2=nrm(P[:,(k+2)%3]-P[:,k]); a[:,k]=np.arccos(np.clip((e1*e2).sum(1),-1,1))
    w=(a*ar[:,None]).reshape(-1); f=np.repeat(np.arange(M),3); order=np.argsort(inv,kind='stable'); si=inv[order]
    st=np.r_[0,np.nonzero(np.diff(si))[0]+1]; en=np.r_[st[1:],len(si)]
    N=np.zeros((M*3,3)); ct=math.cos(math.radians(ang))
    for s,e in zip(st,en):
        idx=order[s:e]; ff=f[idx]; nn=fu[ff]
        if e-s==1: N[idx]=nn; continue
        G=nn@nn.T>ct; N[idx]=(G*w[idx][None,:])@nn
    bad=np.linalg.norm(N,axis=1)<1e-9; N[bad]=fu[f[bad]]
    return nrm(N).reshape(M,3,3)
def pn_subdiv(P,N,U,ex):
    """PN 三角形细分一次：边中点按法线鼓起来，低面数机身变圆滑"""
    def mid(i,j):
        a,b=P[:,i],P[:,j]; na,nb=N[:,i],N[:,j]; d=b-a
        # 三次边界曲线中点
        p=(a+b)/2-( ((d*na).sum(1,keepdims=True)*na)-((d*nb).sum(1,keepdims=True)*nb) )/8*1.0
        n=nrm(na+nb); return p,n,(U[:,i]+U[:,j])/2
    ab,bc,ca=mid(0,1),mid(1,2),mid(2,0)
    t=lambda x,y,z:np.stack([x,y,z],1)
    A=[(P[:,i],N[:,i],U[:,i]) for i in range(3)]
    tr=[(A[0],ab,ca),(ab,A[1],bc),(ca,bc,A[2]),(ab,bc,ca)]
    return (np.concatenate([t(x[0],y[0],z[0]) for x,y,z in tr]),np.concatenate([t(x[1],y[1],z[1]) for x,y,z in tr]),np.concatenate([t(x[2],y[2],z[2]) for x,y,z in tr]),[np.concatenate([e]*4) for e in ex])
def cut(P,U,ex,x):
    """用平面 X=x 切开三角形；返回 (前半, 后半)"""
    s=P[:,:,0]-x; pos=(s>=0).sum(1)
    F=[P[pos==3],U[pos==3],[e[pos==3] for e in ex]]; B=[P[pos==0],U[pos==0],[e[pos==0] for e in ex]]
    m=(pos==1)|(pos==2); Pm,Um,sm=P[m],U[m],s[m]; exm=[e[m] for e in ex]
    fp,fu,fe,bp,bu,be=[],[],[],[],[],[]
    for i in range(len(Pm)):
        p,u,d=Pm[i],Um[i],sm[i]; single=[k for k in range(3) if (d[k]>=0)==((d>=0).sum()==1)][0]
        a,b,c=single,(single+1)%3,(single+2)%3
        t1=d[a]/(d[a]-d[b]); t2=d[a]/(d[a]-d[c]); p1=p[a]+(p[b]-p[a])*t1; p2=p[a]+(p[c]-p[a])*t2; u1=u[a]+(u[b]-u[a])*t1; u2=u[a]+(u[c]-u[a])*t2
        S=([p[a],p1,p2],[u[a],u1,u2]); D=[([p1,p[b],p[c]],[u1,u[b],u[c]]),([p1,p[c],p2],[u1,u[c],u2])]
        front=d[a]>=0
        for lst,isf in ((  [S],front),(D,not front)):
            for pp,uu in lst: (fp if isf else bp).append(pp); (fu if isf else bu).append(uu); (fe if isf else be).append(i)
    def j(X,pp,uu,ee):
        if pp: X[0]=np.concatenate([X[0],np.array(pp)]); X[1]=np.concatenate([X[1],np.array(uu)]); X[2]=[np.concatenate([e,q[ee]]) for e,q in zip(X[2],exm)]
        return X
    return j(F,fp,fu,fe),j(B,bp,bu,be)
def loops(P,weld=1e-3):
    from collections import defaultdict
    q=np.round(P.reshape(-1,3)/weld).astype(np.int64); u,idx,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); V=P.reshape(-1,3)[idx]; F=inv.reshape(-1,3)
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    D=set(); cnt=defaultdict(int)
    for a,b,c in F.tolist():
        for x,y in ((a,b),(b,c),(c,a)): D.add((x,y)); cnt[(min(x,y),max(x,y))]+=1
    nx=defaultdict(list)
    for (x,y),n in cnt.items():
        if n==1: (nx[x].append(y) if (x,y) in D else nx[y].append(x))
    used=set(); out=[]
    for s in list(nx):
        if s in used: continue
        lp=[s]; used.add(s); c=s
        while True:
            n=[k for k in nx[c] if k not in used]
            if not n: break
            c=n[0]; used.add(c); lp.append(c)
        if len(lp)>=4: out.append(V[lp])
    return out
def sample(P,n,seed=1):
    ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); k=np.random.default_rng(seed).choice(len(P),n,p=ar/ar.sum()); r=np.random.default_rng(seed+1).random((n,2)); m=r.sum(1)>1; r[m]=1-r[m]
    return P[k,0]+(P[k,1]-P[k,0])*r[:,:1]+(P[k,2]-P[k,0])*r[:,1:]
def profile(S):
    xn,xt=S[:,0].max(),S[:,0].min(); L=xn-xt; st=np.arange(0,L+.2,.2); pr=np.full((len(st),3),np.nan)
    d=xn-S[:,0]; o=np.argsort(d); d=d[o]; S=S[o]
    for i,s in enumerate(st):
        a,b=np.searchsorted(d,[s-.18,s+.18])
        if b-a<12: continue
        q=S[a:b]; pr[i]=[q[:,1].max(),q[:,1].min(),np.abs(q[:,2]).max()]
    ok=~np.isnan(pr[:,0]); R=np.median(pr[ok&(st>.25*L)&(st<.7*L),2])
    for i in range(len(st)):
        if ok[i]:
            a,b=np.searchsorted(d,[st[i]-.18,st[i]+.18]); q=S[a:b]; up=q[q[:,1]>=pr[i,0]-1.15*min(R,pr[i,2])]
            if len(up)>5: pr[i,2]=np.abs(up[:,2]).max()
    for j in range(3): pr[:,j]=np.interp(st,st[ok],pr[ok,j])
    k=np.ones(3)/3
    for j in range(3): pr[1:-1,j]=np.convolve(pr[:,j],k,'same')[1:-1]
    return xn,L,st,pr,float(R)
