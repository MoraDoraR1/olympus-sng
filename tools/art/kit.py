"""올림포스 도시 에셋 공용 키트 — 재질·부품·조명·카메라.

모든 스프라이트는 같은 직교 카메라(방위 45도, 고도 30도 = 2:1 픽셀 등각)와 같은 태양으로 렌더한다.
x로 1유닛 = 화면 (+12, +6)px, y로 1유닛 = (+12, -6)px, 높이 1유닛 = 14.7px (원본 픽셀 기준).
건물 정면은 -y(화면 왼쪽 아래), 옆면은 +x(화면 오른쪽 아래).
렌더는 원본의 SS배로 뽑고 pixelize.py가 줄이면서 팔레트·외곽선을 입힌다.
"""
import bpy, math, os, random
from mathutils import Vector, Matrix, noise

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("ART_OUT", os.path.join(ROOT, "tools/art/out"))
EL, AZ = 30.0, 45.0
PPU = 12 * math.sqrt(2)  # 1유닛당 원본 픽셀
SS = 4
U = 1.0   # 모델 단위(괴물은 1 = 10cm로 짓는다: U = PPU/ppu 만큼 재질 크기를 키운다)
ZK = 1.0  # 깊이 패스 배율
M = {}
PAL = {
    # 이름: (색, 거칠기, 금속, 얼룩 세기, 얼룩 크기, AO 세기)
    "marble": ("#E9DFCD", .5, 0, .05, 3, .5), "marble2": ("#CDBEA5", .65, 0, .08, 3, .55),
    "stone": ("#B0A898", .85, 0, .15, 3, .55), "stoneD": ("#827B70", .9, 0, .16, 3, .55), "stoneL": ("#CFC6B4", .85, 0, .1, 3, .55),
    "roof": ("#D8683C", .6, 0, .15, 5, .5), "roofD": ("#AE4D2D", .7, 0, .12, 5, .5),
    "blue": ("#2F74B5", .45, 0, .09, 4, .5), "blueD": ("#215589", .5, 0, .08, 4, .5),
    "gold": ("#F5B92E", .26, .7, .03, 3, .3), "bronze": ("#B9763A", .35, .7, .06, 4, .4), "iron": ("#7D8791", .35, .7, .06, 4, .4),
    "plaster": ("#EED9B4", .8, 0, .06, 3, .55), "mud": ("#D9AE7C", .9, 0, .12, 3, .55),
    "wood": ("#9A6538", .75, 0, .16, 6, .55), "woodL": ("#C08D55", .75, 0, .14, 6, .5), "woodD": ("#65412A", .8, 0, .14, 6, .5), "door": ("#46301F", .7, 0, .08, 6, .4),
    "thatch": ("#DDB55C", .95, 0, .2, 9, .55), "thatchD": ("#B98F40", .95, 0, .2, 9, .55),
    "grass": ("#82B54C", .95, 0, .12, .5, .35), "grass2": ("#97C65A", .95, 0, .1, 1.2, .3), "grassD": ("#6BA043", .95, 0, .12, 1.0, .35),
    "path": ("#E5CB9B", .95, 0, .09, 2.5, .35), "dirt": ("#C89B66", .95, 0, .14, 2.5, .4), "soil": ("#94663F", .95, 0, .15, 4, .4), "sand": ("#EBD5A4", .95, 0, .07, 2, .3),
    "leaf": ("#5F9A41", .9, 0, .22, 4, .5), "olive": ("#93AE60", .9, 0, .2, 4, .5), "cypress": ("#3F7747", .9, 0, .2, 5, .5), "vine": ("#4C8A3E", .9, 0, .2, 6, .5),
    "wheat": ("#F0C250", .8, 0, .12, 6, .45), "hay": ("#E6B850", .9, 0, .18, 9, .5), "grape": ("#7A4B9A", .5, 0, .1, 5, .4), "lettuce": ("#7FBF4F", .85, 0, .15, 6, .5),
    "red": ("#C9413A", .7, 0, .06, 4, .45), "canvas": ("#F3E3C0", .85, 0, .05, 3, .5), "purple": ("#7C4FA8", .6, 0, .06, 4, .45),
    "clay": ("#CF7B4A", .6, 0, .1, 6, .5), "sack": ("#D8BE8C", .95, 0, .1, 8, .5), "rope": ("#CDAA6B", .95, 0, .1, 9, .4),
    "water": ("#4DB7CE", .08, 0, .05, 1.2, .1), "black": ("#2B2622", .6, 0, .05, 4, .3), "white": ("#FFFFFF", .5, 0, .0, 4, .3), "snow": ("#F6F8FB", .7, 0, .03, 2, .4),
}

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]

def mat(name, spec=None):
    if not isinstance(name, str): return name
    if name in M: return M[name]
    emit = 0
    if name == "win": spec, emit = ("#FFC65E", .5, 0, .0, 3, 0), .75
    if name == "fire": spec, emit = ("#FF8A24", .6, 0, .3, 5, 0), .42
    if name == "glow": spec, emit = ("#6FD0F5", .4, 0, .0, 3, 0), .5
    if spec is None: spec = PAL[name] if name in PAL else (name, .6, 0, .06, 4, .45)
    hexc, rough, metal, var, scale, ao = spec
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    col = lin(hexc)
    tc = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale/U; n.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Position"], n.inputs["Vector"])
    r = N.new("ShaderNodeMapRange")
    for k, v in (("From Min", .3), ("From Max", .7), ("To Min", 1 - var), ("To Max", 1 + var)): r.inputs[k].default_value = v
    L.new(n.outputs["Fac"], r.inputs["Value"]); fac = r.outputs[0]
    if ao:
        a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = .35*U; a.samples = 5
        ar = N.new("ShaderNodeMapRange"); ar.inputs["To Min"].default_value = 1 - ao; L.new(a.outputs["AO"], ar.inputs["Value"])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(fac, mu.inputs[0]); L.new(ar.outputs[0], mu.inputs[1]); fac = mu.outputs[0]
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = col; L.new(fac, vm.inputs["Scale"])
    L.new(vm.outputs[0], b.inputs["Base Color"])
    if emit: b.inputs["Emission Color"].default_value = col + [1]; b.inputs["Emission Strength"].default_value = emit
    M[name] = m; return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); random.seed(7)

# ---------- 기본 도형 ----------
def fin(o, m, bev=0, seg=2):
    o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = True
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = True
    else:
        e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(38)
    return o
def mesh(v, f):
    me = bpy.data.meshes.new("m"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(o); return o
def group(x=0, y=0, z=0, rz=0, s=1):
    e = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler[2] = rz; e.scale = (s, s, s); return e
class into:
    """with into(g): 안에서 만든 모든 물체를 g의 자식으로 붙인다."""
    def __init__(s, g): s.g = g
    def __enter__(s): s.before = set(bpy.data.objects); return s.g
    def __exit__(s, *a):
        for o in set(bpy.data.objects) - s.before:
            if o.parent is None: o.parent = s.g
def box(x, y, z, w, d, h, m, bev=.03, rz=0, taper=1):
    v = [(sx*w/2*(taper if sz else 1), sy*d/2*(taper if sz else 1), sz*h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
    o = mesh(v, [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]); o.location = (x, y, z); o.rotation_euler[2] = rz; return fin(o, m, min(bev, w/3, d/3, h/3))
def lathe(x, y, z, prof, m, n=24, bev=0):
    v = []; f = []
    for r, h in prof:
        for i in range(n): a = 2*math.pi*i/n; v.append((r*math.cos(a), r*math.sin(a), h))
    for k in range(len(prof)-1):
        for i in range(n): j = (i+1) % n; f.append((k*n+i, k*n+j, (k+1)*n+j, (k+1)*n+i))
    f += [tuple(range(n-1, -1, -1)), tuple(range((len(prof)-1)*n, len(prof)*n))]
    o = mesh(v, f); o.location = (x, y, z); return fin(o, m, bev)
def cyl(x, y, z, r, h, m, r2=None, n=22, bev=.02):
    r2 = r if r2 is None else r2
    return lathe(x, y, z, [(r, 0), (max(r2, .003), h)], m, n, bev if r2 > .02 else 0)
def dome(x, y, z, r, m, h=None, n=28):
    h = h or r; return lathe(x, y, z, [(max(.003, r*math.cos(t*math.pi/16)), h*math.sin(t*math.pi/16)) for t in range(9)], m, n)
def tube(p1, p2, r, m, r2=None, n=10):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; o = cyl(0, 0, 0, r, d.length, m, r2, n, 0); o.location = p1
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def ball(x, y, z, r, m, sq=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r); o = bpy.context.object; o.scale = sq; o.location = (x, y, z); o.rotation_euler = rot; o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = True
    return o
def blob(x, y, z, r, m, sq=(1, 1, 1), amp=.18, freq=1.6, sub=3, seed=0, flat=False):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; off = Vector((seed*7.1, seed*3.3, seed))
    for v in o.data.vertices: v.co *= 1 + amp*2*noise.noise(v.co*freq + off)
    o.scale = (r*sq[0], r*sq[1], r*sq[2]); o.location = (x, y, z); o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = not flat
    return o
def prism(pts, y0, y1, m, bev=.01):
    """xz 평면의 다각형 pts를 y0~y1로 밀어낸 기둥."""
    n = len(pts); v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    return fin(mesh(v, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))] + [(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]), m, bev)

# ---------- 건축 부품 ----------
def gable(x, y, z, w, d, h, m="roof", over=.14, pm="marble", rz=0, ridge=None, ribs=True, gold=False):
    """박공지붕. 용마루는 y축 방향(rz로 회전)."""
    g = group(x, y, z, rz); W, D = w/2+over, d/2+over
    with into(g):
        prism([(-W, 0), (W, 0), (0, h)], -D+.1, D-.1, pm)
        t = .075; L = math.hypot(W, h); nx, nz = h/L, W/L
        for s in (-1, 1):
            prism([(0, h), (s*(W+.03), -.03), (s*(W+.03+nx*t), -.03+nz*t), (0, h+t*1.25)], -D, D, m, .008)
            if ribs:
                k = max(4, round(2*D/.19))
                for i in range(k):
                    yy = -D+(i+.5)*2*D/k; tube((s*.02, yy, h+t*1.05), (s*(W+.03+nx*t), yy, -.03+nz*t), .052, m, n=8)
        rm = ridge or ("gold" if gold else {"roof": "roofD", "blue": "blueD", "thatch": "thatchD"}.get(m, m))
        tube((0, -D-.03, h+.09), (0, D+.03, h+.09), .085, rm, n=12)
        if gold:
            for yy in (-D, D): ball(0, yy, h+.2, .11, "gold")
            for sx in (-1, 1): ball(sx*W, -D+.02, .1, .08, "gold")
    return g
def hip(x, y, z, w, d, h, m="roof", over=.16, rz=0, top=0.0):
    g = group(x, y, z, rz); W, D = w/2+over, d/2+over
    with into(g):
        fin(mesh([(-W, -D, 0), (W, -D, 0), (W, D, 0), (-W, D, 0), (-W*top, -D*top, h), (W*top, -D*top, h), (W*top, D*top, h), (-W*top, D*top, h)] if top else [(-W, -D, 0), (W, -D, 0), (W, D, 0), (-W, D, 0), (0, 0, h)],
                 [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] if top else [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]), m, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): tube((sx*W, sy*D, .03), (sx*W*top, sy*D*top, h+.03), .06, {"roof": "roofD", "blue": "blueD", "thatch": "thatchD"}.get(m, m))
    return g
def cone(x, y, z, r, h, m="roof", n=24, ribs=True):
    cyl(x, y, z, r, h, m, .01, n)
    if ribs:
        for i in range(12): a = i*math.pi/6; tube((x+r*math.cos(a), y+r*math.sin(a), z+.02), (x, y, z+h), .035, m, .01, 6)
    return cyl(x, y, z-.05, r*1.02, .07, {"roof": "roofD", "blue": "blueD", "thatch": "thatchD"}.get(m, m), n=n)
def column(x, y, z, h, r=.1, m="marble", cap=None):
    box(x, y, z, r*2.7, r*2.7, h*.05, m, .01); N = 32; K = 5; v = []; f = []
    for k in range(K+1):
        t = k/K; rr = r*(1-.16*t*t)
        for i in range(N): a = 2*math.pi*i/N; q = rr*(1 if i % 2 else .88); v.append((q*math.cos(a), q*math.sin(a), t*h*.83))
    for k in range(K):
        for i in range(N): j = (i+1) % N; f.append((k*N+i, k*N+j, (k+1)*N+j, (k+1)*N+i))
    o = mesh(v, f); o.location = (x, y, z+h*.05); fin(o, m); c = cap or m
    lathe(x, y, z+h*.88, [(r*.85, 0), (r*1.35, h*.05), (r*1.35, h*.06)], c, 16); box(x, y, z+h*.94, r*2.9, r*2.9, h*.06, c, .01)
def crenels_round(x, y, z, r, m, k=9, s=.18, h=.2):
    for i in range(k): a = i*2*math.pi/k+.2; box(x+r*math.cos(a), y+r*math.sin(a), z, s*.75, s, h, m, .02, a)
def crenels_box(x, y, z, w, d, m, s=.2, h=.2, step=.42):
    for axis, L, off in ((0, w, d), (1, d, w)):
        k = max(2, round(L/step)); 
        for i in range(k+1) if axis == 0 else range(1, k):
            t = -L/2+i*L/k
            for sg in (-1, 1):
                px, py = (t, sg*off/2) if axis == 0 else (sg*off/2, t); box(x+px, y+py, z, s, s, h, m, .02)
def window(x, y, z, w=.22, h=.3, face="-y", frame="woodD", lit="win"):
    if face == "-y": box(x, y, z-.03, w+.1, .06, h+.08, frame, .01); box(x, y-.03, z, w, .04, h, lit, .008)
    else: box(x, y, z-.03, .06, w+.1, h+.08, frame, .01); box(x+.03, y, z, .04, w, h, lit, .008)
def door(x, y, z, w=.42, h=.68, face="-y", frame="woodD", m="door", arch=False):
    if face == "-y":
        box(x, y, z, w+.14, .08, h+.08, frame, .015); box(x, y-.04, z, w, .05, h, m, .01); ball(x+w*.28, y-.08, z+h*.5, .025, "gold")
        if arch: cyl(x, y+.02, z+h-.02, w/2+.07, .06, frame).rotation_euler = (math.pi/2, 0, 0); cyl(x, y-.03, z+h-.03, w/2, .04, m).rotation_euler = (math.pi/2, 0, 0)
    else:
        box(x, y, z, .08, w+.14, h+.08, frame, .015); box(x+.04, y, z, .05, w, h, m, .01)
def stairs(x, y, z, w, n, rise, run, m="marble2"):
    """y가 커질수록 올라가는 계단."""
    for i in range(n): box(x, y+i*run, z, w, run*1.05, rise*(i+1), m, .012)
def flag(x, y, z, h=.9, m="blue", w=.44):
    cyl(x, y, z, .025, h, "gold", n=8, bev=0); ball(x, y, z+h, .045, "gold"); n = 10; v = []; f = []
    for i in range(n+1): t = i/n; yy = .06*math.sin(t*6); v += [(x+t*w, y+yy, z+h-.05-.02*t), (x+t*w, y+yy, z+h-.36+.05*t)]
    for i in range(n): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    o = fin(mesh(v, f), m); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .018
def banner(x, y, z, w, h, m="blue", face="-y", emblem="gold"):
    """벽에 거는 세로 깃발."""
    if face == "-y":
        tube((x-w*.6, y-.05, z+h), (x+w*.6, y-.05, z+h), .025, "gold"); prism([(x-w/2, z+h), (x-w/2, z+.12), (x, z), (x+w/2, z+.12), (x+w/2, z+h)], y-.06, y-.03, m, .004); c = cyl(x, y-.05, z+h*.55, w*.26, .03, emblem, n=18); c.rotation_euler = (math.pi/2, 0, 0)
    else:
        g = group(x, y, z, math.pi/2)
        with into(g): banner(0, 0, 0, w, h, m, "-y", emblem)
def shield(x, y, z, r=.2, m="red", face="-y", c="gold"):
    g = group(x, y, z, 0 if face == "-y" else math.pi/2)
    with into(g):
        for rr, mm, d in ((r, c, .05), (r*.84, m, .07), (r*.3, c, .1)): cyl(0, 0, 0, rr, d, mm, n=26, bev=.015).rotation_euler = (math.pi/2, 0, 0)
def amphora(x, y, z=0, s=1, m="clay"):
    lathe(x, y, z, [(.05*s, 0), (.13*s, .12*s), (.16*s, .26*s), (.12*s, .38*s), (.06*s, .44*s), (.06*s, .5*s), (.085*s, .53*s)], m, 18)
def barrel(x, y, z=0, r=.19, h=.42, side=None):
    g = group(x, y, z)
    with into(g):
        lathe(0, 0, 0, [(r*.82, 0), (r, h*.3), (r, h*.7), (r*.82, h)], "wood", 20)
        for t in (.18, .82): cyl(0, 0, h*t-.02, r*.96, .045, "iron", n=20, bev=0)
    if side is not None: g.rotation_euler = (math.pi/2, 0, side); g.location.z += r
def crate(x, y, z=0, s=.36, rz=0, m="woodL"):
    g = group(x, y, z, rz)
    with into(g):
        box(0, 0, 0, s, s, s, m, .015)
        for sx in (-1, 1):
            for sy in (-1, 1): box(sx*s*.46, sy*s*.46, 0, s*.14, s*.14, s*1.03, "wood", .008)
        for zz in (0, s*.88): box(0, -s*.49, zz, s, .035, s*.14, "wood", .005); box(s*.49, 0, zz, .035, s, s*.14, "wood", .005)
def sack(x, y, z=0, s=1, seed=0): blob(x, y, z+.13*s, .17*s, "sack", (1, .9, 1), .1, 1.5, 2, seed); cyl(x, y, z+.25*s, .05*s, .09*s, "sack", .08*s, 10, 0)
def cypress(x, y, z=0, h=1.5, seed=0): cyl(x, y, z, .055, .22, "woodD", n=8); blob(x, y, z+h*.55, h*.5, "cypress", (.29, .29, 1.05), .14, 2.4, 3, seed)
def olive(x, y, z=0, s=1, seed=0, m="olive"):
    tube((x, y, z), (x+.04*s, y, z+.5*s), .08*s, "wood", .05*s, 8)
    for i in range(6): a = i*1.257+seed; k = .22*s*(i > 0); blob(x+k*math.cos(a), y+k*math.sin(a), z+(.62+.1*(i % 3)+.16*(i == 0))*s, .26*s, m, (1, 1, .88), .16, 2, 3, seed+i)
def rock(x, y, z, r, seed=0, m="stone"): return blob(x, y, z, r, m, (1.1, .95, .8), .28, 1.1, 2, seed, True)
def tuft(x, y, z=0, s=1, seed=0):
    r = random.Random(seed)
    for i in range(5): a = r.uniform(0, 6.3); tube((x, y, z), (x+.09*s*math.cos(a), y+.09*s*math.sin(a), z+r.uniform(.1, .18)*s), .018*s, "grass2", .003, 5)
def flower(x, y, z=0, m="white", s=1): tube((x, y, z), (x, y, z+.12*s), .008*s, "leaf", n=5); ball(x, y, z+.13*s, .035*s, m, (1, 1, .6))
def brazier(x, y, z=0, s=1, m="bronze"):
    cyl(x, y, z, .11*s, .05*s, m); cyl(x, y, z, .035*s, .5*s, m); lathe(x, y, z+.48*s, [(.05*s, 0), (.17*s, .12*s), (.17*s, .14*s)], m, 18); lathe(x, y, z+.6*s, [(.13*s, 0), (.15*s, .08*s), (.08*s, .24*s), (.005, .44*s)], "fire", 12); ball(x+.05*s, y-.09*s, z+.7*s, .085*s, "win")
def grapes(x, y, z, s=1):
    for i in range(9): r = random.Random(i); ball(x+r.uniform(-.05, .05)*s, y+r.uniform(-.05, .05)*s, z-.02*i*s, .035*s, "grape")
def star(x, y, z, r, m="gold"):
    pts = [(r*(1 if i % 2 == 0 else .45)*math.sin(i*math.pi/5), r*(1 if i % 2 == 0 else .45)*math.cos(i*math.pi/5)) for i in range(10)]
    o = prism(pts, -.05, .05, m); o.location = (x, y, z); o.rotation_euler[2] = math.radians(45); return o

# ---------- 장면 ----------
def stage(w, h, ax=None, ay=None, samples=16, target=(0, 0, 0), sun=3.5, sky=.85, el=EL, az=AZ, elong=34, sunrot=-58, ppu=PPU):
    """w,h: 원본 픽셀 캔버스. (ax, ay): 월드 원점이 놓일 픽셀 위치."""
    samples = int(os.environ.get("DRAFT", samples)); ax = w/2 if ax is None else ax; ay = h*.72 if ay is None else ay; big = max(w, h)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles
    c.samples = samples; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.use_adaptive_sampling = False
    sc.render.resolution_x = w*SS; sc.render.resolution_y = h*SS; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.66, .80, 1, 1); bg.inputs[1].default_value = sky
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(2); l.color = (1, .92, .80); lo = bpy.data.objects.new("sun", l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(elong), 0, math.radians(sunrot))
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = big/ppu; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    e, a = math.radians(el), math.radians(az-90); d = Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e))); co.location = Vector(target)+d*60; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.clip_end = 200
    cam.shift_x = (w/2-ax)/big; cam.shift_y = (ay-h/2)/big
def shot(name, shadow=True, shelong=None):
    """본체(name.png), 면 방향(name.n.png), 깊이(name.z.png), 그림자(name.sh.png)를 렌더한다."""
    sc = bpy.context.scene; p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True); vl = sc.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = True
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); rl = nt.nodes.new("CompositorNodeRLayers"); cp = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], cp.inputs["Image"])
    fo = nt.nodes.new("CompositorNodeOutputFile"); fo.base_path = os.path.dirname(p); fo.format.file_format = "PNG"; fo.format.color_depth = "16"; fo.format.color_mode = "RGB"; fo.format.color_management = "OVERRIDE"; fo.format.view_settings.view_transform = "Raw"
    b = os.path.basename(p); fo.file_slots.clear(); fo.file_slots.new(b+".n."); fo.file_slots.new(b+".z.")
    sep = nt.nodes.new("CompositorNodeSeparateXYZ"); com = nt.nodes.new("CompositorNodeCombineXYZ"); nt.links.new(rl.outputs["Normal"], sep.inputs[0])
    for i in range(3): m = nt.nodes.new("CompositorNodeMath"); m.operation = "MULTIPLY_ADD"; m.inputs[1].default_value = .5; m.inputs[2].default_value = .5; nt.links.new(sep.outputs[i], m.inputs[0]); nt.links.new(m.outputs[0], com.inputs[i])
    nt.links.new(com.outputs[0], fo.inputs[0]); mr = nt.nodes.new("CompositorNodeMapRange"); mr.use_clamp = True
    for i, v in ((1, 60-20*ZK), (2, 60+20*ZK), (3, 0), (4, 1)): mr.inputs[i].default_value = v
    nt.links.new(rl.outputs["Depth"], mr.inputs[0]); nt.links.new(mr.outputs[0], fo.inputs[1])
    sc.render.filepath = p+".png"; bpy.ops.render.render(write_still=True); f = f"{sc.frame_current:04d}.png"
    for k in "nz": os.replace(f"{p}.{k}.{f}", f"{p}.{k}.png")
    sc.use_nodes = False
    if shadow:
        o = mesh([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)]); o.is_shadow_catcher = True
        if shelong is not None:  # 키 큰 물체는 그림자를 발밑으로 모은다
            for l in [x for x in bpy.data.objects if x.type == "LIGHT"]:
                if l.name.startswith("sun"): l.rotation_euler[0] = math.radians(shelong)
                else: l.hide_render = True
        sc.render.resolution_x //= SS; sc.render.resolution_y //= SS; sc.cycles.samples = 24; sc.render.filepath = p+".sh.png"; bpy.ops.render.render(write_still=True)
    print("SHOT", name, flush=True)
def shard(names):
    """SHARD=i/n 이면 n등분한 i번째 몫만 처리(병렬 렌더용)."""
    i, n = map(int, os.environ.get("SHARD", "0/1").split("/")); return names[i::n]
def argv():
    import sys; return sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
