import json,datetime as D
F=json.load(open('job/flights.json')); S=set()
for f in F:
    t=f['t0']-1800
    while t<=f['t1']+1800: S.add(D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y-%m-%d')); t+=1800
print('days='+json.dumps(sorted(S)))
