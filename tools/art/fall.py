"""괴물이 쓰러지는 동작. blender -b --python fall.py -- [괴물[:동작번호] ...]
monsters.py의 모델을 그대로 불러 관절만 다시 잡는다(생김새는 고치지 않는다). 결과는 out/fall/<이름>-<번호>.png, fall_sheet.py가 한 줄로 묶는다.
두 발: 휘청 → 한쪽 무릎 → 두 무릎 → 쓰러짐(방향은 괴물마다 다르다). 뱀 몸: 상체가 꺾이며 똬리가 풀림. 네발: 앞다리가 접히고 옆으로 누움."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creature, anatomy, monsters as Z
from monsters import *
P_ = {}; POSE = []; TAG = {}  # 이번 장면의 값, 자세 함수들, 날개 물체 표시
MAN, SMALL, BIG = (84, 62, 42, 44), (300, 216, 164, 142), (368, 272, 196, 194)  # 캔버스 폭·높이, 발 위치
# ---------- 자세(뼈) ----------
def legs(b, L, R):
    for s, g, (u, l, f) in (("L", 1, L), ("R", -1, R)):
        b.aim(f"upperleg01.{s}", (u[0]*g, *u[1:]), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (l[0]*g, *l[1:]), f"foot.{s}")
        if f: b.aim(f"foot.{s}", (f[0]*g, *f[1:]))
def arm(b, s, u, l): g = 1 if s == "L" else -1; b.aim(f"upperarm01.{s}", (u[0]*g, *u[1:]), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (l[0]*g, *l[1:]), f"wrist.{s}")
BENT = ((.3, -.45, -1), (.05, .5, -1), (.05, -1, -.5)); KNEEL = ((.22, .02, -1), (.05, 1, -.1), (0, 1, -.3)); FRONT = ((.38, -1, -.12), (.0, -.06, -1), (0, -1, -.25)); SIT = ((.32, -.5, -1), (.1, 1, -.02), (0, 1, -.2)); LONG = ((.16, .06, -1), (.08, .12, -1), (0, -.5, -1))
def hurt(b): legs(b, BENT, ((.2, .1, -1), (.05, .35, -1), (.05, -1, -.5))); b.turn("spine03", x=-14).turn("spine01", x=-8).turn("head", x=-16); arm(b, "L", (1, -.2, -.1), (.6, -.8, .5)); arm(b, "R", (-1*-1, -.1, -.2), (.6, -.7, .3))
def shaken(b): b.turn("spine03", x=-12).turn("spine01", x=-8).turn("head", x=-16); arm(b, "L", (1, -.2, -.1), (.6, -.8, .5)); arm(b, "R", (1, -.1, -.2), (.6, -.7, .3))
def rock(f, u, l):  # 기간테스는 떠받친 바위를 끝까지 놓지 않는다
    def g(b): f(b); [arm(b, s, u, l) for s in "LR"]
    return g
def knee(b): legs(b, KNEEL, FRONT); b.turn("spine03", x=14).turn("spine01", x=8).turn("neck01", x=10).turn("head", x=18); arm(b, "L", (.45, -.25, -1), (.0, -.9, -.6)); arm(b, "R", (.8, -.55, -.55), (.1, -1, .15))
def kneels(b): legs(b, SIT, SIT); b.turn("spine03", x=20).turn("spine01", x=12).turn("neck01", x=14).turn("head", x=26, z=6); arm(b, "L", (.35, -.1, -1), (.05, -.25, -1)); arm(b, "R", (.45, -.3, -1), (.1, -.5, -1))
def robed(b): legs(b, ((.1, .0, -1), (.03, 1, -.12), (0, 1, -.3)), ((.1, -.3, -1), (.03, 1, -.05), (0, 1, -.3))); b.turn("spine03", x=14).turn("spine01", x=8).turn("neck01", x=10).turn("head", x=20); arm(b, "L", (.5, -.4, -.9), (-.2, -1, .1)); arm(b, "R", (.7, -.6, -.4), (.1, -1, .25))
def prone(b): legs(b, LONG, ((.26, -.08, -1), (.1, .3, -1), (0, -.3, -1))); b.turn("neck01", x=-14).turn("head", z=42, x=-14); arm(b, "L", (1, .02, .5), (-.1, -.1, 1)); arm(b, "R", (1, .0, .0), (.5, -.1, 1))
def supine(b): legs(b, ((.4, -.5, -1), (.2, .55, -1), (0, -.7, -1)), LONG); b.turn("spine01", x=-4).turn("neck01", x=-6).turn("head", z=-34, x=-8); arm(b, "L", (1, .06, .12), (.8, .02, .5)); arm(b, "R", (1, .08, -.15), (.9, .05, -.3))
def onside(b): legs(b, ((.05, -.6, -1), (.0, .7, -1), (0, -.5, -1)), ((.05, -.25, -1), (0, .5, -1), (0, -.5, -1))); b.turn("spine03", x=14).turn("neck01", x=8).turn("head", x=12); arm(b, "L", (.15, -.8, -.5), (-.2, -1, .2)); arm(b, "R", (.2, -.8, .3), (.0, -1, .3))
def fling(b): b.turn("spine03", x=-16).turn("spine01", x=-10).turn("head", x=-18); arm(b, "L", (1, -.1, .2), (.6, -.5, 1)); arm(b, "R", (1, .0, .1), (.6, -.5, .9))
def limp(b): b.turn("spine03", x=14).turn("spine01", x=10).turn("neck01", x=14).turn("head", x=26); arm(b, "L", (.4, -.35, -1), (.1, -.4, -1)); arm(b, "R", (.45, -.3, -1), (.1, -.5, -1))
def drape_(b): b.turn("spine03", x=6).turn("neck01", x=6).turn("head", x=6, z=38); arm(b, "L", (.8, -.5, .5), (.3, -.4, 1)); arm(b, "R", (.9, -.2, .1), (.5, -.6, .8))
def topple(b): legs(b, SIT, SIT); b.turn("spine03", x=8).turn("neck01", x=10).turn("head", x=14, z=14); arm(b, "L", (.8, -.7, -.3), (.2, -1, .1)); arm(b, "R", (.8, -.5, -.3), (.2, -1, .2))
def swoon(b): legs(b, SIT, KNEEL); b.turn("spine03", x=-10).turn("spine01", x=-8).turn("neck01", x=-10).turn("head", x=-16); arm(b, "L", (1, .0, -.3), (.6, -.3, -.4)); arm(b, "R", (1, .0, -.1), (.6, -.4, .4))
def none(b): pass
# ---------- 온몸 변형 ----------
def rot(ax, d): return np.array(Matrix.Rotation(math.radians(d), 3, ax))
def warp(v, q):
    """v: 서 있는 좌표(바닥 z=0) → 쓰러지는 좌표. q의 값은 모두 0이면 그대로다."""
    if q.get("flat"):  # 허리 아래 기둥이 주저앉는다(뱀 몸): zr 위는 눌리고 앞으로 밀린다
        zr, zw, k = q["zr"], q["zw"], q["flat"]; h = np.clip((v[:, 2]-zr)/(zw-zr), 0, 1); drop = (np.clip(v[:, 2], zr, zw)-zr)*k; v = v.copy(); v[:, 2] -= drop; v[:, 1] -= h*k*q.get("push", 2.5); v[:, 2] *= 1-.18*k
        q = {**q, "zw": zr+(zw-zr)*(1-k)}
    if q.get("bend") or q.get("lean"):  # 허리에서 앞(bend)·옆(lean)으로 꺾인다
        z0 = q["zw"]; u = np.clip((v[:, 2]-z0+1.6)/3.2, 0, 1); u = u*u*(3-2*u); o = np.array([0, -q.get("push", 2.5)*q.get("flat", 0), z0]); w = v.copy()
        for i in range(12):
            a = i/12+1/24; m = u >= a; R = rot("X", q.get("bend", 0)/12) @ rot("Y", q.get("lean", 0)/12); w[m] = (w[m]-o) @ R.T+o
        v = w
    if q.get("squash"): v = v*np.array([1+.12*q["squash"], 1+.08*q["squash"], 1-q["squash"]])
    if q.get("claw"): k = q["claw"]*np.clip((v[:, 2]-3)/2, 0, 1); v = v.copy(); v[:, 2] = v[:, 2]*(1-k)+(3+(v[:, 2]-3)*.3)*k; v[:, 0] *= 1+.14*k  # 치켜든 집게가 떨어진다
    if q.get("suck"): C = np.array([0, 0, 13.]) ; d = v-C; r = np.linalg.norm(d, axis=1, keepdims=True); a = np.radians(q.get("twist", 0))*np.clip(r[:, 0]/9, 0, 1.4); c, s = np.cos(a), np.sin(a); d = np.stack([d[:, 0]*c-d[:, 2]*s, d[:, 1], d[:, 0]*s+d[:, 2]*c], 1); v = C+d*(1-q["suck"])
    for ax in ("X", "Y", "Z"):
        if q.get("tilt"+ax): o = np.array([0, q.get("py", 0), q.get("pz", 0)]); v = (v-o) @ rot(ax, q["tilt"+ax]).T+o
    return v
def bake(q):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        r = o
        while r.parent: r = r.parent
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); M_ = np.array(o.matrix_world); n = len(me.vertices); v = np.empty(n*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M_[:3, :3].T+M_[:3, 3]; L.append([o, me, v, P_["name"].startswith("fall/medusa") and abs(r.scale.x-.62) < .01, TAG.get(o.name)])
        if o.matrix_world.determinant() < 0: me.flip_normals()
    body = [v for o, _, v, st, _ in L if not st and (o.name.startswith("body") if q.get("ground") == "body" else True) and len(v)]; z0 = min(v[:, 2].min() for v in body)
    for x in L:
        x[2] = x[2]-np.array([0, 0, z0]); w = x[4]
        if w and q.get("wing"): g, root = w; root = np.array(root)-np.array([0, 0, z0]); x[2] = (x[2]-root) @ (rot("Y", g*q["wing"]) @ rot("Z", g*q.get("wfold", 0))).T+root
        if not x[3]: x[2] = warp(x[2], q)
    lo = min(x[2][:, 2].min() for x in L if not x[3] and len(x[2]) and (x[0].name.startswith("body") if q.get("ground") == "body" else True)) if q.get("ground") else 0
    for o, me, v, st, w in L:
        if not st: v = v-np.array([0, 0, lo])
        d = np.minimum(v[:, 2], 0); v = v.copy()
        if d.min(initial=0) < 0 and not q.get("float"): k = 1+np.clip(-d, 0, 6)*.03; v[:, 0] *= k; v[:, 1] *= k; v[:, 2] = np.where(d < 0, .04+.02*np.exp(d), v[:, 2])  # 바닥에 닿은 천·무기는 바닥에 눕는다
        me.vertices.foreach_set("co", v.ravel()); me.update(); n = bpy.data.objects.new("fall", me); bpy.context.collection.objects.link(n)
    [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.split(".")[0] != "fall"]]
# ---------- monsters.py에 끼워 넣기 ----------
_build = anatomy.Body.build; _beast = Z.beast; _wing, _bat = Z.wing, Z.batwing; FIRST = [None]
def build(s, *a, **k):
    if FIRST[0] is None:
        FIRST[0] = s; s.solve(); r0 = {n: m.copy() for n, m in s.rot.items()}
        def key(f): s.rot = {n: m.copy() for n, m in r0.items()}; f(s); return {n: m.to_quaternion() for n, m in s.rot.items()}
        A, B = key(POSE[0]), key(POSE[1]); u = P_["u"]; s.rot = {n: A[n].slerp(B[n] if A[n].dot(B[n]) >= 0 else -B[n], u).to_matrix() for n in A}
    return _build(s, *a, **k)
def beast_(k, pose, **kw): p = dict(pose); [p.__setitem__(n, tuple(i+j for i, j in zip(p.get(n, (0, 0, 0)), d))) for n, d in Z.LEG.items()]; return _beast(k, p, **kw)
def tagged(f):
    def g(pts, *a, **k):
        n = set(o.name for o in bpy.data.objects); r = f(pts, *a, **k); p = Vector(pts[0] if f is _wing else pts); [TAG.__setitem__(o.name, (1 if p.x > 0 else -1, tuple(p))) for o in bpy.data.objects if o.name not in n]; return r
    return g
def finish_(name, w, h, ax, ay, rz=0, ppu=4.4, samples=16, lift=0., keep_z=None, shift=(0, 0), shelong=22):
    q = P_
    if q["name"].startswith("fall/centaur"): limb([(0, -10.5, 5.5), (0, -9.3, 4.4), (0, -7.4, 3.5), (0, -4.2, 2.9)], [1.4, 2.0, 2.65, 2.9], skin("#7B4527", cav=1.1, var=.1, scale=3), 30, 22, up=(0, 0, 1))  # 사람 허리와 말 가슴 사이(고른 그림에서 메운 자리)
    bake(q); w, h, ax, ay = (344, 216, 208, 142) if q["name"].startswith("fall/cyclops") else MAN if w < 60 else BIG if w > 200 else SMALL; creature.finish(q["name"], w, h, ax, ay, rz, ppu, samples, lift, 0, shift, shelong)
anatomy.Body.build = build; Z.beast = beast_; Z.wing = tagged(_wing); Z.batwing = tagged(_bat); Z.finish = finish_
# ---------- 괴물마다의 순서: (자세A, 자세B, 섞기, 변형A, 변형B) ----------
def seq(*keys, n=()):
    """keys: (자세, 변형). n: 화면에 낼 위치(0=첫 자세, 1=둘째 …, 소수는 사이)."""
    F = []
    for t in n: i = min(int(t), len(keys)-2); (a, qa), (b, qb) = keys[i], keys[i+1]; u = t-i; F.append((a, b, u, {k: qa.get(k, 0)*(1-u)+qb.get(k, 0)*u if isinstance(qa.get(k, qb.get(k)), (int, float)) else qb.get(k, qa.get(k)) for k in {*qa, *qb}}))
    return F
G = {"ground": "body"}; T8 = (0, .55, 1, 2, 3, 3.6, 4)
def biped(end, tilt, mid=knee, down=kneels, over=None): return seq((shaken if mid is robed else hurt, {**G}), (mid, {**G}), (down, {**G, **{a: b*.05 for a, b in tilt.items()}}), (over or topple, {**G, **{a: b*.48 for a, b in tilt.items()}}), (end, {**G, **tilt}), n=T8)  # 넘어지는 도중에도 다리는 접힌 채다
def snake(zr=3.4, zw=8.8, lean=20, side=1, wing=0, flat=.72, **k):
    W = dict(zr=zr, zw=zw, ground="all", **k); return seq((fling, {**W, "bend": -10, "lean": -8*side}), (limp, {**W, "bend": 18, "lean": lean*.6*side, "flat": .16, "wing": wing*.45}), (limp, {**W, "bend": 50, "lean": lean*side, "flat": .42, "wing": wing*.8}), (drape_, {**W, "bend": 92, "lean": lean*side, "flat": flat, "wing": wing, "wfold": 12}), n=(0, .6, 1, 2, 2.4, 2.75, 3))
def fold(f, h, m=""): return {f"{n}_{s}": (x*(1 if s == "L" else .88), 0, 0) for s in "LR" for n, x in {**dict(zip(("FrontLeg1", "FrontLeg2", "FrontLeg3"), f)), **dict(zip(("BackLeg1", "BackLeg2", "BackLeg3"), h))}.items()}
WOLF = ({}, fold((35, -95, 30), (0, 0, 0)), fold((35, -95, 30), (-45, 70, -75)), fold((-14, 18, 10), (12, -14, 8)))  # 네발: 앞다리 접힘 → 뒷다리도 접힘 → 옆으로 누워 풀림
HORSE = ({}, {"Bone_L": (-55, 0, 0), "Bone_L.001": (125, 0, 0), "Bone_R": (-8, 0, 0), "Bone_R.001": (48, 0, 0)}, {"Bone_L": (-55, 0, 0), "Bone_L.001": (125, 0, 0), "Bone_R": (-8, 0, 0), "Bone_R.001": (48, 0, 0), "Bone_L.004": (-62, 0, 0), "Bone_L.005": (132, 0, 0), "Bone_R.004": (-62, 0, 0), "Bone_R.005": (120, 0, 0)}, {"Bone_L": (-12, 0, 0), "Bone_L.001": (22, 0, 0), "Bone_R": (30, 0, 0), "Bone_R.001": (-40, 0, 0), "Bone_R.003": (14, 0, 0)})
QN = (0, .55, 1, 2, 2.35, 2.75, 3)
def quad(tilt=82, pitch=12, wing=0, **k):
    W = {"ground": "all", **k}; return seq((fling, {**W, "tiltX": -9}), (limp, {**W, "tiltX": pitch, "wing": wing*.4}), (limp, {**W, "tiltX": 2, "wing": wing*.7}), (limp, {**W, "tiltY": tilt, "wing": wing}), n=QN)
SEQ = {
    "minotaur": biped(prone, {"tiltX": 86}), "satyr": biped(supine, {"tiltX": -86, "tiltZ": -58}, over=swoon), "cyclops": biped(onside, {"tiltY": -82}), "empusa": biped(onside, {"tiltY": 80}), "gigantes": seq((rock(hurt, (.9, -.15, .75), (-.28, -.05, 1)), {**G}), (rock(knee, (.9, -.35, .7), (-.28, -.3, 1)), {**G}), (rock(kneels, (.95, -.6, .5), (-.3, -.6, 1)), {**G, "tiltX": 4}), (rock(topple, (.8, -.4, .8), (-.2, -.5, 1)), {**G, "tiltX": 40}), (rock(prone, (.5, .0, 1), (-.1, .0, 1)), {**G, "tiltX": 86}), n=T8),
    "cronus": biped(prone, {"tiltX": 84}, robed, robed), "uranus": biped(robed, {"tiltX": 12}, robed, robed, robed), "harpy": seq((fling, {**G, "tiltX": -14}), (hurt, {**G, "wing": 34, "tiltX": 10}), (kneels, {**G, "wing": 62, "tiltX": 26}), (prone, {**G, "wing": 74, "wfold": 24, "tiltX": 84}), n=(0, .5, 1, 1.6, 2, 2.5, 3)),
    "gorgon": snake(side=1), "lamia": snake(side=-1), "medusa": snake(4.0, 10.0, side=-1, wing=48), "echidna": snake(4.0, 9.8, side=1, wing=40), "typhon": snake(4.2, 8.6, side=1, wing=42, lean=10),
    "centaur": quad(-80), "cerberus": quad(82), "griffin": quad(80, wing=52),
    "karkinos": seq((none, {"ground": "all", "tiltY": -13, "tiltX": -6}), (none, {"ground": "all", "squash": .2, "tiltY": 12}), (none, {"ground": "all", "squash": .4, "claw": .55, "tiltY": 3}), (none, {"ground": "all", "squash": .56, "claw": 1, "tiltY": -5}), n=(0, .5, 1, 1.5, 2, 2.6, 3)),
    "hydra": seq((none, {"ground": "all"}), (none, {"ground": "all", "squash": .1}), (none, {"ground": "all", "squash": .24}), (none, {"ground": "all", "squash": .34}), n=(0, .5, 1, 1.5, 2, 2.5, 3)),
    "chaos": seq((none, {"suck": -.1, "twist": -10, "float": 1}), (none, {"suck": .14, "twist": 26, "float": 1}), (none, {"suck": .5, "twist": 95, "float": 1}), (none, {"suck": .9, "twist": 240, "float": 1}), n=(0, .6, 1, 1.5, 2, 2.5, 3)),
}
MEN = {"a": biped(prone, {"tiltX": 86}), "b": seq((hurt, {**G}), (hurt, {**G, "tiltX": -16}), (supine, {**G, "tiltX": -50}), (supine, {**G, "tiltX": -87}), n=(0, .6, 1, 1.5, 2, 2.6, 3))}  # 병사: 무릎 꿇고 앞으로 / 맞고 뒤로
SEQ.update({f"soldier_{v}{d}": q for v, q in MEN.items() for d in "fb"})
HY = (1, 5, 0, 6, 2, 4, 3)  # 히드라 머리가 떨어지는 차례(가운데가 마지막까지 버틴다)
if __name__ == "__main__":
    N = [f"{k.split(':')[0]}-{i}" for k in (argv() or SEQ) for i in ([int(x) for x in k.split(":")[1].split(",")] if ":" in k else range(7))]
    for nm in shard(N):
        k, i = nm.rsplit("-", 1); i = int(i); a, b, u, q = SEQ[k][i]; P_.clear(); P_.update(q); P_.update(u=u, name=f"fall/{nm}"); POSE[:] = [a, b]; TAG.clear(); FIRST[0] = None; Z.LEG.clear()
        if k in ("centaur", "cerberus", "griffin"):
            S_ = HORSE if k == "centaur" else WOLF; m = min(int(QN[i]), 2); f = QN[i]-m; A, B = S_[m], S_[m+1]; Z.LEG.update({j: tuple(x*(1-f)+y*f for x, y in zip(A.get(j, (0, 0, 0)), B.get(j, (0, 0, 0)))) for j in {*A, *B}})
        for j, h in enumerate(HY): Z.DROOP[h] = max(0., min(1., i*1.45-j*.95)) if k == "hydra" else 0.
        if k.startswith("soldier"):
            import folk; begin(folk.PPU_); folk.soldier("walk", 0); finish_(None, 44, 46, 0, 0, 0 if k[-1] == "f" else 180, folk.PPU_, 24)
        else: getattr(Z, k)()
