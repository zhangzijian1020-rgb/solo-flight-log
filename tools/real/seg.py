import sys; sys.path.insert(0,'/home/claude/real')
import trk; from trk import *
trk.PICK['FR6516|2026-05-14']='48c2a2'
CSM={'FR2672|2026-05-09':'RYR598Z','FR6516|2026-05-14':'RYR8FJ','W62427|2026-05-14':'WZZ148','QR245|2026-09-13':'QTR47Q','TK2000|2026-09-16':'THY1SF','TK2001|2026-09-18':'THY8FV','QR240|2026-09-18':'QTR56L'}
def points(f):
    P,i=load(f); cs=CSM.get(f['k'],f['cs']); last=None; cur=[]; R=[]
    for q in P:
        e=q[8] or {}; c=e.get('flight'); c=c.strip() if c else None
        if c and '@' not in c: last=c
        R.append((q,last))
    # 呼号只在一部分点上有：往前补
    nxt=None
    for k in range(len(R)-1,-1,-1):
        q,c=R[k]
        if c is None: R[k]=(q,nxt)
        else: nxt=c
    Q=[q for q,c in R if c==cs]
    o=[]
    for q in Q:
        if (q[6] or 0)&1: continue
        if o and q[0]-o[-1][0]<.5: continue
        if o:
            d=km(o[-1][1],o[-1][2],q[1],q[2]); dt=q[0]-o[-1][0]
            if d/dt*3600>1350 and d>1.5: continue
        o.append(q)
    return o,i
if __name__=='__main__':
    T=lambda t: D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%d %H:%M:%S')
    for f in F:
        P,i=points(f)
        if not P: print(f['k'],'--'); continue
        air=[q for q in P if q[3]!='ground']; g0=[q for q in P if q[3]=='ground' and q[0]<air[0][0]+600]; g1=[q for q in P if q[3]=='ground' and q[0]>air[-1][0]-600]
        sh=lambda q: (T(q[0]),round(km(q[1],q[2],*f['pa'])),round(km(q[1],q[2],*f['pb'])),q[3],q[4],q[7])
        print(f['k'],len(P),'| g0',len(g0),(T(g0[-1][0]),g0[-1][4]) if g0 else '','| first',sh(air[0]),sh(air[min(6,len(air)-1)]),'| last',sh(air[-1]),'| g1',len(g1),(T(g1[0][0]),g1[0][4]) if g1 else '')
