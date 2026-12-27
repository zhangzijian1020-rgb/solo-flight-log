"""把 FlightGear 的 AC3D 机型模型整理成网站用的紧凑网格（每个机型一个 .bin.gz）。
坐标：米，+X 机头，+Y 向上，+Z 右翼；原点在机身长度中点、机身轴线高度。
每个顶点：位置（int16 量化）、部件号（uint8）、涂装坐标 lv（int16×2）。
"""
import sys, re, json, gzip, struct, math, numpy as np
sys.path.insert(0, '/home/claude/acx')
import classify as C, raw
from asm import T
from holes import weld, loops
import fast_simplification as FS

BODY, WING, HSTAB, FIN, COWL, METAL, FAN, PYLON, WINGLET, GLASS, DARK, EXCL = range(12)
I = np.eye(4)
A = "A320-family/"

def a320set(fus, hx, vx, neo=False):
    W = T(x=15.28, z=-1.06019)
    out = [(A + fus, I), (A + "Models/Wings/a320.wings.ac", W), (A + "Models/a320.hstab.ac", T(x=hx)), (A + "Models/a320.vstab.ac", T(x=vx))]
    if not neo: out.append((A + "Models/Wings/a320.winglets.ac", W))
    for sg, side in ((-1, "left"), (1, "right")):
        E = W @ T(x=-1.38, y=sg * 5.755, z=-1.0170087, h=-sg * 1) @ T(p=2.2)
        out += [(A + "Engines/Models/cfm56.ac", E @ T(x=0.941)), (A + "Engines/Models/a320.nacelle.cfm.ac", E), (A + "Engines/Models/a320.pylon.cfm.%s.ac" % side, E)]
    return out

B738 = [(f, I) for f in ['737-800/Models/737-800.ac', '737-800/Models/LWing.ac', '737-800/Models/RWing.ac', '737-800/Models/HorzStab.ac', '737-800/Models/VertStab.ac', '737-800/Models/winglet.ac']]
NB = dict(pitch=.508, ww=.25, wh=.33, dw=.81, dh=1.9, wide=0)
WB = dict(pitch=.533, ww=.26, wh=.38, dw=1.07, dh=1.95, wide=1)
MODELS = {
    "a320": dict(files=a320set("Models/a320.fuselage.ac", 34.1512207, 32.2535728), doors=[.125, .4, .86], **NB, ck="airbus"),
    "a321": dict(files=a320set("Models/a321.fuselage.ac", 36.8212207, 34.9235728), doors=[.105, .36, .62, .86], **NB, ck="airbus"),
    "a21n": dict(files=a320set("Models/a321.fuselage.ac", 36.8212207, 34.9235728, neo=True), doors=[.105, .36, .62, .86], **NB, ck="airbus", neo=True),
    "b738": dict(files=B738, doors=[.12, .43, .87], **NB, ck="737",
                 extra={r'^windows(lh|rh)$': EXCL}),
    "b772": dict(files=[("777/Models/777-200.ac", I)], doors=[.085, .27, .5, .7, .87], **WB, ck="boeing"),
    "b77w": dict(files=[("777/Models/777-300ER.ac", I)], doors=[.085, .26, .47, .69, .87], **WB, ck="boeing"),
    "b788": dict(files=[("787-8/Models/787-8.ac", I)], doors=[.085, .27, .62, .87], **WB, ck="787"),
    "b789": dict(files=[("787-9/Models/787-9.ac", I)], doors=[.085, .27, .62, .87], **WB, ck="787"),
    "a333": dict(files=[("A330-300-Prestes/Models/A330-300.ac", I)], doors=[.085, .27, .6, .86], **WB, ck="airbus"),
    "a359": dict(files=[("A350XWB/Models/A350XWB-900.ac", I)], doors=[.085, .26, .6, .86], **WB, ck="a350",
                 extra={r'^Cube\.004$|^Cube\.030$|^Fuselage\.000$|^sensors$': EXCL, r"^Cube\.0(05|06|11|14)$": BODY}),
}
BUDGET = 26000

def tri_normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); l = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(l, 1e-12), l[:, 0] / 2

def decimate(V, F, ratio):
    if ratio >= .98 or len(F) < 200: return V, F
    try:
        v2, f2 = FS.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - ratio, agg=7)
        if len(f2) < 20: return V, F
        return v2.astype(np.float64), f2.astype(np.int64)
    except Exception as e:
        print("   decimate failed", e); return V, F

def crease_split(V, F, part, ang=42):
    """每个顶点按 (部件, 法线簇) 拆开，这样运行时 computeVertexNormals 得到的是带棱角的光滑法线"""
    fn, _ = tri_normals(V, F); ct = math.cos(math.radians(ang))
    vf = [[] for _ in range(len(V))]
    for fi, (a, b, c) in enumerate(F):
        vf[a].append(fi); vf[b].append(fi); vf[c].append(fi)
    newV = []; newP = []; F2 = F.copy(); key = {}
    for vi, faces in enumerate(vf):
        clusters = []  # (part, normal_sum, [faces])
        for fi in faces:
            p = part[fi]; n = fn[fi]; placed = False
            for cl in clusters:
                if cl[0] == p:
                    m = cl[1] / max(np.linalg.norm(cl[1]), 1e-12)
                    if np.dot(m, n) > ct: cl[1] += n; cl[2].append(fi); placed = True; break
            if not placed: clusters.append([p, n.copy(), [fi]])
        for cl in clusters:
            nid = len(newV); newV.append(V[vi]); newP.append(cl[0])
            for fi in cl[2]:
                r = F[fi]
                for k in range(3):
                    if r[k] == vi: F2[fi, k] = nid
    return np.array(newV), F2, np.array(newP, dtype=np.uint8)

def sharklet(V, F, part, info=None):
    """A321neo：在翼尖加上翘的鲨鳍小翼（按翼尖弦长生成）"""
    add_v = []; add_f = []
    wv = V[np.unique(F[part == WING])]
    prof = [(0, 0), (.12, 1), (.45, .85), (1, 0), (.45, -.6), (.12, -.7)]
    m = len(prof)
    for sg in (1, -1):
        side = wv[wv[:, 2] * sg > 0]; zt = np.abs(side[:, 2]).max()
        tip = side[np.abs(side[:, 2]) > zt - .3]
        xle, xte = tip[:, 0].max(), tip[:, 0].min(); y0 = tip[:, 1].mean(); c0 = xle - xte
        H = 2.43; n = 10; base = len(V) + len(add_v); z = zt; y = y0
        for i in range(n + 1):
            q = i / n; phi = math.radians(80) * min(1, q / .4)
            if i > 0: z += math.cos(phi) * H / n; y += math.sin(phi) * H / n
            c = c0 * (1 - .65 * q); le = xle - c0 * .1 * min(1, q / .4) - math.tan(math.radians(38)) * (y - y0)
            th = .07 * c; ny = math.cos(phi); nz = -math.sin(phi)
            for sx, sy in prof:
                add_v.append([le - c * sx, y + ny * sy * th, sg * (z + nz * sy * th)])
        for i in range(n):
            for k in range(m):
                a_ = base + i * m + k; b_ = base + i * m + (k + 1) % m; c_ = a_ + m; d_ = b_ + m
                add_f += [[a_, c_, b_], [b_, c_, d_]]
        tipb = base + n * m; cen = len(V) + len(add_v); add_v.append(list(np.mean(np.array(add_v[-m:]), 0)))
        for k in range(m): add_f.append([tipb + k, tipb + (k + 1) % m, cen])
    V2 = np.vstack([V, np.array(add_v)]); F2 = np.vstack([F, np.array(add_f, dtype=np.int64)])
    P2 = np.concatenate([part, np.full(len(add_f), WINGLET, dtype=np.uint8)])
    return V2, F2, P2

def build(mid, spec, preview=True):
    files = spec["files"]
    kept, info = C.build(mid, files, extra=spec.get("extra"), verbose=False)
    xn, L, P = info['xn'], info['L'], info['P']
    st, prof = info['st'], info['prof']
    hw = prof[:, 2]; yT = prof[:, 0]; yc = yT - hw
    mx = float(np.median(hw[(st > .25 * L) & (st < .7 * L)])); cyl = np.where(hw >= .97 * mx)[0]
    nose = float(st[cyl[0]]); tail0 = float(st[cyl[-1]]); tail = L - tail0
    ycm = float(np.median(yc[cyl]))
    # ---- 合并所有部件、逐三角形修正部件号 ----
    Vs = []; Fs = []; Ps = []; off = 0; holes_n = 0; glass_nose = 0; panes = []
    for n, v, t, p in kept:
        v2, t2 = weld(v, t)
        cen = v2[t2].mean(1); d = xn - cen[:, 0]
        pr = P(cen[:, 0]); top = pr[:, 0]; hwc = pr[:, 2]
        pp = np.full(len(t2), p, dtype=np.int64)
        if p == BODY:
            pp[(cen[:, 1] > top + .35) & (d > .55 * L) & (np.abs(cen[:, 2]) < .8)] = FIN
            lat = np.abs(cen[:, 2]) > hwc + .6
            pp[lat & (d > .8 * L)] = HSTAB; pp[lat & (d <= .8 * L)] = WING
            if n in info['skin']:
                for lp in loops(v2, t2):
                    pts = v2[lp]; c = pts.mean(0); per = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1).sum()
                    q = P(np.array([c[0]]))[0]; f = (c[1] - (q[0] - q[2])) / q[2]
                    area = .5 * np.linalg.norm(np.cross(pts - c, np.roll(pts, -1, 0) - c).sum(0))
                    dn = xn - c[0]
                    if .3 < per < 2.2 and area > .03 and -.3 < f < .7 and .06 * L < dn < .85 * L:
                        holes_n += 1; panes.append(pts)          # 客舱窗洞：补一块深色玻璃
                    elif dn < nose * 1.15 and .5 < per < 9 and area > .05 and f > -.15:
                        panes.append(pts)                         # 驾驶舱窗洞
        if p == GLASS:
            glass_nose += int(((d < .16 * L)).sum())
        Vs.append(v2); Fs.append(t2 + off); Ps.append(pp); off += len(v2)
    # 窗洞补玻璃：从中心扇形三角化，沿外法线外移 1 厘米，免得和背后的板重叠闪烁
    for pts in panes:
        c = pts.mean(0); q = P(np.array([c[0]]))[0]; ycq = q[0] - q[2]
        out = np.array([0, c[1] - ycq, c[2]]); out /= max(np.linalg.norm(out), 1e-9)
        base = off; Vs.append(np.vstack([pts, c]) + out * .01)
        n = len(pts); tri = [[base + k, base + (k + 1) % n, base + n] for k in range(n)]
        Fs.append(np.array(tri, dtype=np.int64)); Ps.append(np.full(n, GLASS, dtype=np.int64)); off += n + 1
    V = np.vstack(Vs); F = np.vstack(Fs); part = np.concatenate(Ps).astype(np.uint8)
    # 退化三角形
    _, area = tri_normals(V, F); ok = area > 1e-7; F = F[ok]; part = part[ok]
    # 平移：机头在 +L/2，机身轴线 y=0
    V = V - np.array([xn - L / 2, ycm, 0])
    sh = lambda x: x  # 已平移
    # ---- 减面 ----
    total = len(F)
    if spec.get("neo"):
        pass
    if total > BUDGET:
        keepParts = []
        keep = int((part == BODY).sum() + (part == GLASS).sum() + (part == FIN).sum())
        r = max(.2, (BUDGET - keep) / max(1, total - keep))
        nv = []; nf = []; np_ = []; o2 = 0
        for pi in np.unique(part):
            m = part == pi; f = F[m]
            u, inv = np.unique(f, return_inverse=True); vv = V[u]; ff = inv.reshape(-1, 3)
            ratio = 1.0 if pi in (BODY, GLASS, FIN) else r * (.5 if pi in (FAN, METAL) else 1.0)
            vv, ff = decimate(vv, ff, ratio)
            nv.append(vv); nf.append(ff + o2); np_.append(np.full(len(ff), pi, np.uint8)); o2 += len(vv)
        V = np.vstack(nv); F = np.vstack(nf); part = np.concatenate(np_)
    else:
        # 风扇叶片之类的小细节单独减一点
        m = part == FAN
        if m.sum() > 1200:
            nv = []; nf = []; np_ = []; o2 = 0
            for pi in np.unique(part):
                mm = part == pi; f = F[mm]
                u, inv = np.unique(f, return_inverse=True); vv = V[u]; ff = inv.reshape(-1, 3)
                if pi == FAN: vv, ff = decimate(vv, ff, 1000 / mm.sum())
                nv.append(vv); nf.append(ff + o2); np_.append(np.full(len(ff), pi, np.uint8)); o2 += len(vv)
            V = np.vstack(nv); F = np.vstack(nf); part = np.concatenate(np_)
    if spec.get("neo"):
        # A321neo：去掉翼尖小翼（翼刀）后加鲨鳍小翼，发动机短舱放大一点（LEAP 更粗）
        V, F, part = sharklet(V, F, part)
        em = np.isin(part, [COWL, METAL, FAN])
        for sg in (1, -1):
            sel = np.unique(F[em][(V[F[em]].mean(1)[:, 2] * sg) > 0])
            c = V[sel].mean(0); k = np.array([1.06, 1.12, 1.12])
            V[sel] = c + (V[sel] - c) * k
    # ---- 窗户背板：机身开了窗洞的机型，在窗带后面放一圈暗色衬板 ----
    holes = holes_n >= 10 and not spec.get("paint")
    winFs = .16
    band_v = []; band_f = []
    if False:
        d0 = nose + .6; d1 = tail0 + 1.5
        ds = np.arange(d0, d1, .45)
        fss = np.linspace(-.05, .42, 5)
        skinS = C.sample_surface(V, F[part == BODY], 260000)
        for sg in (1, -1):
            grid = np.zeros((len(ds), len(fss), 3))
            sideS = skinS[skinS[:, 2] * sg > 0]
            for i, dd in enumerate(ds):
                x = L / 2 - dd
                q = P(np.array([x + xn - L / 2]))[0]; h = q[2]; ycl = q[0] - h - ycm
                near = sideS[np.abs(sideS[:, 0] - x) < .3]
                for j, f in enumerate(fss):
                    y = ycl + f * h
                    r = h * math.sqrt(max(0, 1 - f * f))
                    sel = near[np.abs(near[:, 1] - y) < .1]
                    if len(sel) >= 3: r = min(r, np.abs(sel[:, 2]).max())
                    grid[i, j] = (x, y, sg * max(0, r * .975 - .06))
            base = len(V) + len(band_v)
            band_v += list(grid.reshape(-1, 3))
            nj = len(fss)
            for i in range(len(ds) - 1):
                for j in range(nj - 1):
                    a = base + i * nj + j; b = a + 1; c = a + nj; d = c + 1
                    band_f += [[a, c, b], [b, c, d]]
        V = np.vstack([V, np.array(band_v)]); F = np.vstack([F, np.array(band_f, dtype=np.int64)])
        part = np.concatenate([part, np.full(len(band_f), DARK, np.uint8)])
    # ---- 机身和玻璃三角形统一朝外（着色器把背面画成暗色：窗洞、驾驶舱窗里看进去是黑的） ----
    ob = np.isin(part, [BODY, GLASS])
    if ob.any():
        cen = V[F[ob]].mean(1); q = P(cen[:, 0] + xn - L / 2); ycq = q[:, 0] - q[:, 2] - ycm
        outw = np.c_[np.zeros(len(cen)), cen[:, 1] - ycq, cen[:, 2]]
        nrm, _ = tri_normals(V, F[ob]); flip = (nrm * outw).sum(1) < 0
        idx = np.where(ob)[0][flip]; F[idx] = F[idx][:, [0, 2, 1]]
        print("   flipped", int(flip.sum()), "of", int(ob.sum()))
    # ---- 棱角拆分 ----
    V, F, vpart = crease_split(V, F, part)
    # ---- 涂装坐标 ----
    lv = np.zeros((len(V), 2))
    x = V[:, 0]; d = L / 2 - x
    q = P(x + xn - L / 2); top = q[:, 0] - ycm; hwv = np.maximum(q[:, 2], .05); ycv = top - hwv
    mb = (vpart == BODY) | (vpart == DARK)
    lv[mb, 0] = (V[mb, 1] - ycv[mb]) / hwv[mb]; lv[mb, 1] = hwv[mb]
    finfo = {}
    mf = vpart == FIN
    if mf.any():
        fv = V[mf]; y1 = fv[:, 1].max(); xm_ = fv[:, 0].mean()
        ftri = F[np.isin(F, np.where(mf)[0]).all(1)]
        fsamp = np.vstack([fv, C.sample_surface(V, ftri, 20000)]) if len(ftri) else fv
        y0 = float(P(np.array([xm_ + xn - L / 2]))[0][0] - ycm)
        v_ = np.clip((fv[:, 1] - y0) / (y1 - y0), -.3, 1)
        vs_ = np.clip((fsamp[:, 1] - y0) / (y1 - y0), -.3, 1)
        bins = np.linspace(-.3, 1, 27); le = []; te = []; bc = []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            s = fsamp[(vs_ >= b0) & (vs_ <= b1)]
            if len(s): le.append(s[:, 0].max()); te.append(s[:, 0].min()); bc.append((b0 + b1) / 2)
        le = np.array(le); te = np.array(te); bc = np.array(bc)
        LE = np.interp(v_, bc, le); TE = np.interp(v_, bc, te)
        lv[mf, 0] = np.clip((LE - fv[:, 0]) / np.maximum(LE - TE, .05), 0, 1); lv[mf, 1] = v_
        finfo = dict(y0=round(y0, 3), y1=round(float(y1), 3), le=[round(float(a), 3) for a in le], te=[round(float(a), 3) for a in te], v=[round(float(a), 3) for a in bc])
    me = np.isin(vpart, [COWL, METAL, FAN])
    for sg in (1, -1):
        s = me & (V[:, 2] * sg > 0)
        if not s.any(): continue
        cw = s & (vpart == COWL)
        ref = V[cw] if cw.any() else V[s]
        xa, xb = ref[:, 0].max(), ref[:, 0].min()
        lv[s, 0] = (xa - V[s, 0]) / max(xa - xb, .1)
    mw = vpart == WINGLET
    if mw.any():
        wy = V[mw, 1]; lv[mw, 0] = (wy - wy.min()) / max(np.ptp(wy), .05)
    # ---- 灯的位置 ----
    wingv = V[np.isin(vpart, [WING])]
    lights = {}
    for sg, nm in ((1, "R"), (-1, "L")):
        s = wingv[wingv[:, 2] * sg > 0]; i = np.argmax(np.abs(s[:, 2])); tipz = np.abs(s[:, 2]).max()
        t = s[np.abs(s[:, 2]) > tipz - .4]
        lights["nav" + nm] = [round(float(t[:, 0].max()), 3), round(float(t[:, 1].mean()), 3), round(float(sg * tipz), 3)]
        lights["str" + nm] = [round(float(t[:, 0].min()), 3), round(float(t[:, 1].mean()), 3), round(float(sg * tipz), 3)]
    bv = V[vpart == BODY]
    lights["tail"] = [round(float(bv[:, 0].min()), 3), round(float(bv[np.argmin(bv[:, 0]), 1]), 3), 0]
    midv = bv[np.abs(bv[:, 0] - (L / 2 - .45 * L)) < 1.0]
    lights["bcnT"] = [round(float(L / 2 - .45 * L), 3), round(float(midv[:, 1].max()), 3), 0]
    lights["bcnB"] = [round(float(L / 2 - .5 * L), 3), round(float(midv[:, 1].min()), 3), 0]
    # ---- 量化写出 ----
    lo = V.min(0); hi = V.max(0); sc = np.maximum(hi - lo, 1e-6)
    qp = np.round((V - lo) / sc * 65534 - 32767).astype(np.int16)
    ql = np.round(np.clip(lv, -3.2, 3.2) * 10000).astype(np.int16)
    F = F.astype(np.uint16 if len(V) < 65535 else np.uint32)
    hdr = dict(id=mid, L=round(float(L), 3), nose=round(nose, 3), tail0=round(tail0, 3), R=round(float(mx), 3),
               lo=[float(a) for a in lo], hi=[float(a) for a in hi], nv=int(len(V)), ni=int(F.size), i32=bool(F.dtype == np.uint32),
               holes=bool(holes), glassNose=bool(glass_nose > 0), winFs=winFs, doors=[round(f * L, 3) for f in spec["doors"]],
               pitch=spec["pitch"], ww=spec["ww"], wh=spec["wh"], dw=spec["dw"], dh=spec["dh"], wide=spec["wide"], ck=spec["ck"],
               lights=lights, fin=finfo, span=round(float(np.abs(V[:, 2]).max() * 2), 3))
    hj = json.dumps(hdr, separators=(',', ':')).encode()
    hj += b' ' * ((4 - len(hj) % 4) % 4)
    buf = b'SFM1' + struct.pack('<I', len(hj)) + hj
    buf += qp.tobytes(); pb = vpart.tobytes(); pb += b'\0' * ((4 - len(pb) % 4) % 4); buf += pb
    buf += ql.tobytes(); fb = F.tobytes(); fb += b'\0' * ((4 - len(fb) % 4) % 4); buf += fb
    gz = gzip.compress(buf, 9)
    open(f'/home/claude/acx/models/{mid}.bin.gz', 'wb').write(gz)
    cnt = {C.PN[p]: int((vpart[F[:, 0].astype(np.int64)] == p).sum()) for p in np.unique(vpart)}
    print(f"{mid}: L={L:.1f} nose={nose:.1f} tail={tail:.1f} R={mx:.2f} tris={len(F)} verts={len(V)} holes={holes_n} glassNose={glass_nose>0} raw={len(buf)//1024}KB gz={len(gz)//1024}KB", cnt)
    if preview:
        np.savez(f'/home/claude/acx/out/{mid}.npz', V=V, F=F.astype(np.int64), part=vpart, lv=lv)
    return hdr

if __name__ == "__main__":
    import os
    os.makedirs('/home/claude/acx/models', exist_ok=True)
    ids = sys.argv[1:] or list(MODELS)
    for k in ids:
        build(k, MODELS[k])
