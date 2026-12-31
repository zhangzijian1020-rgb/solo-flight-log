"""把驾驶舱的几次渲染合成网页用的三张图：pit-s（天光）、pit-n（夜里的灯）、pit-m（红：显示屏，绿：小屏，蓝：窗）。
用法：python compose_pit.py 前缀 输出目录 [名字]   例：站着的 compose_pit.py P /…/override/cabin pit，坐着的 compose_pit.py Q /…/override/cabin pil"""
import sys, os, glob, numpy as np
from PIL import Image
pre, out = sys.argv[1], sys.argv[2]; nm = sys.argv[3] if len(sys.argv) > 3 else "pit"; B = "/home/claude/bl/out/"
def avg(k):
    fs = sorted(glob.glob(B + pre + k + "[0-9].npy")); a = sum(np.load(f).astype(np.float32) for f in fs) / len(fs); print(k, len(fs), a.shape, np.percentile(a[..., :3], [50, 99, 99.9])); return a
def save(a, scale, name, q):
    v = np.clip(a[..., :3] / scale, 0, 1) ** (1 / 2.2); im = Image.fromarray((v * 255 + .5).astype("uint8")); im.save(os.path.join(out, name), quality=q, method=6); print(name, im.size, os.path.getsize(os.path.join(out, name)) // 1024, "KB")
s = avg("S"); n = avg("N"); m = np.load(B + pre + "M.npy").astype(np.float32); win = 1 - np.clip(s[..., 3], 0, 1)
# 窗的边缘：背景是透明的，颜色按盖住的比例预乘过，还原成不透明时的颜色，免得边上发黑
al = np.clip(s[..., 3:4], .02, 1); s[..., :3] = np.where(s[..., 3:4] > .02, s[..., :3] / al, 0); an = np.clip(n[..., 3:4], .02, 1); n[..., :3] = np.where(n[..., 3:4] > .02, n[..., :3] / an, 0)
save(s, .12, nm + "-s.webp", 88); save(n, .36, nm + "-n.webp", 88)      # 倍数要和 pit.js 着色器里的 .12、.36 一致
q = np.stack([np.clip(m[..., 0], 0, 1), np.clip(m[..., 1], 0, 1), win], -1); im = Image.fromarray((q * 255 + .5).astype("uint8")); im.save(os.path.join(out, nm + "-m.webp"), quality=90, method=6); print("pit-m", os.path.getsize(os.path.join(out, nm + "-m.webp")) // 1024, "KB")
