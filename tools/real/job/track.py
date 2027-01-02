"""从 adsb.lol 的公开存档（GitHub releases，ODbL）里找出某一天他坐过的那几架飞机，只留航班前后那一段。用法：track.py 2025-05-30"""
import sys,os,json,gzip,zlib,tarfile,subprocess,datetime as D,math,re,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
day=sys.argv[1]; OUT='out/trk'; os.makedirs(OUT,exist_ok=True); LOG=open(f'{OUT}/{day}.log','w'); T0=time.time()
def log(*a): s=' '.join(str(x) for x in a); print(s,flush=True); LOG.write(s+'\n'); LOG.flush()
F=json.load(open('job/flights.json')); d0=int(D.datetime.fromisoformat(day+'T00:00:00+00:00').timestamp()); d1=d0+86400
W=[f for f in F if f['t1']+5400>d0 and f['t0']-3600<d1]; log(day,'flights',[f['k'] for f in W])
def api(u):
    r=urllib.request.Request('https://api.github.com/'+u,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'solo-flight-log'}); return json.load(urllib.request.urlopen(r,timeout=60))
def find():
    y,dd=day[:4],day.replace('-','.'); repo=f'adsblol/globe_history_{y}'
    for suf in ('planes-readsb-prod-0','planes-readsb-prod-0tmp','planes-readsb-staging-0'):
        try: return repo,api(f'repos/{repo}/releases/tags/v{dd}-{suf}')
        except Exception as e: log('tag',suf,e)
    for p in range(1,12):
        try: R=api(f'repos/{repo}/releases?per_page=100&page={p}')
        except Exception as e: log('list',p,e); break
        if not R: break
        c=[r for r in R if dd in r['tag_name'] and 'mlat' not in r['tag_name'] and any('.tar' in a['name'] for a in r['assets'])]
        if c: return repo,sorted(c,key=lambda r:('prod' not in r['tag_name'],r['tag_name']))[0]
    return repo,None
repo,rel=find()
if not rel: log('NO RELEASE'); sys.exit(0)
A=sorted([a for a in rel['assets'] if '.tar' in a['name']],key=lambda a:a['name']); log(rel['tag_name'],[(a['name'],a['size']) for a in A])
import orjson
hexes={f['hex']:f for f in W if f['hex']}; css=[('"flight":"'+f['cs']+' ').encode() for f in W]; types=sorted({('"t":"'+t+'"').encode() for f in W for t in f['ty']})
def km(a,b,c,d): p=math.radians((a+c)/2); return 111.2*math.hypot(a-c,(((b-d+540)%360)-180)*math.cos(p))
def near(j,f):
    ts=j['timestamp']; a=b=False
    for q in j['trace']:
        t=ts+q[0]
        if abs(t-f['t0'])<4500 and km(q[1],q[2],*f['pa'])<70: a=True
        if abs(t-f['t1'])<4500 and km(q[1],q[2],*f['pb'])<70: b=True
        if a and b: return True
    return False
def work(nb):
    n,b=nb
    if b[:2]==b'\x1f\x8b':
        try: b=zlib.decompress(b,31)
        except Exception: return None
    hx=n.rsplit('_',1)[1][:-5]; why=[]
    if hx in hexes: why.append('hex')
    if any(c in b for c in css): why.append('cs')
    if not why and not any(t in b[:400] for t in types): return None
    try: j=orjson.loads(b)
    except Exception as e: return ('ERR',n,str(e))
    res=[]
    for f in W:
        k=[]
        if f['hex']==hx: k.append('hex')
        if ('"flight":"'+f['cs']+' ').encode() in b: k.append('cs')
        if not k and (j.get('t') in f['ty'] or not f['ty']) and near(j,f): k.append('route')
        if k: res.append((f,k))
    return (hx,j,res) if res else None
p=subprocess.Popen(['bash','-c','set -o pipefail; for u in "$@"; do curl -sSL --retry 6 --retry-all-errors "$u" || exit 7; done','x']+[a['browser_download_url'] for a in A],stdout=subprocess.PIPE,bufsize=1<<20)
n=0; hit=0
def members():
    global n
    t=tarfile.open(fileobj=p.stdout,mode='r|',bufsize=1<<20)
    for m in t:
        if m.isfile() and '/trace_full_' in m.name:
            n+=1; yield m.name,t.extractfile(m).read()
ex=ThreadPoolExecutor(4); pend=[]
def done(r):
    global hit
    if r is None: return
    if r[0]=='ERR': log('bad json',r[1],r[2]); return
    hx,j,res=r; ts=j['timestamp']
    for f,k in res:
        q=[x for x in j['trace'] if f['t0']-3600<=ts+x[0]<=f['t1']+5400]; fl=sorted({(x[8] or {}).get('flight','').strip() for x in q if x[8]}-{''})
        log('HIT',f['k'],hx,j.get('r'),j.get('t'),k,'points',len(q),'callsigns',fl, (round((ts+q[0][0]-f['t0'])/60),round((ts+q[-1][0]-f['t1'])/60)) if q else '')
        if not q: continue
        if 'cs' not in k and 'hex' in k and fl and f['cs'] not in fl and len(fl)==1 and fl[0][:3]==f['cs'][:3] and fl[0][3:].isdigit(): log('  note: other flight number in window')
        o={kk:j.get(kk) for kk in ('icao','r','t','desc')}; o.update(k=f['k'],why=k,ts=ts,trace=q); hit+=1
        gzip.open(f"{OUT}/{f['k'].replace('|','_')}__{day}__{hx}.json.gz",'wt',compresslevel=9).write(json.dumps(o,separators=(',',':')))
try:
    for nb in members():
        pend.append(ex.submit(work,nb))
        while len(pend)>64: done(pend.pop(0).result())
except Exception as e: log('STREAM ERROR',type(e).__name__,e)
for q in pend: done(q.result())
log('files',n,'hits',hit,'curl',p.wait(),'seconds',round(time.time()-T0))
