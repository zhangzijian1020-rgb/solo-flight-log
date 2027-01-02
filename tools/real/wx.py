"""机场天气报告（METAR）→ 数：时间、风、能见度、天气现象、云层（几成、多高）、气温、气压"""
import re,json,datetime as D
M=json.load(open('/home/claude/fdjob/out/metar.json'))
def parse(s,ref):
    o=dict(raw=s); m=re.search(r'\b(\d{2})(\d{2})(\d{2})Z',s); 
    if not m: return None
    r=D.datetime.fromtimestamp(ref,D.timezone.utc); c=[]
    for k in(-1,0,1):
        d=r+D.timedelta(days=k)
        if d.day==int(m[1]): c.append(d.replace(hour=int(m[2])%24,minute=int(m[3]),second=0,microsecond=0).timestamp())
    if not c: return None
    o['t']=min(c,key=lambda x:abs(x-ref)); b=re.split(r'\b(?:NOSIG|BECMG|TEMPO|RMK)\b',s)[0]
    m=re.search(r'\b(\d{3}|VRB)(\d{2,3})(?:G(\d{2,3}))?(KT|MPS)\b',b)
    if m: k=1 if m[4]=='KT' else 1.94384; o['wd']=None if m[1]=='VRB' else int(m[1]); o['ws']=round(int(m[2])*k,1); o['g']=round(int(m[3])*k) if m[3] else None
    if 'CAVOK' in b: o['vis']=10000; o['cavok']=1
    else:
        m=re.search(r'(?:KT|MPS)(?: \d{3}V\d{3})? (\d{4})(?:NDV)?\b',b); 
        if m: o['vis']=int(m[1])
        else:
            m=re.search(r'\b(?:(\d+) )?(M)?(\d+)(?:/(\d+))?SM\b',b)
            if m: o['vis']=round(((int(m[1]) if m[1] else 0)+int(m[3])/(int(m[4]) if m[4] else 1))*1609)
    o['wx']=re.findall(r'(?<= )([-+]?(?:VC)?(?:TS|SH|FZ|BL|DR|MI|BC|PR)?(?:DZ|RA|SN|SG|PL|GR|GS|UP|BR|FG|FU|HZ|DU|SA|VA|SQ|FC|TS)+)(?= |$)',b)
    o['cl']=[[{'FEW':.18,'SCT':.42,'BKN':.75,'OVC':1.,'VV':1.}[a],int(h)*100,t] for a,h,t in re.findall(r'\b(FEW|SCT|BKN|OVC|VV)(\d{3})(CB|TCU)?',b)]
    m=re.search(r' (M?\d{2})/(M?\d{2})(?= |$)',b); f=lambda x:-int(x[1:]) if x[0]=='M' else int(x)
    if m: o['tc'],o['td']=f(m[1]),f(m[2])
    m=re.search(r'\bQ(\d{4})',b); 
    if m: o['q']=int(m[1])
    else:
        m=re.search(r'\bA(\d{4})\b',b)
        if m: o['q']=round(int(m[1])*.338639)
    return o
def near(key,ref,n=1):
    L=[x for x in (parse(s,ref) for s in M.get(key,[])) if x]; L.sort(key=lambda x:abs(x['t']-ref)); return L[:n] if n>1 else (L[0] if L else None)
if __name__=='__main__':
    for k,v in M.items():
        r=[parse(s,json.load(open('/home/claude/real/rt.json')).get(k.split(' ')[0],[0,0])[0 if k.endswith('dep') else 1]) for s in v[:1]]
        for x in r: print(k,x and {a:b for a,b in x.items() if a!='raw'},'|',v[0][:110])
