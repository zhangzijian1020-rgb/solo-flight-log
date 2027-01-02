"""A330 驾驶舱：FlightGear Airbus_A330 的开源座舱模型（GPL-2.0），用 Blender 的光线追踪分别算两种光：
   s 窗外的天光 / n 夜里的仪表背光和顶灯 / m 遮罩（窗、显示屏）。做法和 A320 的 cockpit.py 一样，只是模型由 fd330.py 从一块块面板拼起来。
   坐标：FlightGear x 朝后、y 朝右、z 朝上；换到 Blender：X 朝右、Y 朝前、Z 朝上。"""
import bpy, math, sys, pickle, os, re, numpy as np
from mathutils import Vector
A = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
W, SPP, PASS, OUT = int(A.get("w", 960)), int(A.get("spp", 32)), A.get("pass", "s"), A.get("out", "/home/claude/bl/out/c3"); SEED = int(A.get("seed", 0))
EYE = tuple(float(v) for v in A.get("eye", "0,-.90,.745").split(","))
O, MATS = pickle.load(open("/tmp/fd330.pkl", "rb"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
SCREEN = {"pfd1.screen", "pfd2.screen", "ND.screen", "ND_R.screen", "uecam.screen", "lecam.screen"}
SMALL = {"mcdu1.screen", "mcdu2.screen", "iesi.screen", "clock_display", "efis_display_foil", "atc_screen", "radio_active.screen", "radio_stby.screen"}
LIT = {"ap1_led", "a-thr_led", "fd1_led", "fd2_led", "cstr_led", "cstr_led.001", "radio_vhf1_led", "audio_vhf1_led", "ecam_sts_led__"}
HIDE = re.compile(r"(^hud|^sfl\.00[26]|\.axis|^trk|fpa\.ind|hdg2|vs\.ind\.001|WindowGlass|visor|Headset|Sticker|_on$|_unlk$|^[lnr]gear_down|_sgn$|iesi_screen|clock_display_illum|^level|light_on|torch|^DoorC$|radio_sel_led|fcu_labels_hud|_lit$|gear_lever_down_arrow|master_\w+_on|flag_|^window\.0|CockpitDoorFault|CockpitDoorOpen|prio_\w+\.(arrow|capt)|prio_fo_fo|engine_fault|engine_fire|atc_fail)")
OHL = re.compile(r"(1F|2F|1O|2O|1S|2S|1D|2D|1A|2A|1E|2E|1M|2M|1C|2C|LightOB|Ind1F|Ind1S)$")
def cls(x):
    n, tag, tex, wv, su, _ = x; b = os.path.basename(tex); mt = {MATS[s[1]][0] for s in su}
    if HIDE.search(n) or (tag.startswith("OH") and OHL.search(n)): return None
    if n.endswith("_led") and n not in LIT: return None
    if PASS == "m": return "mR" if n in SCREEN else "mG" if n in SMALL else None if b in ("fcu.png", "fcu2.png") else "mK"
    if b in ("fcu.png", "fcu2.png"): return None
    if n in SCREEN or n in SMALL: return "screen"
    if n in LIT: return "lit:" + tex
    if n in ("seat7", "seat1", "seat8"): return "dim:" + tex
    return "tex:" + tex if tex else "mat:" + str(sorted(mt)[0])
G = {}
for x in O:
    c = cls(x)
    if c: G.setdefault(c, []).append(x)
# 会发光的字：这些贴图只有字是亮的（带透明），夜里当灯箱；其余的只按材质受光
GL = ("glare_labels.png", "fcu_labels.png", "main_labels.png", "Pedestal_low_glare.png", "ECAM_glare.png", "MCDU-glare.png", "Clock-glare.png", "markings.png", "markingsEPR.png", "brightness.png", "ohpanel2-illu.png", "ecam_glare.png")
def material(c):
    m = bpy.data.materials.new(c[-60:]); m.use_nodes = True; nt = m.node_tree
    if c in ("mR", "mG", "mK"):
        nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = {"mR": (1, 0, 0, 1), "mG": (0, 1, 0, 1)}.get(c, (0, 0, 0, 1)); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; b.inputs["Specular IOR Level"].default_value = .35
    def img(f):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=True); t.interpolation = "Linear"; return t
    if c == "screen": b.inputs["Base Color"].default_value = (.004, .004, .005, 1); b.inputs["Roughness"].default_value = .12; return m
    if c.startswith("lit:"): t = img(c[4:]); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6 if PASS == "n" else .9; b.inputs["Base Color"].default_value = (0, 0, 0, 1); return m
    if c.startswith("dim:"): t = img(c[4:]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (.14, .145, .16, 1); nt.links.new(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7; return m
    if c.startswith("tex:"):
        f = c[4:]; t = img(f); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if "leather" in f.lower() or "fabric" in f or "carpet" in f: b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .15
        if PASS == "n" and os.path.basename(f) in GL: mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (1, .90, .74, 1); nt.links.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .42
        return m
    k = [q for q in MATS if q[0] == c[4:]][0]; v = min(.8, k[1]); b.inputs["Base Color"].default_value = (v ** 2.2, v ** 2.2, v ** 2.2, 1); return m
# 巡航时的样子：油门杆在 CL 卡位（模型里这一格是 35 度），起落架手柄朝上、襟翼 0、减速板收起都是模型的初始位置
THR = {"thr_l", "thr_r", "rev_l", "rev_r", "thr_l_button", "thr_r_button", "thr_l_screw", "thr_r_screw"}
def pose(x):
    wv = x[3]
    if x[0] in THR:
        a = math.radians(float(A.get("thr", 35))); px, pz = -.1872, -.1174; dx, dz = wv[:, 0] - px, wv[:, 2] - pz; wv = np.stack([px + dx * math.cos(a) - dz * math.sin(a), wv[:, 1], pz + dx * math.sin(a) + dz * math.cos(a)], 1)
    return wv
info = {}
for c, xs in G.items():
    V, F, UV, n0 = [], [], [], 0
    for x in xs:
        wv = pose(x); V.append(np.stack([wv[:, 1], -wv[:, 0], wv[:, 2]], 1))
        for fl, mi, rf in x[4]:
            if (fl & 15) != 0 or len(rf) < 3: continue
            q = [r[0] + n0 for r in rf]
            if len(set(q)) < 3: continue
            seen = set(); keep = [i for i, v in enumerate(q) if not (v in seen or seen.add(v))]
            F.append([q[i] for i in keep]); UV.extend([(rf[i][1], rf[i][2]) for i in keep])
        n0 += len(wv)
    if not F: continue
    me = bpy.data.meshes.new(c[-60:]); me.from_pydata(np.vstack(V).tolist(), [], F); uv = me.uv_layers.new(name="u"); uv.data.foreach_set("uv", np.array(UV, dtype=np.float32).ravel()); me.validate(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    try: me.set_sharp_from_angle(angle=math.radians(32))
    except Exception as e: print("sharp", e)
    o = bpy.data.objects.new(c[-60:], me); sc.collection.objects.link(o); me.materials.append(material(c)); info[os.path.basename(c)] = len(F)
print({k: v for k, v in info.items()})
def board(vs):
    me = bpy.data.meshes.new("board"); me.from_pydata(vs, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("board", me); sc.collection.objects.link(o)
    m = bpy.data.materials.get("board") or bpy.data.materials.new("board"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .01, .01, 1); me.materials.append(m)
if A.get("board", "1") == "1":
    board([(-.80, .60, .325), (.80, .60, .325), (.80, .60, .40), (-.80, .60, .40)]); board([(-.80, 1.0, -.6), (.80, 1.0, -.6), (.80, 1.0, .30), (-.80, 1.0, .30)]); board([(-1.75, -1.75, -.54), (1.75, -1.75, -.54), (1.75, 1.05, -.54), (-1.75, 1.05, -.54)])
    for q in (-1.72, 1.72): board([(q, -1.75, -.6), (q, 1.05, -.6), (q, 1.05, .0), (q, -1.75, .0)])
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]; bg.inputs[1].default_value = 0
if PASS == "s":
    co = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    nt.links.new(co.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.5, .5, .5, 1); e[1].position = 1; e[1].color = (.7, .7, .7, 1)
    for p, v in ((.42, .62), (.50, 1.0), (.58, .95)): q = e.new(p); q.color = (v, v, v, 1)
    bg.inputs[1].default_value = 1.0
def lamp(kind, loc, tgt, **k):
    l = bpy.data.lights.new(kind, kind); o = bpy.data.objects.new(kind, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for a, v in k.items(): setattr(l, a, v)
    return o
if PASS == "n":
    lamp("AREA", (0, .52, .335), (0, .56, 0), energy=.55, size=1.3, shape="RECTANGLE", size_y=.02, color=(1, .86, .68)); lamp("AREA", (0, -.30, 1.05 if A.get("dome") else 1.30), (0, .10, 0), energy=.35, size=.10, color=(1, .84, .64))
    for x, z, w_, h_ in ((-.55, .22, .15, .15), (-.35, .22, .15, .15), (.012, .23, .15, .15), (.012, .05, .15, .15), (.35, .22, .15, .15), (.55, .22, .15, .15)): lamp("AREA", (x, .47, z), (x, -.3, z + .15), energy=.030, size=w_, shape="RECTANGLE", size_y=h_, color=(.45, .68, 1))
cam = bpy.data.cameras.new("cam"); cob = bpy.data.objects.new("cam", cam); sc.collection.objects.link(cob); sc.camera = cob; cob.location = EYE; cam.clip_start = .01
pit = math.radians(float(A.get("pit", -12))); yaw = math.radians(float(A.get("yaw", 0))); cob.rotation_euler = (math.pi / 2 + pit, 0, -yaw)
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.seed = SEED; cy.use_adaptive_sampling = False; cy.use_denoising = A.get("dn", "1") == "1"; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 7; cy.diffuse_bounces = 5; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.transparent_max_bounces = 12
if A.get("pano"):
    y0, y1, p0, p1 = [math.radians(float(v)) for v in A["pano"].split(",")]; cam.type = "PANO"
    t = cam if hasattr(cam, "panorama_type") else cam.cycles; t.panorama_type = "EQUIRECTANGULAR"; t.longitude_min, t.longitude_max, t.latitude_min, t.latitude_max = y0, y1, p0, p1; cob.rotation_euler = (math.pi / 2, 0, 0); H = round(W * (p1 - p0) / (y1 - y0))
else: cam.sensor_fit = "HORIZONTAL"; cam.angle = math.radians(float(A.get("fov", 86))); H = round(W * float(A.get("asp", .625)))
r.resolution_x, r.resolution_y = W, H; r.threads_mode = "FIXED"; r.threads = 2; r.film_transparent = True; sc.view_settings.view_transform = "Raw"; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
r.filepath = OUT + ".exr"; import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time() - t0, 1), "s", W, H)
im = bpy.data.images.load(r.filepath); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[::-1]; np.save(OUT + ".npy", a.astype(np.float16)); print(a[..., :3].max(), a[..., :3].mean())
