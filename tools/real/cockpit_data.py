"""四班有驾驶舱的航班：把航迹、当天的高空风和气温、算出来的发动机状态，做成每 4 秒一行的表，给驾驶舱的屏幕用"""
import sys,pickle; sys.path.insert(0,'/home/claude/real')
from build import *; import perf; from perf import atm,cas,G0
from scipy.ndimage import gaussian_filter1d as gf
SER=pickle.load(open('/tmp/series.pkl','rb')); FULL=pickle.load(open('/tmp/full.pkl','rb')); SKY='/home/claude/fdjob/out/sky/'
CK={'CX958|2025-05-30':dict(ac='A330',eng=perf.trent,pax=164),'CX376|2025-08-08':dict(ac='A330',eng=perf.trent,pax=216),'CX963|2025-07-16':dict(ac='A321N',eng=perf.leap,pax=194),'CX303|2025-08-20':dict(ac='A321N',eng=perf.leap,pax=186)}
QNH=json.load(open('/home/claude/real/qnh.json')) if os.path.exists('/home/claude/real/qnh.json') else {}
def air(k):
    """当天的气温、风：美国海洋大气局的全球资料，沿航迹每五分钟一列、21 个气压层"""
    z=np.load(SKY+k.replace('|','_')+'.npz'); ts=z['ts'].astype(float); lp=np.log(z['lv'].astype(float)*100)
    def f(t,p):
        j=np.clip(np.searchsorted(ts,t)-1,0,len(ts)-2); u=np.clip((t-ts[j])/(ts[j+1]-ts[j]),0,1); o=[]
        for v in ('tmp','u','v'):
            A=z[v]; x=np.array([np.interp(np.log(pp),lp[::-1],(A[a]*(1-w)+A[a+1]*w)[::-1]) for a,w,pp in zip(j,u,p)]); o.append(x)
        return o
    return f
def make(k):
    c=CK[k]; f=BY[k]; t,la,lo,h,rec,inf=SER[k]; R,off,land,i=clean(f); st=2; t,la,lo,h,rec=[x[::st] for x in (t,la,lo,h,rec)]; dt=t[1]-t[0]; n=len(t); inf=inf[0]
    Q0,Q1=qn(k,'dep') or 1013,qn(k,'arr') or 1013; qq=np.where(t<t[n//2],Q0,Q1); ht=h; h=h-(qq-1013.25)*27.3*np.clip((18000-h)/15000,0,1); T0,p=atm(h); T,u,v=air(k)(t,p); gx=np.gradient(lo)*111320*np.cos(np.radians(la))/dt; gy=np.gradient(la)*110950/dt; gx,gy=gf(gx,2.5),gf(gy,2.5); gs=np.hypot(gx,gy); ax,ay=gx-u,gy-v; tas=np.hypot(ax,ay); M=tas/np.sqrt(1.4*287.05*T); ias=cas(M,p); tk=np.degrees(np.arctan2(gx,gy))%360; hd=np.degrees(np.arctan2(ax,ay))%360
    # 高度是气压高度；真实几何高度按当天气温换算，升降率按气压高度算
    vs=gf(np.gradient(h)/dt*60,3); gam=np.arctan2(vs*.00508*T/T0,np.maximum(tas,30)); acc=gf(np.gradient(tas)/dt,6); air_=(t>=inf['toff'])&(t<=inf['tdn'])
    # 重量：空机 + 人（每人连行李 95 公斤）+ 油（先假定，再用算出来的总油耗回代一次；落地剩的按规定最低限度）
    ac=perf.AC[c['ac']]; zf=ac['oew']+c['pax']*95; rem=6200 if c['ac']=='A330' else 2700; burn=np.zeros(n)
    flap=np.where(h<3500,np.clip((3500-h)/3000,0,1),0)*.055*np.where(t>t[n//2],1,.45)
    for _ in range(3):
        m=zf+rem+(burn[-1]-burn); D_,cl=perf.drag(c['ac'],m,np.maximum(M,.2),p,flap); F=D_+m*G0*np.sin(gam)+m*acc; F=np.where(air_,F,np.where(t<inf['toff'],.82*(316e3 if c['ac']=='A330' else 143e3)*2*.86,0)); F=np.maximum(gf(F,2.5),0); r=c['eng'](F/2,np.maximum(M,0),T,p); burn=np.r_[0,np.cumsum(r['ff'][:-1]*2*dt/3600)]
    wd=np.degrees(np.arctan2(-u,-v))%360; ws=np.hypot(u,v)/.514444; al=cl/(.088/np.sqrt(np.maximum(.3,1-M*M)))-1.1-flap*95; pit=np.where(air_,np.degrees(gam)+np.clip(al,-2,9),0); pit=gf(np.where(t<inf['toff'],0,pit),2); om=gf(np.gradient(np.unwrap(np.radians(tk)))/dt,3); rol=np.degrees(np.arctan(tas*om/G0)); rol=np.where(air_,np.clip(rol,-28,28),0)
    S=np.r_[0,np.cumsum(np.hypot(np.diff(la)*110.95,np.diff(lo)*111.32*np.cos(np.radians(la[1:]))))]/1.852; nm=S[-1]-S
    # 当时飞机自己发出来的：应答机编码、自动驾驶选的高度、风（有的才填）
    sel=[None]*n; sq=[None]*n; P,_=points(f); a=s=None; idx=0; ev=[]
    for q in P:
        e=q[8] or {}
        if 'nav_altitude_mcp' in e: ev.append((q[0],'a',e['nav_altitude_mcp']))
        if 'squawk' in e: ev.append((q[0],'s',e['squawk']))
    lst={'a':None,'s':None}; lt=-1e9; lastrec=max([q[0] for q in P if q[3]!='ground'] or [0]); firstrec=P[0][0]
    for j in range(n):
        while idx<len(ev) and ev[idx][0]<=t[j]: lst[ev[idx][1]]=ev[idx][2]; idx+=1
        if firstrec-40<=t[j]<=lastrec+45: sel[j]=lst['a']; sq[j]=lst['s']
    chk=[(q[0],(q[8] or {}).get('ias'),(q[8] or {}).get('mach'),(q[8] or {}).get('tas'),(q[8] or {}).get('wd'),(q[8] or {}).get('ws'),(q[8] or {}).get('roll'),(q[8] or {}).get('oat')) for q in P if q[8] and ('ias' in q[8] or 'wd' in q[8])]
    for x in chk[::max(1,len(chk)//12)]:
        j=int((x[0]-t[0])/dt); 
        if 0<=j<n: print('   对照',D.datetime.fromtimestamp(x[0],D.timezone.utc).strftime('%H:%M:%S'),'记录 ias/M/tas/风/坡度/温',x[1:],'| 算出来',round(float(ias[j])),round(float(M[j]),3),round(float(tas[j]/.514444)),'%d/%d'%(wd[j],ws[j]),round(float(rol[j]),1),round(float(T[j]-273.15),1))
    crz=np.median(h[h>h.max()-400]); ix=np.nonzero(h>h.max()-250)[0]; tc,td=ix[0],ix[-1]
    o=lambda x,d: [None if (y is None or not np.isfinite(y)) else (round(float(y),d) if d else int(round(float(y)))) for y in x]
    st2=2; z=slice(None,None,st2); N_=(None,)
    wp=names(k,t,la,lo); wp+= [['T/C',round(float(la[tc]),4),round(float(lo[tc]),4),int(t[tc]),1],['T/D',round(float(la[td]),4),round(float(lo[td]),4),int(t[td]),-1]]; wp.sort(key=lambda w:w[3])
    tr=np.where(t<t[n//2],9000 if f['a']=='HKG' else 9850,11000 if f['b']=='HKG' else 11800); pf=np.where(h>tr,h,h+(qq-1013.25)*27.3)
    C=dict(la=o(la[z],4),lo=o(lo[z],4),ft=o(pf[z],0),gs=o(gs[z]/.514444,0),tas=o(tas[z]/.514444,0),m=o(M[z],3),ias=o(np.maximum(30,ias[z]),0),hd=o(hd[z],1),tk=o(tk[z],1),vs=o(np.round(vs[z]/50)*50,0),wd=o(wd[z],0),ws=o(ws[z],0),sat=o(T[z]-273.15,1),ff=o(np.round(r['ff'][z]/20)*20,0),n1=o(r['n1'][z],1),n2=o(r['n2'][z],1),egt=o(r['egt'][z],0),fu=o(np.round(burn[z]/10)*10,0),nm=o(nm[z],1),rol=o(rol[z],1),pit=o(pit[z],1),alt_sel=sel[z],sq=sq[z],rec=[1 if x else 0 for x in rec[z]])
    if r['epr'] is not None: C['epr']=o(r['epr'][z],3); C['n3']=o(r['n3'][z],1)
    for w in ('alt_sel','sq'):       # 大多数时候不变，写成 [从第几行起, 值]
        a=[]; p_='~'
        for i_,x in enumerate(C[w]):
            if x!=p_: a.append([i_,x]); p_=x
        C[w]=a
    q=[Q0,Q1]; J=dict(t0=int(t[0]),dt=dt*st2,n=len(C['la']),fl=int(round(crz/100)),to=int(inf['toff']),ta=int(inf['tdn']),ta_ft=9000 if f['a']=='HKG' else 9850,tl_ft=9000 if f['b']=='HKG' else 11800,qnh=q,wp=wp,c=C)
    print(k,'巡航',round(crz),'总油耗',round(burn[-1]),'kg','巡航时 N1 %.1f EGT %.0f FF %.0f M %.3f ias %.0f tas %.0f'%tuple(float(x[len(x)//2]) for x in (r['n1'],r['egt'],r['ff'],M,ias,tas/.514444)),'重量',round(float(m[0])),round(float(m[-1])))
    print('   航路点',' '.join(w[0] for w in wp)); return J
def names(k,t,la,lo):
    """离航迹 2.5 公里以内的公开航路点，去掉挨得太近的"""
    cs=[]; 
    for n in G:
        if not(la.min()-.1<n[1]<la.max()+.1 and lo.min()-.1<n[2]<lo.max()+.1): continue
        d=np.hypot((la-n[1])*110.95,(lo-n[2])*111.32*math.cos(math.radians(n[1]))); j=int(d.argmin())
        if d[j]<2.5: cs.append((j,float(d[j]),n))
    cs.sort(); o=[]
    for j,d,n in cs:
        if o and dist(o[-1][1:3],n[1:3])<14: continue
        o.append([n[0],round(n[1],4),round(n[2],4),int(t[j]),0])
    return o
if __name__=='__main__':
    os.makedirs('/tmp/real',exist_ok=True)
    for k in CK:
        J=make(k); s=json.dumps(J,separators=(',',':')); open('/tmp/real/'+k.replace('|','-')+'.json','w').write(s); print('   ',len(s))
