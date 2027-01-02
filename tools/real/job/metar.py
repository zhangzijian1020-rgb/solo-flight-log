"""机场当时的实况报文：爱荷华州立大学的公开存档"""
import json,time,urllib.request,os
os.makedirs('out/metar',exist_ok=True); R={}
for k,u in json.load(open('job/metar.json')):
    for i in range(4):
        try: R[k]=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'solo-flight-log personal site'}),timeout=60).read().decode().strip().split('\n')[1:]; break
        except Exception as e: R[k]=['ERR '+str(e)]; time.sleep(5+10*i)
    print(k,len(R[k]),R[k][:1],flush=True); time.sleep(1.2)
json.dump(R,open('out/metar/metar.json','w'),indent=0)
