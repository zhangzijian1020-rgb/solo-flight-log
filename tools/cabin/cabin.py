"""机舱侧壁 + 舷窗：几何按真实尺寸（单位：米），用 Blender 的光线追踪分别算几种光：
   c 舱内灯光 / s 窗外天光 / l 低角度阳光 / h 高角度阳光。网页里按当时的太阳把它们加起来。
   x：沿机身，y：朝窗外为正，z：朝上。人坐在 y<0 那一侧往 +y 看。"""
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector

A = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
W, SPP = int(A.get("w", 960)), int(A.get("spp", 48))
H = round(W * float(A.get("ez", .54)) / float(A.get("ex", .72)))
OUT, PASS, SHADE = A.get("out", "/home/claude/bl/out/t"), A.get("pass", "s"), float(A.get("shade", 0))
KIND = A.get("kind", "std")
#            玻璃开口半宽/半高   窗框外缘半宽/半高    超椭圆指数  窗距
DIM = {"std": (.1165, .1590, .1860, .2420, 2.9, .533), "b787": (.1360, .2335, .2060, .3150, 3.0, .610)}[KIND]
GA, GB, OA, OB, NE, PITCH = DIM
EXT_X, EXT_Z = float(A.get("ex", .72)), float(A.get("ez", .54))          # 画面盖住的范围（在 y=0 这个平面上）
SINGLE = int(A.get("single", 0))
EYE = .62

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def sup(t, a, b, n=NE):
    c, s = math.cos(t), math.sin(t)
    return a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)

def rect(t, a, b):
    c, s = math.cos(t), math.sin(t); k = 1 / max(abs(c) / a, abs(s) / b)
    return c * k, s * k

R_WALL = 1.75
def curve(z): return -(R_WALL - math.sqrt(max(1e-6, R_WALL ** 2 - z * z)))      # 侧壁上下往里弯

SEG = 320
def loft(rings, cx, name, mat, seam=()):
    bm = bmesh.new(); rows = []
    for (fn, y, wall) in rings:
        row = []
        for i in range(SEG):
            t = 2 * math.pi * (i + .5) / SEG; x, z = fn(t); X = cx + x
            yy = y + curve(z) * wall
            for s in seam: yy += .0065 * math.exp(-((X - s) / .0021) ** 2)
            row.append(bm.verts.new((X, yy, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(SEG):
            j = (i + 1) % SEG; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o

def mat(name, col, rough, bump=0, scale=700, spec=.5, trans=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if trans:
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = (1, .86, .66, 1); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans
        nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 3
        c = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(c.outputs["Object"], n.inputs["Vector"])
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .0006
        nt.links.new(n.outputs[0], u.inputs["Height"]); nt.links.new(u.outputs[0], b.inputs["Normal"])
    return m

M_WALL = mat("wall", (.76, .755, .735), .46)
M_LIP = mat("lip", (.70, .695, .68), .34)
M_SEAL = mat("seal", (.035, .036, .040), .55)
M_FRAME = mat("frame", (.20, .205, .215), .42)
M_SHADE = mat("shade", (.66, .645, .61), .42, trans=.05)
M_ROOM = mat("room", (.30, .30, .31), .9)

seams = [-PITCH / 2, PITCH * 1.5] if not SINGLE else []
CELL = PITCH / 2 if not SINGLE else 1.9
def window(cx):
    D = .054                                                    # 窗框往外凹进去多深
    def mix(q, e=1.0):
        q = q ** e; return GA + .0135 + (OA - GA - .0135) * q, GB + .0165 + (OB - GB - .0165) * q
    rings = []
    for d in (0, .0005, .001, .0016, .0023, .0031, .004, .0055, .008, .012, .02, .035, .06):   # 从面板边缘往窗框走
        rings.append((lambda t, d=d: rect(t, CELL - d, .95 - d), 0, 1))
    for q in ((.5, .2, .06) if not SINGLE else [i / 90 for i in range(89, 0, -1)]):                                     # 平的侧壁
        def f(t, q=q):
            r = rect(t, CELL - .06, .95 - .06); s = sup(t, OA + .014, OB + .014); return s[0] + (r[0] - s[0]) * q, s[1] + (r[1] - s[1]) * q
        rings.append((f, 0, 1))
    N = 40                                                      # 圆角 → 斜面 → 收口：一条平滑的剖面
    for k in range(N + 1):
        u = k / N; q = 1 - u; ax, bz = mix(q)
        if k == 0: ax, bz = OA + .012, OB + .012
        s = u * u * (3 - 2 * u); y = D * (.10 * u + .90 * (s ** 1.12))
        rings.append((lambda t, ax=ax, bz=bz: sup(t, ax, bz), y, 1 - .55 * u))
    loft(rings, cx, "wall%.2f" % cx, M_WALL, seams)
    e = .45                                                     # 收口以后的曲面跟着侧壁弯一点
    a0, b0 = mix(0)
    lip = [(a0, b0, D), (a0 - .0012, b0 - .0012, D + .0022), (a0 - .0014, b0 - .0014, D + .0046), (a0 - .0004, b0 - .0004, D + .0068)]
    loft([(lambda t, a=a, b=b: sup(t, a, b), y, e) for a, b, y in lip], cx, "lip%.2f" % cx, M_LIP)
    sl = [(a0 + .020, b0 + .020, D + .0072), (a0 + .020, b0 + .020, D + .0135), (a0 - .002, b0 - .002, D + .0140), (GA + .006, GB + .006, D + .0150)]
    loft([(lambda t, a=a, b=b: sup(t, a, b), y, e) for a, b, y in sl], cx, "slot%.2f" % cx, M_SEAL)
    fr = [(GA + .006, GB + .006, D + .0150), (GA + .003, GB + .003, D + .0190), (GA + .002, GB + .002, D + .034), (GA, GB, D + .046), (GA + .001, GB + .001, D + .056)]
    loft([(lambda t, a=a, b=b: sup(t, a, b), y, e) for a, b, y in fr], cx, "frame%.2f" % cx, M_FRAME)

def shade(cx, open_):
    """遮光板：open_ 0 = 全关，1 = 全开"""
    D = .054 + .0102; h = 2 * GB + .045; top = GB + .024; z1 = -GB - .021 + open_ * (2 * GB + .040)
    bm = bmesh.new(); nx, nz = 60, 150; rows = []
    for j in range(nz + 1):
        z = z1 + (h) * j / nz; row = []
        for i in range(nx + 1):
            x = cx + (GA + .027) * (2 * i / nx - 1); y = D + curve(max(-.3, min(.3, z))) * .45
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = bpy.data.meshes.new("shade"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("shade", me); sc.collection.objects.link(o); me.materials.append(M_SHADE)
    # 把手：贴着下沿的一条圆润的横杠
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, D - .0052 + curve(z1 + .024) * .45, z1 + .031)); b = bpy.context.object; b.scale = (.092, .0110, .0140)
    bpy.ops.object.transform_apply(scale=True); mo = b.modifiers.new("b", "BEVEL"); mo.width = .0046; mo.segments = 6; b.data.materials.append(M_SHADE)
    for p in b.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, D - .0010 + curve(z1 + .008) * .45, z1 + .0085)); b = bpy.context.object; b.scale = (2 * (GA + .024), .0042, .0095)
    bpy.ops.object.transform_apply(scale=True); mo = b.modifiers.new("b", "BEVEL"); mo.width = .0019; mo.segments = 4; b.data.materials.append(M_SHADE)
    for p in b.data.polygons: p.use_smooth = True

WS = [0] if SINGLE else range(-3, 4)
for i in WS: window(i * PITCH)
for i in WS:
    if i == 0: v = SHADE
    else: v = {-1: float(A.get("sl", 0.0)), 1: float(A.get("sr", 1.0))}.get(i, 1.0 if abs(i) == 2 else 0.0)
    if v < 1: shade(i * PITCH, v)

# 舱里：一个灰色的大盒子，窗外的光进来以后会在里面反弹
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new("room"); bm.to_mesh(me); bm.free()
room = bpy.data.objects.new("room", me); room.scale = ((PITCH * 7 if not SINGLE else 3.8) - .002, 3.4, 1.90 if PASS != "r" else 3.6); room.location = (0, -1.70 - .0, 0); sc.collection.objects.link(room); me.materials.append(M_ROOM)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > .5], context="FACES"); bm.to_mesh(me); bm.free()   # 朝窗的一面打开
room.location.y = -1.70 - .02

wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]
bg.inputs[1].default_value = 0
def lamp(kind, **k):
    l = bpy.data.lights.new(kind, kind); o = bpy.data.objects.new(kind, l); sc.collection.objects.link(o)
    for a, v in k.items():
        if a in ("loc", "rot"): setattr(o, {"loc": "location", "rot": "rotation_euler"}[a], v)
        else: setattr(l, a, v)
    return o
if PASS == "c":
    o = lamp("AREA", loc=(0, -.62, .74), energy=9, size=2.8); o.data.shape = "RECTANGLE"; o.data.size_y = .22
    o.rotation_euler = (Vector((0, -.10, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    o = lamp("AREA", loc=(0, -1.6, .55), energy=7, size=2.4); o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
elif PASS == "r":            # 阅读灯：从头顶斜着打在标题那一块墙上
    o = lamp("SPOT", loc=(-.44, -.60, 1.45), energy=26, spot_size=math.radians(47), spot_blend=1.0, shadow_soft_size=.03); o.rotation_euler = (Vector((-.44, 0, -.02)) - o.location).to_track_quat("-Z", "Y").to_euler()
elif PASS == "s":
    co = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    nt.links.new(co.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.55, .55, .55, 1); e[1].position = 1; e[1].color = (.62, .62, .62, 1)
    for p, v in ((.40, .72), (.495, .95), (.56, 1.0), (.72, .78)): q = e.new(p); q.color = (v, v, v, 1)
    bg.inputs[1].default_value = 1.6
else:
    el = math.radians({"l": 11, "h": 40}[PASS]); az = math.radians(float(A.get("az", {"l": 54, "h": 30}[PASS])))
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))      # 指向太阳（右前方）
    o = lamp("SUN", energy=5.0, angle=math.radians(1.6)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -EYE, .0); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan(EXT_X / EYE)
cam.clip_start = .01
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .012
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 8; cy.diffuse_bounces = 6; cy.caustics_reflective = False; cy.sample_clamp_indirect = 6
bx = A.get("box")            # 只算中间一块，但分辨率更高：box=半宽,半高,倍数
if bx:
    bw, bh, k = map(float, bx.split(",")); W, H = round(W * k), round(H * k); r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .5 - bw / EXT_X / 2, .5 + bw / EXT_X / 2, .5 - bh / EXT_Z / 2, .5 + bh / EXT_Z / 2
r.resolution_x, r.resolution_y = W, H; r.threads_mode = "FIXED"; r.threads = 2; r.film_transparent = True
sc.view_settings.view_transform = "Raw"; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
r.filepath = OUT + ".exr"; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(OUT + ".exr"); W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); np.save(OUT + ".npy", px.reshape(H, W, 4)[::-1].astype(np.float16)); print("OK", OUT)
