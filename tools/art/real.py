"""실제 재질로 짓는 건물 키트 — 몬스터 그림체(차분한 색, 촘촘하고 뭉개진 질감)에 맞춘 재질과 부품.
질감 사진은 Poly Haven(CC0) 1k diffuse. 환경변수 TEX 폴더에 <이름>.jpg 로 둔다(목록은 CREDITS.md)."""
import os, math, random, bmesh
from kit import *
import kit, numpy as np
TEX = os.environ.get("TEX", os.path.join(OUT, "tex")); IM = {}
# 이름: (사진, 색, 사진 한 장이 덮는 크기, 요철, 대비, 때, 이끼)
MT = {
    "ashlar": ("white_sandstone_blocks_02", "#A89880", 1.5, .5, 1.25, .5, .25), "ashlarL": ("white_sandstone_blocks_02", "#C2B499", 1.7, .4, 1.1, .4, .12),
    "rubble": ("old_stone_wall", "#8F8371", 1.5, .6, 1.3, .5, .3), "rubbleD": ("rustic_stone_wall", "#75695A", 1.3, .6, 1.2, .5, .35),
    "lime": ("rock_face_03", "#C6B99F", 1.6, .35, .75, .45, .12), "limeD": ("rock_face_03", "#A2947C", 1.6, .4, .9, .5, .25), "marbleW": ("rock_face_03", "#D6CDBB", 1.8, .3, .55, .35, .05),
    "rockN": ("rock_face_03", "#8F8069", 1.3, .8, 1.5, .4, .45),
    "daub": ("worn_plaster_wall", "#BFA382", 2.2, .25, .9, .6, .12), "mudN": ("brown_mud_dry", "#9C7B57", 1.8, .35, .8, .5, .1), "stucco": ("damaged_plaster", "#C9B698", 2.6, .25, .8, .6, .08),
    "timber": ("rough_wood", "#6B513A", 1.1, .5, 1.3, .25, 0), "timberL": ("rough_wood", "#8E6F4E", 1.0, .45, 1.2, .2, 0), "timberD": ("rough_wood", "#4A382B", 1.1, .5, 1.3, .2, 0), "plank": ("weathered_planks", "#7A5C42", 1.2, .45, 1.2, .25, 0),
    "flag": ("cobblestone_floor_08", "#94897A", 2.0, .5, 1.2, .35, .35), "earth": ("dirt_floor", "#A48A66", 2.6, .3, 1.1, .35, .1), "soilN": ("farm_soil", "#6A4E36", 1.6, .6, 1.4, .3, 0),
    "bronzeN": ("rock_face_03", "#8A6A3C", 1.0, .2, .8, .3, .1), "ironN": ("rock_face_03", "#5C5F63", 1.0, .2, .8, .3, 0),
    "clothR": ("dirt_floor", "#8E3B31", 1.4, .2, .9, .45, 0), "clothB": ("dirt_floor", "#4A6078", 1.4, .2, .9, .45, 0), "clothN": ("dirt_floor", "#BCA988", 1.4, .2, .9, .45, 0), "clothP": ("dirt_floor", "#5F4465", 1.4, .2, .9, .45, 0),
    "clayN": ("dirt_floor", "#A5623F", .8, .2, .9, .4, 0), "sackN": ("dirt_floor", "#A88F66", .7, .4, 1.1, .4, 0), "hayN": ("thatch_roof_angled", "#B08F4E", .7, .7, 1.2, .2, 0),
    "dark": ("rock_face_03", "#2A211C", 1.0, .1, .6, 0, 0), "leafN": ("leafy_grass", "#6F8145", .55, .9, 1.5, 0, 0), "leafO": ("leafy_grass", "#8A9268", .55, .9, 1.4, 0, 0), "leafC": ("leafy_grass", "#4E6844", .5, .9, 1.5, 0, 0), "barkN": ("bark_brown_02", "#6E5C49", .8, .6, 1.3, 0, .1),
}
def image(n):
    if n not in IM:
        i = bpy.data.images.load(os.path.join(TEX, n+".jpg")); i.scale(512, 512); a = np.empty(512*512*4, np.float32); i.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]; a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); IM[n] = (i, a.mean(0))
    return IM[n]
def rm(name, vcol=False, uv=False):
    """실제 재질. vcol: 정점 색(기와 낱장·돌 하나하나의 색 차이)을 곱한다. uv: 경사면처럼 결 방향이 정해진 면."""
    key = f"{name}{'*' if vcol else ''}{'^' if uv else ''}"
    if key in M: return M[key]
    tex, hx, sc, bump, con, grime, moss = MT[name]; im, mean = image(tex)
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .86 if name not in ("bronzeN", "ironN") else .5; b.inputs["Metallic"].default_value = .45 if name in ("bronzeN", "ironN") else 0
    b.inputs["Specular IOR Level"].default_value = .2
    g = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo")
    def op(kind, a, c=None, clamp=False):
        x = N.new("ShaderNodeMath"); x.operation = kind; x.use_clamp = clamp
        for i, v in enumerate((a, c)):
            if v is None: continue
            L.new(v, x.inputs[i]) if hasattr(v, "links") else setattr(x.inputs[i], "default_value", v)
        return x.outputs[0]
    def rng(v, *k):
        x = N.new("ShaderNodeMapRange"); L.new(v, x.inputs[0])
        for i, q in enumerate(k): x.inputs[i+1].default_value = q
        return x.outputs[0]
    def mix(a, c, f, mode="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        for s, v in ((6, a), (7, c), (0, f)): L.new(v, x.inputs[s]) if hasattr(v, "links") else setattr(x.inputs[s], "default_value", v)
        return x.outputs[2]
    def nz(scale, det=3, sq=None):
        v = g.outputs["Position"]
        if sq: q = N.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY"; L.new(v, q.inputs[0]); q.inputs[1].default_value = sq; v = q.outputs[0]
        x = N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = det; L.new(v, x.inputs["Vector"]); return x.outputs["Fac"]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/sc,)*3; L.new(tc.outputs["UV" if uv else "Object"], mp.inputs[0]); cr = N.new("ShaderNodeCombineXYZ"); r = oi.outputs["Random"]
    [L.new(op("MULTIPLY", r, k), cr.inputs[i]) for i, k in enumerate((7.3, 3.1, 5.7))]; L.new(cr.outputs[0], mp.inputs["Location"])
    t = N.new("ShaderNodeTexImage"); t.image = im; t.projection = "FLAT" if uv else "BOX"; t.projection_blend = .15 if not uv else 0; L.new(mp.outputs[0], t.inputs[0])
    d = N.new("ShaderNodeVectorMath"); d.operation = "DIVIDE"; L.new(t.outputs[0], d.inputs[0]); d.inputs[1].default_value = tuple(mean); ga = N.new("ShaderNodeGamma"); ga.inputs[1].default_value = con; L.new(d.outputs[0], ga.inputs[0])
    col = mix(lin(hx)+[1], ga.outputs[0], 1., "MULTIPLY")
    if vcol: at = N.new("ShaderNodeVertexColor"); at.layer_name = "Col"; col = mix(col, at.outputs[0], 1., "MULTIPLY")
    # 때: 세로로 흘러내린 자국 + 넓은 얼룩
    f = op("MULTIPLY", rng(nz(1.3), .3, .7, 1-.32*grime, 1+.2*grime), rng(nz(3.2, 2, (2.6, 2.6, .5)), .35, .65, 1-.3*grime, 1+.1*grime))
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .6; ao.samples = 6; f = op("MULTIPLY", f, rng(ao.outputs["AO"], 0, 1, .32, 1.05)); f = op("MULTIPLY", f, rng(g.outputs["Pointiness"], .44, .58, .62, 1.28))
    f = op("MULTIPLY", f, rng(r, 0, 1, .9, 1.08))
    if moss: s = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], s.inputs[0]); k = op("MULTIPLY", rng(nz(2.6, 4), .5, .62, 0, 1), rng(s.outputs[2], -.2, .7, .35, 1)); col = mix(col, lin("#5D6238")+[1], op("MULTIPLY", k, moss*1.8, True))
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(col, v.inputs[0]); L.new(f, v.inputs["Scale"]); L.new(v.outputs[0], b.inputs["Base Color"])
    if bump: bw = N.new("ShaderNodeRGBToBW"); L.new(t.outputs[0], bw.inputs[0]); bn = N.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bump; bn.inputs["Distance"].default_value = .05; L.new(bw.outputs[0], bn.inputs["Height"]); L.new(bn.outputs[0], b.inputs["Normal"])
    if name in ("ear", "blade", "straw") or name.startswith("lf_"):  # 얇은 잎·이삭은 하늘을 보는 것처럼 빛을 받게 해 검게 뭉치지 않도록 한다
        c = N.new("ShaderNodeVectorMath"); c.operation = "ADD"; L.new(g.outputs["Normal"], c.inputs[0]); c.inputs[1].default_value = (0, 0, {"straw": .3}.get(name, 1.6)); q = N.new("ShaderNodeVectorMath"); q.operation = "NORMALIZE"; L.new(c.outputs[0], q.inputs[0]); L.new(q.outputs[0], b.inputs["Normal"])
        if name != "straw": ao.inputs["Distance"].default_value = .22; b.inputs["Emission Strength"].default_value = .16; L.new(v.outputs[0], b.inputs["Emission Color"])
    M[key] = m; return m
def paintmesh(o, cols):
    """면마다 색(1.0 = 원래 색)을 정점 색으로 넣는다."""
    a = o.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); i = 0; buf = []
    for p, c in zip(o.data.polygons, cols): buf += [*c, 1]*p.loop_total
    a.data.foreach_set("color", buf)
CL = {}
def cloud(s):
    if s not in CL or CL[s].name not in bpy.data.textures: t = bpy.data.textures.new(f"c{s}", "CLOUDS"); t.noise_scale = s; t.noise_depth = 2; CL[s] = t
    return CL[s]
def wear(o, amp=.05, size=.35, bev=.05, lv=4):
    """닳고 울퉁불퉁한 모서리: 모서리를 깎고 잘게 나눈 뒤 구름 무늬로 민다."""
    [o.modifiers.remove(m) for m in list(o.modifiers)]
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    if amp: s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = lv; d = o.modifiers.new("d", "DISPLACE"); d.texture = cloud(size); d.texture_coords = "GLOBAL"; d.strength = amp; d.mid_level = .5
    return o
def B(x, y, z, w, d, h, m, rz=0, taper=1, amp=.045, size=.35, bev=None, lv=4): return wear(box(x, y, z, w, d, h, rm(m), 0, rz, taper), amp, size, min(.045, w/4, d/4, h/4) if bev is None else bev, lv)
def C(x, y, z, r, h, m, r2=None, n=18, amp=.03): return wear(cyl(x, y, z, r, h, rm(m), r2, n, 0), amp, .3, .02, 3)
def beam(p, q, r, m="timber", r2=None, amp=.02): return wear(tube(p, q, r, rm(m), r2, 8), amp, .25, 0, 2)
def J(r, k, g=.0): v = r.uniform(1-k, 1+k); return (v*(1+r.uniform(-g, g)), v, v*(1-r.uniform(-g, g)))
TILE = {"clay": ["#8C4A32", "#9A5638", "#7C4230", "#A8674A", "#6E4334", "#94603F"], "slate": ["#606A72", "#6C767B", "#535C64", "#7B8485", "#5C666C", "#6E7872"]}
MT["tileN"] = ("dirt_floor", "#FFFFFF", .5, .3, .9, .55, .32)
def shingles(P0, U, V, lu, lv, kind="clay", seed=1, sag=.07, a=.15, c=.2, r=.055):
    """P0에서 U(용마루 방향)·V(처마 방향)로 펼친 지붕면에 수키와를 한 장씩 얹는다. 낱장마다 색·높이·틀어짐이 다르다."""
    rd = random.Random(seed); U, V = Vector(U).normalized(), Vector(V).normalized(); W = V.cross(U); W = W if W.z > 0 else -W; vs = []; fs = []; cs = []; nu, nv = max(2, round(lu/a)), max(2, round(lv/c)); du, dv = lu/nu, lv/nv
    P = Vector(P0); base = [lin(h) for h in TILE[kind]]
    def low(u, v): return -sag*math.sin(math.pi*min(1, max(0, u/lu)))*(1-.4*v/lv)+.05*(noise.noise(Vector((u*1.1+seed, v*1.3, seed*3.1))))
    for j in range(nv):
        for i in range(nu):
            if rd.random() < .012: continue
            u0, v0 = (i+.5)*du+rd.uniform(-.012, .012), j*dv+rd.uniform(-.02, .02); tw = rd.uniform(-.05, .05); lift = rd.uniform(0, .012); col = rd.choice(base); k = rd.uniform(.72, 1.22)*(1+.35*noise.noise(Vector((u0*.9, v0*.9, seed)))); b0 = len(vs)
            for e in (0, 1):
                vv = v0+e*dv*1.12; h0 = .035 if e else .0
                for q in range(5): t = math.pi*q/4; uu = u0-math.cos(t)*r*1.12+tw*(e-.5)*dv; vs.append(tuple(P+U*uu+V*vv+W*(low(u0, vv)+math.sin(t)*r*.85+h0+lift)))
            for q in range(4): fs.append((b0+q, b0+q+1, b0+q+6, b0+q+5)); cs.append([x*k for x in col])
            fs.append((b0+5, b0+6, b0+7, b0+8, b0+9)); cs.append([x*k*.45 for x in col])
    nx, ny = 14, 6; b0 = len(vs)
    for j in range(ny+1):
        for i in range(nx+1): u, v = lu*i/nx, lv*1.02*j/ny; vs.append(tuple(P+U*u+V*v+W*(low(u, v)-.005)))
    for j in range(ny):
        for i in range(nx): q = b0+j*(nx+1)+i; fs.append((q, q+1, q+nx+2, q+nx+1)); cs.append([x*.42 for x in base[2]])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("tileN", True)); return o
def tiled(x, y, z, w, d, h, wallm, kind="clay", over=.18, rz=0, seed=1, sag=.07, gab=None, a=.15):
    """기와 박공지붕. 용마루는 y축(rz로 회전), 박공벽은 wallm."""
    g = group(x, y, z, rz); X, D = w/2+over, d/2+over
    with into(g):
        o = prism([(-w/2, -.02), (w/2, -.02), (0, h*w/(2*X)-.02)], -d/2, d/2, rm(gab or wallm), 0); wear(o, .02, .3, 0, 3); L = math.hypot(X, h)
        for s in (-1, 1): shingles((0, -D, h+.03), (0, 1, 0), (s*X, 0, -h), 2*D, L, kind, seed+s, sag, a)
        rd = random.Random(seed); n = round(2*D/.2); base = [lin(c) for c in TILE[kind]]
        for i in range(n):
            t = (i+.5)/n; yy = -D+2*D*t; zz = h+.05-sag*math.sin(math.pi*t); o = tube((0, yy-D/n*1.1, zz), (0, yy+D/n*1.1, zz+rd.uniform(-.01, .02)), .085, rm("tileN", True), .075, 10); c = rd.choice(base); k = rd.uniform(.7, 1.1); paintmesh(o, [[q*k for q in c]]*len(o.data.polygons))
        for s in (-1, 1): 
            for e in (-1, 1): beam((0, e*(D-.05), h-.05), (s*(X-.02), e*(D-.05), -.07), .045, "timber")
            for i in range(max(3, round(d/.42))): yy = -d/2+d*(i+.5)/max(3, round(d/.42)); beam((s*w*.4, yy, h*.12), (s*(X-.04), yy, -.09), .035, "timberD", amp=0)
    return g
def thatched(x, y, z, w, d, h, wallm, over=.26, rz=0, seed=1, sag=.08):
    """두툼한 이엉 지붕: 볏단을 층층이 겹치고 처마 끝을 거칠게 풀어 놓는다."""
    g = group(x, y, z, rz); X, D = w/2+over, d/2+over; rd = random.Random(seed); L = math.hypot(X, h); base = [lin(c) for c in ("#8C7448", "#7A6440", "#9E8655", "#6A5838", "#A08A5E")]; MT["straw"] = ("thatch_roof_angled", "#FFFFFF", .8, .6, 1.1, .5, .2)
    with into(g):
        wear(prism([(-w/2, -.02), (w/2, -.02), (0, h*w/(2*X)-.02)], -d/2, d/2, rm(wallm), 0), .02, .3, 0, 3)
        for s in (-1, 1):
            V = Vector((s*X, 0, -h)).normalized(); W = Vector((s*h, 0, X)).normalized(); vs = []; fs = []; cs = []; rows = 7
            for j in range(rows):
                n = round(2*D/.07)
                for i in range(n):
                    yy = -D+2*D*(i+rd.random())/n; v0 = L*j/rows-.05; ln = L/rows*rd.uniform(1.25, 1.75); lo = -sag*math.sin(math.pi*(yy+D)/(2*D)); wd = rd.uniform(.03, .06); dy = rd.uniform(-.05, .05); P = Vector((0, yy, h+lo)); th = rd.uniform(.09, .14); b0 = len(vs); c = rd.choice(base); k = rd.uniform(.7, 1.25)*(1+.3*noise.noise(Vector((yy, j*.4, seed*2.2))))
                    for e, (vv, up, ww) in enumerate(((v0, th*.55, wd), (v0+ln*.6, th*1.15, wd), (v0+ln, th*.55, wd*.55))):
                        for q in (-1, 0, 1): vs.append(tuple(P+V*vv+W*(up+(.022 if q == 0 else 0))+Vector((0, q*ww+dy*e*.5, 0))))
                    for e in (0, 1):
                        for q in (0, 1): t = b0+e*3+q; fs.append((t, t+1, t+4, t+3)); cs.append([x*k*(1 if e == 0 else .82) for x in c])
            for e, (yy) in enumerate(np.linspace(-D+.04, D-.04, 12)[:-1]):
                y1 = yy+(2*D-.08)/11; b0 = len(vs); l0, l1 = [-sag*math.sin(math.pi*(q+D)/(2*D)) for q in (yy, y1)]
                for q, l in ((yy, l0), (y1, l1)): vs += [tuple(Vector((0, q, h+l))+W*.08), tuple(Vector((0, q, h+l))+V*L*.98+W*.05), tuple(Vector((0, q, h+l))+V*L*.98-W*.06), tuple(Vector((0, q, h+l))-W*.05)]
                fs += [(b0, b0+1, b0+5, b0+4), (b0+1, b0+2, b0+6, b0+5), (b0+2, b0+3, b0+7, b0+6)]; cs += [[x*.5 for x in base[1]]]*3
                if e in (0, 10): q = b0 if e == 0 else b0+4; fs.append((q, q+1, q+2, q+3)); cs.append([x*.6 for x in base[1]])
            o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("straw", True))
        n = 9
        for i in range(n): t = (i+.5)/n; yy = -D+2*D*t; o = tube((0, yy-D/n*1.2, h+.11-sag*math.sin(math.pi*t)), (0, yy+D/n*1.2, h+.11-sag*math.sin(math.pi*t)), .1+rd.uniform(-.01, .02), rm("straw", True), n=8); c = rd.choice(base); paintmesh(o, [[q*.9 for q in c]]*len(o.data.polygons)); wear(o, .05, .15, 0, 2)
        for i in range(5): t = (i+.5)/5; yy = -D+2*D*t; [beam((q*.12, yy, h+.26-sag*math.sin(math.pi*t)), (-q*.3, yy+.05, h-.05), .022, "timberD", amp=0) for q in (-1, 1)]
    return g
def opening(x, y, z, w, h, face="-y", shut=True, m="timber", lintel="limeD", deep=.1):
    """창·문: 어두운 구멍 + 돌 인방 + 낡은 나무 덧문."""
    g = group(x, y, z, 0 if face == "-y" else math.pi/2)
    with into(g):
        box(0, .02, 0, w, .06, h, rm("dark"), 0); B(0, -.0, h, w+.18, .12, .1, lintel, amp=.02, lv=3); B(0, -.0, -.06, w+.14, .13, .06, lintel, amp=.02, lv=3)
        if shut: [wear(box(s*(w/2+w*.24), -.035, .0, w*.46, .035, h*.98, rm("plank"), 0), .015, .3, 0, 2) for s in (-1, 1)]
    return g
def doorway(x, y, z, w, h, face="-y", m="plank", frame="limeD", ajar=False):
    g = group(x, y, z, 0 if face == "-y" else math.pi/2)
    with into(g):
        box(0, .02, 0, w, .06, h, rm("dark"), 0); [B(s*(w/2+.06), 0, 0, .12, .14, h, frame, amp=.02, lv=3) for s in (-1, 1)]; B(0, 0, h, w+.36, .16, .14, frame, amp=.03, lv=3); B(0, -.08, -.03, w+.2, .26, .06, frame, amp=.02, lv=3)
        wear(box(-w*.24 if ajar else 0, -.03, 0, w*.5 if ajar else w*.96, .04, h*.97, rm(m), 0), .015, .3, 0, 2); [box(-w*.24 if ajar else 0, -.055, h*q, w*.5 if ajar else w*.94, .02, .045, rm("ironN"), 0) for q in (.22, .72)]
    return g
def pillar(x, y, z, h, r, m="lime", flutes=14, base=True):
    """닳은 도리스식 기둥: 배흘림, 홈, 이어 붙인 돌 마디."""
    K = 9; Nn = flutes*2; v = []; f = []; rd = random.Random(int(x*91+y*57))
    for k in range(K+1):
        t = k/K; rr = r*(1-.2*t**1.6)*(1+.012*math.sin(t*math.pi))*(1-.035*(k in (3, 6)))
        for i in range(Nn): a = 2*math.pi*i/Nn; q = rr*(1 if i % 2 else .9); v.append((q*math.cos(a), q*math.sin(a), t*h*.88))
    for k in range(K):
        for i in range(Nn): j = (i+1) % Nn; f.append((k*Nn+i, k*Nn+j, (k+1)*Nn+j, (k+1)*Nn+i))
    o = mesh(v, f); o.location = (x, y, z); o.rotation_euler = (rd.uniform(-.008, .008), rd.uniform(-.008, .008), rd.uniform(0, 1)); o.data.materials.append(rm(m)); wear(o, .02, .25, 0, 1)
    c = lathe(x, y, z+h*.87, [(r*.8, 0), (r*.9, h*.02), (r*1.3, h*.06), (r*1.32, h*.07)], rm(m), 16); wear(c, .01, .3, 0, 1); B(x, y, z+h*.935, r*2.75, r*2.75, h*.065, m, amp=.012, lv=2, bev=.015)
def steps(x, y, z, w, n, rise, run, m="limeD"):
    for i in range(n): B(x, y+i*run+run*.5, z, w*(1+.02*((i*7) % 3-1)), run*1.08, rise*(i+1), m, amp=.035, bev=.03, lv=3)
def yard(pts, m="earth", h=.05, seed=1, fade=.0):
    """불규칙한 마당: 네모 판이 아니라 밟혀 다져진 흙·돌바닥."""
    rd = random.Random(seed); n = len(pts); P = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i+1) % n]); k = max(2, int((b-a).length/.3))
        for j in range(k): t = j/k; p = a.lerp(b, t); q = noise.noise(Vector((p.x*1.3, p.y*1.3, seed)))*.34+rd.uniform(-.05, .05); P.append(p+p.normalized()*q)
    c = Vector((0, 0)); R = [1, .97, .8, .5, .2]; H = [-.02, h*.7, h, h, h]; v = [(p.x*r, p.y*r, z+.02*noise.noise(Vector((p.x*r*2, p.y*r*2, seed)))) for r, z in zip(R, H) for p in P]; f = []; N_ = len(P)
    for k in range(len(R)-1):
        for i in range(N_): j = (i+1) % N_; f.append((k*N_+i, k*N_+j, (k+1)*N_+j, (k+1)*N_+i))
    f.append(tuple((len(R)-1)*N_+i for i in range(N_))); o = mesh(v, f); o.data.materials.append(rm(m)); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def boulder(x, y, z, r, seed=0, m="rockN", sq=(1.1, .95, .8)):
    o = blob(x, y, z, r, rm(m), sq, .26, 1.2, 4, seed, False); d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("v", "VORONOI"); t.noise_scale = .5; t.distance_metric = "DISTANCE"; d.texture = t; d.texture_coords = "GLOBAL"; d.strength = -.22*r; d.mid_level = .3; return o
def scatter(n, x0, y0, x1, y1, z, r=(.03, .09), seed=1, m="limeD"):
    rd = random.Random(seed)
    for i in range(n): q = rd.uniform(*r); o = blob(rd.uniform(x0, x1), rd.uniform(y0, y1), z+q*.3, q, rm(m), (1.2, 1, .7), .25, 1.4, 1, i+seed)
def leaves(x, y, z, r, m="leafN", n=420, sq=(1, 1, .85), seed=0, s=.07):
    """잎 뭉치: 잎 조각 수백 장을 공 표면에 흩뿌린다."""
    rd = random.Random(seed); vs = []; fs = []; cs = []; core = blob(x, y, z, r*.8, rm(m), sq, .2, 1.6, 3, seed); hx = MT[m][1]; MT["lf_"+m] = (MT[m][0], "#FFFFFF", .5, .3, 1.1, 0, 0); c0 = lin(hx)
    for i in range(n):
        d = Vector((rd.gauss(0, 1), rd.gauss(0, 1), rd.gauss(0, 1))).normalized(); rr = r*rd.uniform(.72, 1.06)*(1+.3*noise.noise(d*1.7+Vector((seed, 0, 0)))); p = Vector((x+d.x*rr*sq[0], y+d.y*rr*sq[1], z+d.z*rr*sq[2])); u = d.cross(Vector((rd.gauss(0, 1), rd.gauss(0, 1), rd.gauss(0, 1)))).normalized(); w = (d*.5+u.cross(d)).normalized(); q = s*rd.uniform(.6, 1.3); b = len(vs); vs += [tuple(p-u*q*.5), tuple(p+w*q), tuple(p+u*q*.5), tuple(p-w*q*.8)]; fs.append((b, b+1, b+2, b+3)); k = rd.uniform(.6, 1.35)*(.8+.35*max(0, d.z)); cs.append([c0[0]*k*rd.uniform(.9, 1.2), c0[1]*k, c0[2]*k])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("lf_"+m, True)); return o
def oliveT(x, y, z=0, s=1, seed=0, m="leafO"):
    rd = random.Random(seed); top = Vector((x+rd.uniform(-.1, .1)*s, y+rd.uniform(-.1, .1)*s, z+.62*s)); beam((x, y, z-.03), top, .1*s, "barkN", .06*s, .05); n = 5
    for i in range(n): a = i*2*math.pi/n+seed; k = .32*s; p = top+Vector((k*math.cos(a), k*math.sin(a), rd.uniform(.12, .36)*s)); beam(top, p, .045*s, "barkN", .02*s, .02); leaves(*p, .3*s*rd.uniform(.85, 1.15), m, int(200*s*s)+60, (1.05, 1.05, .8), seed*9+i, .075*s)
    leaves(top.x, top.y, top.z+.42*s, .32*s, m, int(220*s*s)+60, (1.1, 1.1, .8), seed*9+7, .075*s)
def cypressT(x, y, z=0, h=2., seed=0): beam((x, y, z-.03), (x, y, z+.35), .06, "barkN"); [leaves(x+.02*math.sin(i*2), y, z+h*(.2+.75*i/6), h*.13*math.sin(math.pi*(.18+.72*i/6))**.7+.02, "leafC", int(170*h/2), (1, 1, 1.7), seed*7+i, .06) for i in range(7)]
def bushT(x, y, z=0, s=.3, seed=0, m="leafN"): leaves(x, y, z+s*.55, s, m, 240, (1.15, 1.1, .75), seed, .07)
def jar(x, y, z=0, s=1, m="clayN"): return wear(lathe(x, y, z, [(.05*s, 0), (.13*s, .12*s), (.17*s, .28*s), (.12*s, .4*s), (.06*s, .46*s), (.06*s, .52*s), (.09*s, .55*s)], rm(m), 16), .015, .2, 0, 1)
def cask(x, y, z=0, r=.2, h=.44):
    wear(lathe(x, y, z, [(r*.8, 0), (r, h*.3), (r, h*.7), (r*.8, h)], rm("plank"), 16), .015, .2, 0, 1); [cyl(x, y, z+h*t-.02, r*.95, .04, rm("ironN"), n=16, bev=0) for t in (.2, .8)]
def chest(x, y, z=0, s=.36, rz=0): B(x, y, z, s, s, s*.9, "plank", rz, amp=.02, lv=3); g = group(x, y, z, rz); 
def sackT(x, y, z=0, s=1, seed=0): blob(x, y, z+.13*s, .19*s, rm("sackN"), (1, .9, .95), .14, 1.5, 3, seed); cyl(x, y, z+.27*s, .05*s, .08*s, rm("sackN"), .08*s, 10, 0)
def cloth(x, y, z, w, h, m="clothR", face="-y", seed=1, tatter=.1):
    """벽이나 장대에 걸린 낡은 천: 주름지고 아랫단이 해졌다."""
    rd = random.Random(seed); g = group(x, y, z, 0 if face == "-y" else math.pi/2); nx, ny = 9, 9; v = []; f = []
    with into(g):
        e = [rd.uniform(0, tatter) for _ in range(nx+1)]
        for j in range(ny+1):
            for i in range(nx+1): t, u = j/ny, i/nx; v.append(((u-.5)*w*(1-.06*t), -.04-.05*t*math.sin(u*9+seed)-.02*t, -t*(h-e[i])))
        for j in range(ny):
            for i in range(nx): q = j*(nx+1)+i; f.append((q, q+1, q+nx+2, q+nx+1))
        o = mesh(v, f); o.data.materials.append(rm(m)); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02; [setattr(p, "use_smooth", True) for p in o.data.polygons]; beam((-w*.58, -.04, .01), (w*.58, -.04, .01), .028, "timberD", amp=0)
    return g
def pennon(x, y, z, h=1.1, m="clothR", w=.5, seed=1):
    beam((x, y, z), (x+.02, y, z+h), .03, "timberD", .02, 0); v = []; f = []; n = 10
    for i in range(n+1): t = i/n; yy = .07*math.sin(t*6+seed)*t; v += [(x+t*w, y+yy, z+h-.04-.1*t), (x+t*w*.94, y+yy*1.2, z+h-.38+.04*t)]
    for i in range(n): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    o = mesh(v, f); o.data.materials.append(rm(m)); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02
def aspisN(x, y, z, r=.22, m="clothR", face="-y"):
    g = group(x, y, z, 0 if face == "-y" else math.pi/2)
    with into(g): [setattr(cyl(0, 0, 0, rr, d, rm(mm), n=20, bev=.015), "rotation_euler", (math.pi/2, 0, 0)) for rr, d, mm in ((r, .05, "bronzeN"), (r*.82, .07, m), (r*.28, .1, "bronzeN"))]
def grain(x, y, z, w, d, seed=1, h=(.34, .52), dens=1.5, cols=("#CFAE62", "#DCBD74", "#BC9A50", "#E3C988"), cut=None):
    """밀밭: 줄기 하나하나가 기울고 색이 다르다."""
    rd = random.Random(seed); vs = []; fs = []; cs = []; MT["ear"] = ("thatch_roof_angled", "#FFFFFF", .5, .3, .9, .1, 0); cc = [lin(c) for c in cols]
    for i in range(int(w*d*260*dens)):
        px, py = x+rd.uniform(-w/2, w/2), y+rd.uniform(-d/2, d/2)
        if cut and cut(px, py): continue
        row = .5+.5*math.cos((px-x)*2*math.pi/.34)
        if rd.random() > .35+.65*row: continue
        H = rd.uniform(*h)*(1+.25*noise.noise(Vector((px*.8, py*.8, seed)))); lx, ly = .1+rd.uniform(-.06, .08)+.08*noise.noise(Vector((px, py, 3))), rd.uniform(-.07, .07); c = rd.choice(cc); k = rd.uniform(.7, 1.2); b = len(vs); q = .014
        vs += [(px-q, py-q, z), (px+q, py+q, z), (px+lx+q, py+ly+q, z+H*.72), (px+lx-q, py+ly-q, z+H*.72)]; fs.append((b, b+1, b+2, b+3)); cs.append([e*k*.55 for e in c]); e = .05; b += 4
        vs += [(px+lx-e, py+ly-e, z+H*.7), (px+lx+e, py+ly+e, z+H*.7), (px+lx*1.5+e*.6, py+ly*1.4+e*.6, z+H), (px+lx*1.5-e*.6, py+ly*1.4-e*.6, z+H)]; fs.append((b, b+1, b+2, b+3)); cs.append([e_*k for e_ in c])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("ear", True)); return o
def turf(x, y, z, r, n=60, seed=1, cols=("#6B7A42", "#7E8A50", "#59683A")):
    rd = random.Random(seed); vs = []; fs = []; cs = []; MT["blade"] = ("leafy_grass", "#FFFFFF", .5, .2, .8, 0, 0); cc = [lin(c) for c in cols]
    for i in range(n):
        a, q = rd.uniform(0, 6.3), r*math.sqrt(rd.random()); px, py = x+q*math.cos(a), y+q*math.sin(a); h = rd.uniform(.08, .2); t = rd.uniform(0, 6.3); b = len(vs); c = rd.choice(cc); k = rd.uniform(.75, 1.2); vs += [(px-.02, py-.02, z), (px+.02, py+.02, z), (px+.08*math.cos(t), py+.08*math.sin(t), z+h)]; fs.append((b, b+1, b+2)); cs.append([e*k for e in c])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("blade", True)); return o
def palisade(x0, y0, x1, y1, z=0, h=.42, seed=1):
    rd = random.Random(seed); L = math.hypot(x1-x0, y1-y0); n = max(1, round(L/.5)); P = []
    for i in range(n+1): t = i/n; p = (x0+(x1-x0)*t+rd.uniform(-.03, .03), y0+(y1-y0)*t+rd.uniform(-.03, .03)); q = h*rd.uniform(.85, 1.15); beam((*p, z-.03), (p[0]+rd.uniform(-.04, .04), p[1]+rd.uniform(-.04, .04), z+q), .045, "timber"); P.append((p, q))
    for k in (.4, .8): [beam((*a, z+qa*k+rd.uniform(-.03, .03)), (*b, z+qb*k+rd.uniform(-.03, .03)), .028, "timberL", amp=.01) for (a, qa), (b, qb) in zip(P, P[1:])]
def torch(x, y, z, h=.9): beam((x, y, z), (x, y, z+h), .035, "timberD", amp=0); lathe(x, y, z+h, [(.05, 0), (.11, .1), (.1, .12)], rm("ironN"), 10); lathe(x, y, z+h+.1, [(.07, 0), (.075, .06), (.005, .24)], "fireN", 8)
kit.PAL["fireN"] = ("#D98A3A", .7, 0, .25, 6, 0)
def roundroof(x, y, z, prof, kind="clay", seed=1, a=.15, c=.2, knob=True):
    """둥근 지붕(원뿔·돔). prof: (반지름, 높이) 목록을 위에서 아래로. 줄마다 기와 수를 줄여 가며 낱장으로 얹는다."""
    rd = random.Random(seed); base = [lin(q) for q in TILE[kind]]; vs = []; fs = []; cs = []; P = [Vector(p) for p in prof]; L = [0]
    for p, q in zip(P, P[1:]): L.append(L[-1]+(q-p).length)
    def at(s):
        s = max(0, min(L[-1]*1.0, s)); i = max(k for k in range(len(P)-1) if L[k] <= s+1e-9); t = (s-L[i])/max(1e-6, L[i+1]-L[i]); d = (P[i+1]-P[i]).normalized(); return P[i].lerp(P[i+1], t), Vector((-d.y, d.x)) if d.x > 0 or d.y > 0 else Vector((-d.y, d.x))
    n = max(3, round(L[-1]/c)); dl = L[-1]/n
    for j in range(n):
        pb, _ = at((j+1)*dl); m = max(6, round(2*math.pi*pb.x/a)); off = rd.random()
        for i in range(m):
            an = 2*math.pi*(i+off)/m; col = rd.choice(base); k = rd.uniform(.72, 1.2)*(1+.3*noise.noise(Vector((math.cos(an)*1.5, math.sin(an)*1.5, j*.5+seed)))); b = len(vs); half = math.pi/m*1.04
            for e in (0, 1):
                p, nr = at((j+e*1.12)*dl-(.0 if e else .02)); h0 = .035 if e else 0
                for q in range(4): t = q/3; aa = an-half+2*half*t; up = math.sin(math.pi*t)*.045+h0+rd.uniform(0, .006); r = p.x+abs(nr.x)*up; vs.append((x+r*math.cos(aa), y+r*math.sin(aa), z+p.y+abs(nr.y)*up))
            for q in range(3): fs.append((b+q, b+q+1, b+q+5, b+q+4)); cs.append([v*k for v in col])
            fs.append((b+4, b+5, b+6, b+7)); cs.append([v*k*.45 for v in col])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("tileN", True)); lathe(x, y, z, [(max(.01, p.x*.985), p.y-.012) for p in reversed(P)], rm("dark"), 28)
    if knob: wear(lathe(x, y, z+P[0].y-.03, [(.13, 0), (.15, .07), (.07, .13), (.1, .2), (.01, .32)], rm("bronzeN"), 12), 0, 0, 0)
    return o
def drum(x, y, z, r, h, m, r2=None, amp=.05, n=28): return wear(cyl(x, y, z, r, h, rm(m), r2, n, 0), amp, .5, .03, 4)
def merlons(x, y, z, w, m="ashlar", s=.24, h=.28, k=3, r=None):
    if r: [B(x+r*math.cos(a), y+r*math.sin(a), z, s, s*1.05, h, m, a, amp=.03, lv=2) for a in [i*2*math.pi/k+.2 for i in range(k)]]; return
    for i in range(k):
        t = -w/2+w*i/(k-1)
        for sg in (-1, 1): B(x+t, y+sg*w/2, z, s, s, h, m, amp=.03, lv=2); (B(x+sg*w/2, y+t, z, s, s, h, m, amp=.03, lv=2) if 0 < i < k-1 else None)
def ballistaN(x, y, z, s=1, rz=0):
    g = group(x, y, z, rz, s)
    with into(g):
        for sx in (-1, 1): beam((sx*.28, .3, 0), (0, .05, .34), .045, "timber", amp=0); beam((sx*.28, -.25, 0), (0, .0, .34), .045, "timber", amp=0); beam((0, -.3, .42), (sx*.52, -.1, .46), .045, "timberL", .028, 0); tube((sx*.52, -.1, .46), (0, .3, .4), .012, rm("sackN"), n=5)
        beam((0, .5, .34), (0, -.52, .43), .06, "timber", amp=0); beam((0, .25, .43), (0, -.68, .5), .022, "timberL", amp=0); tube((0, -.66, .5), (0, -.84, .515), .05, rm("ironN"), .003)
def logpile(x, y, z, n=3, L=1.3, r=.15, seed=1):
    rd = random.Random(seed)
    for lv in range(n):
        for i in range(n-lv):
            px = x+(i-(n-lv-1)/2)*r*2.05; pz = z+r+lv*r*1.75; a, b = -L/2+rd.uniform(-.08, .08), L/2+rd.uniform(-.08, .08); q = r*rd.uniform(.88, 1.08); beam((px, y+a, pz), (px, y+b, pz), q, "barkN", amp=.03); [tube((px, y+e, pz), (px, y+e+(.02 if e > 0 else -.02), pz), q*.86, rm("timberL"), n=12) for e in (a, b)]
def plankpile(x, y, z, w=.9, d=.45, n=5, rz=0):
    rd = random.Random(n); g = group(x, y, z, rz)
    with into(g): [B(rd.uniform(-.04, .04), rd.uniform(-.03, .03), i*.08, w*rd.uniform(.9, 1.05), d, .07, "timberL" if i % 2 else "plank", rd.uniform(-.05, .05), amp=.01, lv=2) for i in range(n)]
def blocks(x, y, z, rows, m="lime", s=.38, seed=1):
    rd = random.Random(seed)
    for k, n in enumerate(rows):
        for i in range(n): B(x+(i-(n-1)/2)*s*1.12, y+rd.uniform(-.03, .03), z+k*s*.7, s*rd.uniform(.9, 1.05), s*.85, s*.68, m, rd.uniform(-.09, .09), amp=.04, bev=.025, lv=3)
def crane(x, y, z, h=2., dx=-.95, dy=-.2, load="lime"):
    B(x, y, z, .6, .6, .14, "timberD", amp=.02, lv=2); beam((x, y, z), (x, y, z+h), .085, "timber"); [beam((x+a*.42, y+b*.42, z+.05), (x, y, z+h*.55), .04, "timber", amp=0) for a, b in ((1, 0), (-1, 0), (0, 1))]; t = (x+dx, y+dy, z+h+.2); beam((x-dx*.25, y-dy*.25, z+h*.52), t, .06, "timberL", .045); tube((x, y, z+h-.02), t, .02, rm("sackN"), n=5); tube(t, (t[0], t[1], z+.78), .016, rm("sackN"), n=5); B(t[0], t[1], z+.46, .4, .34, .28, load, .2, amp=.03, lv=3); [tube((t[0]+q*.17, t[1], z+.74), (t[0], t[1], z+.98), .012, rm("sackN"), n=5) for q in (-1, 1)]
def cartN(x, y, z, rz=0, load=None):
    g = group(x, y, z, rz)
    with into(g):
        B(0, 0, .3, .95, .55, .07, "plank", amp=.01, lv=2); [B(0, s*.27, .36, .95, .04, .16, "plank", amp=.01, lv=2) for s in (-1, 1)]; beam((.45, -.12, .33), (1.0, -.12, .12), .028, "timberL", amp=0); beam((.45, .12, .33), (1.0, .12, .12), .028, "timberL", amp=0)
        for s in (-1, 1): o = cyl(-.1, s*.34, .25, .25, .05, rm("timberD"), n=16); o.rotation_euler = (math.pi/2, 0, 0); o = cyl(-.1, s*.37, .25, .07, .05, rm("ironN"), n=8); o.rotation_euler = (math.pi/2, 0, 0)
        if load: load()
def statueN(x, y, z, s=1, m="bronzeN"):
    B(x, y, z, .42*s, .42*s, .5*s, "lime", amp=.02, lv=3); wear(lathe(x, y, z+.5*s, [(.12*s, 0), (.15*s, .15*s), (.1*s, .4*s), (.15*s, .6*s), (.13*s, .72*s), (.05*s, .78*s)], rm(m), 14), .02, .15, 0, 2); ball(x, y, z+1.35*s, .085*s, rm(m)); beam((x+.12*s, y, z+1.15*s), (x+.26*s, y-.05, z+1.5*s), .035*s, m, amp=0); beam((x+.26*s, y-.05, z+.75*s), (x+.26*s, y-.05, z+1.85*s), .018*s, m, amp=0)

def lean_thatch(x, y, z, w, d, rise, seed=1):
    """한쪽으로 기운 이엉 지붕(앞이 낮다). 가운데 높이가 z."""
    MT["straw"] = ("thatch_roof_angled", "#FFFFFF", .8, .6, 1.1, .5, .2); rd = random.Random(seed); base = [lin(c) for c in ("#8C7448", "#7A6440", "#9E8655", "#6A5838", "#A08A5E")]; vs = []; fs = []; cs = []; L = math.hypot(d, rise); V = Vector((0, -d, -rise)).normalized(); N_ = Vector((0, -rise, d)).normalized(); O = Vector((x, y+d/2, z+rise/2)); rows = 8
    for j in range(rows):
        for i in range(round(w/.07)):
            xx = -w/2+w*(i+rd.random())/round(w/.07); v0 = L*j/rows-.05; ln = L/rows*rd.uniform(1.25, 1.75); th = rd.uniform(.08, .13); wd = rd.uniform(.03, .06); P = O+Vector((xx, 0, -.05*math.sin(math.pi*(xx/w+.5)))); b = len(vs); c = rd.choice(base); k = rd.uniform(.7, 1.25)*(1+.3*noise.noise(Vector((xx, j*.4, seed*2.2)))); dx = rd.uniform(-.05, .05)
            for e, (vv, up, ww) in enumerate(((v0, th*.55, wd), (v0+ln*.6, th*1.15, wd), (v0+ln, th*.55, wd*.55))): vs += [tuple(P+V*vv+N_*(up+(.022 if q == 0 else 0))+Vector((q*ww+dx*e*.5, 0, 0))) for q in (-1, 0, 1)]
            for e in (0, 1):
                for q in (0, 1): t = b+e*3+q; fs.append((t+1, t, t+3, t+4)); cs.append([v*k*(1 if e == 0 else .82) for v in c])
    o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("straw", True)); g = group(x, y, z-.03); 
    with into(g): q = B(0, 0, -.04, w*.98, L*.98, .08, "timberD", amp=.02); q.rotation_euler = (math.atan2(rise, d), 0, 0)
