"""机场当时的天气报告（爱荷华州立大学的 METAR 存档）。一次只问一条，慢慢来，不给人家添负担。"""
import json,os,time,urllib.request,urllib.parse
os.makedirs('out',exist_ok=True); O={}; L=json.load(open('job/metar2.json')); T0=time.time(); gap=9
def one(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'solo-flight-log (personal travel log, one-time)'}),timeout=70) as r: return r.status,r.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')[:200]
    except Exception as e: return 0,repr(e)[:200]
todo=L[:]; rnd=0
while todo and time.time()-T0<100*60 and rnd<5:
    left=[]; rnd+=1
    for k,st,a,b in todo:
        if time.time()-T0>100*60: left.append([k,st,a,b]); continue
        u='https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?data=metar&tz=UTC&format=onlycomma&report_type=3&report_type=4&station=%s&sts=%s&ets=%s'%(st,a,b); c,x=one(u)
        if c==200 and x.startswith('station,'): O[k]=[l.split(',',2)[2] for l in x.strip().split('\n')[1:] if l.count(',')>=2]; print(k,st,len(O[k]),flush=True); gap=max(7,gap*.97)
        else: print('retry',k,c,x[:90].replace('\n',' '),flush=True); left.append([k,st,a,b]); gap=min(40,gap*1.25); time.sleep(20)
        json.dump(O,open('out/metar.json','w'),ensure_ascii=False,indent=0); time.sleep(gap)
    todo=left
print('done',len(O),'of',len(L),'left',[x[0] for x in todo])
