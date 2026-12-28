"""사람형 괴물·영웅의 몸 — MakeHuman(CC0) 기본 체형을 근육·나이·성별로 변형하고 뼈대로 자세를 잡는다.
데이터 폴더(MPFB2의 src/mpfb/data 와 CC0 에셋 팩)는 저장소에 넣지 않는다: MH_DATA, MH_PACKS 환경변수로 넘긴다."""
import bpy, bmesh, os, json, gzip, math, glob
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from kit import *

D = os.environ["MH_DATA"]; P = os.environ["MH_PACKS"]
_obj = None; _w = None; _rig = None
def base():
    """기본 메시: 꼭짓점(x 오른쪽, y 뒤, z 위 / 1 = 10cm), 면, 그룹별 면 번호."""
    global _obj
    if _obj is None:
        v = []; f = []; g = {}; cur = None; uv = []; fuv = []
        for l in open(D+"/3dobjs/base.obj"):
            t = l.split()
            if not t: continue
            if t[0] == "v": x, y, z = map(float, t[1:4]); v.append((x, -z, y))
            elif t[0] == "vt": uv.append((float(t[1]), float(t[2])))
            elif t[0] == "g": cur = g.setdefault(t[1], [])
            elif t[0] == "f": cur.append(len(f)); q = [c.split("/") for c in t[1:]]; f.append([int(c[0])-1 for c in q]); fuv.append([int(c[1])-1 for c in q])
        _obj = (np.array(v), f, g, np.array(uv), fuv)
    return _obj
def target(path):
    """모핑 파일 → (번호, 변위)."""
    p = path if os.path.exists(path) else f"{D}/targets/{path}.target.gz"
    op = gzip.open(p, "rt") if p.endswith("gz") else open(p); idx = []; d = []
    for l in op:
        t = l.split()
        if len(t) == 4 and t[0][0] != "#": idx.append(int(t[0])); x, y, z = map(float, t[1:]); d.append((x, -z, y))
    return np.array(idx, int), np.array(d, float).reshape(-1, 3)
def shape(sex="male", age="young", muscle=1., weight=.5, prop=.5, height=.5, extra=None, race="caucasian", bulk=1.):
    """macro 변형을 섞은 몸 좌표. muscle·weight·prop·height는 0~1."""
    v = base()[0].copy(); ks = {}
    def two(x, lo, mid, hi): return [(lo, 1-x*2), (mid, x*2)] if x < .5 else [(mid, 2-x*2), (hi, x*2-1)]
    mm = two(muscle, "minmuscle", "averagemuscle", "maxmuscle"); ww = two(weight, "minweight", "averageweight", "maxweight")
    ks[f"macrodetails/{race}-{sex}-{age}"] = 1
    for m, a in mm:
        for w, b in ww:
            k = a*b
            if k < 1e-3: continue
            ks[f"macrodetails/universal-{sex}-{age}-{m}-{w}"] = k
            if prop != .5: ks[f"macrodetails/proportions/{sex}-{age}-{m}-{w}-{'idealproportions' if prop > .5 else 'uncommonproportions'}"] = k*abs(prop-.5)*2
            if height != .5: ks[f"macrodetails/height/{sex}-{age}-{m}-{w}-{'maxheight' if height > .5 else 'minheight'}"] = k*abs(height-.5)*2
    for n, k in (extra or {}).items():
        for q in ([n.replace("*", "l"), n.replace("*", "r")] if "*" in n else [n]): ks[q] = ks.get(q, 0)+k
    if bulk != 1:  # 근육 과장: 평균 근육과의 차이를 더 민다
        a, b = f"macrodetails/universal-{sex}-{age}-maxmuscle-averageweight", f"macrodetails/universal-{sex}-{age}-averagemuscle-averageweight"; ks[a] = ks.get(a, 0)+bulk-1; ks[b] = ks.get(b, 0)-bulk+1
    for n, k in ks.items():
        i, d = target(n); v[i] += d*k
    return v
def rig():
    global _rig, _w
    if _rig is None:
        r = json.load(open(D+"/rigs/standard/rig.default.json")); _rig = r.get("bones", r); w = json.load(open(D+"/rigs/standard/weights.default.json"))["weights"]; _w = w
    return _rig, _w
def joints(v):
    """관절 큐브의 중심 → 뼈의 시작·끝."""
    _, f, g, _, _ = base(); R, _ = rig(); c = {}
    for n, fs in g.items():
        if n.startswith("joint-"): c[n] = v[sorted({i for k in fs for i in f[k]})].mean(0)
    def pt(e):
        if e["strategy"] == "CUBE": return c[e["cube_name"]]
        if e["strategy"] == "VERTEX": return v[e["vertex_index"]]
        if e["strategy"] == "MEAN": return v[e["vertex_indices"]].mean(0)
        return np.array(e["default_position"])*10
    return {n: (pt(b["head"]), pt(b["tail"])) for n, b in R.items()}
class Body:
    """자세를 잡을 수 있는 몸. pose()로 뼈를 돌리고, build()로 메시를 만든다. 좌표는 발바닥이 z=0, 정면 -y."""
    def __init__(s, **kw):
        s.v0 = shape(**kw); _, f, g, uv, fuv = base(); s.J = joints(s.v0); R, W = rig(); s.par = {n: b["parent"] for n, b in R.items()}
        s.rot = {n: Matrix.Identity(3) for n in R}; s.scl = {}; s.kids = {}
        for n, p in s.par.items(): s.kids.setdefault(p, []).append(n)
        n = len(s.v0); s.W = {b: (np.array([i for i, _ in l], int), np.array([k for _, k in l])) for b, l in W.items() if l}
        tot = np.zeros(n); [np.add.at(tot, i, k) for i, k in s.W.values()]; s.tot = np.maximum(tot, 1e-6); s.none = tot < 1e-6; s.dom = np.full(n, "", object); best = np.zeros(n)
        for b, (i, k) in s.W.items(): h = k > best[i]; s.dom[i[h]] = b; best[i[h]] = k[h]
    def turn(s, bone, x=0, y=0, z=0):
        """월드 축 기준 회전(도). x: 앞뒤 숙임(+ = 앞으로), y: 좌우 기울임, z: 좌우 돌림. 부모 회전에 이어진다."""
        s.rot[bone] = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X") @ s.rot[bone]; return s
    def aim(s, bone, to, tip=None):
        """bone이 부모까지 적용된 상태에서 to 방향을 보게 돌린다. tip을 주면 그 뼈의 끝점까지를 축으로 삼는다."""
        s.solve(); h, t = Vector(s.J[bone][0]), Vector(s.J[tip or bone][1 if not tip else 0]); pr = s.G[s.par[bone]][0] if s.par[bone] else Matrix.Identity(3)
        q = (t-h).rotation_difference(pr.inverted() @ Vector(to)); s.rot[bone] = q.to_matrix(); return s
    def size(s, bone, k): s.scl[bone] = k; return s
    def align(s, side, want):
        """손목을 팔 축으로 돌려 쥔 자루가 want 방향에 가깝게 한다."""
        s.solve(); f = (s.pos(f"wrist.{side}")-s.pos(f"lowerarm01.{side}")).normalized(); a = s.hand(side)[1]; w = Vector(want).normalized(); pa, pw = (a-f*a.dot(f)).normalized(), (w-f*w.dot(f)).normalized()
        if pa.dot(pw) < 0 and False: pw = -pw
        an = pa.angle(pw)*(1 if pa.cross(pw).dot(f) > 0 else -1); an = max(-1.9, min(1.9, an)); q = Matrix.Rotation(an, 3, f)
        for b, k in ((f"lowerarm02.{side}", .5), (f"wrist.{side}", 1)):
            pr = s.G[s.par[b]][0].normalized(); qq = Matrix.Rotation(an*(.5), 3, f); s.rot[b] = pr.inverted() @ qq @ pr @ s.rot[b]; s.solve()
        return s
    def solve(s):
        s.G = {}
        def go(n, pr, pt):  # x' = R(x-h0)+t
            h0 = Vector(s.J[n][0]); p = s.par[n]
            t = pr @ (h0-Vector(s.J[p][0]))+pt if p else h0.copy(); r = pr @ s.rot[n]*s.scl.get(n, 1); s.G[n] = (r, t)
            for k in s.kids.get(n, []): go(k, r, t)
        for n in s.kids.get("", []) + s.kids.get(None, []): go(n, Matrix.Identity(3), Vector())
        return s
    def skin(s, v=None, idx=None):
        s.solve(); v = s.v0 if v is None else v; o = np.zeros_like(v)
        for b, (i, k) in s.W.items():
            r, t = s.G[b]; o[i] += ((v[i]-s.J[b][0]) @ np.array(r).T+np.array(t))*k[:, None]
        o /= s.tot[:, None]
        if s.none.any(): r, t = s.G["root"]; o[s.none] = ((v[s.none]-s.J["root"][0]) @ np.array(r).T+np.array(t))
        return o
    def at(s, bone, off=(0, 0, 0), tail=False, local=True):
        """자세가 적용된 뼈의 위치(+뼈 기준 이동). 월드 단위(크기·바닥 보정 전)."""
        r, t = s.G[bone]; h = Vector(s.J[bone][0]); p = Vector(s.J[bone][1]) if tail else h; return r @ (p-h+Vector(off))+t if local else r @ (p-h)+t+Vector(off)
    def normals(s, p):
        _, f, g, _, _ = base(); n = np.zeros_like(p); F = np.array([f[k] for k in g["body"]]); c = np.cross(p[F[:, 2]]-p[F[:, 0]], p[F[:, 3]]-p[F[:, 1]])
        for i in range(4): np.add.at(n, F[:, i], c)
        return n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    def grip(s, side, a=62, thumb=35):
        """손가락을 쥔다(a = 마디마다 굽히는 각도)."""
        ax = Vector(s.J[f"finger2-1.{side}"][0]-s.J[f"finger5-1.{side}"][0]).normalized(); fwd = Vector(s.J[f"finger3-1.{side}"][0]-s.J[f"wrist.{side}"][0]).normalized(); th = Vector(s.J[f"finger1-3.{side}"][1]-s.J[f"finger2-1.{side}"][0]); palm = ax.cross(fwd); palm = palm if palm.dot(th) > 0 else -palm
        ax = ax if (Matrix.Rotation(.3, 3, ax) @ fwd).dot(palm) > 0 else -ax
        for f in range(2, 6):
            for j in (1, 2, 3): s.rot[f"finger{f}-{j}.{side}"] = Matrix.Rotation(math.radians(a*(1 if j < 3 else .7)), 3, ax)
        for j, k in ((2, 1), (3, 1)): s.rot[f"finger1-{j}.{side}"] = Matrix.Rotation(math.radians(thumb*k), 3, ax)
        return s
    def hand(s, side):
        """쥔 손의 가운데 위치와 자루 방향(새끼→검지)."""
        s.solve(); w = lambda b, t=0: s.G[b][0] @ Vector(s.J[b][t]-s.J[b][0])+s.G[b][1]; a, b = w(f"finger2-1.{side}"), w(f"finger5-1.{side}"); c, d = w(f"finger2-2.{side}", 1), w(f"finger5-2.{side}", 1); return (a+b+c+d)/4, (a-b).normalized()
    def pos(s, bone, t=0): s.solve(); return s.G[bone][0] @ Vector(s.J[bone][t]-s.J[bone][0])+s.G[bone][1]
    def ring(s, z0, band=.5, n=28, xmax=2.2, out=.12, bones=("spine", "pelvis", "root", "upperleg01")):
        """몸통을 z0(기본 자세 높이)에서 감는 고리의 점들."""
        p = s.skin(); nn = s.normals(p); f = base(); ids = np.array(sorted({i for k in f[2]["body"] for i in f[1][k]})); q = s.v0[ids]; ok = (abs(q[:, 2]-z0) < band) & (abs(q[:, 0]) < xmax) & np.array([any(s.dom[i].startswith(b) for b in bones) for i in ids]); ids = ids[ok]; q = s.v0[ids]; c = q.mean(0); an = np.arctan2(q[:, 1]-c[1], q[:, 0]-c[0]); R = []
        for i in range(n):
            t = -math.pi+2*math.pi*i/n; d = np.abs((an-t+math.pi) % (2*math.pi)-math.pi); w = np.exp(-(d/.16)**2-((q[:, 2]-z0)/(band*.6))**2)+1e-9; R.append(Vector((p[ids]*w[:, None]).sum(0)/w.sum()+(nn[ids]*w[:, None]).sum(0)/w.sum()*out))
        return R
    def shell(s, keep, off=.15, m="bronze", thick=.08, sub=1, name="armor", smooth=0, cuts=()):
        """몸 표면을 그대로 띄워 갑옷·옷을 만든다. keep(v0 중심, 주 뼈 이름)."""
        _, f, g, _, _ = base(); p = s.skin(); n = s.normals(p); fs = [k for k in g["body"] if keep(s.v0[f[k]].mean(0), s.dom[f[k][0]])]; used = sorted({i for k in fs for i in f[k]}); mp = {i: j for j, i in enumerate(used)}
        o = mesh([tuple(p[i]+n[i]*off) for i in used], [[mp[i] for i in f[k]] for k in fs]); o.name = name; o.data.materials.append(m if not isinstance(m, str) else mat(m))
        for q in o.data.polygons: q.use_smooth = True
        if smooth: x = o.modifiers.new("m", "SMOOTH"); x.iterations = smooth; x.factor = .5
        if cuts:  # (점, 바깥 방향) 평면으로 가장자리를 반듯하게 자른다
            bm = bmesh.new(); bm.from_mesh(o.data)
            for co, no in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
            bm.to_mesh(o.data); bm.free()
        x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = thick; x.offset = 1
        if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
        return o
    def band(s, part, side, t0, t1, off=.14, m="bronze", thick=.12):
        """팔다리에 두르는 띠·보호대. part: upperarm/lowerarm/upperleg/lowerleg, t0~t1: 그 마디에서의 구간(0~1)."""
        e = {"upperarm": "lowerarm01", "lowerarm": "wrist", "upperleg": "lowerleg01", "lowerleg": "foot"}[part]; a, b = s.pos(f"{part}01.{side}"), s.pos(f"{e}.{side}"); d = (b-a).normalized(); near = {"upperarm": ("upperarm", "lowerarm01"), "lowerarm": ("lowerarm", "wrist"), "upperleg": ("upperleg",), "lowerleg": ("lowerleg", "foot")}[part]
        return s.shell(lambda c, q: q.startswith(near) and q.endswith(side), off, m, thick, cuts=[(a.lerp(b, t0), -d), (a.lerp(b, t1), d)])
    def build(s, m="#C98F68", groups=("body",), keep=None, sub=1, name="body"):
        """피부 메시를 만든다. keep(중심좌표 v0, 주 뼈)이 False인 면은 뺀다."""
        _, f, g, uv, fuv = base(); p = s.skin(); s.P = p; fs = [k for q in groups for k in g[q]]
        if keep: fs = [k for k in fs if keep(s.v0[f[k]].mean(0), s.dom[f[k][0]])]
        used = sorted({i for k in fs for i in f[k]}); mp = {i: j for j, i in enumerate(used)}; o = mesh([tuple(p[i]) for i in used], [[mp[i] for i in f[k]] for k in fs]); o.name = name; s.used = used
        l = o.data.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv[[u for k in fs for u in fuv[k]]].ravel())
        if m: o.data.materials.append(m if not isinstance(m, str) else mat(m))
        for q in o.data.polygons: q.use_smooth = True
        if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
        return o
    def wear(s, path, m=None, sub=0, scale=1.):
        """MakeHuman 옷·머리·뿔(mhclo)을 몸에 맞춰 붙인다. 몸의 자세를 따라 휜다."""
        path = glob.glob(P+"/**/"+path+".mhclo", recursive=True)[0]; L = open(path, errors="ignore").read().split("\n"); sc = [1, 1, 1]; rows = []; on = False; objf = None; mtl = None
        for l in L:
            t = l.split()
            if not t or t[0][0] == "#": continue
            if t[0] == "obj_file": objf = l.split(None, 1)[1].strip()
            elif t[0] in ("x_scale", "y_scale", "z_scale"): a, b, d = int(t[1]), int(t[2]), float(t[3]); ax = {"x": 0, "y": 2, "z": 1}[t[0][0]]; sc["xyz".index(t[0][0])] = abs(s.v0[a][ax]-s.v0[b][ax])/d
            elif t[0] == "verts": on = True
            elif t[0] in ("delete_verts", "weights"): on = False
            elif on and t[0].lstrip("-").isdigit():
                if len(t) == 1: rows.append(((int(t[0]),)*3, (1, 0, 0), (0, 0, 0)))
                elif len(t) >= 9: rows.append((tuple(map(int, t[:3])), tuple(map(float, t[3:6])), tuple(map(float, t[6:9]))))
        ii = np.array([r[0] for r in rows]); ww = np.array([r[1] for r in rows]); dd = np.array([r[2] for r in rows])*np.array(sc)*scale; dd = np.stack([dd[:, 0], -dd[:, 2], dd[:, 1]], 1)
        v = (s.v0[ii]*ww[..., None]).sum(1)+dd; out = np.zeros_like(v); tw = np.zeros(len(v)); s.solve()
        for b, (i, k) in s.W.items():
            full = np.zeros(len(s.v0)); full[i] = k; kk = (full[ii]*np.abs(ww)).sum(1); h = kk > 1e-5
            if not h.any(): continue
            r, t = s.G[b]; out[h] += ((v[h]-s.J[b][0]) @ np.array(r).T+np.array(t))*kk[h, None]; tw[h] += kk[h]
        out /= np.maximum(tw, 1e-6)[:, None]; F = []; UV = []; fu = []
        for l in open(os.path.join(os.path.dirname(path), objf), errors="ignore"):
            t = l.split()
            if not t: continue
            if t[0] == "vt": UV.append((float(t[1]), float(t[2])))
            elif t[0] == "f": q = [c.split("/") for c in t[1:]]; F.append([int(c[0])-1 for c in q]); fu += [int(c[1])-1 if len(c) > 1 and c[1] else 0 for c in q]
        o = mesh([tuple(x) for x in out], F); o.name = os.path.basename(path)
        if UV: l = o.data.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array(UV)[fu].ravel())
        if m: o.data.materials.append(m if not isinstance(m, str) else mat(m))
        for q in o.data.polygons: q.use_smooth = True
        if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
        o["dir"] = os.path.dirname(path); return o
