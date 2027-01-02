"""夜里起降的那些机场周围的真实道路：OpenStreetMap（Geofabrik 分区文件）。大路存成折线，小路栅格化成 30 米一格的密度"""
import sys,os,json,subprocess,numpy as np,math,time
AREA={'CHC':((-43.50,172.58),['australia-oceania/new-zealand'],.38,.50),'LHR':((51.48,-.38),['europe/united-kingdom/england/greater-london','europe/united-kingdom/england/surrey','europe/united-kingdom/england/berkshire','europe/united-kingdom/england/buckinghamshire'],.34,.55),'HKG':((22.40,113.95),['asia/china/hong-kong','asia/china/guangdong','asia/china/macau'],.52,.60),'HGH':((30.23,120.35),['asia/china/zhejiang'],.45,.52),'HAK':((19.95,110.42),['asia/china/hainan','asia/china/guangdong'],.40,.45),'CAN':((23.30,113.30),['asia/china/guangdong'],.45,.50),'BKK':((13.72,100.68),['asia/thailand'],.45,.46),'DOH':((25.28,51.50),['asia/gcc-states'],.42,.46),'SFO':((37.65,-122.25),['north-america/us/california/norcal'],.45,.56),'HNL':((21.38,-157.95),['north-america/us/hawaii'],.40,.44),'HRB':((45.68,126.45),['asia/china/heilongjiang'],.40,.56),'AKL':((-36.95,174.78),['australia-oceania/new-zealand'],.42,.52),'ROM':((41.85,12.55),['europe/italy/centro'],.42,.55),'IST':((41.15,28.90),['europe/turkey'],.40,.55),'NBO':((-1.30,36.90),['africa/kenya'],.42,.42),'PVG':((31.18,121.60),['asia/china/shanghai','asia/china/jiangsu','asia/china/zhejiang'],.45,.55),'ZQN':((-45.02,168.72),['australia-oceania/new-zealand'],.25,.34),'PEK':((40.02,116.50),['asia/china/beijing','asia/china/hebei'],.45,.58)}
a=sys.argv[1]; (la,lo),src,dy,dx=AREA[a]; os.makedirs('out/roads',exist_ok=True); os.makedirs('tmp',exist_ok=True); L=open(f'out/roads/{a}.log','w')
def log(*x): s=' '.join(map(str,x)); print(s,flush=True); L.write(s+'\n'); L.flush()
bb=f'{lo-dx},{la-dy},{lo+dx},{la+dy}'; CL={'motorway':0,'motorway_link':0,'trunk':1,'trunk_link':1,'primary':2,'primary_link':2,'secondary':3,'secondary_link':3,'tertiary':4,'tertiary_link':4,'residential':5,'unclassified':5,'living_street':5}
W=H=None; cx=111320*math.cos(math.radians(la)); cy=110950; W=int(2*dx*cx/30); H=int(2*dy*cy/30); R=np.zeros((H,W),np.float32); XY=[]; OF=[0]; C=[]; LIT=[]; seen=set(); cnt=[0]*6
for s in src:
    f='tmp/'+s.replace('/','_')+'.osm.pbf'; t=time.time(); fr={'north-america/us/hawaii':'north-america/us-pacific/hawaii'}.get(s,s.replace('europe/united-kingdom','europe/united_kingdom').replace('greater-london','greater_london'))
    for k in range(4):
        ok=False
        for u in (f'https://download.geofabrik.de/{s}-latest.osm.pbf',f'https://ftp5.gwdg.de/pub/misc/openstreetmap/download.geofabrik.de/{s}-latest.osm.pbf',f'https://download.openstreetmap.fr/extracts/{fr}-latest.osm.pbf',f'https://download.openstreetmap.fr/extracts/{fr}.osm.pbf'):
            r=subprocess.run(['curl','-sSfL','--connect-timeout','25','-w','%{http_code} %{size_download}','-o',f,u],capture_output=True,text=True); log(u,r.stdout,r.stderr[:120].strip())
            if r.returncode==0 and os.path.getsize(f)>200000: ok=True; break
        if ok: break
        time.sleep(30)
    try:
        subprocess.run(['osmium','extract','-b',bb,'-s','complete_ways','--overwrite','-o','tmp/e.osm.pbf',f],check=True,capture_output=True,text=True)
        subprocess.run(['osmium','tags-filter','--overwrite','-o','tmp/h.osm.pbf','tmp/e.osm.pbf','w/highway='+','.join(CL)],check=True,capture_output=True,text=True)
        q=subprocess.Popen(['osmium','export','-f','geojsonseq','-x','print_record_separator=false','--geometry-types=linestring','-a','id','-o','-','tmp/h.osm.pbf'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    except subprocess.CalledProcessError as e: log('ERR',e.stderr[:400]); continue
    for line in q.stdout:
        line=line.strip().lstrip('\x1e')
        if not line: continue
        j=json.loads(line); p=j['properties']; i=p.get('@id'); c=CL.get(p.get('highway'))
        if c is None or i in seen: continue
        seen.add(i); cnt[c]+=1; g=np.asarray(j['geometry']['coordinates'],float)
        if p.get('tunnel') in ('yes','building_passage'): continue
        if c<5: XY.append(np.round(g*1e5).astype(np.int32)); OF.append(OF[-1]+len(g)); C.append(c); LIT.append({'yes':1,'no':0}.get(p.get('lit'),2)); continue
        x=(g[:,0]-(lo-dx))*cx/30; y=((la+dy)-g[:,1])*cy/30
        for k in range(len(g)-1):
            n=max(1,int(math.hypot(x[k+1]-x[k],y[k+1]-y[k])*1.5)); u=(np.arange(n)+.5)/n; X=(x[k]+(x[k+1]-x[k])*u).astype(int); Y=(y[k]+(y[k+1]-y[k])*u).astype(int); m=(X>=0)&(X<W)&(Y>=0)&(Y<H); np.add.at(R,(Y[m],X[m]),1/1.5)
    log(s,'ways',cnt,round(time.time()-t),'s')
if XY: np.savez_compressed(f'out/roads/{a}.npz',xy=np.vstack(XY),of=np.array(OF,np.int32),c=np.array(C,np.uint8),lit=np.array(LIT,np.uint8),res=np.clip(R*60,0,255).astype(np.uint8),box=np.array([lo-dx,la-dy,lo+dx,la+dy]))
log(a,'done',len(C),os.path.getsize(f'out/roads/{a}.npz') if XY else 0)
