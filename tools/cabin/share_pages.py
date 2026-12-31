#!/usr/bin/env python3
"""给每一班飞机做一个分享用的小网页（f/航班-日期/）和一张 1200x630 的预览图，再给首页做一张封面。
预览图就是“坐回我的座位”里那扇窗的样子。加了新航班以后重跑一遍，已经有图的会跳过。
用法：先把网站在本机跑起来，再  python3 share_pages.py http://127.0.0.1:8766/ 输出目录 [cover|legs|pages|all] [--force]
pages 是四个功能各自的入口：watch/ 九十秒、windows/ 五十五扇窗、cockpit/ 驾驶舱、guess/ 猜地点，发出去带各自的预览图。"""
import io, os, sys, html, json, time
from playwright.sync_api import sync_playwright
from PIL import Image

SITE = "https://zhangzijian1020-rgb.github.io/solo-flight-log/"
base, out = sys.argv[1], sys.argv[2]
what = sys.argv[3] if len(sys.argv) > 3 else "all"
force = "--force" in sys.argv
only = [a[2:] for a in sys.argv if a.startswith("k=")]
ARGS = ["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"]

CARD = """
#seat :is(.st-top,.st-f,.st-hi,.st-nt,.st-wi,.st-now,.st-r){display:none!important}
#seat .st-l{left:44px!important;top:auto!important;bottom:54px!important;width:226px!important;min-width:0!important}
#seat .st-no{font-size:92px!important}#seat .st-se{font-size:21px!important;line-height:1.4!important;margin-top:16px!important;font-weight:500!important}
#pv{position:absolute;right:44px;bottom:54px;width:226px;text-align:right;color:rgba(248,243,233,.95);font-family:var(--ui)}
#pv b{display:block;font:600 46px/1 var(--ui-r);letter-spacing:-.02em}#pv p{margin:16px 0 0;font-size:31px;font-weight:600;line-height:1.36}#pv i{display:block;margin-top:14px;font-style:normal;font-size:21px;color:rgba(248,243,233,.76);font-variant-numeric:tabular-nums}
#pv p.n{font-size:27px}#seat.k7::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(26,25,27,.97) 5%,rgba(26,25,27,0) 27%,rgba(26,25,27,0) 73%,rgba(26,25,27,.97) 95%)}
#ps{position:absolute;left:44px;top:42px;font:700 27px/1 var(--ui-d);letter-spacing:.06em;color:rgba(248,243,233,.95)}
"""

def page_html(d):
    e = lambda s: html.escape(s, quote=True)
    url, img = SITE + "f/" + d["key"] + "/", SITE + "f/" + d["key"] + "/p.jpg"
    title = f'{d["fl"]} {d["a"]} → {d["b"]}' + (f'，坐到 {d["seat"]} 往外看' if d["seat"] else "")
    desc = d["msg"] or f'{d["date"]}，{d["type"]}，{d["al"]}'
    to = "../../?" + ("seat=" if d["seat"] else "f=") + d["key"]
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}｜独行航迹</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="独行航迹 · Solo Flight Log">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{img}">
<meta name="theme-color" content="#080c20"><link rel="canonical" href="{url}">
<script>location.replace("{to}")</script><noscript><meta http-equiv="refresh" content="0;url={to}"></noscript>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d16;color:#f3ecdc;font:16px/1.7 system-ui,sans-serif;text-align:center}}img{{max-width:min(92vw,900px);height:auto;border-radius:14px}}a{{color:#ffb340}}</style></head>
<body><main><a href="{to}"><img src="p.jpg" width="1200" height="630" alt="{e(title)}"></a><p>{e(title)}</p></main></body></html>
'''

# 四个功能的入口页：[目录, 标题, 说明, 跳转用的脚本]
PAGES = [
    ("watch", "九十秒看完这两年", "55 班飞机，14 个国家和地区。十三段路，配着当时写在日志上的话。", 'location.replace("../?watch")'),
    ("windows", "55 班飞机，55 扇窗", "每一扇窗都按那一班的日期、时间和座位画出来。点一扇，坐进去。", 'location.replace("../?windows")'),
    ("cockpit", "驾驶舱的门开着", "2025 年夏天，我在日志上问过四次，能不能看看驾驶舱。今天，门开着。", 'location.replace("../?cockpit="+encodeURIComponent(location.search.slice(1)))'),
    ("guess", "猜猜这五张照片是在哪拍的", "在地球上点出拍照的地方，按距离算分，满分 5,000。", '{const q=new URLSearchParams(location.search);location.replace("../?guess="+encodeURIComponent(q.get("p")||"")+(q.get("s")?"&s="+encodeURIComponent(q.get("s")):""))}'),
]
def feature_html(k, title, desc, js):
    e = lambda s: html.escape(s, quote=True); url, img = SITE + k + "/", SITE + k + "/p.jpg"; to = "../?" + k
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}｜独行航迹</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="独行航迹 · Solo Flight Log">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{img}">
<meta name="theme-color" content="#080c20"><link rel="canonical" href="{url}">
<script>{js}</script><noscript><meta http-equiv="refresh" content="0;url={to}"></noscript>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d16;color:#f3ecdc;font:16px/1.7 system-ui,sans-serif;text-align:center}}img{{max-width:min(92vw,900px);height:auto;border-radius:14px}}a{{color:#ffb340}}</style></head>
<body><main><a href="{to}"><img src="p.jpg" width="1200" height="630" alt="{e(title)}"></a><p>{e(title)}</p></main></body></html>
'''
# 猜地点的预览图：几张照片拼满，左边压暗写标题
GUESS_CARD = """()=>{ const d=document.createElement("div"); d.id="gp"; d.style.cssText="position:fixed;inset:0;z-index:99999;background:#0b0d16;color:#fff;font-family:var(--ui)"; const G=[["g9536",380,0,430,330],["ks0004",818,0,382,330],["kn0019",380,338,300,292],["c7672",688,338,262,292],["g8726",958,338,242,292]]; G.forEach(([id,x,y,w,h])=>{ const i=new Image(); i.src="gallery/"+id+".webp"; i.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;object-fit:cover`; d.append(i); });
  const g=document.createElement("div"); g.style.cssText="position:absolute;inset:0;background:linear-gradient(90deg,#0b0d16 32.500%,rgba(11,13,22,.70) 45%,rgba(11,13,22,0) 64%)"; d.append(g); const t=document.createElement("div"); t.style.cssText="position:absolute;left:56px;top:0;bottom:0;width:400px;display:flex;flex-direction:column;justify-content:center;gap:20px"; t.innerHTML='<svg width="54" height="66" viewBox="0 0 54 66"><path d="M27 64C24 50 4 42 4 25a23 23 0 0 1 46 0c0 17-20 25-23 39z" fill="#ff9f0a"/><circle cx="27" cy="25" r="9" fill="#fff"/></svg><b style="font-size:64px;line-height:1.16;letter-spacing:-.01em">猜猜<br>这是哪</b><span style="font-size:24px;line-height:1.6;color:rgba(255,255,255,.8)">五张旅行照片，<br>在地球上点出拍照的地方。</span><span style="position:absolute;left:0;bottom:46px;font-size:21px;font-weight:600;color:rgba(255,255,255,.7)">独行航迹</span>'; d.append(t); document.body.append(d); }"""

with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    if what in ("cover", "all"):
        cx = b.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=2, locale="zh-CN", service_workers="block"); pg = cx.new_page()
        pg.goto(base + "index.html"); pg.wait_for_function("window.CZ&&CZ.on", timeout=90000); pg.wait_for_timeout(3000)
        pg.add_style_tag(content=".in-run .in-copy{opacity:1!important}.in-row,.in-sum{display:none!important}.in-copy h1{font-size:74px!important}.in-copy p{font-size:23px!important;line-height:1.7!important;max-width:none!important;white-space:nowrap}.in-copy{left:62px!important;width:430px!important;transition:none!important}")
        pg.evaluate("""()=>{ window.requestAnimationFrame=()=>0; window.__t=performance.now(); performance.now=()=>window.__t; document.getElementById("inP").innerHTML=document.getElementById("inP").textContent.replace(/，(?=[^，]*$)/,"，<br>"); window.__go=ms=>{ for(let i=0;i<Math.round(ms/33);i++){ window.__t+=33; update(window.__t,33); } if(is3D()) czFrame(window.__t); drawOverlay(window.__t); }; introOpen(); }""")
        for ms in (400, 900, 1400, 700): pg.evaluate("ms=>{ if(INTRO.st==='open') __go(ms); }", ms); pg.wait_for_timeout(700)
        for _ in range(6): pg.evaluate("()=>{ if(INTRO.st==='open') __go(66); }"); pg.wait_for_timeout(500)
        im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((1200, 630), Image.LANCZOS)
        os.makedirs(os.path.join(out, "share"), exist_ok=True); im.save(os.path.join(out, "share", "cover.jpg"), quality=88, optimize=True, progressive=True)
        print("cover", os.path.getsize(os.path.join(out, "share", "cover.jpg")) // 1024, "KB", pg.evaluate("INTRO.st")); cx.close()
    if what in ("legs", "all"):
        cx = b.new_context(viewport={"width": 1200, "height": 630}, locale="zh-CN", service_workers="block")
        cx.add_init_script("try{localStorage.setItem('sfl-intro','1')}catch(e){}"); pg = cx.new_page()
        pg.goto(base + "index.html"); pg.wait_for_function("window.CZ&&CZ.on", timeout=90000); pg.wait_for_timeout(1500)
        L = pg.evaluate("()=>LEGS.map(L=>({i:L.i,key:legKey(L),fl:L.fl,a:cn(L.a),b:cn(L.b),date:longDate(L.date),d:L.date.replace(/-/g,'.'),seat:L.seat||'',type:L.type?typeName(L.type):'',al:aln(L.al),msg:excerpt(logMsg(L)||'',150)}))")
        pg.add_style_tag(content=CARD)
        pg.evaluate("""()=>{ window.requestAnimationFrame=()=>0; window.__t=performance.now(); performance.now=()=>window.__t;
          stLay=function(){ const S=SEAT, D=S.G, s0=H*(D===ST_G.b787?.80:.74)/(2*D.hh); S.R0={S:s0,cx:W/2,cy:H*.5,tall:false}; S.w.classList.remove("tall"); S.fv=2*Math.atan(Math.tan(20*D2R)*(H/2)/(D.hh*s0))/D2R; S.lw=W; S.lh=H; }; }""")
        for d in L:
            if only and d["key"] not in only: continue
            dd = os.path.join(out, "f", d["key"]); jpg = os.path.join(dd, "p.jpg"); os.makedirs(dd, exist_ok=True)
            open(os.path.join(dd, "index.html"), "w", encoding="utf-8").write(page_html(d))
            if os.path.exists(jpg) and not force: continue
            t0 = time.time()
            pg.evaluate("""async d=>{ await seatOpen(LEGS[d.i],{}); SEAT.shT=1; SEAT.sh=1; SEAT.qk=2.4; SEAT.ft=16; let v=document.getElementById("pv"); if(!v){ v=document.createElement("div"); v.id="pv"; SEAT.w.appendChild(v); const s=document.createElement("div"); s.id="ps"; s.textContent="独行航迹"; SEAT.w.appendChild(s); } v.innerHTML="<b></b><p></p><i></i>"; v.children[0].textContent=d.fl; SEAT.w.classList.toggle("k7",SEAT.G===ST_G.b787); { const c=v.children[1], n=d.a.length+d.b.length; c.className=n>5?"n":""; c.textContent=""; if(n>7) c.append(d.a+" →",document.createElement("br"),d.b); else c.textContent=d.a+" → "+d.b; c.style.whiteSpace="nowrap"; } v.children[2].textContent=d.d; for(let j=0;j<14;j++){ window.__t+=16; seatFrame(window.__t); } }""", d)
            for _ in range(4): pg.wait_for_timeout(450); pg.evaluate("()=>{ for(let j=0;j<5;j++){ window.__t+=16; seatFrame(window.__t); } }")
            Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(jpg, quality=84, optimize=True, progressive=True)
            print(d["i"], d["key"], os.path.getsize(jpg) // 1024, "KB", round(time.time() - t0, 1), "s", flush=True)
        cx.close()
    if what in ("pages", "all"):
        for k, title, desc, js in PAGES:
            if only and k not in only: continue
            dd = os.path.join(out, k); jpg = os.path.join(dd, "p.jpg"); os.makedirs(dd, exist_ok=True); open(os.path.join(dd, "index.html"), "w", encoding="utf-8").write(feature_html(k, title, desc, js))
            if os.path.exists(jpg) and not force: continue
            cx = b.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=2 if k in ("windows", "guess") else 1, locale="zh-CN", service_workers="block"); cx.add_init_script("try{localStorage.setItem('sfl-intro','1')}catch(e){}"); pg = cx.new_page(); pg.goto(base + "index.html"); pg.wait_for_function("window.CZ&&CZ.on", timeout=90000); pg.wait_for_timeout(1500)
            if k == "guess": pg.evaluate(GUESS_CARD); pg.wait_for_timeout(2500)
            elif k == "windows": pg.add_style_tag(content=".wn-x{display:none!important}#wins header{padding:26px 44px 14px!important}#wins header h2{font-size:34px!important}#wins header p{font-size:17px!important}.wn small{display:none!important}"); pg.evaluate("winsOpen()"); pg.wait_for_timeout(5000)
            elif k == "cockpit":
                pg.add_style_tag(content="#seat :is(.st-top,.st-f,.st-svb){display:none!important}#ps{position:absolute;left:52px;bottom:44px;right:52px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.8)}#ps p{margin:0 0 14px;font:500 40px/1.2 Caveat;color:#fff7e6}#ps b{font:600 22px/1 var(--ui);opacity:.86}#pg{position:absolute;inset:55% 0 0;background:linear-gradient(rgba(5,7,11,0),rgba(5,7,11,.86))}")
                pg.evaluate("()=>{ CK.seen=true; seatOpen(LEGS.find(L=>L.fl==='CX963'&&ckHas(L)),{ck:1}); }"); pg.wait_for_function("SEAT.ck===1", timeout=60000); pg.evaluate("()=>{ SEAT.qk=3; const g=document.createElement('div'); g.id='pg'; const s=document.createElement('div'); s.id='ps'; s.innerHTML='<p></p><b>独行航迹</b>'; s.firstChild.textContent=ckWords(SEAT.L); SEAT.w.append(g,s); }"); pg.wait_for_timeout(9000)
            else:
                pg.add_style_tag(content=".hl-b,.hl-x,.hl-p,.hl-t{visibility:hidden!important}"); pg.evaluate("()=>{ hlStart(); hlFrom(5); }"); pg.wait_for_function("play.t>.42", timeout=120000); pg.wait_for_timeout(300)
            Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((1200, 630), Image.LANCZOS).save(jpg, quality=86, optimize=True, progressive=True); print(k, os.path.getsize(jpg) // 1024, "KB", flush=True); cx.close()
    b.close()
