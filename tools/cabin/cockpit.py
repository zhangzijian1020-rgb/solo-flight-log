"""驾驶舱：FlightGear A320-family 的开源座舱模型（GPL-2.0），用 Blender 的光线追踪分别算两种光：
   s 窗外的天光 / n 夜里的仪表背光和顶灯 / m 遮罩（窗、显示屏）。网页里按当时的天光把它们加起来，屏幕上的内容由网页实时画。
   模型坐标：x 朝后、y 朝上、z 朝左；换到 Blender：X 朝右、Y 朝前、Z 朝上。"""
import bpy, math, sys, pickle, os, numpy as np
from mathutils import Vector
A = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
W, SPP, PASS, OUT = int(A.get("w", 960)), int(A.get("spp", 32)), A.get("pass", "s"), A.get("out", "/home/claude/bl/out/ck"); SEED = int(A.get("seed", 0))
EYE = tuple(float(v) for v in A.get("eye", "0,-.98,.80").split(","))
RES = "/home/claude/src3d/A320-family/Models/FlightDeck/res/"
O, MATS = pickle.load(open("/tmp/fd.pkl", "rb"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
from PIL import Image
BT = np.asarray(Image.open(RES + "fd_buttons.png").convert("RGB"), float) / 255
LIT = {"ap1_led", "a-thr_led", "fd1_led", "fd2_led", "cstr_led", "cstr_led.001", "radio_vhf1_led.cpt", "radio_vhf1_led.fo", "audio_vhf1_led.cpt", "audio_vhf1_led.fo"}
HIDE = ("trk.ind", "trk2.ind", "fpa.ind", "hdg2.ind", "vs.ind.001", "WindowGlass", "visor", "hud", "HUD", "EFB", "torch", "Sticker", "sfl_", "fuselage_glass", "Headset", "lamp_beam", "WindowShade")
def cls(x):
    n, _, tex, wv, su, _ = x
    if any(h in n for h in HIDE): return None
    if PASS == "m": return "mR" if n == "main_panel_screen" else "mG" if n in ("mcdu1.screen", "mcdu2.screen", "iesi_screen", "clock_display", "efis_display_foil") else "mB" if n in ("WindowGlassCpt", "WindowGlassFo") else None if MATS[su[0][1]][0] in ("glass.002", "HUDscreen.001", "inop.001") or tex in ("fcu.png", "fd_glare.png") else "mK"
    mt = {MATS[s[1]][0] for s in su}
    if "glass.002" in mt or "HUDscreen.001" in mt or "inop.001" in mt: return None
    if tex == "fd_glare.png": return "glare"
    if tex == "fd_buttons.png":
        uv = np.array([[r[1], r[2]] for s in su for r in s[2]])
        if uv[:, 1].min() > .745:
            h, w = BT.shape[:2]; u0, v0 = uv.min(0); u1, v1 = uv.max(0); a = BT[int((1 - v1) * h):max(int((1 - v0) * h), int((1 - v1) * h) + 1), int(u0 * w):max(int(u1 * w), int(u0 * w) + 1)]
            if a.max() > .42: return "lit" if n in LIT else None
    if tex in ("fcu.png", "MCDU_screen.png", "iesi.png", "ECAM.png") or n in ("main_panel_screen",) or tex == "dcdu-screen.png": return "screen" if n == "main_panel_screen" else None if tex == "fcu.png" else "screen"
    return "tex:" + tex if tex else "mat:" + str(sorted(mt)[0])
G = {}
for x in O:
    c = cls(x)
    if c: G.setdefault(c, []).append(x)
def material(c):
    if c in ("mR", "mG", "mK", "mB"):
        m = bpy.data.materials.new(c); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = {"mR": (1, 0, 0, 1), "mG": (0, 1, 0, 1)}.get(c, (0, 0, 0, 1)); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
    m = bpy.data.materials.new(c); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; b.inputs["Specular IOR Level"].default_value = .35
    def img(f, raw=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(RES + f, check_existing=True); t.interpolation = "Linear"; return t
    if c == "screen": b.inputs["Base Color"].default_value = (.004, .004, .005, 1); b.inputs["Roughness"].default_value = .12; return m
    if c == "glare":            # 面板上的字：白天是漆，夜里会发光
        t = img("fd_glare.png"); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if PASS == "n": mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (1, .90, .74, 1); nt.links.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .42
        return m
    if c == "lit":
        t = img("fd_buttons.png"); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6 if PASS == "n" else .9; b.inputs["Base Color"].default_value = (0, 0, 0, 1); return m
    if c.startswith("tex:"):
        t = img(c[4:]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if "leather" in c or "fabric" in c or "carpet" in c: b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .15
        return m
    k = [q for q in MATS if q[0] == c[4:]][0]; v = min(.8, k[1]); b.inputs["Base Color"].default_value = (v ** 2.2, v ** 2.2, v ** 2.2, 1); return m
# 巡航时油门杆在 CL 卡位（25 度）；模型坐标 x 朝后、y 朝上
THR = ("thr_l_body", "thr_r_body", "thr_l_button", "thr_r_button", "thr_l_screw", "thr_r_screw", "rev_l", "rev_r", "thr_l", "thr_r")
def pose(x):
    wv = x[3]
    if x[0] in THR:
        a = math.radians(float(A.get("thr", 25))); px, py = -.1607, -.1289; dx, dy = wv[:, 0] - px, wv[:, 1] - py; wv = np.stack([px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a), wv[:, 2]], 1)
    return wv
info = {}
for c, xs in G.items():
    V, F, UV, n0 = [], [], [], 0
    for x in xs:
        wv = pose(x); V.append(np.stack([-wv[:, 2], -wv[:, 0], wv[:, 1]], 1))
        for fl, mi, rf in x[4]:
            if (fl & 15) != 0 or len(rf) < 3: continue
            if x[0] == "pedestal_low_glare.001" and all(.83 < r[1] < .95 and r[2] < .04 for r in rf): continue      # 某一架飞机上贴的限制标牌
            q = [r[0] + n0 for r in rf]
            if len(set(q)) < 3: continue
            seen = set(); keep = [i for i, v in enumerate(q) if not (v in seen or seen.add(v))]
            F.append([q[i] for i in keep]); UV.extend([(rf[i][1], rf[i][2]) for i in keep])
        n0 += len(wv)
    me = bpy.data.meshes.new(c); me.from_pydata(np.vstack(V).tolist(), [], F); uv = me.uv_layers.new(name="u"); uv.data.foreach_set("uv", np.array(UV, dtype=np.float32).ravel()); me.validate(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    try: me.set_sharp_from_angle(angle=math.radians(32))
    except Exception as e: print("sharp", e)
    o = bpy.data.objects.new(c, me); sc.collection.objects.link(o); me.materials.append(material(c)); info[c] = len(F)
print({k: v for k, v in info.items()})
# 模型的接缝会漏光：在外面挡几块黑板（窗户以下的部分）
def board(vs):
    me = bpy.data.meshes.new("board"); me.from_pydata(vs, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("board", me); sc.collection.objects.link(o)
    m = bpy.data.materials.get("board") or bpy.data.materials.new("board"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .01, .01, 1); me.materials.append(m)
board([(-.80, .60, .325), (.80, .60, .325), (.80, .60, .40), (-.80, .60, .40)]); board([(-.80, 1.0, -.6), (.80, 1.0, -.6), (.80, 1.0, .30), (-.80, 1.0, .30)]); board([(-1.75, -1.75, -.54), (1.75, -1.75, -.54), (1.75, 1.05, -.54), (-1.75, 1.05, -.54)])
for q in (-1.72, 1.72): board([(q, -1.75, -.6), (q, 1.05, -.6), (q, 1.05, .0), (q, -1.75, .0)])
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]; bg.inputs[1].default_value = 0
if PASS == "s":                 # 天空上亮下暗；颜色以后再乘
    co = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    nt.links.new(co.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.5, .5, .5, 1); e[1].position = 1; e[1].color = (.7, .7, .7, 1)
    for p, v in ((.42, .62), (.50, 1.0), (.58, .95)): q = e.new(p); q.color = (v, v, v, 1)
    bg.inputs[1].default_value = 1.0
def lamp(kind, loc, tgt, **k):
    l = bpy.data.lights.new(kind, kind); o = bpy.data.objects.new(kind, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for a, v in k.items(): setattr(l, a, v)
    return o
if PASS == "n":                 # 遮光罩下面的泛光灯照着仪表板，头顶一盏调暗的灯
    lamp("AREA", (0, .52, .335), (0, .56, 0), energy=.55, size=1.3, shape="RECTANGLE", size_y=.02, color=(1, .86, .68)); lamp("AREA", (0, -.30, 1.30), (0, .10, 0), energy=.35, size=.10, color=(1, .84, .64))
    for x, z, w_, h_ in ((-.50, .16, .15, .15), (-.33, .16, .15, .15), (0, .23, .15, .15), (0, .06, .15, .15), (.33, .16, .15, .15), (.50, .16, .15, .15)): lamp("AREA", (x, .47, z), (x, -.3, z + .15), energy=.030, size=w_, shape="RECTANGLE", size_y=h_, color=(.45, .68, 1))
cam = bpy.data.cameras.new("cam"); cob = bpy.data.objects.new("cam", cam); sc.collection.objects.link(cob); sc.camera = cob; cob.location = EYE; cam.clip_start = .01
pit = math.radians(float(A.get("pit", -12))); yaw = math.radians(float(A.get("yaw", 0))); cob.rotation_euler = (math.pi / 2 + pit, 0, -yaw)
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.seed = SEED; cy.use_adaptive_sampling = False; cy.use_denoising = A.get("dn", "1") == "1"; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 7; cy.diffuse_bounces = 5; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.transparent_max_bounces = 12
if A.get("pano"):               # 左右、上下各看多少度
    y0, y1, p0, p1 = [math.radians(float(v)) for v in A["pano"].split(",")]; cam.type = "PANO"
    t = cam if hasattr(cam, "panorama_type") else cam.cycles; t.panorama_type = "EQUIRECTANGULAR"; t.longitude_min, t.longitude_max, t.latitude_min, t.latitude_max = y0, y1, p0, p1; cob.rotation_euler = (math.pi / 2, 0, 0); H = round(W * (p1 - p0) / (y1 - y0))
else: cam.sensor_fit = "HORIZONTAL"; cam.angle = math.radians(float(A.get("fov", 86))); H = round(W * float(A.get("asp", .625)))
r.resolution_x, r.resolution_y = W, H; r.threads_mode = "FIXED"; r.threads = 2; r.film_transparent = True; sc.view_settings.view_transform = "Raw"; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
r.filepath = OUT + ".exr"; import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time() - t0, 1), "s", W, H)
im = bpy.data.images.load(r.filepath); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[::-1]; np.save(OUT + ".npy", a.astype(np.float16)); print(a[..., :3].max(), a[..., :3].mean())
