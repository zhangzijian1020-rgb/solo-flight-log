"""翼尖装置：按真机的构型放样生成。
先把机翼在接口站位切齐，取出那里的真实翼型，再沿一条空间曲线（脊线）往外放样，弦长、后掠、厚度逐站变化，
所以根部和机翼是同一个截面，没有台阶；弯折处是连续圆弧，不是硬折。
坐标：x 向前，y 向上，z 向外（右翼为正）；单位米。"""
import numpy as np, math
N=36                       # 每个截面的点数（上表面 + 下表面）
def cutz(P,U,ex,z,sg,cut):
    """用 |Z|=z 的平面切开一侧机翼，只留内侧"""
    sw=lambda Q:Q[:,:,[2,1,0]]
    F,B=cut(sw(P)*np.array([sg,1,1.]),U,ex,z); Q=B[0]*np.array([sg,1,1.]); return sw(Q),B[1],B[2]
def section(P,z,sg):
    """平面 |Z|=z 和网格的交线，返回线段 (k,2,3)"""
    s=P[:,:,2]*sg-z; m=(s.min(1)<0)&(s.max(1)>0); out=[]
    for t,d in zip(P[m],s[m]):
        q=[t[a]+(t[b]-t[a])*(d[a]/(d[a]-d[b])) for a,b in((0,1),(1,2),(2,0)) if d[a]*d[b]<0]
        if len(q)==2: out.append(q)
    return np.array(out)
def naca(t):
    """对称翼型，归一化弦长：返回 N 个 (c, h)，从后缘沿上表面到前缘，再沿下表面回到后缘"""
    b=np.linspace(0,math.pi,N//2+1); c=.5*(1+np.cos(b)); y=5*t*(.2969*np.sqrt(c)-.126*c-.3516*c**2+.2843*c**3-.1036*c**4); return np.r_[np.c_[c,y],np.c_[c[::-1][1:-1],-y[::-1][1:-1]]]
def root_foil(S):
    """把交线整理成同一种排列：c=0 前缘、1 后缘，h 是相对弦线的高度 / 弦长。上下表面取交线的包络"""
    Q=S.reshape(-1,3); i,j=np.argmax(Q[:,0]),np.argmin(Q[:,0]); le,te=Q[i],Q[j]; ch=le[0]-te[0]; c=(le[0]-S[:,:,0])/ch; h=(S[:,:,1]-(le[1]+(te[1]-le[1])*c))/ch
    T=naca(.1); half=N//2; up=np.zeros(N); dn=np.zeros(N)
    for k in range(N):
        q=min(max(T[k,0],.002),.998); a,b=c[:,0],c[:,1]; m=(np.minimum(a,b)<=q)&(np.maximum(a,b)>=q)&(np.abs(a-b)>1e-7)
        if m.any(): v=h[m,0]+(h[m,1]-h[m,0])*(q-a[m])/(b[m]-a[m]); up[k]=v.max(); dn[k]=v.min()
    H=np.where(np.arange(N)<=half,up,dn); H[0]=0; H[half]=0; return le,te,ch,np.c_[T[:,0],H]
def smooth(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*(3-2*t)
def loft(ST,sg,cap=True):
    """ST：一串站位，每个是 dict(o=前缘点, d=弦向单位向量(前缘→后缘), n=厚度方向, c=弦长, f=翼型)。返回三角形和顶点法线"""
    R=np.array([[s['o']+s['d']*s['c']*q[0]+s['n']*s['c']*q[1] for q in s['f']] for s in ST]); m,n=R.shape[:2]
    a=np.roll(R,-1,1)-np.roll(R,1,1); b=np.empty_like(R); b[1:-1]=R[2:]-R[:-2]; b[0]=R[1]-R[0]; b[-1]=R[-1]-R[-2]; NN=np.cross(a,b); NN/=np.maximum(np.linalg.norm(NN,axis=2,keepdims=True),1e-9)
    cen=R.mean(1,keepdims=True); s=np.sign(((R-cen)*NN).sum()); NN*=s
    T=[];TN=[]
    for i in range(m-1):
        for j in range(n):
            k=(j+1)%n; q=[(i,j),(i+1,j),(i+1,k),(i,k)]
            for tr in((0,1,2),(0,2,3)): T.append([R[q[u]] for u in tr]); TN.append([NN[q[u]] for u in tr])
    if cap:
        e=R[-1]; c0=e.mean(0); h=N//2; ax=np.cross(ST[-1]['d'],ST[-1]['n']); ax=ax*np.sign(((c0-R[-2].mean(0))*ax).sum())
        for j in range(1,h): 
            a_,b_=j,(n-j)%n; c_,d_=j-1,(n-j+1)%n
            for tr in((e[c_],e[a_],e[b_]),(e[c_],e[b_],e[d_])): T.append(list(tr)); TN.append([ax]*3)
        T.append([e[h-1],e[h],e[(n-h+1)%n]]); TN.append([ax]*3)
    T=np.array(T); TN=np.array(TN); g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=(g*TN.sum(1)).sum(1)<0; T[f]=T[f][:,[0,2,1]]; TN[f]=TN[f][:,[0,2,1]]
    return T,TN
def spine(z0,y0,slope,R,cant,H,n1=10,n2=12):
    """后视图里的脊线：从机翼上反方向出发，经半径 R 的圆弧转到 cant（与水平面的夹角），再直着升到总高 H。返回 [(z,y,角度,弧长)]"""
    a0=math.atan(slope); a1=cant; out=[]; s=0
    if abs(a1-a0)>1e-6 and R>0:
        sg=1 if a1>a0 else -1; cz,cy=z0-math.sin(a0)*R*sg,y0+math.cos(a0)*R*sg
        for i in range(n1+1): a=a0+(a1-a0)*i/n1; out.append((cz+math.sin(a)*R*sg,cy-math.cos(a)*R*sg,a,abs(a-a0)*R))
    else: out.append((z0,y0,a0,0))
    z,y,a,s=out[-1]; rem=(H-(y-y0))/math.sin(a1) if abs(math.sin(a1))>1e-3 else H
    for i in range(1,n2+1): t=rem*i/n2; out.append((z+math.cos(a1)*t,y+math.sin(a1)*t,a1,s+t))
    return out
def device(le,te,foil,ch,sp,xle,chord,thick,sg,sm=.35,twist=0,toe=0):
    """沿脊线放样。xle(u)：前缘向后退多少米；chord(u)：弦长；u 为归一化弧长"""
    L=sp[-1][3]; ST=[]; t0=np.ptp(foil[:,1])
    for z,y,a,s in sp:
        u=s/L; f1=naca(thick(u)); w=1-smooth(0,sm,u); f=np.c_[foil[:,0],foil[:,1]*w*(1 if t0>0 else 0)+f1[:,1]*(1-w)]
        dy=(te[1]-le[1])*w                               # 根部保持机翼自己的安装角
        o=np.array([le[0]-xle(u),y,z*sg]); d=np.array([-chord(u),dy*math.cos(a),0]); d/=np.linalg.norm(d); n=np.array([0,math.cos(a),-math.sin(a)*sg]); ST.append(dict(o=o,d=d,n=n,c=chord(u),f=f))
    return ST
# ---------------------------------------------------------------- 各型号
from scipy.interpolate import PchipInterpolator as PC
lin=lambda a,b:(lambda u:a+(b-a)*u)
def blade(le,te,foil,ch,sp,sg,xle,chord,thick,sm=.35,paint0=0.,sign=1,root=True):
    ST=device(le,te,foil,ch,sp,xle,chord,thick,sg,sm); T,TN=loft(ST,sg); L=sp[-1][3]
    return T
def flat(le,te,foil,ch,sg,z,LE,TE,Y,tcr,n=26,sm=.5):
    """平直的斜削翼尖（777-300ER、787）：前后缘各是一条光滑曲线，末端收圆"""
    zz=z[0]+(z[-1]-z[0])*(1-np.cos(np.linspace(0,math.pi/2,n)[::-1]))[::-1]*1.0 if False else np.linspace(z[0],z[-1],n); fl,ft,fy=PC(z,LE),PC(z,TE),PC(z,Y); ST=[]
    sl=np.gradient(fy(zz),zz)
    for i,q in enumerate(zz):
        u=(q-z[0])/(z[-1]-z[0]); w=1-smooth(0,sm,u); f1=naca(tcr(u)); f=np.c_[foil[:,0],foil[:,1]*w+f1[:,1]*(1-w)]; c=float(fl(q)-ft(q)); a=math.atan(sl[i]); dy=(te[1]-le[1])*w
        d=np.array([-c,dy,0]); d/=np.linalg.norm(d); ST.append(dict(o=np.array([float(fl(q)),float(fy(q)),q*sg]),d=d,n=np.array([0,math.cos(a),-math.sin(a)*sg]),c=c,f=f))
    return loft(ST,sg)[0]
D2=math.pi/180
def tip(kind,le,te,foil,ch,z0,sl,sg):
    """返回 [(三角形, 部件符号)]：+1 上翼片 / 平尖，-1 下翼片"""
    y0=le[1]
    if kind=='blended':      # 737NG 融合式小翼：大半径弯起，高约 2.4 米，外倾约 13°
        sp=spine(z0,y0,sl,.95,77*D2,2.42,14,12); return [(blade(le,te,foil,ch,sp,sg,lambda u:.10*u+1.50*u**1.25,lambda u:ch*(1-u)+.50*u-.10*math.sin(math.pi*u),lin(.10,.085)),1)]
    if kind=='ssw':          # 分叉弯刀小翼：上翼片的尖端往后弯成弯刀形，下面再伸出一片短的
        sp=spine(z0,y0,sl,.95,77*D2,2.52,14,18); up=blade(le,te,foil,ch,sp,sg,lambda u:.10*u+1.46*u**1.25+.52*max(0,(u-.80)/.20)**2,lambda u:(ch*(1-u)+.52*u-.08*math.sin(math.pi*u))*(1-.72*max(0,(u-.80)/.20)**1.8),lin(.10,.08))
        k=5; z,y,a,s=sp[k]; u=s/sp[-1][3]; cc=ch*(1-u)+.5*u; o=np.array([le[0]-(.10*u+1.46*u**1.25)-.30*cc,y+.02,z-.02]); L=1.08; b=-50*D2; sp2=[(o[2]+math.cos(b)*L*t,o[1]+math.sin(b)*L*t,b,L*t) for t in np.linspace(0,1,15)]; f=naca(.09)
        lo=blade(o,o-np.array([cc*.62,0,0]),f,cc*.62,sp2,sg,lambda u:.48*u+.50*u**2.2,lambda u:(cc*.62)*(1-u)**.75*.86+.10,lin(.09,.07)); return [(up,1),(lo,-1)]
    if kind=='max':          # 737 MAX 双羽式：上下两片共用一个根部，都往外撇、往后掠
        sp=spine(z0,y0,sl,.42,71*D2,2.10,10,14); up=blade(le,te,foil,ch,sp,sg,lambda u:.06*u+1.52*u**1.12+.20*max(0,(u-.82)/.18)**2,lambda u:(ch*1.02*(1-u)+.50*u-.06*math.sin(math.pi*u))*(1-.42*max(0,(u-.82)/.18)**1.6),lin(.10,.08))
        k=3; z,y,a,s=sp[k]; o=np.array([le[0]-.16,y0+.05,z0+.10]); L=1.24; b=-41*D2; sp2=[(o[2]+math.cos(b)*L*t,o[1]+math.sin(b)*L*t,b,L*t) for t in np.linspace(0,1,15)]; f=naca(.095); c1=ch*.86
        lo=blade(o,o-np.array([c1,0,0]),f,c1,sp2,sg,lambda u:.92*u**1.08+.13*max(0,(u-.8)/.2)**2,lambda u:(c1*(1-u)+.40*u)*(1-.40*max(0,(u-.8)/.2)**1.6),lin(.095,.08)); return [(up,1),(lo,-1)]
    if kind=='c919':         # C919：弯起半径大、后掠大，比 A320 的鲨鳍矮
        sp=spine(z0,y0,sl,1.30,66*D2,1.86,14,12); return [(blade(le,te,foil,ch,sp,sg,lambda u:.35*u+1.62*u**1.5,lambda u:ch*(1-u)**1.02+.42*u,lin(.11,.085)),1)]
    if kind=='a330':         # A330：小半径折起、外倾大
        sp=spine(z0,y0,sl,.80,56*D2,1.72,10,12); return [(blade(le,te,foil,ch,sp,sg,lambda u:.25*u+2.55*u**1.05,lambda u:ch*(1-u)+.98*u-.10*math.sin(math.pi*u),lin(.10,.075)),1)]
    if kind=='rake787': return [(flat(le,te,foil,ch,sg,[z0,27.2,27.8,28.4,29.0,29.5,29.82,30.02],[le[0],-9.60,-10.24,-11.0,-11.90,-12.80,-13.50,-14.08],[te[0],-11.79,-12.12,-12.53,-13.06,-13.62,-14.02,-14.30],[y0,3.42,3.52,3.62,3.72,3.81,3.87,3.91],lambda u:.12-.03*u),0)]
    if kind=='rake777': return [(flat(le,te,foil,ch,sg,[z0,30.2,30.7,31.2,31.7,32.1,32.4],[le[0],-14.93,-15.38,-15.98,-16.70,-17.36,-17.98],[te[0],-16.90,-17.21,-17.56,-17.96,-18.31,-18.60],[y0,1.52,1.58,1.64,1.70,1.745,1.78],lambda u:.10-.02*u),0)]
CFG={'b738':('blended',16.66),'b737':('blended',16.66),'b738s':('ssw',16.66),'b38m':('max',16.93),'b39m':('max',16.93),'c919':('c919',16.26),'a333':('a330',28.05),'a332':('a330',28.05),'b788':('rake787',26.6),'b789':('rake787',26.6),'b77w':('rake777',29.6)}
def apply(mid,P,U,pt,tx,nm,names,cut,WING,LIP,WINGLET,PYLON):
    if mid not in CFG: return P,U,pt,tx,nm
    kind,z0=CFG[mid]; k=pt!=WINGLET; J=[]; P,U,pt,tx,nm=P[k],U[k],pt[k],tx[k],nm[k]; new=[]
    for sg in(1,-1):
        m=np.isin(pt,[WING,LIP,PYLON])&(P[:,:,2].max(1)*sg>z0-3 if sg>0 else -P[:,:,2].min(1)>z0-3)&(P.mean(1)[:,2]*sg>0); q=P[m]
        S,S2=section(q,z0-.02,sg),section(q,z0-.5,sg); le,te,ch,foil=root_foil(S); l2=S2.reshape(-1,3)[np.argmax(S2.reshape(-1,3)[:,0])]; sl=(le[1]-l2[1])/.48; le=np.array([le[0],le[1],z0]); te=np.array([te[0],te[1],z0]); J.append(le[1])
        a,b,c=cutz(P[m],U[m],[pt[m],tx[m],nm[m]],z0,sg,cut); P,U,pt,tx,nm=np.concatenate([P[~m],a]),np.concatenate([U[~m],b]),np.r_[pt[~m],c[0]],np.r_[tx[~m],c[1]],np.r_[nm[~m],c[2]]
        for T,s in tip(kind,le,te,foil,ch,z0,sl,sg): new.append((T,'tip%s'%('+' if s>0 else '-' if s<0 else '0'),WINGLET if s else WING))
    for T,n,p in new:
        if n not in names: names.append(n)
        P=np.concatenate([P,T]); U=np.concatenate([U,np.zeros((len(T),3,2))]); pt=np.r_[pt,np.full(len(T),p)]; tx=np.r_[tx,np.full(len(T),-1)]; nm=np.r_[nm,np.full(len(T),names.index(n))]
    JOINT[mid]=(float(np.mean(J)),z0); return P,U,pt,tx,nm

# 接口处的高度和位置：给涂装坐标用（上翼片 0→1，下翼片 0→-1；另一个坐标是弦向 0→1）
JOINT={'sharklet':(1.12,16.30),'fence':(1.16,16.30),'a359':(3.12,29.95)}
def coords(V,mw,yj,fence=False):
    """V 已经平移过；yj：接口高度。返回 (高度坐标, 弦向坐标)"""
    q=V[mw]; h=np.zeros(len(q)); c=np.zeros(len(q)); up=q[:,1].max()-yj; dn=yj-q[:,1].min(); y=q[:,1]-yj
    h=np.where(y>=0,y/max(up,.05),y/max(dn,.05) if dn>.25 else 0)
    for sd in(1,-1):
        for half in(1,-1):
            m=(q[:,2]*sd>0)&((h>=0) if half>0 else (h<0))
            if m.sum()<8: continue
            a=np.abs(h[m]); x=q[m,0]; B=np.linspace(0,1,15); L=[];T=[];C=[]
            for b0,b1 in zip(B[:-1],B[1:]):
                k=(a>=b0-.03)&(a<=b1+.03)
                if k.sum()>1: L.append(x[k].max()); T.append(x[k].min()); C.append((b0+b1)/2)
            if not C: continue
            l,t=np.interp(a,C,L),np.interp(a,C,T); c[m]=np.clip((l-x)/np.maximum(l-t,.05),0,1)
    if fence: z=np.abs(q[:,2]); pl=z>16.72; h=np.where(pl,np.where(h>=0,np.maximum(h,.14),np.minimum(h,-.14)),0)      # 端板整片上色，翼尖的灯罩不上
    return h,c
