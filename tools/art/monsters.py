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
    def pb(n, x=0, y=0, z=0): q = bn[n]; q.rotation_mode = "QUATERNION"; w = Matrix.Rotation(math.radians(x), 3, "X") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(z), 3, "Z"); r = q.bone.matrix_local.to_3x3(); q.rotation_quaternion = (r.inverted() @ w @ r).to_quaternion()
    for q in bn: q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (1, 0, 0, 0); q.location = (0, 0, 0)
    pb("Bone_R", -48); pb("Bone_R.001", 78); pb("Bone_R.002", 20); pb("Bone_L", 8); pb("Bone_L.003", -10); pb("Bone_L.004", 6); pb("Bone_R.003", 14); pb("Bone.003", 0, 0, 0)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ho.evaluated_get(dg)); mw = ho.matrix_world.copy(); W = {g.index: g.name for g in ho.vertex_groups}; neck = {v.index for v in ho.data.vertices if sum(g.weight for g in v.groups if W[g.group] in ("Bone.001", "Bone.002", "Bone.001_L", "Bone.001_R")) > .72}
    h2 = bpy.data.objects.new("horse", me); bpy.context.collection.objects.link(h2); me.transform(Matrix.Scale(k, 4) @ mw); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in neck], context="VERTS"); bm.to_mesh(me); bm.free()
    t2 = tail.data.copy(); t2.transform(Matrix.Scale(k, 4) @ tail.matrix_world); to = bpy.data.objects.new("tail", t2); bpy.context.collection.objects.link(to); [bpy.data.objects.remove(o) for o in (arm, ho, tail)]
    for q in me.polygons: q.use_smooth = True
    x = h2.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = 1; coat = skin("#7B4527", cav=1.1, var=.1, scale=3); paint(h2, coat); paint(to, "#2E1B14"); zs = [v.co.z for v in me.vertices]; ys = [v.co.y for v in me.vertices]; print("horse", min(ys), max(ys), min(zs), max(zs))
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
    def pb(n, x=0, y=0, z=0): q = bn[n]; w = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X"); r = q.bone.matrix_local.to_3x3(); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (r.inverted() @ w @ r).to_quaternion()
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
NAMES = ["minotaur", "centaur", "cerberus", "gorgon"]
if __name__ == "__main__":
    for n in shard(argv() or NAMES): globals()[n]()
