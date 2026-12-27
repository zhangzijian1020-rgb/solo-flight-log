import sys, re, json, numpy as np
sys.path.insert(0,'/home/claude/acx')
from asm import load, T
import raw
BODY,WING,HSTAB,FIN,COWL,METAL,FAN,PYLON,WINGLET,GLASS,DARK,EXCL=range(12)
PN="BODY WING HSTAB FIN COWL METAL FAN PYLON WINGLET GLASS DARK EXCL".split()
R=lambda p:re.compile(p,re.I)
RULES=[  # (regex, part) first match wins; WINDOWS handled separately
 (R(r'window|windshield|windscreen|glass|vidro|janela'),'WIN'),
 (R(r'winglet|sharklet|wingtip|wing\.?tip|fence'),WINGLET),
 (R(r'vstab|vert|rudder|leme|deriva|^fin\b|^fin|fin$|tailfin'),FIN),
 (R(r'hstab|horz|elevator|profundor|stab'),HSTAB),
 (R(r'pylon|suport.*(turbo|tubo|intake)|(turbo|tubo).*suport|enginestrut|fairingpylon'),PYLON),
 (R(r'blade|spinner|(?<!tubo)(?<!turbo)fan(?!c)|fan_|lfan|rfan|helice'),FAN),
 (R(r'nozzle|exhaust|core|plug|tailpipe|tailcone|cone_eng|^cone|pin(tubo|turbo)|back(tubo|turbo)|cfm.*core'),METAL),
 (R(r'eng|nacelle|cowl|revers|intake|inlet|casing|(tubo|turbo)fan|chrome|duct'),COWL),
 (R(r'flap|slat|aileron|spoiler|krueger|wingsuport|canoe|track|^wing|wing|asa|ible|oble|lowerpanel|panelupper|panel1upper|fairing\d|fairing[lr]\d|flapfairing'),WING),
 (R(r'fuselage|fuse|body|barriga|belly|door|porta|exit|hatch|nose|radome|cargo|apu|tail$|^tail'),BODY),
]
def sample_surface(V,F,n):
    """在三角形表面上按面积均匀撒点（低面数模型的顶点太稀，不能直接拿顶点统计截面）"""
    a=V[F[:,0]];b=V[F[:,1]];c=V[F[:,2]]
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; tot=ar.sum()
    if tot<=0: return V
    k=np.random.default_rng(1).choice(len(F),size=n,p=ar/tot)
    u=np.random.default_rng(2).random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]
    return a[k]+(b[k]-a[k])*u[:,:1]+(c[k]-a[k])*u[:,1:]
FUSE=R(r'^fuselage$|^fuselage\.0+$|^fuselage$|fuselage|^fuse$')
def build(name, files, fuse_names=None, extra=None, verbose=True):
    objs=[]
    for f,M in files: objs+=load(f,M,tag=f.split('/')[-1])
    extra=extra or {}
    recs=[]
    for (n,v,t,tag) in objs:
        if raw.EX.search(n): continue
        p=None
        for k,pp in extra.items():
            if re.search(k,n,re.I): p=pp; break
        if p is None:
            for rx,pp in RULES:
                if rx.search(n): p=pp; break
        if p=='WIN':
            if np.ptp(v[:,0])>5:
                # 一整条客舱窗：只留机头那几块（驾驶舱窗），其余不要
                cen=v[t].mean(1); nosex=v[:,0].max()
                tt=t[cen[:,0]>nosex-0.0]  # placeholder, refined after profile
                recs.append([n,v,t,'WINSPLIT',tag]); continue
            p=GLASS
        recs.append([n,v,t,p if p is not None else -1,tag])
    # fuselage skin -> profile
    cand=[r for r in recs if r[3]==BODY and (FUSE.search(r[0]) if fuse_names is None else re.search(fuse_names,r[0],re.I))]
    big=max(cand,key=lambda r:len(r[2])); Lb=np.ptp(big[1][:,0])
    fs=[r for r in cand if r is big or np.ptp(r[1][:,0])>.5*Lb]
    skin_ids=set(id(r) for r in fs)
    FV=np.vstack([sample_surface(r[1],r[2],60000) for r in fs]+[r[1] for r in fs])
    xn=FV[:,0].max(); xt=FV[:,0].min(); L=xn-xt
    st=np.arange(0,L+.25,.25); prof=np.zeros((len(st),3))   # yTop, yBot, halfW
    for i,dd in enumerate(st):
        m=np.abs((xn-FV[:,0])-dd)<.35
        if m.sum()<3: prof[i]=np.nan; continue
        q=FV[m]; prof[i]=[q[:,1].max(),q[:,1].min(),np.abs(q[:,2]).max()]
    okp=~np.isnan(prof[:,2]); mids=okp&(st>.2*L)&(st<.8*L)
    Rm=float(np.median(prof[mids,2]))
    for i,dd in enumerate(st):
        if not okp[i]: continue
        m=np.abs((xn-FV[:,0])-dd)<.35; q=FV[m]
        up=q[q[:,1]>=prof[i,0]-1.15*min(Rm,prof[i,2])]
        if len(up)>=3: prof[i,2]=np.abs(up[:,2]).max()
    for j in range(3):
        y=prof[:,j]; ok=~np.isnan(y); prof[:,j]=np.interp(st,st[ok],y[ok])
    def P(x):
        d=np.clip(xn-x,0,L); return np.stack([np.interp(d,st,prof[:,j]) for j in range(3)],-1)
    # 客舱窗条：机头 12% 以内的三角形当驾驶舱玻璃
    for r in recs:
        if r[3]=='WINSPLIT':
            cen=r[1][r[2]].mean(1); r[2]=r[2][(xn-cen[:,0])<.12*L]; r[3]=GLASS
    recs=[r for r in recs if len(r[2])]
    # interior / unknown fallback
    kept=[]
    for r in recs:
        n,v,t,p,tag=r
        pr=P(v[:,0]); yT,yB,hw=pr[:,0],pr[:,1],pr[:,2]; h=yT-yB
        inside=(np.abs(v[:,2])<hw*.9)&(v[:,1]<yT-.08*h)&(v[:,1]>yB+.12*h)&(v[:,0]<xn-.02*L)&(v[:,0]>xt+.02*L)
        if p in (-1,BODY,DARK) and inside.mean()>.97 and id(r) not in skin_ids:
            if verbose and len(t)>50: print("  interior:",n,len(t))
            continue
        if p==-1:
            c=v.mean(0); pc=P(np.array([c[0]]))[0]
            if abs(c[2])<pc[2]*1.1 and pc[1]-.3<c[1]<pc[0]+.3: p=BODY
            elif c[1]>pc[0]+.5 and xn-c[0]>.6*L: p=FIN
            elif xn-c[0]>.78*L: p=HSTAB
            else: p=WING
            if verbose and len(t)>30: print("  guess",PN[p],n,len(t))
        if p==EXCL: continue
        kept.append((n,v,t,p))
    return kept,dict(xn=xn,xt=xt,L=L,st=st,prof=prof,P=P,skin=[r[0] for r in fs])
PALP=[(232,232,228),(140,150,165),(120,175,225),(215,60,60),(250,240,200),(90,90,100),(25,25,30),(170,200,90),(245,150,30),(20,30,90),(10,10,10)]
def preview(kept,fn,W=1000,H=620):
    from preview import render
    import preview as pv
    pv.PAL=PALP
    V=[];F=[];Pp=[];off=0
    for n,v,t,p in kept: V.append(v);F.append(t+off);Pp+=[p]*len(t);off+=len(v)
    render(np.vstack(V),np.vstack(F),np.array(Pp),fn,W,H)
if __name__=="__main__":
    I=np.eye(4)
    sets={"b738":[(f,I) for f in ['737-800/Models/737-800.ac','737-800/Models/LWing.ac','737-800/Models/RWing.ac','737-800/Models/HorzStab.ac','737-800/Models/VertStab.ac','737-800/Models/winglet.ac']],
      "b77w":[("777/Models/777-300ER.ac",I)],"b772":[("777/Models/777-200.ac",I)],"b788":[("787-8/Models/787-8.ac",I)],"b789":[("787-9/Models/787-9.ac",I)],
      "a359":[("A350XWB/Models/A350XWB-900.ac",I)],"a333":[("A330-300-Prestes/Models/A330-300.ac",I)],"a321":raw.a321()}
    for k in sys.argv[1:]:
        kept,info=build(k,sets[k])
        cnt={}
        for n,v,t,p in kept: cnt[PN[p]]=cnt.get(PN[p],0)+len(t)
        print(k,"L=%.1f"%info['L'],cnt)
        preview(kept,f'out/{k}_cls.png')
