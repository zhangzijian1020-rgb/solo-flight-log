import json,gzip,glob,os,math,collections,datetime as D
B='/home/claude/fdjob/'; F=json.load(open(B+'job/flights.json'))
PICK={'CA111|2025-07-02':'78115d','MU722|2025-07-23':'782296','NZ628|2026-03-22':'c829ac','BA801|2026-05-17':'408229','KQ887|2026-08-20':'04c15a','UA1346|2026-10-08':'a290d0'}
def km(a,b,c,d): p=math.radians((a+c)/2); return 111.2*math.hypot(a-c,(((b-d+540)%360)-180)*math.cos(p))
def load(f):
    hx=PICK.get(f['k'],f['hex']); P=[]; info={}
    for p in sorted(glob.glob(B+'out/trk/'+f['k'].replace('|','_')+'__*__'+(hx or 'zz')+'.json.gz')):
        j=json.load(gzip.open(p)); info={k:j.get(k) for k in('icao','r','t','desc')}
        for q in j['trace']: P.append((j['ts']+q[0],*q[1:]))
    P.sort(key=lambda q:q[0]); return P,info
# 一架飞机一天飞好几段：按着陆和长时间的空档切开，挑和这一班时间、起点、终点对得上的那一段
def legs(f,P):
    S=[]; cur=[]
    for q in P:
        if cur:
            g=q[0]-cur[-1][0]; a=cur[-1]; d=km(a[1],a[2],q[1],q[2]); jump=(q[6] or 0)&2
            if (jump and g>600) or (g>1500 and d<40): S.append(cur); cur=[]
        cur.append(q)
    if cur: S.append(cur)
    return S
if __name__=='__main__':
    T=lambda t: D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%H:%M')
    for f in F:
        P,inf=load(f); 
        if not P: print(f['k'],'— 没有记录'); continue
        for s in legs(f,P):
            a,b=s[0],s[-1]; al=[q[3] for q in s if isinstance(q[3],(int,float))]; gap=sorted([(round((s[i+1][0]-s[i][0])/60),i) for i in range(len(s)-1)],reverse=True)[:3]; ex=collections.Counter(k for q in s if q[8] for k in q[8]); cs={(q[8] or {}).get('flight','').strip() for q in s}-{''}
            print(f['k'],inf['r'],inf['t'],cs,len(s),T(a[0]),T(b[0]),'plan',T(f['t0']),T(f['t1']),'| A %.0fkm %s | B %.0fkm %s | max %s | gaps %s |'%(km(a[1],a[2],*f['pa']),a[3],km(b[1],b[2],*f['pb']),b[3],max(al) if al else None,[g for g,_ in gap]),' '.join(f'{k}:{v}' for k,v in ex.items() if k in('wd','oat','nav_altitude_mcp','nav_qnh','squawk','ias','mach','nav_modes','true_heading','roll')))
