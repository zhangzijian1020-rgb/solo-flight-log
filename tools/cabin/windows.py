#!/usr/bin/env python3
"""从每一班的预览图里把舷窗抠出来，做成“五十五扇窗”那面墙用的小图（cabin/w/航班-日期.webp，带透明），
顺便记下每扇窗透进来的光是什么颜色。用法：python3 windows.py 预览图目录(f) 输出目录(cabin/w) 颜色表.json"""
import sys, os, json
import numpy as np
from PIL import Image
src, out, js = sys.argv[1:4]; os.makedirs(out, exist_ok=True); D = {}
SH = {0: (205, 279, 2.9, 171, 233), 1: (172, 291, 3.0, 145, 252)}            # 外圈半宽、半高、超椭圆指数、玻璃半宽、半高（预览图里的像素）
for key in sorted(os.listdir(src)):
    f = os.path.join(src, key, "p.jpg")
    if not os.path.exists(f): continue
    im = Image.open(f).convert("RGB"); g = np.asarray(im.convert("L"), float)
    # 787 的窗更高：看玻璃上沿外面那一圈在不在更靠上的位置
    big = int(g[315, 600 - 205:600 - 195].std() < 9 and g[24:30, 600].max() - g[33:36, 600].min() > 14)
    a, b, n, ga, gb = SH[big]
    c = im.crop((600 - a, 315 - b, 600 + a, 315 + b)); w, h = c.size
    k = 4; yy, xx = np.mgrid[0:h * k, 0:w * k]; m = (np.abs((xx + .5) / k - a) / (a - .6)) ** n + (np.abs((yy + .5) / k - b) / (b - .6)) ** n <= 1
    al = Image.fromarray((m * 255).astype("uint8")).resize((w, h), Image.BOX); c.putalpha(al)
    H = 332 if not big else 392; c = c.resize((round(w * H / h), H), Image.LANCZOS); c.save(os.path.join(out, key + ".webp"), quality=80, method=6, alpha_quality=90)
    p = np.asarray(im.crop((600 - int(ga * .7), 315 - int(gb * .75), 600 + int(ga * .7), 315 + int(gb * .75))), float) / 255; rgb = (p ** 2.2).mean((0, 1)); lum = float((rgb * [.3, .59, .11]).sum()); q = (rgb / max(rgb.max(), 1e-4)) ** (1 / 2.2) * 255
    D[key] = [big, "%d,%d,%d" % tuple(q.round()), round(min(1, lum ** .5 * 1.25), 2)]
json.dump(D, open(js, "w"), separators=(",", ":"))
print(len(D), "windows,", sum(v[0] for v in D.values()), "x 787,", sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)) // 1024, "KB"); print([k for k, v in D.items() if v[0]])
