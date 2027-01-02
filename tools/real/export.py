"""full.pkl → 网站用的航迹：data/real/trk.js（每班一串紧凑编码：时刻、纬度、经度、高度、这一点有没有记录）"""
import sys,pickle; sys.path.insert(0,'/home/claude/real')
from build import *
from scipy.ndimage import gaussian_filter1d as gf
O=pickle.load(open('/tmp/full.pkl','rb'))
def series(k,dt=2.):
    N,inf=O[k]; u=np.r_[True,np.diff(N[:,0])>.05]; N=N[u]; t=np.arange(N[0,0],N[-1,0],dt); lo=np.degrees(np.unwrap(np.radians(N[:,2]))); la=np.interp(t,N[:,0],N[:,1]); lo=np.interp(t,N[:,0],lo); h=np.interp(t,N[:,0],N[:,3])
    # 有记录：两个记录点之间不到两分半
    rec=np.zeros(len(t),bool); T=N[:,0]; r=N[:,4]>0
    for a,b in zip(range(len(N)-1),range(1,len(N))):
        if r[a] and r[b] and T[b]-T[a]<150: rec[int((T[a]-t[0])/dt):int((T[b]-t[0])/dt)+2]=True
    def sm(v,s): p=int(5*s/dt); w=np.r_[2*v[0]-v[p:0:-1],v,2*v[-1]-v[-2:-p-2:-1]]; return gf(w,s/dt)[p:-p]
    w=np.clip(gf(rec.astype(float),8/dt),0,1); m=lambda v,a,b:w*sm(v,a)+(1-w)*sm(v,b)
    gnd=np.zeros(len(t),bool)
    for i in inf: gnd|=(t>=i['tdn'])&(t<=i['tdn']+90)
    la2,lo2,h2=m(la,4,11),m(lo,4,11),m(h,5,14)
    # 地面那一段高度不抹
    lift=[i['toff'] for i in inf]; 
    for a in lift: q=(t<a)&(t>a-120); h2[q]=h[q]
    for i in inf: q=(t>i['tdn'])&(t<i['tdn']+120); h2[q]=h[q]
    return t,la2,lo2,h2,rec,inf
def dp(t,la,lo,h,rec,f):
    n=len(t); cx=111.2e3*np.cos(np.radians(la)); d=np.full(n,9e9)
    for p in [f['pa'],f['pb']]+([STOP[f['via']][1]] if f.get('via') else []): d=np.minimum(d,np.hypot((la-p[0])*111.2e3,(((lo-p[1]+540)%360)-180)*cx))
    tol=np.clip(18+.0035*d,18,420); tv=np.where(h>24000,90,35)
    keep=np.zeros(n,bool); keep[[0,-1]]=True; rc=np.nonzero(np.diff(rec.astype(int)))[0]; keep[rc]=True
    st=[(a,b) for a,b in zip(np.nonzero(keep)[0],np.nonzero(keep)[0][1:])]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        s=slice(a+1,b); u=(t[s]-t[a])/(t[b]-t[a]); e=np.hypot((la[s]-la[a]-(la[b]-la[a])*u)*111.2e3,(lo[s]-lo[a]-(lo[b]-lo[a])*u)*cx[s])/tol[s]; v=np.abs(h[s]-h[a]-(h[b]-h[a])*u)/tv[s]; q=np.maximum(e,v); i=int(q.argmax())
        if q[i]>1 or (t[b]-t[a])>900: 
            if q[i]<=1: i=(b-a)//2-1
            j=a+1+i; keep[j]=True; st+=[(a,j),(j,b)]
    return np.nonzero(keep)[0]
def enc(v):
    v=int(v); v=~(v<<1) if v<0 else v<<1; o=''
    while v>=0x20: o+=chr((0x20|(v&0x1f))+63); v>>=5
    return o+chr(v+63)
def pack(t,la,lo,h,rec,K):
    o='';p=[0,0,0,0]
    for i in K:
        q=[int(round((t[i]-t[0])*.5)),int(round(la[i]*1e4)),int(round(lo[i]*1e4)),int(round(h[i]/10))]; o+=enc((q[0]-p[0])*2+(1 if rec[i] else 0))+enc(q[1]-p[1])+enc(q[2]-p[2])+enc(q[3]-p[3]); p=q
    return o
def globe(k,n=None):
    """地球上画线用的：照真实航迹走，但机场附近几十公里内的盘旋、绕圈抹平（在整个地球的尺度上看不见，飞机图标却会跟着打转）"""
    t,la,lo,h,rec,inf=SS[k]; f=BY[k]; out=[]; cut=[0]+[int((i['tdn']+60-t[0])/(t[1]-t[0])) for i in inf[:-1]]+[len(t)]
    ps=[f['pa']]+([STOP[f['via']][1]] if f.get('via') else [])+[f['pb']]
    for a,b,p,q in zip(cut,cut[1:],ps,ps[1:]):
        P=np.c_[la[a:b],lo[a:b]]; w=np.round((P[0,1]-p[1])/360)*360; A=np.array([p[0],p[1]+w]); w=np.round((P[-1,1]-q[1])/360)*360; B_=np.array([q[0],q[1]+w])
        da=np.array([dist(x,p) for x in P[::10]]); db=np.array([dist(x,q) for x in P[::10]]); D0=dist(p,q); R0=min(75,D0*.16); i0=np.nonzero(da>R0)[0]; i0=i0[0]*10 if len(i0) else 0; i1=np.nonzero(db>R0)[0]; i1=i1[-1]*10+10 if len(i1) else len(P)
        Q=np.vstack([A[None],P[i0:i1:5],B_[None]]); Q=dense([tuple(x) for x in Q],5.); Q[:,1]=np.degrees(np.unwrap(np.radians(Q[:,1]))); Q[:,1]+=np.round((A[1]-Q[0,1])/360)*360; s=cum(Q); u,ix=np.unique(np.round(s,3),return_index=True); g=np.arange(0,s[-1]+4,4.); g[-1]=min(g[-1],s[-1]); X=np.c_[np.interp(g,s[ix],Q[ix,0]),np.interp(g,s[ix],Q[ix,1])]
        sg=min(420.,max(30.,D0*.17))/4; pad=min(int(5*sg),len(X)-3)
        def sm(v): z=np.r_[2*v[0]-v[pad:0:-1],v,2*v[-1]-v[-2:-pad-2:-1]] if len(v)>pad+2 else v; r=gf(z,sg); return r[pad:-pad] if len(v)>pad+2 else r
        Y=np.c_[sm(X[:,0]),sm(X[:,1])]; Y[0]=A; Y[-1]=B_; m=max(8,min(90,int(s[-1]/45))); j=np.unique(np.round(np.linspace(0,len(Y)-1,m)).astype(int)); out.append([Y[j],float(cum(Y)[-1])])
    return out
def packg(Y):
    o='';p=[0,0]
    for y in Y: q=[int(round(y[0]*1e3)),int(round(y[1]*1e3))]; o+=enc(q[0]-p[0])+enc(q[1]-p[1]); p=q
    return o
SS={}
def okf(k,inf):      # 离地、接地的时刻准不准：记录离它不到六分钟就算
    N=O[k][0]; T=[r[0] for r in N if r[4]]
    if not T: return [0,0]
    return [int(min(T)-inf[0]['toff']<360),int(inf[-1]['tdn']-max(T)<360)]
if __name__=='__main__':
    R={}; tot=0; S={}
    for f in F:
        t,la,lo,h,rec,inf=series(f['k']); K=dp(t,la,lo,h,rec,f); S[f['k']]=SS[f['k']]=(t,la,lo,h,rec,inf); gl=globe(f['k']); tot+=len(K); air=np.zeros(len(t),bool)
        for i in inf: air|=(t>=i['toff'])&(t<=i['tdn'])
        R[f['k']]=dict(t=round(float(t[0]),0),n=len(K),up=[round(i['toff']-t[0]) for i in inf],dn=[round(i['tdn']-t[0]) for i in inf],rc=round(float(rec[air].mean()),3),rw=[i['rw'] for i in inf],ok=okf(f['k'],inf),g=[packg(y) for y,_ in gl],gk=[round(z) for _,z in gl],d=pack(t,la,lo,h,rec,K))
        if '-v' in sys.argv: print(f['k'],len(t),len(K),len(R[f['k']]['d']),round(float(rec[air].mean()),2))
    pickle.dump(S,open('/tmp/series.pkl','wb')); j=json.dumps(R,separators=(',',':')); open('/tmp/trk.json','w').write(j); os.makedirs('/home/claude/stand_src/override/data/real',exist_ok=True); open('/home/claude/stand_src/override/data/real/trk.js','w').write('/* 每一班的真实航迹，由 tools/real 里的脚本整理。记录来自 adsb.lol（ODbL）；怎么补缺口见 README */\nwindow.TRK='+j+';\n'); import gzip; print(len(R),'点',tot,'字节',len(j),'压缩后',len(gzip.compress(j.encode())))
