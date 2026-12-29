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
# ---------------------------------------------------------------- 737 MAX、C919：数字全部从厂家的图纸上量
# 波音《737 MAX Airplane Characteristics for Airport Planning》D6-38A004 Rev K（2025-07）：第 2-10 页三视图、第 2-14 页侧视图。
#   翼展 35.92 米，小翼总高 2.92 米（9 ft 7 in），上羽离地 5.72～6.07 米，下羽离地 2.79～3.15 米。
#   上羽和水平面夹角 60°，下羽 28.6°；两片的翼尖都到 35.92 米这条线。
# 表里每一行：(离接口的高度或深度, 前缘, 后缘)，前后缘是相对接口后缘往后的距离，单位米
MAX_J=16.64; MAX_UP=60.; MAX_DN=28.6
MAX_U=[(.098,-1.390,0),(.184,-1.238,0),(.279,-1.118,.001),(.375,-1.021,.015),(.47,-.944,.046),(.80,-.692,.167),(1.30,-.309,.350),(2.12,.318,.650),(2.165,.354,.667),(2.19,.415,.676)]
MAX_D=[(.052,-1.388,0),(.100,-1.277,.001),(.149,-1.164,.020),(.197,-1.053,.061),(.36,-.677,.220),(.52,-.307,.376),(.68,.062,.532),(.70,.110,.552),(.72,.190,.571)]
# 中国商飞《C919 用于机场计划的飞机特性手册》C919-SVV19-50009-00：02-02 三视图（ICN-C919-A-192002-A-SVV19-69157-A-004-01）、02-03 侧视图。
#   翼展 35.80 米；小翼从离中心线 16.51 米开始，只抬高 0.9 米，从正面看是一条越来越陡的弧线。
# 俯视图：(离接口往外, 前缘, 后缘)，相对接口前缘往后；正视图：(离接口往外, 抬高)
C9_J=16.51
C9_T=[(0,0,1.61),(.075,.045,1.640),(.169,.085,1.688),(.264,.134,1.725),(.358,.205,1.760),(.453,.291,1.804),(.547,.394,1.848),(.642,.500,1.893),(.736,.630,1.945),(.831,.776,2.005),(.925,.941,2.066),(1.020,1.122,2.133),(1.115,1.339,2.207),(1.209,1.579,2.290),(1.304,1.867,2.400),(1.340,2.010,2.460),(1.357,2.110,2.478),(1.367,2.300,2.490)]
C9_F=[(0,0),(.24,.031),(.49,.085),(.71,.169),(.87,.261),(.96,.322),(1.05,.399),(1.14,.506),(1.235,.629),(1.31,.765),(1.367,.905)]
def spine_pts(z0,y0,pts,n=38):
    """正视图里的一串点连成光滑曲线，按弧长取站，越靠近尖端越密"""
    Q=np.array([(z0+a,y0+b) for a,b in pts]); t=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; f,g=PC(t,Q[:,0]),PC(t,Q[:,1]); u=t[-1]*(1-(1-np.linspace(0,1,n))**1.7); z,y=f(u),g(u); a=np.arctan2(g.derivative()(u),f.derivative()(u)); a=np.convolve(np.r_[a[0],a,a[-1]],[.25,.5,.25],'valid')
    return list(zip(z,y,a,np.r_[0,np.cumsum(np.hypot(np.diff(z),np.diff(y)))]))
def drawn(le,te,foil,sp,sg,LE,TE,thick,sm=.3):
    """按图纸给的前后缘放样。LE、TE：弧长 → 相对 le 往后的距离"""
    L=sp[-1][3]; ST=[]
    for z,y,a,s in sp:
        u=s/L; w=1-smooth(0,sm,u); f1=naca(thick(u)); f=np.c_[foil[:,0],foil[:,1]*w+f1[:,1]*(1-w)]; c=float(TE(s)-LE(s)); dy=(te[1]-le[1])*w
        d=np.array([-c,dy*math.cos(a),-dy*math.sin(a)*sg]); d/=np.linalg.norm(d); ST.append(dict(o=np.array([le[0]-float(LE(s)),y,z*sg]),d=d,n=np.array([0,math.cos(a),-math.sin(a)*sg]),c=c,f=f))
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
    if kind=='max':          # 737 MAX 双羽式小翼（AT winglet）：上下两片从同一个翼尖截面分开
        c=le[0]-te[0]; a0=math.atan(sl); out=[]; yj=y0+sl*(MAX_J-z0); q=MAX_J-z0      # q：接口到折点的水平距离，两段圆弧都以折点为切线交点
        for tab,ang,sn in((MAX_U,MAX_UP*D2,1),(MAX_D,-MAX_DN*D2,-1)):
            R=q/math.cos(a0)/math.tan(abs(ang-a0)/2); sp=spine(z0,y0,sl,R,ang,(tab[-1][0]*sn+yj-y0),12,20); S=np.array([s for _,_,_,s in sp]); H=np.array([(y-yj)*sn for _,y,_,_ in sp]); k=12
            T=[(0.,0.,c)]+[(float(np.interp(h,H[k:],S[k:])),a+c,b+c) for h,a,b in tab if h>=H[k]-.004]; T=np.array([t for i,t in enumerate(T) if i==0 or t[0]>T[i-1][0]+1e-4]); LE,TE=PC(T[:,0],T[:,1]),PC(T[:,0],T[:,2])
            out.append((drawn(le,te,foil,sp,sg,LE,TE,lin(.105,.085)),sn))
        return out
    if kind=='c919':         # C919：矮、弯、后掠的一体化小翼
        e=C9_J-z0; w=e*.533; c=le[0]-te[0]; dc=c-(1.61-e*.333+w)      # 图纸的接口在 16.51 米；机翼在 16.26 米切开，中间先直着接出去
        F=[(0,0)]+[(a+e,b+(a+e)*sl-a*.115+(0 if a<.0 else 0)) for a,b in C9_F]; sp=spine_pts(z0,y0,F); Z=np.array([z-z0 for z,_,_,_ in sp]); S=np.array([s_ for _,_,_,s_ in sp])
        T=np.array([(0,0,c)]+[(a+e,l+w,t+w+dc*max(0,1-a/.8)) for a,l,t in C9_T]); q=np.interp(T[:,0],Z,S)+np.arange(len(T))*1e-7
        return [(drawn(le,te,foil,sp,sg,PC(q,T[:,1]),PC(q,T[:,2]),lin(.11,.085)),1)]
    if kind=='a330':         # A330：小半径折起、外倾大
        sp=spine(z0,y0,sl,.80,56*D2,1.72,10,12); return [(blade(le,te,foil,ch,sp,sg,lambda u:.25*u+2.55*u**1.05,lambda u:ch*(1-u)+.98*u-.10*math.sin(math.pi*u),lin(.10,.075)),1)]
    if kind=='rake787': return [(flat(le,te,foil,ch,sg,[z0,27.2,27.8,28.4,29.0,29.5,29.82,30.02],[le[0],-9.60,-10.24,-11.0,-11.90,-12.80,-13.50,-14.08],[te[0],-11.79,-12.12,-12.53,-13.06,-13.62,-14.02,-14.30],[y0,3.42,3.52,3.62,3.72,3.81,3.87,3.91],lambda u:.12-.03*u),0)]
    if kind=='rake777': return [(flat(le,te,foil,ch,sg,[z0,30.2,30.7,31.2,31.7,32.1,32.4],[le[0],-14.93,-15.38,-15.98,-16.70,-17.36,-17.98],[te[0],-16.90,-17.21,-17.56,-17.96,-18.31,-18.60],[y0,1.52,1.58,1.64,1.70,1.745,1.78],lambda u:.10-.02*u),0)]
CFG={'b738':('blended',16.66),'b737':('blended',16.66),'b738s':('ssw',16.66),'b38m':('max',16.53),'b39m':('max',16.53),'c919':('c919',16.26),'a333':('a330',28.05),'a332':('a330',28.05),'b788':('rake787',26.6),'b789':('rake787',26.6),'b77w':('rake777',29.6)}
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
