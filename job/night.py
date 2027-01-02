"""夜光图（NASA 黑色大理石，VIIRS，500 米一格，GIBS 公开瓦片）：只取他夜里飞过的那些地方"""
import json,os,io,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
T=json.load(open('job/night_tiles.json')); os.makedirs('night',exist_ok=True); bad=[]
def one(q):
    r,c=q; L=('VIIRS_Black_Marble','2016-01-01')
    for k in range(6):
        u=f'https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/{L[0]}/default/{L[1]}/500m/7/{r}/{c}.png'
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'solo-flight-log'}),timeout=60).read(); im=Image.open(io.BytesIO(d)).convert('RGB'); im.save(f'night/{r}_{c}.webp',quality=88,method=6); return im.size
        except Exception as e: err=repr(e)[:160]; time.sleep(2+3*k)
    bad.append([r,c,err]); return None
with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,T))
print(len(R),'ok',sum(1 for x in R if x),R[:2],'bad',bad[:5]); open('night/log.txt','w').write(json.dumps(bad))
