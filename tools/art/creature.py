"""괴물 부품 — 피부·털·비늘·뿔·날개·무기. 단위는 1 = 10cm, 정면 -y."""
from anatomy import *
import kit
RNG = np.random.default_rng(5)
SK = P+"/makehuman_system_assets/skins/"
PH = os.environ.get("PH", "")
def img(path, raw=False):
    i = bpy.data.images.load(path, check_existing=True)
    if raw: i.colorspace_settings.name = "Non-Color"
    return i
def imean(i):
    c = i.copy(); c.scale(48, 48); a = np.array(c.pixels[:]).reshape(-1, 4); bpy.data.images.remove(c); a = a[a[:, :3].sum(1) > .05]; return np.maximum(a[:, :3].mean(0), .01)
def skin(hexc, tex=None, cav=1., rough=.62, metal=0., var=.07, scale=5, ao=.5, nor=None, nk=1., hue=.6, belly=None, spots=None, uvs=None, lum=1.):
    """피부 재질. tex는 색 변화만 빌리고 전체 색은 hexc로 맞춘다. cav는 근육 골의 그늘 세기.
    belly=(색, 축, 시작, 끝): 법선이 아래·앞을 보는 곳. spots=(색, 크기, 문턱): 얼룩."""
    m = bpy.data.materials.new("skin"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    g = N.new("ShaderNodeNewGeometry"); rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = lin(hexc)+[1]; col = rgb.outputs[0]
    def mix(a, c, f, mode="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode; L.new(a, x.inputs[6]) if hasattr(a, "links") else setattr(x.inputs[6], "default_value", a); L.new(c, x.inputs[7]) if hasattr(c, "links") else setattr(x.inputs[7], "default_value", c); L.new(f, x.inputs[0]) if hasattr(f, "links") else setattr(x.inputs[0], "default_value", f); return x.outputs[2]
    def rng(v, a, c, d, e):
        x = N.new("ShaderNodeMapRange"); L.new(v, x.inputs[0])
        for k, q in zip((1, 2, 3, 4), (a, c, d, e)): x.inputs[k].default_value = q
        return x.outputs[0]
    def noise_(sc, detail=3, vec=None): x = N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = sc/kit.U; x.inputs["Detail"].default_value = detail; L.new(vec or g.outputs["Position"], x.inputs["Vector"]); return x.outputs["Fac"]
    if spots: col = mix(col, lin(spots[0])+[1], rng(noise_(spots[1], 2), spots[2]-.03, spots[2]+.03, 0, 1))
    if belly:
        s = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], s.inputs[0]); col = mix(col, lin(belly[0])+[1], rng(s.outputs[belly[1]], belly[2], belly[3], 0, 1))
    if tex:
        i = img(tex); t = N.new("ShaderNodeTexImage"); t.image = i; k = imean(i); d = N.new("ShaderNodeVectorMath"); d.operation = "DIVIDE"; L.new(t.outputs[0], d.inputs[0]); d.inputs[1].default_value = k if hue else (k.mean(),)*3
        c = d.outputs[0]
        if lum != 1: q = N.new("ShaderNodeGamma"); q.inputs[1].default_value = lum; L.new(c, q.inputs[0]); c = q.outputs[0]
        col = mix(col, c, 1., "MULTIPLY")
    pt = rng(g.outputs["Pointiness"], .5-.05/max(cav, .1), .5+.06/max(cav, .1), 1-.5*min(cav, 1.4), 1+.32*min(cav, 1.4)) if cav else None; f = rng(noise_(scale), .3, .7, 1-var, 1+var)
    a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = .5*kit.U; a.samples = 5; ar = rng(a.outputs["AO"], 0, 1, 1-ao, 1); x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY"; L.new(f, x.inputs[0]); L.new(ar, x.inputs[1]); f = x.outputs[0]
    if pt: x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY"; L.new(f, x.inputs[0]); L.new(pt, x.inputs[1]); f = x.outputs[0]
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(col, v.inputs[0]); L.new(f, v.inputs["Scale"]); L.new(v.outputs[0], b.inputs["Base Color"])
    if nor: t = N.new("ShaderNodeTexImage"); t.image = img(nor, True); nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = nk; L.new(t.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs["Normal"])
    return m
def scales(c1, c2, belly=None, size=.7, rough=.42, dark=None, band=0, bump=.35):
    """비늘: UV(u = 길이 dm, v = 둘레 0~1) 기준 격자. band>0 이면 길이 방향 무늬."""
    m = bpy.data.materials.new("scales"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    uv = N.new("ShaderNodeUVMap"); s = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], s.inputs[0]); g = N.new("ShaderNodeNewGeometry")
    def M(op, a, c=None):
        x = N.new("ShaderNodeMath"); x.operation = op
        for i, q in enumerate((a, c)):
            if q is None: continue
            L.new(q, x.inputs[i]) if hasattr(q, "links") else setattr(x.inputs[i], "default_value", q)
        return x.outputs[0]
    def mix(a, c, f):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
        for i, q in ((6, a), (7, c), (0, f)): L.new(q, x.inputs[i]) if hasattr(q, "links") else setattr(x.inputs[i], "default_value", q)
        return x.outputs[2]
    v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 1/size; L.new(g.outputs["Position"], v.inputs["Vector"]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .55; L.new(g.outputs["Position"], n.inputs["Vector"])
    pat = n.outputs["Fac"]
    if band: pat = M("ADD", M("MULTIPLY", M("SINE", M("MULTIPLY", s.outputs[0], 6.283/band)), .32), M("ADD", M("MULTIPLY", M("SUBTRACT", n.outputs["Fac"], .5), .6), .5))
    x = N.new("ShaderNodeMapRange"); L.new(pat, x.inputs[0]); x.inputs[1].default_value = .47; x.inputs[2].default_value = .55; col = mix(lin(c1)+[1], lin(c2)+[1], x.outputs[0])
    sep = N.new("ShaderNodeSeparateColor"); L.new(v.outputs["Color"], sep.inputs[0]); jit = M("ADD", M("MULTIPLY", sep.outputs[0], .5), .75)
    if belly: d = M("ABSOLUTE", M("SUBTRACT", s.outputs[1], .5)); y = N.new("ShaderNodeMapRange"); L.new(d, y.inputs[0]); y.inputs[1].default_value = .13; y.inputs[2].default_value = .16; y.inputs[3].default_value = 1; y.inputs[4].default_value = 0; st = M("ADD", M("MULTIPLY", M("GREATER_THAN", M("FRACT", M("MULTIPLY", s.outputs[0], 1/(size*1.6))), .3), .28), .72); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = lin(belly); L.new(st, vm.inputs["Scale"]); 
    a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = .5*kit.U; a.samples = 5; ao = M("ADD", M("MULTIPLY", a.outputs["AO"], .5), .5); q = N.new("ShaderNodeVectorMath"); q.operation = "SCALE"; L.new(col, q.inputs[0]); L.new(jit, q.inputs["Scale"]); c = q.outputs[0]
    if belly: c = mix(c, vm.outputs[0], y.outputs[0])
    q = N.new("ShaderNodeVectorMath"); q.operation = "SCALE"; L.new(c, q.inputs[0]); L.new(ao, q.inputs["Scale"]); L.new(q.outputs[0], b.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .25; bp.invert = True; L.new(v.outputs["Distance"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
def glow(hexc, k=2.2):
    m = bpy.data.materials.new("glow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(hexc)+[1]; b.inputs["Emission Color"].default_value = lin(hexc)+[1]; b.inputs["Emission Strength"].default_value = k; return m
def paint(o, m): o.data.materials.clear(); o.data.materials.append(m if not isinstance(m, str) else mat(m)); return o

# ---------- 곡선 몸통 ----------
def spline(P_, n=60):
    P_ = [Vector(p) for p in P_]; Q = [P_[0]*2-P_[1]]+P_+[P_[-1]*2-P_[-2]]; o = []
    for i in range(n+1):
        t = i/n*(len(P_)-1); k = min(int(t), len(P_)-2); t -= k; a, b, c, d = Q[k:k+4]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def limb(pts, rad, m, n=None, seg=20, flat=1., up=(0, 0, 1), cap=True, spl=True, ripple=0):
    """pts를 지나는 매끈한 관. rad: 반지름 목록(보간) 또는 함수(t). UV u=길이(dm), v=둘레(0.5 = 배 쪽)."""
    C = spline(pts, n or max(12, len(pts)*10)) if spl else [Vector(p) for p in pts]; K = len(C); fr = rad if callable(rad) else (lambda t: float(np.interp(t, np.linspace(0, 1, len(rad)), rad))); V = []; F = []; uv = []; nrm = None; L = 0
    for i, c in enumerate(C):
        d = (C[min(i+1, K-1)]-C[max(i-1, 0)]).normalized()
        if nrm is None: u = Vector(up); nrm = (u-d*u.dot(d)); nrm = nrm.normalized() if nrm.length > 1e-3 else d.orthogonal().normalized()
        else: nrm = (nrm-d*nrm.dot(d)).normalized()
        bi = d.cross(nrm); r = fr(i/(K-1))*(1+ripple*math.sin(i*2.1)); L += (c-C[i-1]).length if i else 0
        for j in range(seg): a = 2*math.pi*j/seg; V.append(c+(nrm*math.cos(a)*flat+bi*math.sin(a))*r); uv.append((L, j/seg))
    for i in range(K-1):
        for j in range(seg): q = (j+1) % seg; F.append((i*seg+j, i*seg+q, (i+1)*seg+q, (i+1)*seg+j))
    if cap: F += [tuple(range(seg-1, -1, -1)), tuple(range((K-1)*seg, K*seg))]
    o = mesh(V, F); o.data.materials.append(m if not isinstance(m, str) else mat(m)); l = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): u = uv[vi]; w = 1. if len(p.vertices) == 4 and vi % seg == 0 and any(x % seg == seg-1 for x in p.vertices) else u[1]; l.data[li].uv = (u[0], w)
    return o
def horn_(pts, r, m="#E8DCC0", rings=0): return limb(pts, lambda t: r*(1-t)**.8+.02, m, 26, 14, ripple=.0 if not rings else rings)
def snakehead(pos, d, up=(0, 0, 1), s=1., m="#6E8F3F", mouth="#8E2F3B", eye="#FFD84A", jaw=24, fang=True, tongue=True, crest=0):
    """뱀 머리: 납작한 삼각 머리, 눈두덩, 벌어진 턱, 송곳니, 갈라진 혀."""
    d = Vector(d).normalized(); u = Vector(up); u = (u-d*u.dot(d)).normalized(); r = d.cross(u); T = lambda x, y, z: Vector(pos)+(d*x+r*y+u*z)*s
    def loft(prof, m_, seg=16, k=0.):
        V = []; F = []
        for x, w, h, z in prof:
            for j in range(seg): a = 2*math.pi*j/seg; V.append(T(x, w*math.cos(a), z+h*math.sin(a)*(1 if math.sin(a) > 0 else k)))
        n = len(prof)
        for i in range(n-1):
            for j in range(seg): q = (j+1) % seg; F.append((i*seg+j, i*seg+q, (i+1)*seg+q, (i+1)*seg+j))
        o = mesh(V, F+[tuple(range(seg-1, -1, -1)), tuple(range((n-1)*seg, n*seg))]); o.data.materials.append(m_ if not isinstance(m_, str) else mat(m_)); [setattr(p, "use_smooth", True) for p in o.data.polygons]; x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = 1; return o
    mm = m if not isinstance(m, str) else skin(m, cav=.6); a = math.radians(jaw)
    loft([(-.5, .42, .42, 0), (0, .62, .46, .02), (.5, .82, .46, .06), (.95, .74, .42, .1), (1.5, .5, .32, .08), (1.95, .36, .24, .04), (2.2, .2, .14, .03)], mm, k=.35)
    loft([(x*math.cos(a)+.0, w*.92, h, -.1-x*math.sin(a)) for x, w, h in ((-.3, .4, .1), (.3, .74, .12), (.9, .66, .1), (1.45, .46, .08), (1.95, .28, .06))], mm, k=-2.2)
    loft([(x*math.cos(a*.5), w*.8, .05, -.06-x*math.sin(a*.5)) for x, w in ((0, .5), (.7, .7), (1.3, .5), (1.7, .3))], mouth, k=1)
    for sg in (-1, 1):
        ball(*T(1.0, sg*.6, .34), .17*s, glow(eye, 1.2) if isinstance(eye, str) else eye); limb([T(.55, sg*.62, .42), T(1.0, sg*.66, .56), T(1.45, sg*.5, .4)], [.1*s, .15*s, .05*s], mm, 8, 8)
        if fang: horn_([T(1.75, sg*.2, -.02), T(1.8, sg*.2, -.3), T(1.68, sg*.19, -.56)], .075*s, "#FFF6E0"); ball(*T(2.1, sg*.1, .15), .035*s, "black")
    if tongue: y = -.12-.9*math.sin(a*.5); limb([T(1.2, 0, y), T(2.2, 0, y-.05), T(2.7, 0, y+.1)], [.07*s, .06*s, .05*s], "#D8323E", 8, 6); [limb([T(2.65, 0, y+.08), T(3.0, sg*.16, y+.02)], [.05*s, .02*s], "#D8323E", 5, 6, spl=False) for sg in (-1, 1)]
# ---------- 털 ----------
def fur(objs, cols, n=2500, L=.6, r=.09, flow=(0, .4, -1), lift=.35, mask=None, dens=None, bend=.5, seed=1, jit=.25, seg=4, sharp=1.):
    """표면에 털 다발을 심는다. cols: 어두운색→밝은색. mask(p,nrm)→길이 배율(0이면 안 남). flow: 털이 눕는 방향(벡터 또는 함수(p,n))."""
    rg = np.random.default_rng(seed); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); TV = []; TN = []
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); v = np.array([o.matrix_world @ q.co for q in me.vertices]); t = np.array([q.vertices for q in me.loop_triangles]); TV.append(v[t]); e.to_mesh_clear()
    T = np.concatenate(TV); c = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(c, axis=1); nm = c/np.maximum(A, 1e-9)[:, None]; ce = T.mean(1)
    k = np.array([mask(p, q) for p, q in zip(ce, nm)]) if mask else np.ones(len(T)); w = A*(k > 0); w = w/w.sum(); idx = rg.choice(len(T), n, p=w); a, b = rg.random(n), rg.random(n); sw = a+b > 1; a[sw], b[sw] = 1-a[sw], 1-b[sw]
    p = T[idx, 0]+(T[idx, 1]-T[idx, 0])*a[:, None]+(T[idx, 2]-T[idx, 0])*b[:, None]; q = nm[idx]; ln = L*k[idx]*(1+jit*rg.normal(size=n)).clip(.4, 1.7)
    fl = np.array([flow(Vector(x), Vector(y)) for x, y in zip(p, q)]) if callable(flow) else np.tile(np.array(flow, float), (n, 1)); fl = fl-q*(fl*q).sum(1)[:, None]*.9; fl /= np.maximum(np.linalg.norm(fl, axis=1), 1e-6)[:, None]; fl += rg.normal(size=(n, 3))*jit*.6
    d0 = fl*(1-lift)+q*lift; d0 /= np.linalg.norm(d0, axis=1)[:, None]; d1 = d0+np.array([0, 0, -bend]); d1 /= np.linalg.norm(d1, axis=1)[:, None]; sd = np.cross(d0, q); sd /= np.maximum(np.linalg.norm(sd, axis=1), 1e-6)[:, None]; cl = np.array([noise.noise(Vector(x)*.9/kit.U*4) for x in p])*1.1+rg.normal(size=n)*.35; bins = np.digitize(cl, np.linspace(-.55, .55, len(cols)+1)[1:-1])
    for ci, col in enumerate(cols):
        h = np.where(bins == ci)[0]
        if not len(h): continue
        V = []; F = []; m_ = len(h); R = r*(ln[h]/L)[:, None]**.5; o0 = p[h]-q[h]*.08; o1 = p[h]+d0[h]*ln[h][:, None]*.45; o2 = o1+d1[h]*ln[h][:, None]*.6; V = np.stack([o0+sd[h]*R, o0+q[h]*R*.8, o0-sd[h]*R, o1+sd[h]*R*.8, o1+q[h]*R*.8, o1-sd[h]*R*.8, o2], 1).reshape(-1, 3); b_ = np.arange(m_)*7
        F = np.concatenate([np.stack([b_, b_+1, b_+4, b_+3], 1), np.stack([b_+1, b_+2, b_+5, b_+4], 1)]).tolist()+np.concatenate([np.stack([b_+3, b_+4, b_+6], 1), np.stack([b_+4, b_+5, b_+6], 1), np.stack([b_+5, b_+3, b_+6], 1)]).tolist()
        o = mesh(V.tolist(), F); o.name = "fur"; o.data.materials.append(mat_fur(col)); [setattr(x, "use_smooth", True) for x in o.data.polygons]
def mat_fur(c):
    k = "fur"+c
    if k not in M: M[k] = skin(c, cav=0, var=.1, scale=6, rough=.85, ao=.45)
    return M[k]
# ---------- 물건 ----------
def frame(o_pos, z, x=(1, 0, 0)):
    """z축 방향이 z인 그룹."""
    z = Vector(z).normalized(); x = Vector(x); x = (x-z*x.dot(z)); x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized(); y = z.cross(x); g = group(); g.matrix_world = Matrix.Translation(o_pos) @ Matrix((x, y, z)).transposed().to_4x4(); return g
def beveled(pts, th, m, edge=.0): o = prism(pts, -th/2, th/2, m, 0); b = o.modifiers.new("b", "BEVEL"); b.width = th*.42; b.segments = 1; b.limit_method = "ANGLE"; return o
def labrys(L=16, s=1., wood="woodD", steel="iron", trim="gold"):
    """양날 도끼. 손잡이 가운데가 원점, 날은 xz 평면."""
    limb([(0, 0, -L*.45), (0, 0, L*.6)], [.26*s, .22*s], wood, 6, 12, spl=False); cyl(0, 0, -L*.47, .36*s, .5*s, trim); 
    for z in (-.8, -.3, .2, .7): cyl(0, 0, z*s*1.6, .3*s, .28*s, "#7C4A2E", n=14)
    z0 = L*.42; cyl(0, 0, z0-1.1*s, .42*s, 2.6*s, trim, n=16); horn_([(0, 0, z0+1.4*s), (0, 0, z0+2.9*s)], .3*s, steel)
    for g in (-1, 1):
        N_ = 12; ou = [(g*(1.6+1.7*math.cos(t))*s, z0+.2*s+3.0*math.sin(t)*s) for t in np.linspace(-1.25, 1.25, N_)]; inn = [(g*.3*s, z0+.9*s), (g*.3*s, z0-.5*s)]; q = (ou+inn) if g < 0 else (ou+inn)[::-1]; beveled(q, .42*s, steel)
def spear(L=22, m="bronze", wood="wood"):
    limb([(0, 0, -L*.4), (0, 0, L*.5)], [.16, .15], wood, 4, 10, spl=False); o = beveled([(0, L*.5+2.6), (-.55, L*.5+.7), (-.18, L*.5), (.18, L*.5), (.55, L*.5+.7)], .3, m); cyl(0, 0, L*.5-.5, .24, .7, m); horn_([(0, 0, -L*.4), (0, 0, -L*.4-1.1)], .2, m)
def aspis(r=3.6, face="red", trim="bronze", emblem=None):
    """둥근 방패: 앞면이 -y."""
    o = lathe(0, 0, 0, [(.01, .95)]+[(r*.88*math.sin(a), .95*math.cos(a)) for a in (.25, .5, .8, 1.1, 1.35)]+[(r*.9, .12)], face, 40); o.rotation_euler = (math.pi/2, 0, 0); q = lathe(0, 0, 0, [(r*.86, .1), (r*.9, .28), (r, .22), (r, 0), (r*.86, -.05)], trim, 40); q.rotation_euler = (math.pi/2, 0, 0)
    if emblem: emblem(r)
def drape(top, L, m, flare=.25, folds=5, amp=.16, hem=None, n=9, center=None, taper=1., seed=0, wind=(0, 0, 0)):
    """top 점들에서 늘어지는 천(주름 포함). L: 길이(수 또는 함수(i/n))."""
    c = Vector(center) if center is not None else sum(top, Vector())/len(top); K = len(top); V = []; F = []; sm = random.Random(seed); ph = sm.uniform(0, 6)
    for i, p in enumerate(top):
        out = Vector((p.x-c.x, p.y-c.y, 0)); out = out.normalized() if out.length > 1e-4 else Vector((0, -1, 0)); l = L(i/(K-1)) if callable(L) else L
        for j in range(n+1): t = j/n; w = math.sin(i/(K-1)*folds*2*math.pi+ph)*amp*t**.7; V.append(p+out*(flare*l*t**1.3+w*l*.35)+Vector((0, 0, -l*t))+Vector(wind)*t*t*l)
    for i in range(K-1):
        for j in range(n): a = i*(n+1)+j; F.append((a, a+n+1, a+n+2, a+1))
    o = mesh(V, F); o.name = "cloth"; o.data.materials.append(m if not isinstance(m, str) else mat(m)); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    if hem: o.data.materials.append(mat(hem)); [setattr(p, "material_index", 1) for p in o.data.polygons if p.index % n == n-1]
    x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .1; x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = 1; return o
def belt(R, m="#6B3F26", h=.5, th=.14, buckle="gold", disc=False):
    K = len(R); V = []; c = sum(R, Vector())/K; F = []
    for p in R:
        o = Vector((p.x-c.x, p.y-c.y, 0)).normalized(); V += [p+Vector((0, 0, -h/2)), p+o*th+Vector((0, 0, -h/2)), p+o*th+Vector((0, 0, h/2)), p+Vector((0, 0, h/2))]
    for i in range(K):
        j = (i+1) % K; F += [(i*4+a, j*4+a, j*4+(a+1) % 4, i*4+(a+1) % 4) for a in range(4)]
    fin(mesh(V, F), m, .04)
    if buckle: p = min(R, key=lambda q: q.y+abs(q.x)*.8); o = cyl(p.x, p.y-th*.2, p.z, h*.95, .22, buckle, n=20) if disc else lathe(p.x, p.y-th-.1, p.z, [(h*.8, 0), (h*.8, .2), (h*.62, .3), (h*.5, .2), (h*.3, .24), (.02, .34)], buckle, 20); o.rotation_euler = (math.pi/2, 0, 0)
def finish(name, w=160, h=144, ax=80, ay=112, rz=0, ppu=4.4, samples=16, lift=0., keep_z=None, shift=(0, 0), shelong=22):
    """지금까지 만든 모든 물체를 바닥에 세우고 건물과 같은 빛으로 렌더한다."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); z = 1e9
    for o in bpy.data.objects:
        if o.type == "MESH":
            e = o.evaluated_get(dg); me = e.to_mesh(); z = min(z, min(((o.matrix_world @ v.co).z for v in me.vertices), default=1e9)); e.to_mesh_clear()
    g = group(shift[0], shift[1], -(keep_z if keep_z is not None else z)+lift, math.radians(rz))
    for o in bpy.data.objects:
        if o.parent is None and o is not g: o.parent = g
    kit.ZK = kit.PPU/ppu; stage(w, h, ax, ay, samples, ppu=ppu)
    shot(name, shelong=shelong)
def begin(ppu=4.4): reset(); kit.U = kit.PPU/ppu
def scalp(b, line=1.3, back=.2, low=-.1, L=1., front=None):
    """머리카락이 나는 곳(머리 기준 좌표). front: 앞머리 아래 한계."""
    b.solve(); r, t = b.G["head"]; k = b.scl.get("head", 1); ri = r.inverted()
    def f(p, n): q = ri @ (Vector(p)-t); return L if (q.z > line or (q.y > back and q.z > low)) and q.length < 3.2 else 0
    return f
def local(b, bone):
    """bone 기준 좌표 → 월드 함수."""
    b.solve(); r, t = b.G[bone]; return lambda x, y, z: r @ Vector((x, y, z))+t
