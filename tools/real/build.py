"""每一班：记录到的点 + 补上的段 → 完整航迹（时间、经纬度、气压高度、有没有记录）"""
import sys,json,math,csv,heapq,pickle,collections,numpy as np; sys.path.insert(0,'/home/claude/real')
from route import *
IC=dict(HKG='VHHH',HGH='ZSHC',PEK='ZBAA',PVG='ZSPD',HAK='ZJHK',SZX='ZGSZ',TYN='ZBYN',HRB='ZYHB',SIN='WSSS',YIW='ZSYW',AKL='NZAA',CHC='NZCH',ZQN='NZQN',BUD='LHBP',KEF='BIKF',KUL='WMKK',BKK='VTBS',CAN='ZGGG',NBO='HKJK',DOH='OTHH',IST='LTFM',NAV='LTAZ',SFO='KSFO',LAX='KLAX',HNL='PHNL')
RW=collections.defaultdict(list)
for r in csv.DictReader(open('/tmp/oa/runways.csv',encoding='utf8')):
    if r['closed']=='1' or not all(r[q] for q in('le_latitude_deg','le_longitude_deg','he_latitude_deg','he_longitude_deg')) or float(r['length_ft'] or 0)<5800 or r['airport_ident']=='PHNL' and 'W' in r['le_ident']: continue
    A=(float(r['le_latitude_deg']),float(r['le_longitude_deg'])); B=(float(r['he_latitude_deg']),float(r['he_longitude_deg']))
    RW[r['airport_ident']]+=[(r['le_ident'],A,B),(r['he_ident'],B,A)]
CAND='VHHH ZSHC ZBAA ZSPD ZSSS ZJHK ZGSZ ZBYN ZYHB WSSS ZSYW NZAA NZCH NZQN LHBP BIKF WMKK VTBS ZGGG HKJK OTHH LTFM LTAZ KSFO KLAX PHNL EGLL EGKK EGSS LIRF LIRA YSSY'.split()
def icao(f,end):
    p=f['pa'] if end=='a' else f['pb']; return min(CAND,key=lambda c:min(dist(p,((A[0]+B_[0])/2,(A[1]+B_[1])/2)) for _,A,B_ in RW[c]) if RW[c] else 9e9)
def brg(a,b):
    p,q=math.radians(a[0]),math.radians(b[0]); l=math.radians(b[1]-a[1]); return math.degrees(math.atan2(math.sin(l)*math.cos(q),math.cos(p)*math.sin(q)-math.sin(p)*math.cos(q)*math.cos(l)))%360
def go(a,b,d):      # 从 a 朝方位角 b 走 d 公里
    p=math.radians(a[0]); t=math.radians(b); D_=d/6371; q=math.asin(math.sin(p)*math.cos(D_)+math.cos(p)*math.sin(D_)*math.cos(t)); l=math.atan2(math.sin(t)*math.sin(D_)*math.cos(p),math.cos(D_)-math.sin(p)*math.sin(q)); return (math.degrees(q),a[1]+math.degrees(l))
ad=lambda a,b:(a-b+540)%360-180
# ---------- 航路网 ----------
def graph():
    G=collections.defaultdict(list)
    for l in open('/tmp/nav_earth_awy.dat',errors='replace'):
        p=l.split()
        if len(p)<10: continue
        try: a=(p[0],float(p[1]),float(p[2])); b=(p[3],float(p[4]),float(p[5]))
        except ValueError: continue
        d=dist(a[1:],b[1:])
        if d<1400: G[a].append((b,d,p[9])); G[b].append((a,d,p[9]))
    return G
try: G=pickle.load(open('/tmp/awyg.pkl','rb'))
except Exception: G=graph(); pickle.dump(G,open('/tmp/awyg.pkl','wb'))
def airway(a,b,join=170,term=()):
    r=airway_(a,b,join); D0=dist(a,b); r=[x for x in r if all(dist(x[1:3],t)>34 for t in term)]
    while len(r)>1 and (dist(r[0][1:3],b)>D0-4 or dist(a,r[1][1:3])<dist(a,r[0][1:3])): r=r[1:]
    while len(r)>1 and (dist(r[-1][1:3],a)>D0-4 or dist(b,r[-2][1:3])<dist(b,r[-1][1:3])): r=r[:-1]
    if any(dist(x[1:3],b)>D0+15 or dist(x[1:3],a)>D0+15 for x in r): return []
    return r
def airway_(a,b,join=170):       # a、b 之间沿航路网的最短路；返回 [(名字,纬,经,航路)]
    D0=dist(a,b); S='S'; E_='E'; near=lambda p,r:[(n,dist(p,n[1:])) for n in G if abs(n[1]-p[0])<r/100 and abs(ad(n[2],p[1]))<r/100/max(.2,math.cos(math.radians(p[0]))) and dist(p,n[1:])<r]
    Q=[]; best={}; out=dict(near(b,join))
    for n,d in near(a,join): heapq.heappush(Q,(d*1.12+dist(n[1:],b),d*1.12,n,None,None,()))
    k=0
    while Q:
        f_,g,n,w,pv,tr=heapq.heappop(Q); k+=1
        if n==E_: return list(tr)
        if best.get((n,w),9e9)<=g: continue
        best[(n,w)]=g; tr2=tr+((n[0],n[1],n[2],w),)
        if n in out: heapq.heappush(Q,(g+out[n]*1.12,g+out[n]*1.12,E_,None,n,tr2))
        for m,d,ww in G[n]:
            if dist(a,m[1:])+dist(m[1:],b)>D0*1.25+120: continue
            g2=g+d+(0 if w is None or ww==w or set(ww.split('-'))&set(w.split('-')) else 9); heapq.heappush(Q,(g2+dist(m[1:],b),g2,m,ww,n,tr2))
        if k>400000: break
    return []
# ---------- 折线工具 ----------
def dense(ps,step=.4):
    o=[]; 
    for a,b in zip(ps,ps[1:]):
        n=max(1,int(math.ceil(dist(a,b)/step))); o+=[tuple(x) for x in gc(a,b,np.linspace(0,1,n+1)[:-1])]
    return np.array(o+[tuple(ps[-1])])
def smooth(P,s,step=.4,k0=True,k1=True):        # 拐角磨圆：沿线高斯平均，两头钉住
    from scipy.ndimage import gaussian_filter1d
    lo=np.unwrap(np.radians(P[:,1])); la=np.radians(P[:,0]); n=int(4*s/step)+2
    def f(v): w=np.r_[2*v[0]-v[n:0:-1],v,2*v[-1]-v[-2:-n-2:-1]] if len(v)>n+2 else None; return gaussian_filter1d(w,s/step)[n:-n] if w is not None else v
    return np.c_[np.degrees(f(la)),np.degrees(f(lo))]
def cum(P):
    a=np.radians(P); dla=np.diff(a[:,0]); dlo=np.diff(a[:,1]); h=np.sin(dla/2)**2+np.cos(a[:-1,0])*np.cos(a[1:,0])*np.sin(dlo/2)**2; return np.r_[0,np.cumsum(6371*2*np.arcsin(np.minimum(1,np.sqrt(h))))]
def at(P,S,s): s=np.asarray(s); lo=np.degrees(np.unwrap(np.radians(P[:,1]))); return np.c_[np.interp(s,S,P[:,0]),np.interp(s,S,lo)]
def bend(a,b,d0,d1):
    """从 a 到 b 的大圆，两头按记录到的航迹角拐进拐出（d0、d1：比大圆偏右多少度）"""
    D_=dist(a,b); n=max(20,int(D_/8)); u=np.linspace(0,1,n+1); P=gc(a,b,u); Li=min(D_,3600.); lim=lambda x:max(-68,min(68,x)); m0=math.tan(math.radians(lim(d0))); m1=math.tan(math.radians(lim(d1)))
    o=[]
    for i,x in enumerate(u):
        s_=x*D_; e=D_-s_; off=(m0*s_*(1-s_/Li)**2 if s_<Li else 0)-(m1*e*(1-e/Li)**2 if e<Li else 0)
        if abs(off)<.01: o.append(tuple(P[i])); continue
        q=P[min(n,i+1)]; r=P[max(0,i-1)]; o.append(go(tuple(P[i]),brg(r,q)+90,off))
    return np.array(o)
def heads(P):      # 一条路两头 15～70 公里那一段的方向
    S=cum(P); L_=S[-1]; f=lambda s:tuple(at(P,S,[s])[0]); return brg(f(min(12,L_*.1)),f(min(70,L_*.4))),brg(f(max(L_-70,L_*.6)),f(max(L_-12,L_*.9)))
def choose(a,b,hc,gsd,sm):
    """两个记录点之间隔得远：大圆、航路、按两头航迹角弯的曲线，哪条和记录到的方向、用掉的时间最对得上就用哪条"""
    dt=b[0]-a[0]; p,q=tuple(a[1:3]),tuple(b[1:3]); D_=dist(p,q); hi=lambda x:x[3]>15000; cz=[x[4] for x in (a,b) if x[4] and x[3]>24000] or [gsd]; v=sum(cz)/len(cz)*.514444e-3
    need=dt*v-(0 if hi(a) else 60)-(0 if hi(b) else 90); h0=a[5] if a[5] is not None and a[4] else None; h1=b[5] if b[5] is not None else None; C=[]
    def add(nm,P,pen):
        L_=cum(P)[-1]; g0,g1=heads(P); c=abs(L_/max(need,D_*.9)-1)*3.2+pen
        if h0 is not None and hi(a): c+=abs(ad(g0,h0))/45
        if h1 is not None and hi(b): c+=abs(ad(g1,h1))/45
        C.append((c,nm,P,L_))
    add('大圆',dense([p,q],4.),.16)
    w=[x[1:3] for x in airway(p,q,140)]
    for cut in (0,50,110):
        z=[x for x in w if dist(x,p)>cut and dist(x,q)>cut]
        if z: add('航路%d'%cut,smooth(dense([p]+z+[q],1.),9,1.),cut/1500)
    if h0 is not None or h1 is not None:
        G0=brg(p,q); G1=(brg(q,p)+180)%360; d0=ad(h0,G0) if h0 is not None and hi(a) else 0; d1=ad(h1,G1) if h1 is not None and hi(b) else 0
        for k in (1,.7): add('弯%.1f'%k,bend(p,q,d0*k,d1*k),.17)
    c=min(C,key=lambda x:x[0]); CH.append((round(D_),c[1],round(c[3]),round(c[3]/dt*3600),round(v*3600),round(c[0],2),[(x[1],round(x[0],2)) for x in C])); return c[2]
CH=[]
# ---------- 一段缺口怎么补 ----------
GS={'A333':470,'A332':470,'A21N':455,'A321':452,'A320':450,'A20N':450,'B738':450,'B38M':452,'B737':448,'B39M':452,'B77W':485,'B772':480,'B788':485,'B789':488,'A359':488,'C919':448}
_cd={}
def prof(ty):
    if ty not in _cd:
        Tc,Hc,Sc=climb(ty); Td,Hd,Sd=desc(ty)
        # 有的样板在半路平飞了很久（等高度），压成没有长平飞的样子
        def squeeze(T,H,S,cap):
            dt=np.diff(T); dh=np.diff(H); ds=np.diff(S); t=[0.];h=[H[0]];s=[0.]; flat=0
            for a,b,c in zip(dt,dh,ds):
                r=b/max(a,.1)*60
                if r<300: 
                    flat+=a
                    if flat>cap: continue
                else: flat=max(0,flat-a*2)
                t.append(t[-1]+a); h.append(h[-1]+b); s.append(s[-1]+c)
            return np.array(t),np.array(h),np.array(s)
        _cd[ty]=(squeeze(Tc,Hc,Sc,100),squeeze(Td,Hd,Sd,240))
    return _cd[ty]
def extend(pr,hc):       # 样板只到三万英尺左右，再往上按最后那点爬升率外推
    T,H,S=pr
    if hc<=H[-1]: return pr
    r=np.array([[0,0,0],[1,600,13.5],[2.2,1200,29.7],[3.6,1800,48],[5.4,2600,72],[8,3600,107],[12,4800,160],[18,6400,240],[26,9000,346]]); d=hc-H[-1]; return np.r_[T,T[-1]+60*np.interp(d*np.array([.25,.5,.75,1]),r[:,1],r[:,0])],np.r_[H,H[-1]+d*np.array([.25,.5,.75,1])],np.r_[S,S[-1]+np.interp(d*np.array([.25,.5,.75,1]),r[:,1],r[:,2])]
def part(pr,ha,hb):       # 样板里从 ha 到 hb（离机场的高度）那一截，时间和路程都从 0 算起
    T,H,S=pr; n=np.arange(len(H)); H=np.asarray(H,float)+n*1e-6; a=np.interp(ha,H,n); b=np.interp(hb,H,n); i=np.r_[a,[x for x in n if a<x<b],b]; f=lambda V:np.interp(i,n,V); t,h,q=f(T),f(H),f(S); return t-t[0],h,q-q[0]
VAP={'A333':138,'A332':137,'A21N':137,'A321':139,'A320':132,'A20N':132,'B738':141,'B38M':142,'B737':133,'B39M':146,'B77W':147,'B772':138,'B788':142,'B789':145,'A359':140,'C919':135}      # 各型常见落地重量下的进近表速（节）
MACH={'A333':.805,'A332':.805,'A21N':.78,'A321':.78,'A320':.78,'A20N':.78,'B738':.785,'B38M':.785,'B737':.785,'B39M':.79,'B77W':.84,'B772':.835,'B788':.85,'B789':.85,'A359':.85,'C919':.785}
_sky={}
def cruise_gs(k,ty,hc,ta,tb):
    """没有记录的巡航段飞多快：这一型常用的巡航马赫数 + 当天高空的气温和风（沿航线方向的分量）。返回节"""
    if k not in _sky:
        try: z=np.load('/home/claude/fdjob/out/sky/'+k.replace('|','_')+'.npz'); _sky[k]={q:z[q] for q in('ts','sla','slo','lv','tmp','u','v')}
        except Exception: _sky[k]=None
    z=_sky[k]
    if z is None: return GS[ty]
    p=22632.06*math.exp(-(hc*.3048-11000)/6341.6) if hc*.3048>11000 else 101325*(1-.0065*hc*.3048/288.15)**5.25588; lp=np.log(z['lv'].astype(float)*100)[::-1]; f=lambda A:np.array([np.interp(math.log(p),lp,r[::-1]) for r in A]); T=f(z['tmp']); u=f(z['u']); v=f(z['v']); lo=np.unwrap(np.radians(z['slo'])); la=np.radians(z['sla']); c=np.arctan2(np.gradient(lo)*np.cos(la),np.gradient(la)); g=MACH[ty]*np.sqrt(1.4*287.05*T)+u*np.sin(c)+v*np.cos(c); m=(z['ts']>=ta-300)&(z['ts']<=tb+300)
    if m.sum()<1: m[:]=True
    return float(g[m].mean())/.514444
def fill(D_,h0,h1,e0,e1,ty,hc,gs0,gs1,t0=None,t1=None,vv=None,vap=None):
    """沿着 D_ 公里长的路，从 h0 到 h1（英尺）；返回每个采样点的 (路程, 相对时间, 高度)"""
    pc,pd=prof(ty)
    # 只是爬升中的一截、或者只是下降中的一截：照样板里同样高度的那一截，快慢不变，路长多少就拉长多少
    for up,pr,e in ((True,pc,e0),(False,pd,e1)):
        if (h1-h0 if up else h0-h1)<60: continue
        t_,h_,s_=part(extend(pr,max(h0,h1)-e),min(h0,h1)-e,max(h0,h1)-e); L_=s_[-1]
        if L_<.01 or D_>1.8*L_+45 or hc>20000 and max(h0,h1)>hc-800 and D_>1.15*L_: continue
        r=min(1.35,D_/L_); S_=s_*r; T_=t_*r; H_=h_+e; x=D_-S_[-1]
        if not up: S_=S_[-1]-S_[::-1]; T_=T_[-1]-T_[::-1]; H_=H_[::-1]
        if x>.05:       # 剩下的路平飞：爬升的在爬到以后，下降的在往下降以前
            v=max(.07,np.diff(s_[-3:]).sum()/max(1,np.diff(t_[-3:]).sum())) if len(s_)>3 else .12; n=max(2,int(x/6)); u=np.arange(1,n+1)/n*x
            if up: S_=np.r_[S_,S_[-1]+u]; T_=np.r_[T_,T_[-1]+u/v]; H_=np.r_[H_,np.full(n,h1)]
            else: S_=np.r_[0,u[:-1],x+S_]; T_=np.r_[0,u[:-1]/v,x/v+T_]; H_=np.r_[np.full(n,h0),H_]
        if vap and not up and h1-e1<60:       # 最后进近：样板那天的风和今天不一样，换成这一型的进近速度减去当时跑道上的顶风
            dT=np.diff(T_); dS=np.diff(S_); hm=(H_[1:]+H_[:-1])/2-e1; w=np.clip((2600-hm)/1100,0,1); dT=dT*(1-w)+dS/vap*w; T_=np.r_[0,np.cumsum(dT)]
        if t0 is not None and t1 is not None: T_=T_*((t1-t0)/T_[-1])
        H_[0]=h0; H_[-1]=h1; return S_,T_,H_
    if abs(h1-h0)<=60 and h0<hc-1200 and D_<60:       # 平飞的一小截
        n=max(2,int(D_/4)); u=np.arange(n+1)/n; v=(((gs0 or gs1 or 240)+(gs1 or gs0 or 240))/2)*.514444e-3; return u*D_,u*((t1-t0) if t0 is not None and t1 is not None else D_/v),h0+(h1-h0)*u
    pc=extend(pc,hc-e0); pd=extend(pd,hc-e1); s=[0.];t=[0.];h=[h0]
    cl=None; de=None
    if h0<hc-1200:       # 还在爬
        i=np.searchsorted(pc[1],h0-e0); a=np.interp(h0-e0,pc[1]+np.arange(len(pc[1]))*1e-6,np.arange(len(pc[1]))); k0=int(a)+1; Tb=np.interp(a,np.arange(len(pc[0])),pc[0]); Sb=np.interp(a,np.arange(len(pc[0])),pc[2]); m=(pc[1][k0:]<=hc-e0+1)
        cl=(pc[0][k0:][m]-Tb,pc[1][k0:][m]+e0,pc[2][k0:][m]-Sb)
        if not len(cl[0]): cl=None
    if h1<hc-1200:       # 已经在降
        a=np.interp(h1-e1,pd[1]+np.arange(len(pd[1]))*1e-6,np.arange(len(pd[1]))); k0=int(a)+1; Tb=np.interp(a,np.arange(len(pd[0])),pd[0]); Sb=np.interp(a,np.arange(len(pd[0])),pd[2]); m=(pd[1][k0:]<=hc-e1+1)
        de=(pd[0][k0:][m]-Tb,pd[1][k0:][m]+e1,pd[2][k0:][m]-Sb)
        if not len(de[0]): de=None
    Sc=cl[2][-1] if cl else 0; Sd=de[2][-1] if de else 0; Tc=cl[0][-1] if cl else 0; Td=de[0][-1] if de else 0
    if Sc+Sd>D_*.97:     # 路太短，爬不到巡航高度：两边一起按比例缩
        q=D_*.97/(Sc+Sd); z=q**.8
        if cl: cl=(cl[0]*q,e0+(cl[1]-e0)*1.0 if q>.97 else h0+(cl[1]-h0)*z,cl[2]*q)
        if de: de=(de[0]*q,e1+(de[1]-e1)*1.0 if q>.97 else h1+(de[1]-h1)*z,de[2]*q)
        Sc*=q;Sd*=q;Tc*=q;Td*=q
    L_=D_-Sc-Sd; v=((gs0 or GS[ty])+(gs1 or GS[ty]))/2*.514444/1000
    if cl and not de and gs0 and h0<hc-9000: v=GS[ty]*.514444/1000 if not gs1 else gs1*.514444/1000
    if de and not cl and gs1 and h1<hc-9000: v=GS[ty]*.514444/1000 if not gs0 else gs0*.514444/1000
    if vv: v=vv*.514444/1000
    Tk=L_/v; f=1.
    if t0 is not None and t1 is not None:
        T_=t1-t0; need=T_-Tc-Td
        if need>0 and L_/need<.33 and L_/need>.14: Tk=need
        else: f=T_/(Tc+Td+Tk)
    if cl:
        for a,b,c in zip(*cl): s.append(c); t.append(a*f); h.append(b)
    H0=h[-1]; H1=de[1][-1] if de else h1
    n=max(2,int(L_/12)); 
    for j in range(1,n+1):
        u=j/n; s.append(Sc+L_*u); t.append((Tc+Tk*u)*f); h.append(H0+(H1-H0)*max(0,min(1,(u-.46)/.08)) if abs(H1-H0)>50 else H0+(H1-H0)*u)
    if de:
        for a,b,c in list(zip(*de))[::-1][1:]: s.append(Sc+L_+Sd-c); t.append((Tc+Tk+Td-a)*f); h.append(b)
        s.append(D_); t.append((Tc+Tk+Td)*f); h.append(h1)
    return np.array(s),np.array(t),np.array(h)
WIND={}      # 以后从机场天气报告填：{航班键: (起飞地风向,风速,落地地风向,风速)}
def runway(ic,pts,dep,toward,wind=None):
    """有记录就看飞机对着哪条跑道；没有记录就看当时的风，再看往哪边去"""
    c=[]
    for n,A,B_ in RW[ic]:
        h=brg(A,B_); L_=dist(A,B_); q=0; m=0
        for p in pts:
            a=(p[1],p[2]); d=dist(A,a); th=math.radians(ad(brg(A,a),h)); x=abs(d*math.sin(th)); al=d*math.cos(th)
            if dep and not(-.5<al<15) or not dep and not(-34<al<L_+.5): continue
            q+=x*3/(1+max(0,(al-L_ if dep else -al))/6)+(abs(ad(p[5],h))/12 if p[5] is not None else 0); m+=1
        c.append((q/m if m else None,n,A,B_,h))
    k=[x for x in c if x[0] is not None]
    if k and min(k,key=lambda x:x[0])[0]<3.5: z=min(k,key=lambda x:x[0]); return z[1],z[2],z[3],z[4],True
    def w(x):
        h=x[4]; s=abs(ad(h,toward))/60
        if wind and wind[1]>2: s-=wind[1]*math.cos(math.radians(ad(wind[0],h)))/3
        return s
    z=min(c,key=w); return z[1],z[2],z[3],z[4],False
# ---------- 一段航程 ----------
CRZ={'east':{'A333':37100,'A332':37100,'A21N':33100,'A321':33100,'A320':33100,'A20N':33100,'B738':35100,'B38M':35100,'B737':35100,'B77W':33000,'B788':39000,'B789':37000,'A359':39000,'C919':33100},
     'west':{'A333':36100,'A332':36100,'A21N':32100,'A321':32100,'A320':32100,'A20N':32100,'B738':34100,'B38M':34100,'B737':34100,'B77W':32000,'B788':38000,'B789':36000,'A359':38000,'C919':32100}}
def ty1(f): t=f['ty'][0] if f['ty'] else 'A21N'; return 'A321' if t=='C919' else t
def spikes(R):
    """去掉明显飞掉的点：和前后连线差得太远，或者高度突然跳一下"""
    R=[q for q in R if q[1] is not None]
    for _ in range(3):
        o=[R[0]] if R else []
        for a,b,c in zip(R,R[1:],R[2:]):
            if c[0]-a[0]<240 and c[0]>a[0]:
                u=(b[0]-a[0])/(c[0]-a[0]); m=(a[1]+(c[1]-a[1])*u,a[2]+ad(c[2],a[2])*u); d=dist(m,b[1:3]); L_=dist(a[1:3],c[1:3])
                if d>.35+.14*L_ or abs(b[3]-(a[3]+(c[3]-a[3])*u))>350+.45*abs(c[3]-a[3])+8*(c[0]-a[0]): continue
            o.append(b)
        if R: o.append(R[-1])
        if len(o)==len(R): break
        R=o
    return R
def leg(f,ty,ia,pa,ib,pb,R,off,land,tp0,tp1,via0=None,via1=None,hc=None,note=None):
    """返回 [时间, 纬, 经, 英尺, 有记录吗]，从松刹车到滑跑减速"""
    ea,eb=EL[ia[0]],EL[ib[0]]; A_,B_=ia[1],ib[1]; R=spikes(R); info={}
    hdg=brg(pa,pb); side='east' if hdg<180 else 'west'
    alts=[q[3] for q in R if q[3]>24000]; lv=[q[3] for q in R if q[3]>28000 and abs(q[6] or 0)<350]; alts=lv or alts; hc=hc or (max(alts[-1] if alts else 0,alts[0] if alts else 0) or CRZ[side][ty if ty in CRZ[side] else 'A321'])
    if hc<30000: hc=CRZ[side][ty if ty in CRZ[side] else 'A321']
    near0=[q for q in R if dist(q[1:3],pa)<16 and q[3]<ea+7000]; near1=[q for q in R if dist(q[1:3],pb)<32 and q[3]<eb+4600]
    # 跑道
    nx=R[0][1:3] if R else (via0[0] if via0 else None); way0=None
    if nx is None or dist(nx,pa)>120:
        tgt=nx or pb; way0=via0 if via0 is not None else [x[1:3] for x in airway(pa,tgt,170,(pa,pb))]; nx=way0[0] if way0 else tgt
    pv=R[-1][1:3] if R else (via1[-1] if via1 else None); way1=None
    if pv is None or dist(pv,pb)>110:
        if R: way1=via1 if via1 is not None else [x[1:3] for x in airway(pv,pb,170,(pa,pb))]; pv=way1[-1] if way1 else pv
        else: pv=way0[-1] if way0 else pa
    gw=lambda e:(lambda x:(x['wd'],x['ws']) if x and x.get('wd') is not None and x.get('ws') else None)((WX.get(f['k']) or {}).get(e)); w0=gw('dep' if ia[2] else 'via'); w1=gw('arr' if ib[2] else 'via')
    r0=runway(A_,near0[:12],True,brg(pa,nx),w0); r1=runway(B_,near1[-14:],False,brg(pv,pb),w1); info['rw']=(r0[0],bool(r0[4]),r1[0],bool(r1[4]))
    h0,h1=r0[3],r1[3]; L0=dist(r0[1],r0[2])
    lift=go(r0[1],h0,min(2.0,L0*.62)); thr=r1[1]; tdz=go(thr,h1,.45); stop=go(thr,h1,min(2.1,dist(r1[1],r1[2])*.75))
    seg=[]      # (点列, 是否记录)
    # 起飞到第一个记录点
    def path(ps,sm): return smooth(dense(ps),sm) if len(ps)>2 else dense(ps)
    def finals(p):   # 五边：从 p 转到跑道延长线上
        d=dist(p,thr); k=min(18,max(7,d*.35)); a=go(thr,(h1+180)%360,k); q=abs(ad(brg(p,a),h1))
        if q>115: b=go(a,(h1+180)%360+ (50 if ad(brg(a,p),(h1+180)%360)>0 else -50),14); return [b,a]
        return [a]
    def outs(p):     # 离场：先沿跑道方向，再转
        d=dist(lift,p); k=min(7,max(2.5,d*.25)); a=go(lift,h0,k); q=ad(brg(a,p),h0)
        if abs(q)>120: return [a,go(a,h0+(75 if q>0 else -75),9)]
        return [a]
    N=[]        # 完整的 [t,la,lo,ft,rec]
    if not R:
        ps=[lift]+outs(way0[0] if way0 else pb)+list(way0 or [])+finals(way0[-1] if way0 else pa)+[thr,tdz]; P=path(ps,5); S=cum(P); s,t,h=fill(S[-1],ea,eb,ea,eb,ty,hc,None,None,vv=cruise_gs(f['k'],ty,hc,0,9e12)); q=at(P,S,s); t0=tp0+900 if tp0 else 0
        if tp1: t0=(tp0+900+tp1-420-t[-1])/2
        N=[[t0+a,b[0],b[1],c,0] for a,b,c in zip(t,q,h)]
    else:
        a=R[0]; d=dist(lift,a[1:3]); ps=[lift]
        if way0 is not None: ps+=outs(way0[0] if way0 else a[1:3])+list(way0)
        elif d>3 and abs(ad(brg(lift,a[1:3]),h0))>10: ps+=outs(a[1:3])
        ps.append(tuple(a[1:3])); P=path(ps,5 if way0 else min(2.5,d/8+.3)); S=cum(P); s,t,h=fill(max(.3,S[-1]),ea,max(a[3],ea),ea,eb,ty,hc if a[3]>24000 else max(hc,a[3]+3000),None,a[4],vv=cruise_gs(f['k'],ty,hc,0,a[0]) if S[-1]>300 else None); q=at(P,S,s); N=[[a[0]-t[-1]+u,b[0],b[1],c,0] for u,b,c in zip(t,q,h)][:-1]
        N.append([a[0],a[1],a[2],a[3],1])
        for a,b in zip(R,R[1:]):
            dt=b[0]-a[0]; d=dist(a[1:3],b[1:3])
            if dt<1.5: continue
            if dt>150 and d>18:
                climbing=a[3]<hc-2500 and a[3]<30000 and a[0]-R[0][0]<2400 and dist(a[1:3],pa)<500; desc_=b[3]<hc-2500 and b[3]<30000 and dist(b[1:3],pb)<500
                still=climbing and b[3]>=a[3]-300 and b[0]-R[0][0]<1800 and dist(b[1:3],pa)<.6*dist(pa,pb)      # 两头都还在爬
                c_=max(a[3],b[3]) if still or not climbing else hc
                fin=finals(a[1:3]) if dist(b[1:3],pb)<7 and b[3]<eb+1500 and d>25 else []
                best=dense([a[1:3],b[1:3]],1.0) if not fin else path([tuple(a[1:3])]+fin+[tuple(b[1:3])],3); g=((a[4] or GS[ty])+(b[4] or GS[ty]))/2*.514444e-3
                if d>260 and not fin: best=choose(a,b,c_,GS[ty],6)
                P=best; S=cum(P); lo_=max(a[3],b[3],c_); s,t,h=fill(S[-1],a[3],b[3],ea,eb,ty,lo_,a[4],b[4],a[0],b[0]); q=at(P,S,s); N+=[[a[0]+u,x[0],x[1],c,0] for u,x,c in zip(t,q,h)][1:-1]
            N.append([b[0],b[1],b[2],b[3],1])
        a=R[-1]; d=dist(a[1:3],thr); ps=[tuple(a[1:3])]
        if d>.4:
            if way1 is not None: ps+=list(way1)+finals(way1[-1] if way1 else a[1:3])
            elif d>9 and (abs(ad(brg(a[1:3],thr),h1))>6): ps+=finals(a[1:3])
            ps+=[thr,tdz]; P=path(ps,5 if way1 else min(2.5,d/8+.3)); S=cum(P); s,t,h=fill(max(.3,S[-1]),a[3],eb,ea,eb,ty,hc if a[3]>24000 or (S[-1]>260 and a[3]>3000) else max(a[3],eb+10),a[4],None,vv=cruise_gs(f['k'],ty,hc,a[0],9e12) if S[-1]>300 else None,vap=max(95,VAP[ty]-(w1[1]*math.cos(math.radians(ad(w1[0],h1))) if w1 else 0))*.514444e-3); q=at(P,S,s); N+=[[a[0]+u,b[0],b[1],c,0] for u,b,c in zip(t,q,h)][1:]
    info['toff']=N[0][0]; info['tdn']=N[-1][0]
    # 起飞滑跑、着陆滑跑
    lo0=N[0]; d=dist(r0[1],lo0[1:3]); T=max(26,d/.040); pre=[]
    for u in np.linspace(0,1,9)[:-1]: x=go(r0[1],h0,d*u*u); pre.append([lo0[0]-T*(1-u),x[0],x[1],ea,0])
    end=N[-1]; d2=max(.6,dist(end[1:3],stop)); v=.068; post=[]
    for u in np.linspace(0,1,9)[1:]: s_=d2*(1-(1-u)**2); x=go(end[1:3],h1,s_); post.append([end[0]+2*d2/v*u,x[0],x[1],eb,0])
    return pre+N+post,info
STOP={'SYD':('YSSY',(-33.946,151.177),21),'BKK':('VTBS',(13.69,100.75),5)}
def full(k):
    f=BY[k]; ty=ty1(f); A=(f['a'],icao(f,'a'),True); B=(f['b'],icao(f,'b'),True)
    if k=='CX958|2025-07-10' or k=='CX963|2025-07-16': ty='A21N'
    if k=='MU726|2026-03-18': ty='A321'
    if k=='UA2610|2026-10-03': ty='B39M'
    if f.get('via'):
        v=f['via']; ic,pv,ev=STOP[v]; EL[v]=ev; P,i=points(f); g=[q for q in P if q[3]=='ground' and dist(q[1:3],pv)<12]; t0,t1=g[0][0],g[-1][0]; f1=dict(f); hq=lambda q:corr(float(q[3]),qn(k,min((('dep',dist(q[1:3],f['pa'])),('arr',dist(q[1:3],f['pb'])),('via',dist(q[1:3],pv))),key=lambda x:x[1])[0])); cut=lambda a,b:[[q[0],q[1],q[2],hq(q),q[4],q[5],q[7]] for q in P if a<q[0]<b and q[3] not in('ground',None)]
        # 落地、离地时刻取贴地前后的那两个点
        R1=cut(0,t0+1); R2=cut(t1-1,9e12); R1=[q for q in R1 if q[0]<t0]; R2=[q for q in R2 if q[0]>t1]
        a,i1=leg(f,ty,A,f['pa'],(v,ic,False),pv,R1,None,t0,f['t0'],None); b,i2=leg(f,ty,(v,ic,False),pv,B,f['pb'],R2,t1,None,None,f['t1']); return a+b,[i1,i2]
    R,off,land,i=clean(f)
    a,i1=leg(f,ty,A,f['pa'],B,f['pb'],R,off,land,f['t0'],f['t1'],*(VIA.get(k) or (None,None))); return a,[i1]
# 公布航线里 2012 年的表没有的新航路：走台湾海峡外侧的 M503，用有完整记录的 MU726 / MU509 的真实航迹当样板
def tmpl(k,lat0,lat1):
    R=spikes(clean(BY[k])[0]); o=[]; 
    for q in R:
        if min(lat0,lat1)<=q[1]<=max(lat0,lat1) and (not o or dist(o[-1],q[1:3])>25): o.append((q[1],q[2]))
    return o
E_COAST=[(28.01,121.87),(29.21,122.53),(29.96,122.36)]        # 2012 年表里的 W13：BEGMO – TOGUG – HSN
N_=tmpl('MU726|2026-03-18',22.3,26.95)+E_COAST; N_=[p for i,p in enumerate(N_) if p[1]>116.2]
S_=E_COAST[::-1]+tmpl('MU509|2026-05-20',27.49,24.4)+[p for p in tmpl('CX369|2026-03-18',24.3,22.95)]
VIA={'MU722|2025-07-23':(None,N_),'CX376|2025-08-08':(None,N_),'MU726|2026-03-18':(None,E_COAST),'CX303|2025-08-20':(S_,None),'CX369|2026-03-18':([p for p in S_ if p[0]>28.5],None),'MU509|2026-05-20':([p for p in S_ if p[0]>28.5],None),'MU502|2026-05-07':(N_,None)}
if __name__=='__main__':
    Z=lambda t: D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%d %H:%M'); OUT={}
    for f in F:
        CH.clear()
        try: N,inf=full(f['k'])
        except Exception as e:
            import traceback; print(f['k'],'ERR',e); traceback.print_exc(); continue
        for c in CH:
            if '-g' in sys.argv: print('      ',f['k'],*c)
        N=np.array(N,float); OUT[f['k']]=(N,inf); S=cum(N[:,1:3]); rt=sum(b[0]-a[0] for a,b in zip(N,N[1:]) if a[4] and b[4] and b[0]-a[0]<240); air=sum(i['tdn']-i['toff'] for i in inf); back=(np.diff(N[:,0])<0).sum()
        v=np.diff(S)/np.maximum(.5,np.diff(N[:,0]))*3600; bad=(v[20:-20]>1250).sum()
        print('%-17s %s–%s 空中 %3d 分（计划 %3d） %5.0f km 有记录 %3.0f%%  顶 %5.0f  跑道 %s  倒退 %d 超速 %d'%(f['k'],Z(inf[0]['toff']),Z(inf[-1]['tdn']),air/60,(f['t1']-f['t0'])/60,S[-1],100*rt/air,N[:,3].max(),' '.join('%s%s→%s%s'%(i['rw'][0],'' if i['rw'][1] else '?',i['rw'][2],'' if i['rw'][3] else '?') for i in inf),back,bad))
    pickle.dump(OUT,open('/tmp/full.pkl','wb'))
