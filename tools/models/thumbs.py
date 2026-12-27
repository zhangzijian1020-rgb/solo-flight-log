"""机库缩略图：用网站自己的渲染代码把每一架坐过的飞机画成透明底图片。先启动本地网站再运行：python3 thumbs.py [关键字 | new]（new = 只画还没有的）"""
from playwright.sync_api import sync_playwright
import sys, io, os, base64
from PIL import Image
OUT='/home/claude/acx2/thumbs/'; os.makedirs(OUT,exist_ok=True); want=sys.argv[1] if len(sys.argv)>1 else ''
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":1000,"height":700}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:400]))
    pg.goto("http://127.0.0.1:8766/index.html"); pg.wait_for_function("window.THREE&&typeof planeShot==='function'&&LEGS.length",timeout=60000)
    pg.evaluate("()=>{ if(window.CZ&&CZ.w) CZ.w.useDefaultRenderLoop=false; HG.on=true; }")
    ks=pg.evaluate("()=>hgList().map(x=>x.k)"); keep=set(ks); tot=0
    for i,k in enumerate(ks):
        if (want=='new' and os.path.exists(OUT+k+'.webp')) or (want and want!='new' and want not in k): continue
        u=pg.evaluate("async i=>{const x=hgList()[i]; const c=await planeShot(x.L,1680,528); return c.toDataURL('image/png');}",i)
        im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((840,264),Image.LANCZOS); im.save(OUT+k+'.webp',quality=86,method=6); tot+=os.path.getsize(OUT+k+'.webp')
    b.close()
if want in ('','new'):
    for f in os.listdir(OUT):
        if f[:-5] not in keep: os.remove(OUT+f)
print(len(ks),'planes',tot//1024,'KB',errs[:3])
