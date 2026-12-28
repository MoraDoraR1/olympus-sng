"""괴물 19종. MakeHuman·Poly Haven·OpenGameArt의 CC0 모델을 재료로 조립한다(출처는 CREDITS.md).
기준(사용자 확정): 자연스러운 인체 비율, 차분한 색, 살짝 뭉개진 질감. 얼굴·장신구를 또렷하게 과장하지 않는다.
MH_DATA, MH_PACKS, PH, OGA 환경변수로 재료 폴더를 넘긴다. 결과는 out/monsters/<이름>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from creature import *
MALE = SK+"young_caucasian_male/young_lightskinned_male_diffuse.png"
def ph(name, m=None, pos=(0, 0, 0), s=10., rot=(0, 0, 0), cut=None):
    """Poly Haven 머리 조형. cut(정점)→남길지."""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{PH}/{name}/{name}.gltf"); o = next(o for o in set(bpy.data.objects)-a if o.type == "MESH"); mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix()
    if cut:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not cut(v.co)], context="VERTS"); bm.to_mesh(o.data); bm.free()
    if m: paint(o, m)
    o.matrix_world = Matrix.Translation(pos) @ Euler_(rot) @ Matrix.Scale(s, 4); return o
from mathutils import Euler
def Euler_(r): return Euler([math.radians(x) for x in r]).to_matrix().to_4x4()
def hero_body(**kw):
    x = {"arms/*-upperarm-shoulder-muscle-incr": 1, "arms/*-upperarm-muscle-incr": .8, "arms/*-lowerarm-muscle-incr": .9, "torso/torso-muscle-pectoral-incr": .8, "torso/torso-muscle-dorsi-incr": 1, "torso/torso-vshape-incr": .7, "legs/*-upperleg-muscle-incr": .7, "legs/*-lowerleg-muscle-incr": .7}; x.update(kw.pop("extra", {})); d = dict(muscle=1, bulk=1.6, weight=.6, prop=.7, height=.7); d.update(kw); return Body(extra=x, **d)
LEG = {}; DROOP = [0.]*7  # 쓰러지는 동작(fall.py)이 채우는 값: 네발짐승 뼈의 추가 회전, 히드라 머리마다 처진 정도. 비어 있으면 서 있는 그림 그대로다
def minotaur():
    begin(); b = hero_body(bulk=1.8, weight=.66, extra={"torso/torso-scale-horiz-incr": .6}); [b.size(f"wrist.{s}", 1.12) for s in "LR"]
    b.turn("spine03", x=6).turn("spine01", x=6, z=8)
    for s, sg in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (sg*.36, -.42, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (sg*.05, .5, -1), f"foot.{s}").aim(f"foot.{s}", (sg*.05, -.45, -1))
    b.aim("upperarm01.R", (-1, -.15, -.55), "lowerarm01.R").aim("lowerarm01.R", (-.5, -1, .3), "wrist.R").grip("R"); AX = Vector((-.22, -.12, 1)); b.align("R", AX); b.aim("upperarm01.L", (1, .1, -.6), "lowerarm01.L").aim("lowerarm01.L", (.35, -1, -.3), "wrist.L").grip("L", 38, 15)
    nz = b.J["neck02"][0][2]; o = b.build(skin("#A5633C", MALE, cav=1.2, var=.08), keep=lambda c, d: c[2] < nz+.1 and not d.startswith(("foot", "toe")))
    H = b.pos("head"); hd = ph("bull_head", skin("#8A4B2C", PH+"/bull_head/textures/bull_head_diff_1k.jpg", cav=.5, nor=PH+"/bull_head/textures/bull_head_nor_gl_1k.jpg", nk=1.3, lum=.7), s=1, cut=lambda c: c.z > .15 and not (abs(c.x) > .062 and c.z > .372 and c.y < .06)); K = 18.5
    MW = Matrix.Translation(H+Vector((0, .2, .1))) @ Euler_((-6, 0, 14)) @ Matrix.Scale(K, 4) @ Matrix.Translation((0, -.03, -.255)); hd.matrix_world = MW; hp = lambda x, y, z: MW @ Vector((x, y, z))
    for sg in (-1, 1):  # 뿔을 크게 덧씌우고 눈을 밝힌다
        horn_([hp(sg*.062, .014, .374), hp(sg*.09, .012, .38), hp(sg*.135, .0, .392), hp(sg*.17, -.02, .435), hp(sg*.165, -.05, .52)], .62, "#C9A67C"); limb([hp(sg*.045, .014, .37), hp(sg*.072, .013, .376)], [.84, .72], "#4E2917", 3, 16, spl=False); ball(*hp(sg*.0525, -.052, .323), .17, glow("#E8862E", 1.4)); limb([hp(sg*.035, -.066, .335), hp(sg*.052, -.06, .342), hp(sg*.068, -.035, .338)], [.1, .2, .1], "#4A2615", 8, 8)
    fcol = ["#4A2615", "#6B3820", "#8A4C2B"]; NK = b.pos("neck01")
    def mane(p, n): p = Vector(p); return max(0, 1.2-(p-NK-Vector((0, .8, .2))).length/3.4) if p.z > NK.z-2.6 and (p.y > NK.y-.9 or p.z > NK.z+.2) else 0
    fur([o], fcol, 1500, 1.5, .2, (0, .5, -1), .3, mane, seed=2); hz = b.pos("lowerleg01.L").z; fur([o], fcol, 2600, .95, .16, (0, .25, -1), .22, lambda p, n: np.clip((hz+1.9-p[2])/1.6, 0, 1) if p[2] < hz+1.9 else 0, seed=3)
    for s in "LR":
        t = b.pos(f"foot.{s}", 1)
        for k in (-1, 1): lathe(t.x+k*.42, t.y-.1, t.z-.9, [(.7, 0), (.66, .3), (.46, 1.1), (.3, 1.3)], "#2F2420", 14)
        fur([lathe(t.x, t.y, t.z-.1, [(.6, 0), (.8, .8), (.75, 1.6)], "#5A2F1B", 14)], fcol, 130, 1.0, .22, (0, 0, -1), .3, seed=6)
    R = b.ring(b.J["pelvis.L"][0][2]+1.3, .5, out=.02); belt(R, "#5B3420", .95, .2); cy = sum(q.y for q in R)/len(R); fr = sorted([p for p in R if p.y < cy], key=lambda p: p.x); drape([p+Vector((0, -.12, -.2)) for p in fr if abs(p.x-fr[len(fr)//2].x) < 1.4], 4.4, "#9E2F2A", .12, 2, .18, "gold"); bk = sorted([p for p in R if p.y > cy], key=lambda p: p.x); drape([p+Vector((0, .1, -.2)) for p in bk if abs(p.x) < 1.7], 4, "#8C2723", .15, 3, .18, "gold", seed=2)
    for s in "LR": b.band("lowerarm", s, .4, .93, .15, "bronze", .12)
    u = b.pos("upperarm01.L"); ud = (b.pos("lowerarm01.L")-u).normalized(); b.shell(lambda c, d: d.startswith(("shoulder", "upperarm", "clavicle", "spine01", "spine02")) and d.endswith((".L", "1", "2")) and c[0] > .8, .3, "bronze", .2, smooth=3, cuts=[(u+ud*1.7, ud), (u-Vector((.9, 0, 0)), (-1, 0, .25)), (u-Vector((0, 0, 1.3)), (.2, 0, -1))])
    for i in range(3): horn_([u+Vector((.1+.55*i, -.1, .75-.3*i)), u+Vector((.35+.75*i, -.15, 1.9-.55*i))], .26, "iron")
    p, a = b.hand("R")
    with into(frame(p-AX.normalized()*1.4, AX, (1, .45, 0))): labrys(15.5, 1.2)
    nr = lathe(0, 0, 0, [(.36, -.08), (.46, 0), (.36, .08), (.28, 0)], "gold", 20); nr.matrix_world = Matrix.Translation(hp(0, -.118, .205)) @ Euler_((90, 0, 14))
    finish("monsters/minotaur", 176, 152, 84, 112, 26)
def centaur():  # 사용자가 고른 첫 시안 그대로(고치지 말 것)
    begin(4.4); D = os.environ["OGA"]
    with bpy.data.libraries.load(D+"/rhorse/riggedHorse.blend") as (a, c): c.objects = ["Armature", "Plane", "BezierCurve.005"]
    arm, ho, tail = c.objects; [bpy.context.collection.objects.link(o) for o in c.objects]; k = 1.42; bn = arm.pose.bones
    def pb(n, x=0, y=0, z=0): q = bn[n]; x, y, z = (i+j for i, j in zip((x, y, z), LEG.get(n, (0, 0, 0)))); q.rotation_mode = "QUATERNION"; w = Matrix.Rotation(math.radians(x), 3, "X") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(z), 3, "Z"); r = q.bone.matrix_local.to_3x3(); q.rotation_quaternion = (r.inverted() @ w @ r).to_quaternion()
    for q in bn: q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (1, 0, 0, 0); q.location = (0, 0, 0)
    pb("Bone_R", -48); pb("Bone_R.001", 78); pb("Bone_R.002", 20); pb("Bone_L", 8); pb("Bone_L.003", -10); pb("Bone_L.004", 6); pb("Bone_R.003", 14); pb("Bone.003", 0, 0, 0)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ho.evaluated_get(dg)); mw = ho.matrix_world.copy(); W = {g.index: g.name for g in ho.vertex_groups}; neck = {v.index for v in ho.data.vertices if sum(g.weight for g in v.groups if W[g.group] in ("Bone.001", "Bone.002", "Bone.001_L", "Bone.001_R")) > .72}
    h2 = bpy.data.objects.new("horse", me); bpy.context.collection.objects.link(h2); me.transform(Matrix.Scale(k, 4) @ mw); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in neck], context="VERTS"); bm.to_mesh(me); bm.free()
    t2 = tail.data.copy(); t2.transform(Matrix.Scale(k, 4) @ tail.matrix_world); to = bpy.data.objects.new("tail", t2); bpy.context.collection.objects.link(to); [bpy.data.objects.remove(o) for o in (arm, ho, tail)]
    for q in me.polygons: q.use_smooth = True
    x = h2.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = 1; coat = skin("#7B4527", cav=1.1, var=.1, scale=3); paint(h2, coat); paint(to, "#2E1B14"); zs = [v.co.z for v in me.vertices]; ys = [v.co.y for v in me.vertices] if not LEG else [-11.7126, 7.18]; print("horse", min(ys), max(ys), min(zs), max(zs))
    fc = ["#1F120D", "#2E1B14", "#452A1D"]; fur([to], fc, 900, 1.6, .2, (0, .3, -1), .2, seed=8)
    b = Body(muscle=1, bulk=1.35, weight=.5, prop=.9, height=.6, extra={"arms/*-upperarm-shoulder-muscle-incr": .6, "torso/torso-muscle-pectoral-incr": .6, "torso/torso-vshape-incr": .6}); b.turn("spine02", z=10).turn("neck01", z=10).turn("head", z=12)
    b.aim("upperarm01.R", (-1, -.55, .02), "lowerarm01.R").aim("lowerarm01.R", (-.62, -1, .12), "wrist.R").grip("R", 60); b.aim("upperarm01.L", (.95, .35, -.05), "lowerarm01.L").aim("lowerarm01.L", (-1, -.62, .28), "wrist.L").grip("L", 55)
    pz = b.J["pelvis.L"][0][2]; o = b.build(skin("#C98A5E", MALE, cav=1.2), keep=lambda c, d: c[2] > pz-.9 and not d.startswith(("upperleg", "lowerleg")) or (d.startswith("upperarm") or c[2] > pz+2)); 
    finish_pos = Vector((0, min(ys)*1.0, max(zs)*.86)); g0 = [q for q in bpy.data.objects if q in (o,)]; off = Vector((-.1, min(ys)+1.35, max(zs)-1.4))-b.pos("spine05"); o.location = off
    bpy.context.view_layer.update(); T_ = lambda v: v+off
    head = b.pos("head"); hc = ["#2A1710", "#43261A", "#5E3825"]
    fur([o], hc, 900, 1.35, .17, (0, .7, -1), .32, lambda p, n: 1 if (p[2] > head.z+off.z+1.15 or (p[1] > head.y+off.y+.15 and p[2] > head.z+off.z-.2)) and Vector(p-np.array(T_(head))).length < 2.6 else 0, seed=11); chin = T_(b.pos("jaw", 1)); fur([o], hc, 420, .9, .13, (0, -.15, -1), .3, lambda p, n: 1 if Vector(p-np.array(chin)).length < .75 and p[2] < chin.z+.25 else 0, seed=12)
    fur([h2], ["#5E331D", "#7B4527", "#93562F"], 900, 1.0, .16, (0, .5, -1), .3, lambda p, n: 1 if Vector(p-np.array(T_(b.pos("spine05")))).length < 2.6 and p[2] < T_(b.pos("spine05")).z+1 else 0, seed=13)
    R = [T_(p) for p in b.ring(pz+1.2, .5, out=.16)]; belt(R, "#6B3F26", .7, .2, disc=True)
    for i in range(0, len(R)): p = R[i]; q = R[(i+1) % len(R)]; c = sum(R, Vector())/len(R); drape([p+Vector((0, 0, -.2)), (p+q)/2+Vector((0, 0, -.2)), q.lerp(p, .15)+Vector((0, 0, -.2))], 2.3, "#8E3A2B" if i % 2 else "#A5512F", .35, .01, 0, "gold", 4, c)
    p, a = b.hand("R"); p = T_(p); lh = T_(b.hand("L")[0]); tp, bt = p+Vector((-.2, .2, 5.2)), p+Vector((.2, .9, -5.2)); f = (p-lh).normalized(); limb([tp+f*-1.5, tp.lerp(p, .45)+f*.55, p, bt.lerp(p, .45)+f*.55, bt+f*-1.5], [.1, .26, .22, .26, .1], "#8A4E2A", 40, 10); [cyl(p.x, p.y, p.z-.5, .3, 1, "gold", n=12)]; sr = lh+Vector((0, 0, .1))
    for e in (tp+f*-1.4, bt+f*-1.4): limb([e, sr], [.05, .05], "#F4E8CC", 2, 6, spl=False)
    limb([sr-f*.6, p+f*2.6], [.08, .08], "wood", 2, 8, spl=False); horn_([p+f*2.4, p+f*3.7], .24, "iron"); [limb([sr-f*.5, sr+f*.7], [.3, .02], "#E9E1D0", 2, 4, flat=.15, spl=False)]
    b.shell(lambda c, d: d.startswith("lowerarm") and c[2] > -50 and abs(c[0]) > abs(b.J["lowerarm01.L"][0][0])+.6 and abs(c[0]) < abs(b.J["wrist.L"][0][0])-.1, .1, "bronze", .1).location = off
    q0 = T_(b.pos("spine02"))+Vector((.6, 1.5, 1.2)); 
    with into(frame(q0, (.35, .3, 1))):
        lathe(0, 0, -2.4, [(.55, 0), (.72, .3), (.78, 4.6), (.85, 4.8)], "#7C4A2E", 16); cyl(0, 0, 1.6, .84, .4, "gold", n=16)
        for i in range(6): an = i*1.05; limb([(math.cos(an)*.4, math.sin(an)*.4, 1), (math.cos(an)*.45, math.sin(an)*.45, 3.4)], [.06, .06], "wood", 2, 6, spl=False); limb([(math.cos(an)*.45, math.sin(an)*.45, 2.7), (math.cos(an)*.48, math.sin(an)*.48, 3.7)], [.26, .2], "#D8443A" if i % 2 else "#F0E6D2", 2, 4, flat=.2, spl=False)
    finish("monsters/centaur", 176, 152, 84, 112, 14, 4.0, shelong=None)
def cerberus():  # 사용자가 고른 첫 시안 그대로(고치지 말 것)
    begin(4.6); D = os.environ["OGA"]
    with bpy.data.libraries.load(D+"/wolf/wolf.blend") as (a, c): c.objects = ["Armature", "Wolf"]
    arm, wo = c.objects; [bpy.context.collection.objects.link(o) for o in c.objects]; k = 4.3; bn = arm.pose.bones; arm.data.pose_position = "POSE"
    def pb(n, x=0, y=0, z=0): q = bn[n]; x, y, z = (i+j for i, j in zip((x, y, z), LEG.get(n, (0, 0, 0)))); w = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X"); r = q.bone.matrix_local.to_3x3(); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (r.inverted() @ w @ r).to_quaternion()
    coat = skin("#3B3236", cav=.9, var=.12, scale=3, belly=("#5B4A48", 2, -.2, -.7)); objs = []; heads = []
    def pose(yaw, pitch, jaw, x, only, s=1., roll=0):
        for q in bn: q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (1, 0, 0, 0); q.location = (0, 0, 0)
        pb("FrontShoulder_L", -10); pb("FrontLeg1_L", 6); pb("FrontShoulder_R", 16); pb("FrontLeg1_R", -14); pb("BackLeg1_L", -14); pb("BackLeg2_L", 10); pb("BackLeg1_R", 14); pb("Tail1", 58); pb("Tail2", 22); pb("Tail3", 14)
        for n in ("Neck1", "Neck2", "Neck3"): pb(n, pitch/3, 0, yaw/3)
        pb("Head", 14, roll, yaw*.25); pb("Jaw1", jaw); bpy.context.view_layer.update(); 
        for m in wo.modifiers: m.show_viewport = m.show_render = True
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(wo.evaluated_get(dg)); me.transform(wo.matrix_world); o = bpy.data.objects.new("wolf", me); bpy.context.collection.objects.link(o)
        if only:
            ev = bpy.data.meshes.new_from_object(wo.evaluated_get(dg)); W = {g.index: g.name for g in wo.vertex_groups}; bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; keep = {i for i, n in W.items() if n.startswith(("Neck", "Head", "Jaw", "Bone.001"))}; bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for i, w in v[dl].items() if i in keep) < .5], context="VERTS"); bm.to_mesh(me); bm.free()
        piv = Vector((0, -.4, 3.1)); me.transform(Matrix.Scale(k, 4) @ Matrix.Translation(piv+Vector((x, 0, 0))) @ Matrix.Scale(s, 4) @ Matrix.Translation(-piv)); [setattr(q, "use_smooth", True) for q in me.polygons]; sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 2; paint(o, coat); objs.append(o)
        hb = bn["Head"]; f = lambda v: (Matrix.Scale(k, 4) @ Matrix.Translation(piv+Vector((x, 0, 0))) @ Matrix.Scale(s, 4) @ Matrix.Translation(-piv) @ arm.matrix_world) @ v; heads.append((f(hb.head), f(hb.tail), f(bn["Jaw2"].head), f(bn["Jaw2"].tail), (hb.matrix.to_3x3() @ hb.bone.matrix_local.to_3x3().inverted()), s)); return o
    pose(0, -8, 34, 0, False, 1.0); pose(48, 2, 26, .3, True, .95, 6); pose(-48, 6, 30, -.3, True, .95, -6)
    for (h, t, j0, j1, r, s) in heads:
        A = lambda x, y, z: h+r @ Vector((x, y, z))*k*s  # 머리 기준 좌표(정면 -y)
        L_ = (t-h).length
        print("head", h, t, j0, j1)
    [bpy.data.objects.remove(o) for o in (arm, wo)]; globals()["CH"] = heads
    fc = ["#1E181C", "#2F272B", "#463A3D", "#5E4C4A"]
    def fl(p, n): return Vector((0, 1, -.45)) if p.y > -4 else Vector((p.x*.03, .7, -.9))
    fur(objs, fc, 5200, 1.05, .15, fl, .25, lambda p, n: (1.55 if (p[1] < -1 and p[2] > 9) else 1.35 if n[2] > .75 else .8 if p[2] > 5 else .45) if not any((Vector(p)-(h*.35+t*.65)).length < 2.1*s for h, t, *_, s in heads) else .25, seed=21)
    finish("monsters/cerberus", 224, 184, 100, 130, 22, 4.6, shelong=None)
def gorgon():
    begin(); b = Body(sex="female", muscle=.7, weight=.45, prop=.95, height=.6, extra={"torso/torso-vshape-incr": .3}); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.08) for s in "LR"]; b.turn("spine04", x=-4).turn("spine02", z=8, x=4).turn("neck01", x=8).turn("head", z=6, x=4)
    b.aim("upperarm01.R", (-1, -.3, -.45), "lowerarm01.R").aim("lowerarm01.R", (-.55, -1, .35), "wrist.R").grip("R", 60); AX = Vector((-.12, -.05, 1)); b.align("R", AX); b.aim("upperarm01.L", (.95, -.1, -.6), "lowerarm01.L").aim("lowerarm01.L", (.8, -1, .45), "wrist.L").grip("L", 28, 5)
    pz = b.J["pelvis.L"][0][2]; o = b.build(skin("#9DB37A", FEM, cav=1.1), keep=lambda c, d: d.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) or c[2] > pz-.6)
    sc = scales("#5E8A3C", "#3C6130", "#D9C98A", .62, band=5.2); w = b.pos("spine05"); c0 = Vector((w.x, w.y+.1, pz)); T = [c0+Vector(q) for q in ((0, .1, 1.6), (0, 0, .2), (0, .3, -2.4), (.3, 1.6, -5.0), (1.8, 3.5, -6.6), (4.6, 3.2, -7.2), (6.2, .2, -7.3), (4.2, -3.2, -7.3), (0, -4.2, -7.3), (-3.8, -2.6, -7.4), (-5.4, .8, -7.5), (-4.6, 3.6, -7.5), (-7.0, 5.4, -7.4), (-9.4, 4.4, -6.2), (-10.0, 3.4, -4.6))]
    limb(T, [1.5, 1.85, 2.05, 2.15, 2.1, 2.0, 1.85, 1.7, 1.5, 1.3, 1.15, .95, .7, .38, .08], sc, 170, 22, up=(0, 1, .01))
    R = b.ring(pz+1.15, .5, out=.2); belt(R, "gold", .6, .2, "#D8443A")
    for i in range(0, 28, 2): p = R[i]; c_ = sum(R, Vector())/28; o_ = (p-c_); o_.z = 0; o_.normalize(); limb([p+o_*.25, p+o_*.5+Vector((0, 0, -.9)), p+o_*.42+Vector((0, 0, -1.7))], [.42, .4, .06], "gold" if i % 4 else "#5E3B6E", 6, 8, flat=.35, up=o_)
    zb = b.J["breast.L"][0][2]; b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder")) and abs(c[0]) < 2.0, .1, "gold", .12, smooth=1, cuts=[(b.pos("breast.L")*.5+b.pos("breast.R")*.5+Vector((0, 0, .75)), (0, .15, 1)), (b.pos("breast.L")*.5+b.pos("breast.R")*.5+Vector((0, 0, -1.0)), (0, 0, -1))]); nk = b.pos("neck01")
    b.shell(lambda c, d: d.startswith(("neck", "clavicle", "spine01", "shoulder")) and (Vector((c[0], c[1], c[2]))-Vector(b.J["neck01"][0])).length < 2.2, .1, "gold", .12, smooth=2, cuts=[(nk+Vector((0, 0, .3)), (0, -.35, 1)), (nk+Vector((0, 0, -.55)), (0, .5, -1)), (nk+Vector((1.5, 0, 0)), (1, 0, 0)), (nk-Vector((1.5, 0, 0)), (-1, 0, 0))])
    for s in "LR":
        b.band("lowerarm", s, .55, .95, .12, "gold"); b.band("upperarm", s, .62, .78, .12, "gold")
    J = local(b, "head"); hc = J(0, .0, 1.0); up, bk, sd = (J(0, 0, 1)-J(0, 0, 0)).normalized(), (J(0, 1, 0)-J(0, 0, 0)).normalized(), (J(1, 0, 0)-J(0, 0, 0)).normalized(); rg = random.Random(4); sm = [skin(c, cav=.3, var=.1) for c in ("#4E7B34", "#6A9A40", "#38602C")]
    N_ = 15
    for i in range(N_):  # 머리를 부채처럼 감싸는 뱀
        a = -1.9+3.8*i/(N_-1); lay = i % 3; d = (sd*math.sin(a)+up*math.cos(a)*.95+bk*(.35-.3*lay)).normalized(); L = (2.2, 3.1, 1.6)[lay]+rg.uniform(-.2, .3); t_ = sd*math.cos(a)-up*math.sin(a); s1 = 1 if i % 2 else -1; p0 = hc+d*1.0; p1 = p0+d*L*.4+t_*s1*.6; p2 = p0+d*L*.75-t_*s1*.35-bk*.2; fw = (d*.45-bk*.9+t_*s1*.25).normalized(); p3 = p0+d*L+fw*.55
        m_ = sm[i % 3]; limb([hc+d*.4, p0, p1, p2, p3], [.38, .38, .35, .3, .24], m_, 26, 10); snakehead(p3, fw, up=up, s=.58, m=m_, jaw=26, tongue=i % 2 == 0, fang=False)
    fur([o], ["#38602C", "#4E7B34", "#6A9A40"], 420, .7, .24, bk, .2, scalp(b, 1.12, .25, -.3), seed=5)
    for s in "LR": e = b.pos(f"eye.{s}"); ball(*(e-bk*.22), .17, glow("#FFE45C", 1.8))
    p, a = b.hand("R")
    with into(frame(p+AX*.6, AX, (1, .5, 0))): spear(17, "bronze", "wood")
    finish("monsters/gorgon", 176, 152, 84, 112, 26)
FEM = SK+"young_caucasian_female/young_lightskinned_female_diffuse.png"
# ---------- 공용: 머리카락·눈·날개·네발짐승 ----------
def head_axes(b):
    J = local(b, "head"); o = J(0, 0, 0); return J(0, 0, 1.0), (J(0, 0, 1)-o).normalized(), (J(0, 1, 0)-o).normalized(), (J(1, 0, 0)-o).normalized()
def eyes(b, c="#2A1B17", r=.15, k=None):
    bk = head_axes(b)[2]
    for s in "LR": e = b.pos(f"eye.{s}"); ball(*(e-bk*.2), r, glow(c, k) if k else c)
def locks(b, cols, L=3., n=30, spread=2.25, r=.32, wave=.25, seed=1, sc=1., out=0.):
    """정수리에서 어깨 뒤로 흘러내리는 머리 다발. spread: 뒤를 0으로 본 좌우 각도."""
    hc, up, bk, sd = head_axes(b); rg = random.Random(seed); ms = [mat_fur(c) for c in cols]
    for i in range(n):
        a = -spread+2*spread*i/(n-1); h = bk*math.cos(a)+sd*math.sin(a); j = rg.uniform(-.12, .12); l = L*(1-.25*abs(a)/spread)*rg.uniform(.85, 1.12); w = lambda q: (sd*math.sin(q*2.2+i)*wave)
        P_ = [hc+(up*1.12+h*.1)*sc, hc+(up*.85+h*.82)*sc, hc+(h*1.22+up*(.1+j))*sc, hc+(h*1.32-up*.8)*sc+w(1), hc+h*(1.4+out)*sc-up*.9*sc+Vector((0, .15, -l*.5))+w(2), hc+h*(1.35+out*1.6)*sc-up*.9*sc+Vector((0, .3, -l))+w(3)]
        limb(P_, [r*.8, r, r*1.05, r, r*.75, .05], ms[rg.randrange(len(ms))], 22, 8, flat=.7, up=h)
def wing(pts, d0, d1, L0, L1, cols, n=15, r=.62, cov=(.62, .4), th=.13, arm="#7A5A3C", ar=.5, curl=.12):
    """깃털 날개. pts: 어깨→끝의 뼈대, d0/d1: 안쪽/바깥쪽 깃의 방향, cols: 줄마다 색 목록(긴 깃→덮깃)."""
    d0, d1 = Vector(d0).normalized(), Vector(d1).normalized(); C = spline(pts, 60); ax = (C[-1]-C[0]).normalized(); nr = ax.cross(d0.lerp(d1, .5)).normalized(); rg = random.Random(3)
    for row, (k, off) in enumerate([(1., 0.)]+[(c, .16*(i+1)) for i, c in enumerate(cov)]):
        m_ = n if row == 0 else n+4*row
        for sd in ((0,) if row == 0 else (-1, 1)):
            for i in range(m_):
                t = i/(m_-1); p = C[min(60, int(t*60))]; d = d0.lerp(d1, t**1.3).normalized(); l = (L0+(L1-L0)*t)*k*rg.uniform(.94, 1.05)*(1-.25*max(0, t-.85)/.15); c = cols[min(row, len(cols)-1)]; c = c[(i+row) % len(c)]; o_ = nr*(off*sd+(.04 if i % 2 else -.04)); w = r*(1.05 if row else 1)
                limb([p+o_, p+o_+d*l*.45, p+o_+d*l-nr*curl*l*.3], [w*.55, w*.95, w, w*.85, w*.2], mat_fur(c), 9, 8, flat=th, up=nr)
    limb(pts, [ar, ar*.85, ar*.6, ar*.2], mat_fur(arm), 24, 12)
def beast(k, pose, drop=("Neck", "Head", "Jaw", "Tail"), m=None):
    """OpenGameArt 늑대(CC0)의 몸통을 자세를 잡아 굽는다. 반환: 물체, 뼈 위치 함수."""
    with bpy.data.libraries.load(os.environ["OGA"]+"/wolf/wolf.blend") as (a, c): c.objects = ["Armature", "Wolf"]
    arm, wo = c.objects; [bpy.context.collection.objects.link(o) for o in c.objects]; bn = arm.pose.bones; arm.data.pose_position = "POSE"
    for q in bn: q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (1, 0, 0, 0); q.location = (0, 0, 0)
    for n, (x, y, z) in pose.items(): q = bn[n]; w = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X"); r = q.bone.matrix_local.to_3x3(); q.rotation_quaternion = (r.inverted() @ w @ r).to_quaternion()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(wo.evaluated_get(dg)); me.transform(Matrix.Scale(k, 4) @ wo.matrix_world); W = {g.index: g.name for g in wo.vertex_groups}
    if drop:
        bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; kp = {i for i, n in W.items() if n.startswith(drop)}; bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for i, w in v[dl].items() if i in kp) > .55], context="VERTS"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("beast", me); bpy.context.collection.objects.link(o); [setattr(q, "use_smooth", True) for q in me.polygons]; sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 2
    if m: paint(o, m)
    J = {q.name: (Matrix.Scale(k, 4) @ arm.matrix_world @ q.head, Matrix.Scale(k, 4) @ arm.matrix_world @ q.tail) for q in bn}; [bpy.data.objects.remove(x) for x in (arm, wo)]; return o, J
def goat_legs(b, side=("L", "R"), st=((.36, -.42), (-.36, -.42))):
    for s, (x, y) in zip(side, st): sg = 1 if s == "L" else -1; b.aim(f"upperleg01.{s}", (x, y, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (sg*.05, .5, -1), f"foot.{s}").aim(f"foot.{s}", (sg*.05, -.45, -1))
def hoof(b, s, col="#2F2420", leg="#5A2F1B", fc=("#4A2615", "#6B3820", "#8A4C2B"), k=1.):
    t = b.pos(f"foot.{s}", 1)
    for q in (-1, 1): lathe(t.x+q*.34*k, t.y-.1, t.z-.8, [(.56*k, 0), (.53*k, .3), (.38*k, 1.0), (.25*k, 1.2)], col, 14)
    fur([lathe(t.x, t.y, t.z-.1, [(.5*k, 0), (.66*k, .8), (.62*k, 1.6)], leg, 14)], list(fc), 110, .9, .2, (0, 0, -1), .3, seed=6)
def reach(b, s, target): e = b.pos(f"lowerarm01.{s}"); return b.aim(f"lowerarm01.{s}", tuple((Vector(target)-e).normalized()), f"wrist.{s}")
def hips(b, dz=1.2, out=.12): return b.ring(b.J["pelvis.L"][0][2]+dz, .5, out=out)
def skirt(R, L, m, hem="gold", keep=lambda p, c: True, dz=-.2, flare=.2, folds=9, amp=.12, seed=0):
    c = sum(R, Vector())/len(R); K = len(R); a = sorted(range(K), key=lambda i: math.atan2(R[i].x-c.x, -(R[i].y-c.y))); pts = [R[i]+Vector((0, 0, dz)) for i in a if keep(R[i], c)]; return drape(pts+([pts[0]] if len(pts) == K else []), L, m, flare, folds, amp, hem, 10, c, seed=seed)
# ---------- 필드 몬스터 ----------
def satyr():  # 염소 다리 사내, 솔방울 지팡이와 팬파이프
    begin(4.9); b = Body(muscle=.85, bulk=1.15, weight=.45, prop=.7, height=.45, age="young", extra={"torso/torso-vshape-incr": .3}); b.size("head", 1.12); b.turn("spine03", x=5).turn("spine01", z=6).turn("neck01", x=6).turn("head", x=4, z=10); goat_legs(b, st=((.5, -.5), (-.3, -.3)))
    b.aim("upperarm01.R", (-1, -.3, -.45), "lowerarm01.R").aim("lowerarm01.R", (-.5, -.9, .5), "wrist.R").grip("R", 58); AX = Vector((-.12, -.1, 1)).normalized(); b.align("R", AX)
    b.aim("upperarm01.L", (.7, -.35, -.85), "lowerarm01.L"); mo = b.pos("spine01")+Vector((.75, -2.7, .1)); reach(b, "L", mo+Vector((.5, .2, -.5))).grip("L", 48)
    o = b.build(skin("#BD8259", MALE, cav=1.15), keep=lambda c, d: not d.startswith(("foot", "toe"))); eyes(b); fc = ["#3E2517", "#5B3822", "#7A4F31"]; hz = b.J["pelvis.L"][0][2]+.55
    fur([o], fc, 4200, .85, .15, (0, .25, -1), .25, lambda p, n: np.clip((hz-p[2])/.8, .35, 1)*(.6 if p[2] < hz-5 else 1) if p[2] < hz and abs(p[0]) < 3.3 else 0, seed=3); [hoof(b, s, leg="#5B3822", fc=fc) for s in "LR"]
    hc, up, bk, sd = head_axes(b); fur([o], ["#33200F", "#4C3119", "#6A4726"], 700, .85, .2, bk*1+up*-.4, .5, scalp(b, 1.35, .1, -.4), seed=5); ch = b.pos("jaw", 1); fur([o], ["#33200F", "#4C3119", "#6A4726"], 260, .95, .15, (0, -.25, -1), .3, lambda p, n: 1 if (Vector(p)-ch-Vector((0, .2, .1))).length < .85 and p[2] < ch.z+.45 else 0, seed=6)
    for g in (-1, 1):
        horn_([hc+sd*g*.5+up*1.0-bk*.45, hc+sd*g*.7+up*1.9-bk*.35, hc+sd*g*1.05+up*2.4+bk*.6, hc+sd*g*1.45+up*1.95+bk*1.35, hc+sd*g*1.6+up*1.3+bk*1.3], .36, "#B59B74", .05); limb([hc+sd*g*1.0+up*.1, hc+sd*g*1.7+up*.25+bk*.1, hc+sd*g*2.35+up*.1+bk*.2], [.22, .4, .05], "#A9704A", 10, 10, flat=.4, up=bk)
    for i in range(7): x = -.78+.26*i; q = mo+Vector((x, -.05, 0)); limb([q+Vector((0, 0, .25)), q+Vector((0, -.1, -1.15-.16*i))], [.15, .15], "#C9A25E" if i % 2 else "#B58B49", 2, 10, spl=False)
    for z in (-.25, -.75): limb([mo+Vector((-1.0, -.2, z)), mo+Vector((.98, -.2, z))], [.12, .12], "#7C3B26", 2, 8, spl=False)
    p, a = b.hand("R"); limb([p-AX*7.5, p+AX*8], [.2, .18], "#7C5632", 4, 10, spl=False); q = p+AX*8; limb([q-AX*.3, q+AX*.5, q+AX*1.5, q+AX*2.6], [.4, .85, .75, .1], "#8A5F36", 16, 12, ripple=.08)
    for i in range(9): an = i*2.4; h = Vector((math.cos(an), math.sin(an), 0)); limb([q+AX*(-.2-.22*i), q+AX*(.1-.22*i)+h*.6, q+AX*(-.1-.22*i)+h*1.05], [.1, .34, .03], "#5F7D3A" if i % 2 else "#4F6E31", 6, 6, flat=.3, up=AX)
    R = hips(b, 1.5); belt(R, "#6B4A2B", .4, .12, None)
    for i in range(0, len(R), 2): p = R[i]; ball(p.x*1.05, p.y*1.05, p.z-.15, .3, "#5F7D3A" if i % 4 else "#6E3B5A", (1, .7, 1.1))
    for i in range(16): a = i*.393; h = sd*math.cos(a)+bk*math.sin(a); limb([hc+h*1.1+up*.55, hc+h*1.4+up*.95], [.22, .03], "#6C8B40" if i % 2 else "#4F6E31", 5, 6, flat=.4, up=up)
    tl = Vector((0, max(p.y for p in R), R[0].z-1.2)); fur([limb([tl, tl+Vector((0, .7, .3)), tl+Vector((0, 1.3, 1.0))], [.3, .3, .1], "#5B3822", 10, 8)], fc, 160, .8, .2, (0, 1, .4), .3, seed=8)
    finish("monsters/satyr", 176, 152, 84, 112, 24, 4.9)
def harpy():  # 날개 팔과 맹금 다리
    begin(); b = Body(sex="female", muscle=.6, weight=.42, prop=.9, height=.5); b.size("head", 1.14); b.turn("spine03", x=14).turn("spine01", x=6).turn("neck01", x=-10).turn("head", x=-4, z=8)
    for s, sg in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (sg*.3, -.7, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (sg*.05, .55, -1), f"foot.{s}"); b.aim(f"upperarm01.{s}", (sg, .15, .25), f"lowerarm01.{s}")
    zk = b.pos("lowerleg01.L").z; o = b.build(skin("#C79A7B", FEM, cav=1.0), keep=lambda c, d: not d.startswith(("foot", "toe", "lowerleg", "lowerarm", "wrist", "finger", "metacarpal"))); eyes(b, "#3A2418"); cb = ["#4B3A46", "#665062", "#82697A"]; cl = ["#A58B86", "#C2A99B"]
    bz = b.pos("breast.L").z; hc, up, bk, sd = head_axes(b)
    fur([o], cb, 3600, 1.0, .27, (0, .35, -1), .16, lambda p, n: 0 if (p[2] > bz+.75 and abs(p[0]) < 1.5 and p[1] < b.pos("neck01").y) or (Vector(p)-hc).length < 1.9 else .75 if p[2] > bz-.6 else 1.05, seed=4)
    for s, sg in (("L", 1), ("R", -1)):
        p = b.pos(f"upperarm01.{s}"); wing([p+Vector((sg*.3, .1, .1)), p+Vector((sg*3.0, .7, 2.6)), p+Vector((sg*6.0, 1.0, 5.4)), p+Vector((sg*9.4, 1.6, 6.2))], (sg*.12, .3, -1), (sg*1, .35, .25), 5.6, 6.4, [["#4B3A46", "#5B4657"], ["#7A6072", "#6A5264"], ["#B09690", "#9A7F80"]], 16, .62, arm="#8D7079", ar=.62)
        k = b.pos(f"lowerleg01.{s}"); f = k+Vector((sg*.05, 1.5, -2.6)); g_ = f+Vector((sg*.05, -.9, -2.7)); limb([k+Vector((0, .1, .5)), k.lerp(f, .5)+Vector((0, .1, 0)), f], [.95, .75, .4], mat_fur("#665062"), 14, 12); limb([f, g_], [.32, .27], "#B98B3E", 6, 10)
        for dx, dy in ((-.8, -1.25), (0, -1.6), (.8, -1.25), (0, 1.0)): e = g_+Vector((dx, dy, -.1)); limb([g_, g_.lerp(e, .55)+Vector((0, 0, .32)), e], [.27, .25, .2], "#B98B3E", 8, 8); horn_([e+Vector((0, 0, .02)), e+Vector((dx*.22, dy*.22, .02)), e+Vector((dx*.4, dy*.36, -.35))], .17, "#2E2624")
    tl = Vector((0, max(p.y for p in hips(b)), b.J["pelvis.L"][0][2]+.6))+Vector((0, .2, 0)); [limb([tl, tl+Vector((x*1.4, 2.4, -1.4)), tl+Vector((x*2.8, 5.0, -2.2))], [.3, .6, .65, .15], mat_fur(cb[i % 2]), 10, 8, flat=.16, up=(0, .5, 1)) for i, x in enumerate(np.linspace(-1, 1, 7))]
    locks(b, ["#3A2018", "#573024", "#784835"], 3.0, 32, seed=3, wave=.35, out=.25)
    nk = b.pos("neck01"); belt([nk+Vector((math.cos(a)*1.0, math.sin(a)*.95-.1, -.15-.25*math.sin(-a))) for a in np.linspace(0, 2*math.pi, 24, endpoint=False)], "gold", .4, .14, "#8E2F3B", disc=True)
    finish("monsters/harpy", 176, 152, 84, 112, 22)
def cyclops():  # 외눈 거인, 통나무 몽둥이
    begin(5.0); b = hero_body(bulk=1.45, weight=.95, prop=.45, height=.8, extra={"torso/torso-scale-horiz-incr": .8, "stomach/stomach-tone-decr": .6}); b.size("head", 1.2); [b.size(f"wrist.{s}", 1.2) for s in "LR"]; b.turn("spine03", x=8).turn("spine01", x=4, z=6).turn("neck01", x=-4).turn("head", x=-10, z=8)
    for s, sg in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (sg*.3, -.12, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (sg*.08, .1, -1), f"foot.{s}")
    b.aim("upperarm01.R", (-1, -.1, -.75), "lowerarm01.R").aim("lowerarm01.R", (-.5, -1, -.05), "wrist.R").grip("R", 58); AX = Vector((-.42, -.1, 1)).normalized(); b.align("R", AX); b.aim("upperarm01.L", (.9, -.1, -.8), "lowerarm01.L").aim("lowerarm01.L", (.25, -1, -.45), "wrist.L").grip("L", 34, 10)
    sk = skin("#A98468", MALE, cav=1.35, var=.1, spots=("#94705A", .9, .58)); o = b.build(sk); hc, up, bk, sd = head_axes(b); e = (b.pos("eye.L")+b.pos("eye.R"))/2
    c0 = e-bk*.02+up*.12; q = ball(*c0, 1, sk, (.98, .62, .72)); ball(*(c0-bk*.36), .58, "#EFE4CC"); ball(*(c0-bk*.8), .27, "#7A3B1E"); ball(*(c0-bk*1.0), .14, "black"); limb([c0-sd*.85-bk*.2+up*.42, c0-bk*.66+up*.66, c0+sd*.85-bk*.2+up*.3], [.12, .26, .12], "#5E3E2C", 12, 8); limb([c0-sd*.7-bk*.25-up*.3, c0-bk*.55-up*.46, c0+sd*.7-bk*.25-up*.3], [.1, .16, .1], sk, 12, 8)
    fc = ["#3A251A", "#543827", "#735140"]; fur([o], fc, 700, 1.0, .22, bk*1-up*.6, .4, scalp(b, 1.5, .55, -.5), seed=2); ch = b.pos("jaw", 1); fur([o], fc, 460, 1.2, .2, (0, -.15, -1), .3, lambda p, n: 1 if (Vector(p)-ch-Vector((0, .5, .1))).length < 1.2 and p[2] < ch.z+.35 else 0, seed=4); nz = b.pos("breast.L"); fur([o], fc, 190, .45, .1, (0, -.1, -1), .3, lambda p, n: 1 if n[1] < -.4 and (Vector(p)-Vector((0, nz.y, nz.z))).length < 2.3 else 0, seed=5)
    R = hips(b, 1.4, .1); skirt(R, lambda t: 4.2+.6*math.sin(t*31), "#6E4B30", None, flare=.18, folds=7, amp=.2); hd = skirt(R, 3.4, "#8A6242", None, dz=.0, flare=.22, folds=5, amp=.15, seed=3); fur([hd], ["#54361F", "#76502F", "#9A7146"], 1500, .9, .2, (0, 0, -1), .25, seed=9); belt(R, "#3F2A1C", .7, .22, "bronze", disc=True)
    p0 = b.pos("shoulder01.R")+Vector((0, 0, .5)); limb([b.pos("shoulder01.L")+Vector((.4, -.2, .9)), b.pos("spine02")+Vector((.4, -2.35, .2)), Vector((-1.6, min(q.y for q in R)+.2, R[0].z+.6))], [.42, .45, .42], "#5E3E28", 26, 8, flat=.3, up=(0, -1, .3))
    for s in "LR": b.band("lowerarm", s, .55, .95, .16, "#5A3A24", .16); b.band("lowerleg", s, .35, .9, .14, "#6E4B30", .14)
    p, a = b.hand("R"); q0 = p-AX*2.2; club = limb([q0, p, p+AX*3.5, p+AX*7, p+AX*10.2, p+AX*11.2], [.42, .45, .75, 1.25, 1.45, .9], skin("#6B4A30", cav=1.2, var=.2, scale=8), 40, 14, ripple=.07); rg = random.Random(6)
    for i in range(12): z = rg.uniform(5.2, 10.4); an = rg.uniform(0, 6.28); x_ = AX.orthogonal().normalized(); d = x_*math.cos(an)+AX.cross(x_)*math.sin(an); horn_([p+AX*z+d*.9, p+AX*z+d*2.0], .32, "#8C8078")
    for z in (4.6, 8.4): m_ = lathe(0, 0, 0, [(1.05+.12*(z > 5)*2, -.25), (1.22+.12*(z > 5)*2, -.2), (1.22+.12*(z > 5)*2, .2), (1.05+.12*(z > 5)*2, .25)], "#5B5A60", 20); m_.matrix_world = Matrix.Translation(p+AX*z) @ AX.to_track_quat("Z", "Y").to_matrix().to_4x4()
    finish("monsters/cyclops", 176, 152, 84, 112, 26, 5.0)
def griffin():  # 사자 몸, 독수리 머리와 날개
    begin(4.4); k = 4.0; P0 = {"FrontShoulder_L": (-6, 0, 0), "FrontLeg1_L": (4, 0, 0), "FrontShoulder_R": (30, 0, 0), "FrontLeg1_R": (-48, 0, 0), "BackLeg1_L": (-12, 0, 0), "BackLeg2_L": (8, 0, 0), "BackLeg1_R": (12, 0, 0)}
    o, J = beast(k, P0, m=skin("#A97C46", cav=1.0, var=.12, scale=3, belly=("#C9A673", 2, -.2, -.7))); fl = lambda p, n: Vector((0, 1, -.45)); fur([o], ["#80592F", "#A07440", "#BE9257"], 3600, .5, .12, fl, .18, seed=2)
    n0 = J["Neck1"][0]; nb = n0+Vector((0, .5, -.4)); top = n0+Vector((0, -3.6, 5.2)); hc = top+Vector((0, -.5, .5)); wh = ["#B8A58A", "#D6C6A8", "#EADFC6"]; br = ["#8A6A45", "#A5845A", "#C7AA7C"]
    nk = limb([nb+Vector((0, 3.4, -3.0)), nb+Vector((0, .6, -1.9)), nb+Vector((0, -1.3, 1.0)), nb+Vector((0, -3.0, 3.6)), top+Vector((0, .2, .1))], [1.6, 2.7, 2.4, 1.75, 1.45], "#B79A6E", 34, 18); hd = limb([hc+Vector((0, 1.7, .1)), hc+Vector((0, .4, .35)), hc+Vector((0, -1.0, .1)), hc+Vector((0, -2.0, -.2))], [.7, 1.5, 1.3, .6], "#D6C6A8", 24, 18)
    f2 = lambda p, n: Vector((0, .9, -.75)); fur([nk], br, 1500, 1.15, .3, f2, .22, lambda p, n: 1 if p[2] < hc.z-2.6 else 0, seed=3); fur([nk, hd], wh, 1300, .95, .27, f2, .2, lambda p, n: 0 if p[1] < hc.y-1.3 else 1 if p[2] > hc.z-3.2 else 0, seed=4)
    bm = "#C08C2E"; limb([hc+Vector((0, -1.3, .15)), hc+Vector((0, -2.5, .25)), hc+Vector((0, -3.5, -.35)), hc+Vector((0, -3.75, -1.35))], [.85, .72, .42, .06], bm, 24, 14, flat=1.1); limb([hc+Vector((0, -1.3, -.5)), hc+Vector((0, -2.4, -.75)), hc+Vector((0, -3.0, -1.0))], [.55, .42, .1], "#9C6F24", 14, 12, flat=.6)
    for g in (-1, 1):
        ball(*(hc+Vector((g*.95, -1.05, .45))), .26, "#E2A83A"); ball(*(hc+Vector((g*1.12, -1.2, .45))), .14, "black"); limb([hc+Vector((g*.95, -1.75, .75)), hc+Vector((g*1.2, -1.0, .85)), hc+Vector((g*1.15, -.1, .75))], [.1, .24, .08], mat_fur("#A5845A"), 10, 8); limb([hc+Vector((g*.8, .3, 1.2)), hc+Vector((g*1.15, 1.0, 2.2)), hc+Vector((g*1.3, 1.7, 2.9))], [.3, .42, .05], mat_fur("#8A6A45"), 10, 8, flat=.4)
        s = J["FrontShoulder_L" if g > 0 else "FrontShoulder_R"][0]; p = Vector((g*1.5, n0.y+2.2, n0.z+.6)); wing([p, p+Vector((g*1.8, .6, 3.4)), p+Vector((g*3.0, 3.0, 6.0)), p+Vector((g*3.8, 6.6, 7.4))], (g*.15, 1, -.7), (g*.25, 1, .12), 5.0, 6.4, [["#7A5A38", "#8E6C45"], ["#A5845A", "#94744C"], ["#D6C6A8", "#C4AF8A"]], 16, .7, arm="#C4AF8A", ar=.75)
        t = J["FrontToe_L" if g > 0 else "FrontToe_R"][0]
        for dx, dy in ((-.7, -1.1), (0, -1.45), (.7, -1.1)): e = t+Vector((dx, dy, -.15)); limb([t+Vector((0, 0, .1)), t.lerp(e, .55)+Vector((0, 0, .35)), e], [.42, .32, .24], bm, 8, 8); horn_([e, e+Vector((dx*.25, dy*.25, .05)), e+Vector((dx*.4, dy*.42, -.35))], .19, "#2E2624")
    t0 = J["Tail1"][0]; T = [t0+Vector((0, -.3, 0)), t0+Vector((0, 2.0, -.6)), t0+Vector((.3, 4.0, -1.8)), t0+Vector((.6, 6.0, -1.0)), t0+Vector((.6, 6.8, 1.2))]; limb(T, [.55, .4, .32, .3, .25], mat_fur("#A07440"), 40, 10); fur([ball(*T[-1], .6, "#5E3E22")], ["#4A2F19", "#5E3E22", "#7A5530"], 240, 1.6, .24, (0, .5, .8), .5, bend=0, seed=5)
    finish("monsters/griffin", 176, 152, 80, 114, 4, 4.3)
def karkinos():  # 등껍질에 따개비가 앉은 큰 게
    begin(4.4)
    with bpy.data.libraries.load(os.environ["OGA"]+"/crab/crab/crab.blend") as (a, c): c.objects = ["rig crab", "crab"]
    arm, cr = c.objects; [bpy.context.collection.objects.link(o) for o in c.objects]; bn = arm.pose.bones
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(cr.evaluated_get(dg)); K = Matrix.Scale(7.4, 4) @ cr.matrix_world; me.transform(K); W = {g.index for g in cr.vertex_groups if "arm" in g.name}; bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for q, w in v[dl].items() if q in W) > .5], context="VERTS"); bm.to_mesh(me); bm.free(); E = [Matrix.Scale(7.4, 4) @ arm.matrix_world @ bn[n].tail for n in ("left eye", "right eye")]; bd = Matrix.Scale(7.4, 4) @ arm.matrix_world @ bn["body"].head; print("crab", E, bd)
    o = bpy.data.objects.new("crab", me); bpy.context.collection.objects.link(o); [setattr(q, "use_smooth", True) for q in me.polygons]; x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = 2; sh = skin("#7E3B2B", cav=1.3, var=.16, scale=4, rough=.55, belly=("#C09A72", 2, -.1, -.6), spots=("#5E2C24", 1.3, .56)); paint(o, sh); [bpy.data.objects.remove(q) for q in (arm, cr)]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); rg = random.Random(5)
    for i in range(70):
        a, r = rg.uniform(0, 6.28), rg.uniform(0, 1)**.5; hit, loc, nr, _ = o.ray_cast(Vector((bd.x+math.cos(a)*r*5.4, math.sin(a)*r*3.6-1.0, 30)), Vector((0, 0, -1)))
        if not hit or nr.z < .35: continue
        if i % 3: horn_([loc-nr*.1, loc+nr*rg.uniform(.5, 1.0)], rg.uniform(.25, .42), "#C08A66")
        else: s = rg.uniform(.3, .55); m_ = lathe(0, 0, 0, [(s, -.1), (s*.75, s*.7), (s*.45, s*.85), (s*.35, s*.6)], "#C9BFA8", 10); m_.matrix_world = Matrix.Translation(loc) @ nr.to_track_quat("Z", "Y").to_matrix().to_4x4()
    v = np.array([q.co for q in me.vertices]); fy = v[:, 1].min(); zc = float(v[abs(v[:, 0]) < 3][:, 2].mean()); tip = "#D8B58C"
    for g, up_ in ((-1, 5.6), (1, 4.4)):  # 큰 집게: 오른쪽은 치켜들고 왼쪽은 앞으로
        a0 = Vector((g*4.4, fy+2.2, zc)); a1 = a0+Vector((g*2.2, -1.8, up_*.4)); a2 = a1+Vector((g*-.5, -1.7, up_*.6)); limb([a0, a0.lerp(a1, .55)+Vector((0, 0, .5)), a1], [.8, 1.05, .85], sh, 16, 14); ball(*a1, .95, sh); d = (a2-a1).normalized(); sd = Vector((g, 0, 0)); u_ = d.cross(sd).normalized()*(1 if d.cross(sd).z > 0 else -1); limb([a1, a1.lerp(a2, .5), a2+d*.8, a2+d*2.0], [.75, 1.25, 1.85, 1.3], sh, 20, 16, flat=.72, up=u_); w = sd
        limb([a2+d*.9+w*.7, a2+d*3.0+w*1.7, a2+d*5.2+w*1.2, a2+d*6.6-w*.1], [1.25, 1.1, .7, .06], sh, 22, 14, flat=.75, up=u_); limb([a2+d*.9-w*.8, a2+d*2.8-w*1.7, a2+d*4.6-w*1.7, a2+d*6.0-w*.8], [.95, .8, .5, .05], sh, 22, 14, flat=.75, up=u_)
        for t in (2.4, 3.3, 4.2, 5.0): horn_([a2+d*t+w*.75, a2+d*t-w*.05], .26, tip); horn_([a2+d*t-w*1.25, a2+d*t-w*.55], .22, tip)
        for t in (.2, 1.3, 2.4): horn_([a2+d*t+w*1.5, a2+d*(t+.2)+w*2.5], .3, "#C08A66")
        e = Vector((g*1.3, fy+.9, zc+1.0)); limb([e, e+Vector((g*.35, -.5, 1.9))], [.28, .22], sh, 5, 10); ball(*(e+Vector((g*.38, -.55, 2.2))), .42, "#2A1B17")
    finish("monsters/karkinos", 176, 152, 84, 106, 32, 4.9)
def lamia():  # 긴 머리의 뱀 여인, 발톱 손
    begin(); b = Body(sex="female", muscle=.55, weight=.42, prop=.95, height=.6, extra={"torso/torso-vshape-incr": .2}); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.15) for s in "LR"]; b.turn("spine04", x=-6).turn("spine02", z=-8, x=10).turn("neck01", x=-4).turn("head", z=6, x=4)
    b.aim("upperarm01.R", (-1, -.55, .15), "lowerarm01.R").aim("lowerarm01.R", (-.45, -1, .75), "wrist.R").grip("R", 32, 5); b.aim("upperarm01.L", (.9, -.5, -.55), "lowerarm01.L").aim("lowerarm01.L", (.55, -1, .1), "wrist.L").grip("L", 32, 5)
    pz = b.J["pelvis.L"][0][2]; sk = skin("#C6A598", FEM, cav=1.05); o = b.build(sk, keep=lambda c, d: d.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) or c[2] > pz-.6); eyes(b, "#C9962E", .16, 1.0); sc = scales("#6B4668", "#4A3050", "#C2A58A", .62, band=4.2); w = b.pos("spine05"); c0 = Vector((w.x, w.y+.1, pz))
    T = [c0+Vector(q) for q in ((0, .1, 1.6), (0, 0, .2), (0, .5, -2.2), (-.4, 2.2, -4.6), (-2.6, 4.2, -6.6), (-5.6, 3.6, -7.3), (-6.6, .2, -7.4), (-4.0, -3.0, -7.4), (.6, -3.4, -7.4), (4.6, -2.0, -7.4), (6.8, 1.4, -7.3), (7.4, 4.6, -5.6), (8.0, 5.4, -2.6), (9.2, 4.6, -.4), (10.2, 3.6, .2))]
    limb(T, [1.5, 1.85, 2.05, 2.1, 2.0, 1.85, 1.75, 1.6, 1.45, 1.25, 1.05, .85, .6, .35, .06], sc, 180, 22, up=(0, 1, .01)); R = b.ring(pz+1.15, .5, out=.2); belt(R, "#8C6A34", .5, .18, "#4E8A86", disc=True); skirt(b.ring(pz+1.15, .5, out=.42), lambda t: 2.4+1.0*math.sin(t*19), "#5C2F45", "#8C6A34", flare=.34, folds=8, amp=.14)
    mb = b.pos("breast.L")*.5+b.pos("breast.R")*.5; b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder")) and abs(c[0]) < 2.0, .1, "#5C2F45", .12, smooth=1, cuts=[(mb+Vector((0, 0, .75)), (0, .15, 1)), (mb+Vector((0, 0, -1.0)), (0, 0, -1))])
    fur([o], ["#6B4668", "#4A3050"], 340, .4, .2, (0, 0, -1), .1, lambda p, n: 1 if abs(n[0]) > .45 and p[2] < mb.z-.6 and abs(p[0]) < 1.9 and p[2] > pz+.8 else 0, seed=7)
    for s in "LR":
        b.band("lowerarm", s, .6, .95, .12, "#8C6A34"); b.band("upperarm", s, .6, .75, .12, "#8C6A34")
        for f in range(1, 6): q, r_ = b.pos(f"finger{f}-3.{s}", 1), b.pos(f"finger{f}-3.{s}"); d = (q-r_).normalized(); horn_([q-d*.1, q+d*.6+Vector((0, -.1, -.12))], .12, "#3A2630")
    locks(b, ["#1F1820", "#30252F", "#463744"], 5.2, 34, seed=5, wave=.4, out=.2); hc, up, bk, sd = head_axes(b); belt([hc+(sd*math.cos(a)+bk*math.sin(a))*1.3+up*(.62-.12*math.sin(a)) for a in np.linspace(0, 2*math.pi, 24, endpoint=False)], "#B08A44", .28, .1, "#4E8A86", disc=True)
    finish("monsters/lamia", 176, 152, 84, 112, 26)
def empusa():  # 불꽃 머리, 청동 다리와 당나귀 다리
    begin(); b = Body(sex="female", muscle=.6, weight=.4, prop=.95, height=.65); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.15) for s in "LR"]; b.turn("spine03", x=10).turn("spine01", x=6, z=-6).turn("neck01", x=-6).turn("head", z=8, x=-2)
    goat_legs(b, ("R",), ((-.3, -.35),)); b.aim("upperleg01.L", (.32, -.45, -1), "lowerleg01.L").aim("lowerleg01.L", (.1, .22, -1), "foot.L")
    b.aim("upperarm01.R", (-1, -.35, -.1), "lowerarm01.R").aim("lowerarm01.R", (-.5, -.8, .9), "wrist.R").grip("R", 32, 5); b.aim("upperarm01.L", (.95, -.3, -.6), "lowerarm01.L").aim("lowerarm01.L", (.5, -1, .15), "wrist.L").grip("L", 32, 5)
    sk = skin("#B78C80", FEM, cav=1.05); o = b.build(sk, keep=lambda c, d: not d.startswith(("foot.R", "toe")) or d.endswith(".L")); eyes(b, "#F0A03A", .16, 1.2); mb = b.pos("breast.L")*.5+b.pos("breast.R")*.5
    lz = b.J["upperleg01.L"][0][2]-2.6; b.shell(lambda c, d: c[0] > .1 and c[2] < lz and d.startswith(("upperleg", "lowerleg", "foot", "toe")), .1, "bronze", .1, smooth=1); kn = b.pos("lowerleg01.L"); ball(kn.x, kn.y-.75, kn.z, .55, "gold", (1, .6, 1.2)); fc = ["#4A3A34", "#65514A", "#83706A"]; hz = b.J["upperleg01.R"][0][2]-1.4
    fur([o], fc, 1900, .75, .15, (0, .25, -1), .25, lambda p, n: 1 if p[0] < -.15 and p[2] < hz and p[0] > -4 else 0, seed=3); hoof(b, "R", leg="#65514A", fc=fc)
    R = hips(b, 1.3); belt(R, "#3B2830", .55, .18, "gold", disc=True); skirt(R, lambda t: 4.6+1.5*math.sin(t*23)+1.0*math.sin(t*9), "#6E2A2E", None, flare=.16, folds=8, amp=.16, keep=lambda p, c: True); b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder", "pelvis")) and abs(c[0]) < 2.1, .1, "#6E2A2E", .12, smooth=1, cuts=[(mb+Vector((0, 0, .8)), (0, .15, 1)), (R[0]+Vector((0, 0, -.1)), (0, 0, -1))])
    for s in "LR":
        b.band("lowerarm", s, .5, .95, .12, "bronze")
        for f in range(1, 6): q, r_ = b.pos(f"finger{f}-3.{s}", 1), b.pos(f"finger{f}-3.{s}"); d = (q-r_).normalized(); horn_([q-d*.1, q+d*.65+Vector((0, -.1, -.12))], .12, "#2E2024")
    hc, up, bk, sd = head_axes(b); rg = random.Random(8); fm = [glow("#8E3A22", .22), glow("#B4602E", .28), glow("#CF9850", .32)]
    for i in range(46):  # 위로 타오르는 머리
        a = rg.uniform(-1.9, 1.9); h = bk*math.cos(a)+sd*math.sin(a); lay = i % 3; e = rg.uniform(.2, 1.0); l = (3.6, 2.7, 1.9)[lay]*rg.uniform(.75, 1.15); p = hc+h*1.05*e+up*(1.15-.75*e)+bk*.1; w = sd*rg.uniform(-.4, .4); limb([p-h*.2, p+up*l*.35+h*.5+bk*.3+w, p+up*l*.7+h*.55+bk*.9-w, p+up*l+h*.5+bk*1.7], [.42, .48, .3, .03], fm[lay], 14, 8)
    finish("monsters/empusa", 176, 152, 84, 112, 26)
# ---------- 레이드 보스 ----------
def snakehair(b, L, cols, n=15, r=.38, s=.58, seed=4, span=1.9):
    hc, up, bk, sd = head_axes(b); rg = random.Random(seed); sm = [skin(c, cav=.3, var=.1) for c in cols]
    for i in range(n):
        a = -span+2*span*i/(n-1); lay = i % 3; d = (sd*math.sin(a)+up*math.cos(a)*.95+bk*(.35-.3*lay)).normalized(); l = L*(1., 1.4, .72)[lay]+rg.uniform(-.2, .3); t_ = sd*math.cos(a)-up*math.sin(a); s1 = 1 if i % 2 else -1; p0 = hc+d*1.0; fw = (d*.45-bk*.9+t_*s1*.25).normalized(); p3 = p0+d*l+fw*.55
        limb([hc+d*.4, p0, p0+d*l*.4+t_*s1*.6, p0+d*l*.75-t_*s1*.35-bk*.2, p3], [r, r, r*.92, r*.8, r*.64], sm[i % 3], 26, 10); snakehead(p3, fw, up=up, s=s, m=sm[i % 3], jaw=26, tongue=i % 2 == 0, fang=False)
def batwing(root, wrist, tips, body, m="#4A2F3A", bone="#33222B", r=.5):
    """가죽 날개: 어깨 root → 손목 wrist → 손가락 끝 tips → 몸쪽 끝 body."""
    root, wrist, body = Vector(root), Vector(wrist), Vector(body); mm = skin(m, cav=.4, var=.12, scale=3); limb([root, root.lerp(wrist, .5)+Vector((0, .3, .5)), wrist], [r, r*.75, r*.6], bone, 20, 10); C = []
    for t in tips: t = Vector(t); q = wrist.lerp(t, .5)+(wrist-body).normalized()*(t-wrist).length*.1; C.append(spline([wrist, q, t], 14)); limb([wrist, q, t], [r*.55, r*.35, .05], bone, 16, 8)
    C.append(spline([wrist, wrist.lerp(root, .55)+Vector((0, .1, 0)), root.lerp(body, .3), body], 14)); horn_([wrist, wrist+(wrist-root).normalized()*.6+Vector((0, 0, .5)), wrist+(wrist-root).normalized()*.8+Vector((0, 0, 1.3))], .28, "#B8A88C"); nr = (C[0][-1]-wrist).cross(body-wrist).normalized()
    for A, B in zip(C, C[1:]):
        V = []; F = []; U = 8
        for j in range(U+1):
            u = j/U; k = 1-.2*math.sin(math.pi*u)
            for i in range(15): x = i/14*k*14; a = min(int(x), 13); f = x-a; V.append((A[a].lerp(A[a+1], f)).lerp(B[a].lerp(B[a+1], f), u)+nr*.35*math.sin(math.pi*u)*(i/14))
        for j in range(U):
            for i in range(14): q = j*15+i; F.append((q, q+15, q+16, q+1))
        o = mesh(V, F); o.data.materials.append(mm); [setattr(p, "use_smooth", True) for p in o.data.polygons]; x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .1
def cape(b, L, m, flare=.12, folds=6, amp=.2, hem="gold", w=1.0, seed=2):
    l, r_ = b.pos("upperarm01.L"), b.pos("upperarm01.R"); c = b.pos("spine01"); pts = []
    for i in range(17): u = i/16; p = l.lerp(r_, u); p = c.lerp(p, 1)+Vector(((u-.5)*-.4*w, 1.0+1.0*math.sin(math.pi*u), .75+.35*math.sin(math.pi*u))); pts.append(p)
    return drape(pts, L, m, flare, folds, amp, hem, 14, c+Vector((0, -2, 0)), seed=seed)
def robe(b, m, hem="gold", L=9.5, dz=1.5, flare=.17, folds=11, chest=True, cut=(1, 0, .9), seed=1):
    R = hips(b, dz, .22); skirt(hips(b, dz, .55), L, m, hem, flare=flare, folds=folds, amp=.1, seed=seed); c = b.pos("spine02")
    if chest: b.shell(lambda c_, d: d.startswith(("spine", "breast", "clavicle", "shoulder", "pelvis", "root")) and abs(c_[0]) < 2.6, .16, m, .14, smooth=2, cuts=[(c+Vector((.2, 0, .6)), cut), (R[0]+Vector((0, 0, -.3)), (0, 0, -1))])
    return R
def sprinkle(o, n, r, m, seed=1, k=None):
    rg = random.Random(seed); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); P_ = [(o.matrix_world @ p.center, p.normal.copy()) for p in me.polygons]; e.to_mesh_clear(); [ball(*(p+n_*.1), r*rg.uniform(.6, 1.3), m) for p, n_ in rg.sample(P_, min(n, len(P_)))]
def crown(b, m="gold", n=9, h=1.0, z=.85, r=1.32, gem="#8E2F3B"):
    hc, up, bk, sd = head_axes(b); belt([hc+(sd*math.cos(a)+bk*math.sin(a))*r+up*(z-.1*math.sin(a)) for a in np.linspace(0, 2*math.pi, 28, endpoint=False)], m, .42, .14, gem, disc=True)
    for i in range(n): a = 2*math.pi*(i+.5)/n; q = hc+(sd*math.cos(a)+bk*math.sin(a))*(r+.08)+up*(z+.1); horn_([q, q+up*h+(q-hc-up*z).normalized()*.15], .24, m)
def beard(b, cols, L=2.2, n=620, rad=1.25, seed=6): ch = b.pos("jaw", 1); return lambda o: fur([o], cols, n, L, .2, (0, -.12, -1), .25, lambda p, n_: 1 if (Vector(p)-ch-Vector((0, .45, .1))).length < rad and p[2] < ch.z+.45 else 0, seed=seed)
def medusa():  # 황금 날개를 편 뱀 머리 여왕, 곁에는 돌이 된 병사
    begin(5.6); b = Body(sex="female", muscle=.7, weight=.45, prop=.95, height=.65, extra={"torso/torso-vshape-incr": .3}); b.size("head", 1.16); [b.size(f"wrist.{s}", 1.12) for s in "LR"]; b.turn("spine04", x=-6).turn("spine02", x=6, z=6).turn("neck01", x=4).turn("head", z=6, x=2)
    b.aim("upperarm01.R", (-1, -.4, .1), "lowerarm01.R").aim("lowerarm01.R", (-.4, -1, .55), "wrist.R").grip("R", 30, 5); b.aim("upperarm01.L", (.95, -.2, -.7), "lowerarm01.L").aim("lowerarm01.L", (.6, -1, .0), "wrist.L").grip("L", 30, 5)
    pz = b.J["pelvis.L"][0][2]; o = b.build(skin("#A3A98A", FEM, cav=1.1), keep=lambda c, d: d.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) or c[2] > pz-.6); w = b.pos("spine05"); c0 = Vector((w.x, w.y+.1, pz)); sc = scales("#4F6E4A", "#334F3E", "#CDBB8A", .62, band=4.6)
    limb([c0+Vector(q) for q in ((0, .1, 1.6), (0, 0, .2), (0, .3, -2.4), (.2, 1.6, -5.4), (1.6, 3.6, -7.6), (5.0, 3.6, -8.6), (7.0, .4, -8.7), (4.6, -3.6, -8.7), (0, -4.8, -8.7), (-4.6, -3.0, -8.7), (-6.4, 1.0, -8.8), (-5.4, 4.6, -8.8), (-8.4, 6.6, -8.0), (-11.0, 5.4, -6.0), (-11.6, 4.2, -4.0))], [1.5, 1.9, 2.15, 2.3, 2.3, 2.2, 2.05, 1.9, 1.7, 1.5, 1.3, 1.1, .8, .42, .08], sc, 190, 22, up=(0, 1, .01))
    gd = [["#8C6A30", "#A37E3C"], ["#B8934A", "#A5823F"], ["#D8BC7C", "#C6A764"]]
    for g in (-1, 1): p = b.pos("spine01")+Vector((g*.9, 1.1, .2)); wing([p, p+Vector((g*2.4, 1.2, 3.4)), p+Vector((g*5.6, 1.6, 6.2)), p+Vector((g*8.6, 2.2, 6.6))], (g*.15, .3, -1), (g*1, .3, .1), 5.6, 6.2, gd, 15, .66, arm="#C6A764", ar=.65)
    R = b.ring(pz+1.15, .5, out=.2); belt(R, "gold", .6, .2, "#8E2F3B", disc=True); skirt(b.ring(pz+1.15, .5, out=.42), lambda t: 3.0+1.0*math.sin(t*19), "#23504E", "gold", flare=.34, folds=8, amp=.14); mb = b.pos("breast.L")*.5+b.pos("breast.R")*.5
    b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder")) and abs(c[0]) < 2.0, .1, "gold", .12, smooth=1, cuts=[(mb+Vector((0, 0, .75)), (0, .15, 1)), (mb+Vector((0, 0, -1.0)), (0, 0, -1))]); fur([o], ["#4F6E4A", "#334F3E"], 340, .4, .2, (0, 0, -1), .1, lambda p, n: 1 if abs(n[0]) > .45 and p[2] < mb.z-.6 and abs(p[0]) < 1.9 and p[2] > pz+.8 else 0, seed=7)
    for s in "LR": b.band("lowerarm", s, .5, .95, .12, "gold"); b.band("upperarm", s, .6, .78, .12, "gold")
    snakehair(b, 2.5, ("#4F6E3A", "#66874A", "#3A5530"), 17, .42, .66); fur([o], ["#3A5530", "#4F6E3A"], 420, .7, .24, head_axes(b)[2], .2, scalp(b, 1.12, .25, -.3), seed=5); eyes(b, "#E8C24A", .17, 1.3)
    q = Body(muscle=.9, bulk=1.2, weight=.5, prop=.6, height=.5); off = Vector((8.6, -5.4, -8.9-.3)); st = skin("#9C988E", cav=1.3, var=.16, scale=6, rough=.9)
    q.turn("spine03", x=-6).aim("upperarm01.R", (-.8, -.7, .5), "lowerarm01.R").aim("lowerarm01.R", (.4, -.6, 1), "wrist.R").aim("upperarm01.L", (.8, -.6, -.5), "lowerarm01.L").aim("lowerarm01.L", (-.2, -1, .3), "wrist.L").aim("upperleg01.L", (.3, -.5, -1), "lowerleg01.L").aim("lowerleg01.L", (.1, .5, -1), "foot.L"); n0 = set(bpy.data.objects); q.build(st); R2 = hips(q, 1.2); skirt(R2, 3.0, st, None, flare=.2); q.shell(lambda c, d: d.startswith("head") and (c[1] > q.J["eye.L"][0][1]+.35 or c[2] > q.J["eye.L"][0][2]+.5), .14, st, .12); h_ = head_axes(q); beveled([(y, z) for y, z in ((-1.1, 1.0), (-.7, 1.9), (.4, 2.2), (1.4, 1.6), (1.7, .4), (1.2, .5), (.9, 1.2), (0, 1.5))], .4, st).matrix_world = Matrix.Translation(h_[0]) @ Matrix.Rotation(math.pi/2, 4, "Z")
    g = group(0, 0, 0); zf = min((x.matrix_world @ v.co).z for x in set(bpy.data.objects)-n0 if x.type == "MESH" for v in x.data.vertices)
    for x in set(bpy.data.objects)-n0-{g}: x.parent = g if x.parent is None else x.parent
    g.location = Vector((c0.x+8.4, c0.y-5.6, c0.z-10.2-zf*.62)); g.scale = (.62,)*3; g.rotation_euler = (0, 0, -.9)
    finish("monsters/medusa", 224, 184, 104, 138, 24, 5.6)
def hydra():  # 일곱 머리의 늪 뱀
    begin(5.6); sc = scales("#4C7468", "#365A55", "#C4B58C", .72, band=5.0); C = Vector((0, -1.2, 6.2)); rg = random.Random(2)
    limb([C+Vector(q) for q in ((0, -2.0, .6), (0, -.6, 0), (0, 3.2, -.6), (.2, 7.4, -2.0), (1.6, 11.4, -4.6), (4.8, 13.4, -5.4), (8.2, 12.0, -5.5), (9.6, 9.0, -5.4), (9.4, 6.6, -4.4))], [2.2, 3.4, 3.7, 3.0, 1.9, 1.3, .85, .45, .06], sc, 130, 24, up=(0, 0, 1))
    for i in range(16): t = i/15; p = C+Vector((0, -.8+9*t, 3.35-2.1*t*t)); horn_([p-Vector((0, 0, .4)), p+Vector((0, .5, 1.3*(1-.5*t)))], .45*(1-.4*t), "#8AA08A")
    for g in (-1, 1):
        for y, k in ((-.6, 1), (5.0, .95)):
            h = C+Vector((g*2.4, y, -.6)); kn = h+Vector((g*2.3, -1.2, -1.5)); f = Vector((h.x+g*1.9, h.y-1.0, .6)); limb([h, kn, f], [1.7*k, 1.25*k, .85*k], sc, 24, 16, up=(0, 1, .2))
            for dx in (-.75, 0, .75): e = f+Vector((dx*1.2+g*.15, -1.6, -.2)); limb([f+Vector((0, 0, -.1)), f.lerp(e, .55)+Vector((0, 0, .25)), e], [.7, .46, .3], sc, 10, 10); horn_([e, e+Vector((dx*.2, -.5, .05)), e+Vector((dx*.3, -.95, -.3))], .26, "#2E2A26")
    A = [(-1.35, 10.4, 8.0), (-.95, 8.4, 12.2), (-.5, 4.8, 15.4), (0, .2, 17.4), (.5, 4.8, 15.8), (.95, 8.6, 13.0), (1.35, 11.0, 9.6)]; hm = skin("#4C7468", cav=.7, var=.12, spots=("#365A55", 1.2, .55)); 
    for i, (a, x, z) in enumerate(A):
        z += (1.3-z)*DROOP[i]; sx = math.sin(a); r0 = C+Vector((sx*1.6, -1.6*math.cos(a), .8)); hd = Vector((math.copysign(x, a) if a else 0, -4.6-1.0*math.cos(a)-(i % 2)*1.1, z)); m1 = r0+Vector((sx*2.6, .6, z*.42)); m2 = Vector((hd.x*.95, hd.y+3.6, z+1.1)); d = Vector((sx*.35, -1, -.28)).normalized()
        limb([r0, m1, m2, hd+Vector((0, 1.0, .35)), hd], [1.55, 1.2, 1.0, .85, .8], sc, 60, 18, up=(0, 1, .01)); snakehead(hd, d, s=1.5, m=hm, jaw=34, tongue=i % 2 == 0, eye="#E0B040")
        for k in range(6): t = k/5; q = m1.lerp(m2, t)+Vector((0, .95-.1*t, .35)); horn_([q, q+Vector((0, .75, .55))], .26, "#8AA08A")
        for g in (-1, 1): horn_([hd+Vector((g*.6, -.1, .8)), hd+Vector((g*.95, 1.0, 1.4)), hd+Vector((g*1.1, 2.0, 1.5))], .3, "#C9B892")
    finish("monsters/hydra", 224, 184, 104, 144, 22, 5.3)
def echidna():  # 두 갈래 뱀 꼬리와 가죽 날개를 지닌 괴물의 어머니
    begin(5.8); b = Body(sex="female", muscle=.65, weight=.45, prop=.95, height=.65, extra={"torso/torso-vshape-incr": .2}); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.15) for s in "LR"]; b.turn("spine04", x=-6).turn("spine02", x=8, z=4).turn("neck01", x=2).turn("head", z=6, x=2)
    for s, g in (("L", 1), ("R", -1)): b.aim(f"upperarm01.{s}", (g*.95, -.35, -.35), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (g*.75, -1, .7), f"wrist.{s}").grip(s, 26, 5)
    pz = b.J["pelvis.L"][0][2]; o = b.build(skin("#B69788", FEM, cav=1.1), keep=lambda c, d: d.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) or c[2] > pz-.6); eyes(b, "#D8502E", .16, 1.2); w = b.pos("spine05"); c0 = Vector((w.x, w.y+.1, pz)); sc = scales("#4B4A40", "#A08446", "#C9B48A", .66, band=3.4)
    for g in (-1, 1): limb([c0+Vector((g*x, y, z)) for x, y, z in ((0, .1, 1.7), (.25, 0, .2), (1.0, .4, -2.4), (2.4, 1.4, -5.2), (4.6, 1.0, -7.6), (7.0, -1.6, -8.4), (6.6, -4.8, -8.5), (3.6, -5.6, -8.5), (2.4, -3.2, -8.4), (4.8, -1.8-g*.4, -6.6), (8.6, -2.0, -5.4), (10.4, -3.4, -3.4))], [1.5, 1.75, 1.95, 1.9, 1.75, 1.6, 1.45, 1.3, 1.1, .85, .5, .07], sc, 170, 20, up=(0, 1, .01))
    for g in (-1, 1): p = b.pos("spine01")+Vector((g*.8, 1.1, 0)); batwing(p, p+Vector((g*4.6, 1.8, 5.4)), [p+Vector((g*10.4, 2.8, 5.6)), p+Vector((g*10.2, 3.0, .8)), p+Vector((g*7.4, 2.8, -2.8))], p+Vector((g*1.6, 1.0, -4.2)), "#5E3340", "#3A2229", .55)
    R = b.ring(pz+1.15, .5, out=.2); belt(R, "#A08446", .6, .2, "#8E2F3B", disc=True); skirt(b.ring(pz+1.15, .5, out=.42), lambda t: 2.8+1.2*math.sin(t*19), "#3E1F2A", "#A08446", flare=.55, folds=8, amp=.14); mb = b.pos("breast.L")*.5+b.pos("breast.R")*.5
    b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder")) and abs(c[0]) < 2.0, .1, "#3E1F2A", .12, smooth=1, cuts=[(mb+Vector((0, 0, .75)), (0, .15, 1)), (mb+Vector((0, 0, -1.0)), (0, 0, -1))])
    for s in "LR":
        b.band("lowerarm", s, .45, .95, .12, "#A08446")
        for f in range(1, 6): q, r_ = b.pos(f"finger{f}-3.{s}", 1), b.pos(f"finger{f}-3.{s}"); d = (q-r_).normalized(); horn_([q-d*.1, q+d*.65+Vector((0, -.1, -.12))], .12, "#2E2024")
    locks(b, ["#1C1718", "#2D2526", "#443A38"], 4.8, 34, seed=5, wave=.45, out=.25); hc, up, bk, sd = head_axes(b)
    for g in (-1, 1): horn_([hc+sd*g*.7+up*.95, hc+sd*g*1.3+up*1.9+bk*.2, hc+sd*g*1.4+up*3.0-bk*.1, hc+sd*g*1.0+up*3.9-bk*.5], .4, "#8C7C66", .04)
    crown(b, "#A08446", 0, 0, .55, 1.3)
    finish("monsters/echidna", 224, 184, 108, 138, 26, 5.8)
def typhon():  # 뱀 다리와 어깨의 용 머리들, 불타는 눈
    begin(5.6); b = hero_body(bulk=1.6, weight=.75, prop=.5, height=.8, extra={"torso/torso-scale-horiz-incr": .7}); b.size("head", 1.18); [b.size(f"wrist.{s}", 1.2) for s in "LR"]; b.turn("spine03", x=6).turn("spine01", x=4, z=4).turn("neck01", x=-2).turn("head", x=-4, z=8)
    b.aim("upperarm01.R", (-1, -.3, .25), "lowerarm01.R").aim("lowerarm01.R", (-.35, -.8, 1), "wrist.R").grip("R", 40, 10); b.aim("upperarm01.L", (1, -.2, -.45), "lowerarm01.L").aim("lowerarm01.L", (.5, -1, .1), "wrist.L").grip("L", 34, 10)
    pz = b.J["pelvis.L"][0][2]; o = b.build(skin("#6E5A5C", MALE, cav=1.35, var=.1, spots=("#574649", .9, .57)), keep=lambda c, d: d.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) or c[2] > pz-.6); eyes(b, "#F08A2E", .2, 2.0); w = b.pos("spine05"); c0 = Vector((w.x, w.y+.1, pz)); sc = scales("#4E4A5A", "#37333F", "#A8937C", .7, band=4.4); hm = skin("#4E4A5A", cav=.7, var=.12, spots=("#37333F", 1.2, .55))
    for g in (-1, 1): limb([c0+Vector((g*x, y, z)) for x, y, z in ((0, .1, 1.7), (.7, 0, .2), (1.7, .2, -2.2), (3.6, .8, -4.8), (6.4, .2, -6.6), (8.4, -2.8, -7.0), (7.0, -6.2, -7.1), (3.4, -6.4, -7.1), (2.2, -4.4, -6.6))], [1.8, 2.1, 2.4, 2.35, 2.1, 1.85, 1.6, 1.35, 1.15], sc, 150, 22, up=(0, 1, .01)); limb([c0+Vector((g*2.2, -4.4, -6.6)), c0+Vector((g*3.0, -4.2, -4.4)), c0+Vector((g*4.4, -6.2, -3.4))], [1.15, .95, .8], sc, 30, 16, up=(0, 1, .01)); snakehead(c0+Vector((g*4.4, -6.2, -3.4)), (g*.4, -1, -.15), s=1.25, m=hm, jaw=30, eye="#E8902E")
    for g in (-1, 1):
        p = b.pos("spine01")+Vector((g*1.2, 1.4, .2)); batwing(p, p+Vector((g*5.2, 2.2, 6.4)), [p+Vector((g*12.6, 3.2, 6.6)), p+Vector((g*12.0, 3.4, .8)), p+Vector((g*8.6, 3.2, -3.2))], p+Vector((g*2.0, 1.2, -4.6)), "#4A3444", "#2D2230", .65); sh = b.pos(f"shoulder01.{'L' if g > 0 else 'R'}")
        for i, (x, y, z) in enumerate(((2.6, -2.4, 4.6), (4.4, -.6, 6.6), (1.4, -.2, 6.8))): r0 = sh+Vector((g*.9, .8, .3)); e = sh+Vector((g*x, y, z)); limb([r0, r0.lerp(e, .45)+Vector((g*.9, 1.2, .2)), e+Vector((0, .9, .3)), e], [.75, .62, .52, .48], sc, 34, 14, up=(0, 1, .01)); snakehead(e, (g*.35, -1, -.2), s=.92, m=hm, jaw=32, eye="#E8902E", tongue=i != 1)
    fc = ["#241C20", "#3A2D30", "#5A4440"]; hc, up, bk, sd = head_axes(b); fur([o], fc, 800, 1.7, .24, bk*1+up*.3, .5, scalp(b, 1.2, .1, -.5), seed=2); beard(b, fc, 2.1)(o); R = b.ring(pz+1.3, .5, out=.16); belt(R, "#3A2A24", .9, .24, "bronze", disc=True); skirt(b.ring(pz+1.15, .5, out=.42), lambda t: 2.9+.5*math.sin(t*23), "#4A2622", None, flare=1.0, folds=9, amp=.18)
    for s in "LR": b.band("lowerarm", s, .4, .95, .16, "bronze", .16); b.band("upperarm", s, .55, .75, .14, "bronze", .14)
    p, a = b.hand("R"); rg = random.Random(4)  # 손에 쥔 불덩이
    for i in range(20): an = rg.uniform(0, 6.28); d = Vector((math.cos(an)*rg.uniform(.2, 1), math.sin(an)*rg.uniform(.2, 1), 0)); l = rg.uniform(1.6, 3.6); lay = i % 3; q = p+Vector((-.3, -.3, .7)); limb([q+d*.4, q+d*1.1+Vector((0, 0, l*.3)), q+d*.8+Vector((0, .2, l*.65)), q+d*.2+Vector((0, .5, l))], [.5, .6, .36, .03], (glow("#8E3A22", .3), glow("#B4602E", .4), glow("#CF9850", .5))[lay], 14, 8)
    finish("monsters/typhon", 224, 184, 110, 138, 28, 5.2)
def cronus():  # 낫을 든 티탄의 왕
    begin(5.6); b = hero_body(bulk=1.5, weight=.64, prop=.6, height=.8); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.12) for s in "LR"]; b.turn("spine03", x=4).turn("spine01", x=2, z=6).turn("neck01", x=2).turn("head", x=0, z=8)
    for s, g in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (g*.05, -.05 if g > 0 else 0, -1), f"lowerleg01.{s}")
    b.aim("upperarm01.R", (-1, -.25, -.35), "lowerarm01.R").aim("lowerarm01.R", (-.5, -1, .35), "wrist.R").grip("R", 60); AX = Vector((-.1, -.06, 1)).normalized(); b.align("R", AX); b.aim("upperarm01.L", (.8, -.25, -.9), "lowerarm01.L").aim("lowerarm01.L", (.3, -1, .15), "wrist.L").grip("L", 24, 5)
    o = b.build(skin("#A98066", MALE, cav=1.3)); eyes(b, "#E8C24A", .16, 1.2); gr = ["#8C8782", "#B2ACA4", "#D6D0C6"]; pu = skin("#4A3152", cav=.8, var=.1, scale=2, rough=.8); R = robe(b, pu, "gold", 9.6, 1.4); belt(R, "gold", .6, .2, "#8E2F3B", disc=True); cape(b, 14.5, skin("#5E2430", cav=.8, var=.1, scale=2, rough=.8)); beard(b, gr, 2.9, 760, 1.3)(o); locks(b, gr, 2.6, 30, seed=2, wave=.3, r=.34); crown(b, "gold", 9, 1.2)
    for s in "LR": b.band("lowerarm", s, .45, .95, .15, "gold", .14)
    q0 = b.pos("shoulder01.R"); b.shell(lambda c, d: d.startswith(("shoulder", "upperarm", "clavicle")) and d.endswith(".R") and c[0] < -.9, .26, "gold", .18, smooth=3, cuts=[(b.pos("upperarm01.R")+(b.pos("lowerarm01.R")-b.pos("upperarm01.R")).normalized()*1.5, tuple((b.pos("lowerarm01.R")-b.pos("upperarm01.R")).normalized()))])
    p, a = b.hand("R")
    with into(frame(p-AX*1.0, AX, (1, .35, 0))):  # 아다마스 낫
        limb([(0, 0, -8.5), (0, 0, 6)], [.24, .22], "woodD", 6, 12, spl=False); cyl(0, 0, -8.9, .34, .6, "gold"); cyl(0, 0, 5.2, .36, 1.4, "gold", n=16); ou = [(3.6-4.6*math.cos(t), 6.0+4.4*math.sin(t)) for t in np.linspace(0, 2.75, 22)]; inn = [(3.9-4.0*math.cos(t), 5.6+3.5*math.sin(t)) for t in np.linspace(.12, 2.7, 22)]; beveled([(-x, z) for x, z in ou]+[(-x, z) for x, z in inn[::-1]], .34, "iron")
    finish("monsters/cronus", 224, 184, 112, 146, 26, 5.6)
def gigantes():  # 바위를 치켜든 돌 살갗의 거인
    begin(6.4); b = hero_body(bulk=1.75, weight=.85, prop=.4, height=.85, extra={"torso/torso-scale-horiz-incr": 1}); b.size("head", 1.08); [b.size(f"wrist.{s}", 1.25) for s in "LR"]; b.turn("spine03", x=-4).turn("spine01", x=-2, z=6).turn("neck01", x=2).turn("head", x=4, z=8)
    b.aim("upperleg01.L", (.4, -.45, -1), "lowerleg01.L").aim("lowerleg01.L", (.05, .3, -1), "foot.L"); b.aim("upperleg01.R", (-.36, .1, -1), "lowerleg01.R").aim("lowerleg01.R", (-.1, .25, -1), "foot.R")
    for s, g in (("L", 1), ("R", -1)): b.aim(f"upperarm01.{s}", (g*.9, -.25, .75), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (g*-.28, -.15, 1), f"wrist.{s}").grip(s, 14, 5)
    sk = skin("#8D8172", MALE, cav=1.4, var=.16, scale=6, rough=.85, spots=("#6F7A55", 1.0, .6)); o = b.build(sk); eyes(b, "#E8A03A", .2, 1.6); u = (b.pos("wrist.L", 1)+b.pos("wrist.R", 1))/2; rk = blob(u.x, u.y, u.z+3.0, 3.9, skin("#857C70", cav=.6, var=.2, scale=4, rough=.95, spots=("#66704E", .8, .6)), (1.15, .95, .82), .5, .3, 2, 3, True)
    fc = ["#4A3A2C", "#66523E", "#857059"]; hc, up, bk, sd = head_axes(b); fur([o], fc, 700, 1.3, .22, bk*1-up*.3, .4, scalp(b, 1.3, .3, -.5), seed=2); beard(b, fc, 1.7, 520)(o); R = hips(b, 1.4, .1); skirt(R, lambda t: 4.0+.7*math.sin(t*31), "#5E4632", None, flare=.18, folds=7, amp=.2); hd = skirt(R, 3.3, "#6E543A", None, dz=.0, flare=.22, folds=5, amp=.15, seed=3); fur([hd], ["#46331F", "#66502F", "#8A7046"], 1300, .9, .2, (0, 0, -1), .25, seed=9); belt(R, "#3A2A1E", .8, .24, "bronze", disc=True)
    for s, g in (("L", 1), ("R", -1)):
        b.band("lowerarm", s, .35, .95, .18, "bronze", .18); b.shell(lambda c, d: d.startswith(("lowerleg",)) and d.endswith("."+s) and c[1] < b.J[f"lowerleg01.{s}"][0][1]+.25, .16, "bronze", .14, smooth=1); a, e = b.pos(f"upperarm01.{s}"), b.pos(f"lowerarm01.{s}")
        for i in range(4): p = a.lerp(e, .05+.2*i)+Vector((g*.35, .45, .55)); q = blob(p.x, p.y, p.z, .75-.09*i, "stone", (1.1, .9, .85), .28, 1.0, 2, i+3, True)
    finish("monsters/gigantes", 224, 184, 108, 150, 26, 5.0)
def uranus():  # 별이 박힌 밤하늘 망토의 하늘 신, 구름 위
    begin(6.2); b = hero_body(bulk=1.35, weight=.6, prop=.65, height=.8); b.size("head", 1.14); [b.size(f"wrist.{s}", 1.1) for s in "LR"]; b.turn("spine03", x=-2).turn("neck01", x=2).turn("head", x=2, z=8)
    for s, g in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (g*.05, -.04*g, -1), f"lowerleg01.{s}"); b.aim(f"upperarm01.{s}", (g, -.25, -.15 if g > 0 else .1), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (g*.8, -.8, .55 if g > 0 else .8), f"wrist.{s}").grip(s, 20, 5)
    o = b.build(skin("#5C76A6", MALE, cav=1.25)); eyes(b, "#EAF2FF", .17, 1.8); sl = ["#9AA8C0", "#C0CBDC", "#E4EAF2"]; nv = skin("#28305E", cav=.8, var=.12, scale=2, rough=.75); st = glow("#D9D09A", .35); R = robe(b, skin("#A9B4CC", cav=.8, var=.06, scale=2, rough=.8), "gold", 9.4, 1.4, cut=(-1, 0, .9)); belt(R, "gold", .55, .2, "#4C76B8", disc=True); cp = cape(b, 15, nv, .26, 7, .22, "gold", 1.6); sprinkle(cp, 90, .13, st); beard(b, sl, 3.0, 760, 1.3)(o); locks(b, sl, 2.8, 30, seed=2, wave=.35, r=.34); hc, up, bk, sd = head_axes(b)
    crown(b, "gold", 0, 0, .8, 1.32, "#4C76B8")
    for i in range(9): a = -1.5+3.0*i/8; d = sd*math.sin(a)+up*math.cos(a); q = hc+d*2.9+bk*.5; horn_([hc+d*1.5+bk*.4, q-d*.4], .1, "gold"); ball(*q, .3 if i % 2 else .42, st)
    for s in "LR": b.band("lowerarm", s, .5, .95, .14, "gold", .14)
    f = min((o.matrix_world @ v.co).z for v in o.data.vertices); rg = random.Random(7); cm = skin("#D6DCE8", cav=.3, var=.05, scale=2, rough=.95)
    for i in range(30): a = rg.uniform(0, 6.28); r = rg.uniform(1, 6.6)**1; blob(math.cos(a)*r, math.sin(a)*r*.8, f-.6+rg.uniform(-.5, .7), rg.uniform(1.3, 2.4)*(1.1-r/12), cm, (1.25, 1, .72), .12, .5, 3, i)
    p = b.pos("wrist.R", 1)+Vector((-.3, -.6, 1.5)); ball(*p, .85, glow("#8FB4E8", .7)); [limb([p+Vector((math.cos(a)*1.5, math.sin(a)*1.5*.4, math.sin(a)*1.1)) for a in np.linspace(q, q+5.2, 10)], [.05, .1, .1, .05], "gold", 40, 6) for q in (0, 2.2)]
    finish("monsters/uranus", 224, 184, 112, 148, 26, 5.1, lift=2.0)
def chaos():  # 눈이 가득한 태초의 어둠
    begin(6.0); rg = random.Random(9); C = Vector((0, 0, 13)); dk = skin("#2F2440", cav=.8, var=.2, scale=3, rough=.6, spots=("#46305C", 1.0, .55)); blob(*C, 5.2, dk, (1.05, 1, .95), .3, .32, 5, 4); vm = [skin(c, cav=.4, var=.15) for c in ("#2F2440", "#46305C", "#5E3F72")]
    f = Vector((.18, -.9, .36)).normalized()
    for i in range(40):  # 소용돌이치며 풀려 나가는 촉수
        ph_ = i*2.39996; z = 1-2*(i+.5)/40; r = math.sqrt(1-z*z); d = Vector((r*math.cos(ph_), r*math.sin(ph_), z)); t = Vector((-d.y, d.x, 0)); t = t.normalized() if t.length > .1 else Vector((1, 0, 0)); l = rg.uniform(4.2, 7.4)*(1.15 if abs(z) < .5 else .85)
        if d.dot(f) > .5: continue
        dn = Vector((0, 0, -1)) if z < 0 else Vector((0, 0, .35))
        P_ = [C+d*3.4, C+d*5.2+t*.6, C+d*(5.2+l*.35)+t*1.9+dn*.3, C+d*(5.2+l*.62)+t*3.6+dn*.8, C+d*(5.2+l*.7)+t*5.6+dn*.6]; limb(P_, [1.25, 1.0, .72, .42, .05], vm[i % 3], 34, 12)
    e = C+f*4.4; sd = Vector((-f.y, f.x, 0)).normalized(); up = f.cross(sd).normalized()*-1; up = up if up.z > 0 else -up; ball(*e, 2.2, "#D8C9A4"); ball(*(e+f*1.15), 1.3, glow("#C97A2E", .45)); ball(*(e+f*2.0), .55, "black", (.6, .6, 1.4)); limb([e-sd*2.3+f*.4, e+up*1.75+f*1.3, e+sd*2.3+f*.4], [.35, .75, .35], vm[1], 24, 12); limb([e-sd*2.3+f*.4, e-up*1.75+f*1.3, e+sd*2.3+f*.4], [.35, .7, .35], vm[0], 24, 12)
    for i in range(15):
        a, z = rg.uniform(-2.7, -.1), rg.uniform(-.6, .95); r = math.sqrt(1-z*z); d = Vector((math.cos(a)*r, math.sin(a)*r, z)); q = C+d*5.15; s = rg.uniform(.42, .8)
        if (q-e).length < 3.2: continue
        ball(*q, s, "#D8C9A4"); ball(*(q+d*s*.6), s*.58, glow("#C97A2E", .5)); ball(*(q+d*s*1.05), s*.26, "black"); ball(*(q-d*s*.25), s*1.22, vm[1])
    for i in range(20):  # 떠도는 바위와 부서진 기둥
        a = i*.314+rg.uniform(-.1, .1); r = rg.uniform(9.6, 12.4); q = C+Vector((math.cos(a)*r, math.sin(a)*r, math.sin(a+.6)*3.0-1.2)); s = rg.uniform(.45, 1.15)
        if i % 5: blob(*q, s, "stone", (1.1, .9, .8), .28, 1.0, 2, i, True)
        else: o = cyl(0, 0, -1, .8, 2.2, "marble", n=14); o.matrix_world = Matrix.Translation(q) @ Euler_((rg.uniform(20, 90), rg.uniform(0, 60), 0)); 
    finish("monsters/chaos", 224, 184, 112, 142, 28, 5.0, lift=2.)
NAMES = ["satyr", "harpy", "cyclops", "gorgon", "minotaur", "centaur", "griffin", "karkinos", "lamia", "empusa", "medusa", "hydra", "cerberus", "echidna", "typhon", "cronus", "gigantes", "uranus", "chaos"]
if __name__ == "__main__":
    for n in shard(argv() or NAMES): globals()[n]()
