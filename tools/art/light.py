"""시간대별 빛을 렌더한다: 해 방향마다 부드러운 그림자, 저녁 측면광을 받은 모습, 밤의 창·횃불 빛.
./render.sh light.py [b2/farm_2 d2/tree_a w2/gate_1 ...]   — build2·decor2의 모델을 그대로 다시 세워 빛만 바꾼다.
결과(ART_OUT/li): <이름>.s0|s1|s2.png 그림자(새벽·낮·저녁), <이름>.e.png 저녁, <이름>.g.png 밤 불빛. 굽기는 light_sheet.py"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, build2, decor2
from kit import *
SUNS = ((-34, 60), (-58, 34), (150, 60))  # (방위, 천정에서 기운 각): 새벽은 왼쪽에서, 저녁은 오른쪽에서
PAD = 200  # 긴 그림자가 잘리지 않도록 넓힌 캔버스 여백(px)
LIT = []   # 이번 모델의 창·문·불 자리
def watch_(mod):
    for fn in ("opening", "doorway"):
        def wrap(f=getattr(mod, fn), kind=fn):
            def g(x, y, z, w, h, *a, **k): o = f(x, y, z, w, h, *a, **k); LIT.append((kind, o, w, h)); return o
            return g
        setattr(mod, fn, wrap())
for m in (build2, decor2): watch_(m)
DARK = {}
def model(nm):
    g, k = nm.split("/"); reset(); build2.IM.clear(); build2.CL.clear(); LIT.clear()
    if g == "b2":
        a, _, t = k.partition("_"); build2.empty(1) if a == "empty" else build2.ALL[a](int(t)); return (256, 216, 112, 152) if a == "castle" else (144, 144, 72, 106)
    if k in decor2.DECOR: decor2.DECOR[k](); w, h = decor2.SIZE.get(k, (56, 56)); return (w, h, *decor2.ORG.get(k, (w//2, round(h*.72))))
    decor2.piece(k); w, h = (128, 124) if k.startswith("gate") else (76, 96); return w, h, w//2, round(h*.72)
def render(path, scale, samples):
    sc = bpy.context.scene; sc.use_nodes = False; sc.render.use_persistent_data = True; sc.render.resolution_percentage = 100; sc.cycles.samples = samples; sc.render.filepath = path; k = scale/SS
    W, H = sc.render.resolution_x, sc.render.resolution_y; sc.render.resolution_x, sc.render.resolution_y = round(W*k), round(H*k); bpy.ops.render.render(write_still=True); sc.render.resolution_x, sc.render.resolution_y = W, H
def frame(w, h, ax, ay):
    for o in [o for o in bpy.data.objects if o.type in ("CAMERA", "LIGHT")]: bpy.data.objects.remove(o)
    stage(w, h, ax, ay)
    return next(o for o in bpy.data.objects if o.name.startswith("sun"))
def plane(mat=None):
    o = mesh([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)]); o.data.materials.append(mat) if mat else None; return o
def fire_mat(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s; return m
def lamp(p, watt, r=.12, col=(1, .56, .22)):
    l = bpy.data.lights.new("lamp", "POINT"); l.energy = watt; l.shadow_soft_size = r; l.color = col; o = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(o); o.location = p
def one(nm):
    p = os.path.join(OUT, "li", nm); os.makedirs(os.path.dirname(p), exist_ok=True); w, h, ax, ay = model(nm); body = [o for o in bpy.data.objects if o.type == "MESH"]
    # 저녁: 해가 오른쪽 낮은 곳에 있다
    sun = frame(w, h, ax, ay); sun.rotation_euler = (math.radians(58), 0, math.radians(150)); sun.data.energy = 3.9; render(p+".e.png", SS, 16)
    # 그림자: 본체는 카메라에서만 숨긴다
    sun = frame(w+2*PAD, h+PAD, ax+PAD, ay+PAD//2); sun.data.angle = math.radians(9); g = plane(); g.is_shadow_catcher = True
    for o in body: o.visible_camera = False
    for i, (rot, el) in enumerate(SUNS): sun.rotation_euler = (math.radians(el), 0, math.radians(rot)); render(f"{p}.s{i}.png", .5, 16)
    for o in body: o.visible_camera = True
    # 밤: 창과 불만 켜고 해와 하늘을 끈다
    bpy.context.view_layer.update(); fires = [o for o in body if o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("fire")]
    if not LIT and not fires: return print("SHOT", nm, flush=True)
    bpy.data.objects.remove(g); gm = bpy.data.materials.new("gr"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .12, .075, 1); gm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; plane(gm)
    win = fire_mat("litwin", (1, .50, .17), 1.5); fl = fire_mat("litfire", (1, .42, .10), 5)
    for kind, o, ww, hh in LIT:
        M = o.matrix_world
        if kind == "opening":
            for c in o.children:
                if c.type == "MESH" and c.data.materials and c.data.materials[0] and c.data.materials[0].name.startswith("dark"): c.data.materials[0] = win
            lamp(M @ Vector((0, -.32, hh*.45)), 1.6+6*ww*hh, .1)
        else: lamp(M @ Vector((0, -.5, hh+.25)), 9, .1)
    for o in fires: o.data.materials[0] = fl; bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; c = sum(bb, Vector())/8; lamp(c+Vector((0, 0, .22)), 26, .16, (1, .46, .15))
    bpy.data.objects.remove(next(o for o in bpy.data.objects if o.name.startswith("sun"))); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0; render(p+".g.png", 1, 40); print("SHOT", nm, flush=True)
def spots(names):
    """횃불·화로가 그림 어디에 있는지(원점 기준 px) 적어 둔다: 게임이 그 자리에서 불티를 날린다. 렌더하지 않는다."""
    import json; out = {}
    for nm in names:
        model(nm); bpy.context.view_layer.update(); fs = []
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("fire"): bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; c = sum(bb, Vector())/8; fs.append([round(12*(c.x+c.y)), round(6*(c.x-c.y)-PPU*math.cos(math.radians(EL))*c.z)])
        if fs: out[nm.split("/")[1]] = fs
    open(os.path.join(OUT, "li", "fires.json"), "w").write(json.dumps(out)); print("SHOT fires", len(out), flush=True)
if __name__ == "__main__":
    a = argv()
    if a[:1] == ["spots"]: spots([f"b2/{n}_{t}" for n in build2.ALL for t in (1, 2, 3)]+["d2/altar", "d2/campfire", "d2/lamp"]); sys.exit()
    names = a or [f"b2/{n}_{t}" for n in build2.ALL for t in (1, 2, 3)]+["b2/empty"]+[f"d2/{k}" for k in decor2.DECOR]+[f"w2/{k}_{t}" for t in range(4) for k in ("segx", "segy", "tower", "gate")]
    for nm in shard(names): one(nm)
