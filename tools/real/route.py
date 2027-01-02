"""把每一班的公开航迹记录整理成一条完整的路线：有记录的照记录，中间和两头没有接收站的地方按真实的爬升/下降样子和大圆补上，并且标出来哪些是补的。"""
import sys,json,math,numpy as np; sys.path.insert(0,'/home/claude/real')
from seg import *
EL=dict(HKG=28,HGH=23,PEK=116,PVG=13,HAK=75,SZX=13,TYN=2575,HRB=457,SIN=22,YIW=262,AKL=23,CHC=123,ZQN=1171,LON=83,ROM=427,BUD=495,KEF=171,KUL=69,BKK=5,CAN=50,NBO=5330,DOH=13,IST=325,NAV=3100,SFO=13,LAX=125,HNL=13)
KT=.514444*3.6
def gc(a,b,u):      # 大圆上的点
    la1,lo1,la2,lo2=map(math.radians,(*a,*b)); d=2*math.asin(min(1,math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2)))
    if d<1e-9: return np.tile(np.array(a,float),(len(u),1))
    u=np.asarray(u); A=np.sin((1-u)*d)/math.sin(d); B=np.sin(u*d)/math.sin(d); x=A*math.cos(la1)*math.cos(lo1)+B*math.cos(la2)*math.cos(lo2); y=A*math.cos(la1)*math.sin(lo1)+B*math.cos(la2)*math.sin(lo2); z=A*math.sin(la1)+B*math.sin(la2); return np.c_[np.degrees(np.arctan2(z,np.hypot(x,y))),np.degrees(np.arctan2(y,x))]
def dist(a,b): return 6371*2*math.asin(min(1,math.sqrt(math.sin(math.radians(b[0]-a[0])/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(math.radians(((b[1]-a[1]+540)%360)-180)/2)**2)))
def line(ps,n=40):      # 过几个点的折线（每段大圆），拐角磨圆
    o=[np.array(ps[0],float)]
    for a,b in zip(ps,ps[1:]): o+=list(gc(a,b,np.linspace(0,1,n)[1:]))
    return np.array(o)
try: WX=json.load(open('/home/claude/real/wx.json'))
except Exception: WX={}
def corr(h,q):      # 气压高度 → 按当时机场气压修正的海拔（越高修得越少）
    return h+((q or 1013.25)-1013.25)*27.3*max(0,min(1,(18000-h)/15000))
def qn(k,e): return ((WX.get(k) or {}).get(e) or {}).get('q')
def clean(f):
    """取这一班从离地到落地的那些点：[t,lat,lon,ft,gs,trk,vs]，再加上滑行时的首尾时刻"""
    P,i=points(f); 
    if f['k']=='MU551|2026-05-08': P=[q for q in P if q[0]>f['t0']+6000]
    o=[]; land=None; off=None
    for q in P:
        g=q[3]=='ground'; db=km(q[1],q[2],*f['pb']); da=km(q[1],q[2],*f['pa'])
        if g:
            if not o and da<9: off=q[0]
            if o and db<9 and len(o)>5: land=q[0]; break
            continue
        if q[3] is None: continue
        if o and q[0]-o[-1][0]>1500 and km(q[1],q[2],o[-1][1],o[-1][2])<45 and o[-1][3]<6000: break      # 落地以后又飞的下一班
        o.append([q[0],q[1],q[2],corr(float(q[3]),qn(f['k'],'dep' if da<db else 'arr')),q[4],q[5],q[7]])
    return o,off,land,i
TYP={'A333':'A333','A332':'A332','A21N':'A21N','A321':'A321','A320':'A320','A20N':'A320','B738':'B738','B38M':'B38M','B737':'B738','B39M':'B39M','B77W':'B77W','B772':'B772','B788':'B788','B789':'B789','A359':'A359','C919':'A321'}
CLB={'A333':'CX958|2025-05-30','A332':'MU712|2026-03-23','A21N':'CX717|2026-08-05','A321':'MU726|2026-03-18','A320':'NZ515|2026-03-21','B738':'FR2672|2026-05-09','B38M':'FR6516|2026-05-14','B39M':'UA2610|2026-10-03','B77W':'UA869|2026-10-09','B772':'UA1170|2026-10-05','B788':'QR245|2026-09-13','B789':'MU202|2026-05-19','A359':'CX734|2026-01-19'}
DES={'A333':'CX369|2026-03-18','A332':'CX369|2026-03-18','A21N':'BA801|2026-05-17','A321':'TK2001|2026-09-18','A320':'NZ515|2026-03-21','B738':'FR2672|2026-05-09','B38M':'FR6516|2026-05-14','B39M':'UA2610|2026-10-03','B77W':'QR240|2026-09-18','B772':'UA1170|2026-10-05','B788':'QR245|2026-09-13','B789':'QR245|2026-09-13','A359':'CX113|2026-03-18'}
BY={f['k']:f for f in F}; _c={}
def cl(k):
    if k not in _c: _c[k]=clean(BY[k])
    return _c[k]
def climb(ty):      # 样板：离地后第几秒，爬到多高（离机场），飞了多远（公里）
    p,off,_,_=cl(CLB[ty]); e=EL[BY[CLB[ty]]['a']]; t0=p[0][0]-max(0,(p[0][3]-e))/2400*60; d=0; T=[0];H=[0];S=[0]; last=None
    for q in p:
        if last is not None: d+=dist(last[1:3],q[1:3])
        else: d=max(0,(q[0]-t0))*.075
        last=q; T.append(q[0]-t0+.01*len(T)); H.append(max(H[-1],q[3]-e)); S.append(d)
        if q[3]>30500 or q[0]-t0>2100: break
    return np.array(T),np.array(H),np.array(S)
def desc(ty):       # 样板：落地前第几秒，多高，还有多远
    p,_,ld,_=cl(DES[ty]); e=EL[BY[DES[ty]]['b']]; t1=p[-1][0]+max(0,p[-1][3]-e)/750*60; d=0; T=[0];H=[0];S=[0]; last=None
    for q in p[::-1]:
        if last is not None: d+=dist(last[1:3],q[1:3])
        else: d=max(0,(t1-q[0]))*.072
        last=q; T.append(t1-q[0]+.01*len(T)); H.append(max(H[-1],q[3]-e)); S.append(d)
        if q[3]>30500 or t1-q[0]>2400: break
    return np.array(T),np.array(H),np.array(S)
