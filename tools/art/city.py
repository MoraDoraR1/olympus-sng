"""도시 배치·도로망·지형(ground.png)·성벽(wall_{0..3}_{back,front}.png)을 만들고, 게임이 읽는 좌표를 data/city.js로 내보낸다.
python3 city.py <assets/board> [ground|walls|data ...]   — out/d2(소품)·out/w2(성벽) 렌더와 TEX 폴더(질감 사진)가 있어야 한다.
좌표계: 월드 (x, y) → 화면 (CX + 12(x+y), CY + 6(x-y)). 배치를 바꾸려면 아래 PLOTS·STREETS만 고치고 다시 돌린다."""
import sys, os, json, math, random, numpy as np
from PIL import Image
from pathlib import Path
import pixelize
from pixelize import shrink, finish, build_palette, OUT, INK, blur
pixelize.SOFT = 1.3
W, H, CX, CY, WALL = 1920, 1080, 960, 548, 25
TEX = Path(os.environ.get("TEX", OUT/"tex")); ROOT = Path(__file__).resolve().parents[2]
def px(x, y): return CX+12*(x+y), CY+6*(x-y)
def upx(sx, sy): u, v = (sx-CX)/12, (sy-CY)/6; return (u+v)/2, (u-v)/2
# ---------- 배치 ----------
# 건물 정면은 -y. 줄마다 앞쪽에 길이 있고, 칸 간격과 앞뒤 위치를 조금씩 어긋나게 해 자로 잰 느낌을 없앴다.
PLOTS = dict(castle=(-.6, 1.1), tavern=(9.2, -14.6), storage=(10.4, -5.4), academy=(10.3, 3.1), defense=(-9.9, -14.9), watch=(17.5, 9.6), plot1=(-10.3, -6.4), plot2=(-10.3, 2.7), plot3=(-18.0, -13.1), plot4=(17.6, -14.9), plot5=(18.3, -6.7), plot6=(-18.5, -4.1), plot7=(18.0, 1.4), plot8=(9.2, 10.9), plot9=(-18.3, 4.9), plot10=(-9.5, 12.7), plot11=(1.2, 12.6), plot12=(-18.4, 14.0), plot13=(-9.9, 20.5), plot14=(.1, 20.6))
P = dict(  # 갈림길 이름 → 좌표
    out=(0, -46), gate=(0, -25), av1=(.1, -18.4), aS=(0, -13.6), aW=(-2.9, -10.6), aE=(2.9, -10.6), aN=(0, -7.7), cf=(0, -3.6),
    w1=(-14.0, -17.9), w2=(-14.0, -9.0), w3=(-14.2, -.2), w4=(-14.0, 8.9), w5=(-13.6, 17.4), e1=(13.3, -17.9), e2=(14.2, -9.9), e3=(14.1, -1.6), e4=(13.8, 6.2), e5=(13.6, 13.9),
    i2=(-6.3, -10.9), i3=(-6.0, -1.6), i4=(-5.9, 7.7), i5=(-5.0, 16.5), j2=(6.0, -10.2), j3=(6.1, -1.4), j4=(5.7, 7.4), j5=(5.0, 15.9))
# (폭, [갈림길 이름 또는 지나는 점 ...]) — 광장을 둘러싸고 굽이치는 길. 왼쪽 길은 바깥으로 갈수록 올라가고 오른쪽 길은 내려간다
STREETS = [(2.9, ["out", (0, -34), "gate", (.1, -22), "av1", "aS"]), (2.2, ["aN", (0, -5.6), "cf"]), (1.9, ["aS", (-2.3, -12.7), "aW", (-2.3, -8.6), "aN", (2.3, -8.6), "aE", (2.3, -12.7), "aS"]),
    (1.9, [(-20.4, -16.2), "w1", (-7.5, -18.9), "av1", (6, -18.9), "e1", (19.8, -19.4)]), (1.8, [(-21, -7.1), "w2", "i2", "aW"]), (2.0, ["aE", "j2", (10.5, -9.3), "e2", (20.6, -11.1)]),
    (1.8, [(-20.8, 1.7), "w3", (-10, -1.2), "i3", (-3.6, -3.2), "cf", (3.6, -3.2), "j3", (10, -.8), "e3", (20.2, -3.0)]), (1.6, [(-20.9, 10.8), "w4", (-10, 8.0), "i4", (-2, 8.0), (2, 8.3), "j4", (9.5, 6.9), "e4", (19.9, 5.3)]),
    (1.5, ["w5", (-9.4, 16.5), "i5", (.2, 16.7), "j5", (10, 15.0), "e5", (17.2, 16.2)]), (1.4, ["w1", (-14.7, -13.2), "w2", (-14.2, -4.6), "w3", (-14.4, 4.4), "w4", (-13.8, 13.4), "w5"]), (1.6, ["e1", (13.3, -13.7), "e2", (14.7, -5.6), "e3", (13.9, 2.4), "e4", (13.3, 10.3), "e5"]),
    (1.6, ["i2", (-6.5, -6.2), "i3", (-6.6, 3), "i4", (-5.6, 12), "i5"]), (1.6, ["j2", (6.6, -6), "j3", (6.6, 3), "j4", (5.4, 11.7), "j5"])]
LAIR = [upx(CX+a, CY+b) for a, b in ((-556, -206), (-366, -318), (-556, 212), (-362, 322), (556, -206), (366, -318), (556, 212), (362, 322))]  # 몬스터 자리 0~3 왼쪽, 4~7 오른쪽
S1, S2, GA, GB = upx(CX-146, CY+366), upx(CX+110, CY+344), (0, -36), (0, -32)
WILD = [[GA, LAIR[2]], [GB, LAIR[3]], [LAIR[2], LAIR[0]], [LAIR[0], LAIR[1]], [LAIR[3], S1], [S1, S2], [S2, LAIR[7]], [LAIR[7], LAIR[6]], [LAIR[6], LAIR[4]], [LAIR[4], LAIR[5]]]
PROPS = [("fountain", 0, -10.6), ("market_a", -4.6, -13.6), ("market_b", 4.3, -13.9), ("market_c", 4.9, -7.5), ("statue", -3.9, -7.4), ("cart", 2.7, -16.4), ("well", -7.4, -21.4), ("altar", 13.2, 19.0), ("statue", 9.3, 18.0), ("ruins", 18.4, 19.6), ("hay", -16.2, -21.0)]  # 사람이 앞뒤로 지나다니는 소품: 게임이 따로 얹는다
LAMPS = [(-2.2, -22.4), (2.3, -20.7), (-6.1, -17.2), (7.9, -17.4), (-15.5, -10.2), (15.9, -8.4), (-7.6, -.2), (7.6, .1), (-3.9, -5.0), (3.9, -4.6), (-7.2, 9.0), (7.2, 8.6), (-15.6, 1.0), (15.4, 4.2), (-12.2, 15.8), (11.8, 16.0)]  # 길가 횃불: 밤에 길을 밝힌다
FIRES = [("campfire", LAIR[0][0]+1.3, LAIR[0][1]+3.0), ("campfire", LAIR[4][0]-2.9, LAIR[4][1]+1.4), ("campfire", LAIR[7][0]+1.3, LAIR[7][1]+3.0)]  # 야영지 모닥불(지형 그림에 들어 있다)
def spline(pts, step=.8):
    p = [np.array(q, float) for q in pts]; p = [2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out = []
    for i in range(1, len(p)-2):
        a, b, c, d = p[i-1:i+3]; n = max(2, round(np.linalg.norm(c-b)/step))
        for k in range(n): t = k/n; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[p[-2]]
def network():
    """길을 따라 촘촘한 점(약 .8유닛)과 이웃 관계를 만들고, 건물마다 문 앞 점을 가장 가까운 길에 잇는다."""
    nodes, edges, idx, lines = [], [], {}, []
    def node(p, name=None):
        if name in idx: return idx[name]
        nodes.append([round(float(p[0]), 2), round(float(p[1]), 2)]); i = len(nodes)-1
        if name: idx[name] = i
        return i
    for w, seq in STREETS:
        xy = [P[q] if isinstance(q, str) else q for q in seq]; line = spline(xy); n = len(line); lines.append((np.array([w*min(1, .25+(i/5 if not isinstance(seq[0], str) else 1), .25+((n-1-i)/5 if not isinstance(seq[-1], str) else 1)) for i in range(n)]), line)); prev = None
        for q in line:
            nm = next((s for s, v in zip(seq, xy) if isinstance(s, str) and abs(v[0]-q[0])+abs(v[1]-q[1]) < .02), None); i = node(q, nm)
            if prev is not None and prev != i: edges.append([prev, i])
            prev = i
    base = len(nodes); doors = {}
    for k, (x, y) in PLOTS.items():
        d = (x, y-(2.75 if k != "castle" else 4.7)); j = min(range(base), key=lambda n: math.hypot(nodes[n][0]-d[0], nodes[n][1]-d[1])+.4*abs(nodes[n][0]-d[0])); i = node(d); edges.append([i, j]); doors[k] = i; lines.append((1.3, spline([(x, y-2.0), tuple(nodes[j])])))
    return nodes, edges, idx, doors, lines
NODES, EDGES, IDX, DOORS, LINES = network(); LINES.append((2.7, spline([P["out"], (.5, -57), (-.5, -69), (0, -83)])))  # 큰길은 지도 끝까지 이어진다
def paths():
    gate, a, b, L = (0, -26), GA, GB, LAIR; south = [gate, b, L[3], S1, S2, L[7]]
    return [[gate, a, L[2], L[0]], [gate, a, L[2], L[0], L[1]], [gate, a, L[2]], [gate, b, L[3]], [*south, L[6], L[4]], [*south, L[6], L[4], L[5]], [*south, L[6]], south]
def data():
    r = lambda p: [round(v) for v in px(*p)]; size = {}
    for n, *_ in PROPS+[("lamp",)]: im = Image.open(OUT/f"d2/{n}.png"); size[n] = [im.width//4, im.height//4]
    sp = json.loads((OUT/"li/fires.json").read_text()); fires = [[r((x, y))[0]+a, r((x, y))[1]+b] for n, x, y in [p for p in PROPS if p[0] == "altar"]+[("lamp", *p) for p in LAMPS]+FIRES for a, b in sp.get(n, [])]  # 불티가 이는 자리
    d = dict(w=W, h=H, cx=CX, cy=CY, wall=WALL, plots={k: list(v) for k, v in PLOTS.items()}, lairs=[r(p) for p in LAIR], lairPaths=[[r(p) for p in q] for q in paths()], roadOut=[r((0, -26)), r((0, -80))], fires=fires, nodes=NODES, edges=EDGES, doors=DOORS, gate=IDX["gate"], out=IDX["out"], props=[[n, x, y, *size[n]] for n, x, y in PROPS+[("lamp", *p) for p in LAMPS]])
    (ROOT/"data/city.js").write_text("// tools/art/city.py가 만든다. 직접 고치지 말 것(배치·도로망·몬스터 자리 좌표).\nwindow.CITY_MAP = "+json.dumps(d, separators=(",", ":"))+";\n"); print("city.js", len(NODES), "nodes", len(EDGES), "edges")
# ---------- 지형 ----------
def ground(dst):
    K = 2; YY, XX = np.mgrid[0:H*K, 0:W*K].astype(np.float32); YY, XX = (YY+.5)/K, (XX+.5)/K; U, V = (XX-CX)/12, (YY-CY)/6; X, Y = (U+V)/2, (U-V)/2
    def vnoise(s, seed, x=None, y=None):
        r = np.random.default_rng(seed); gx, gy = (XX if x is None else x)/s, (YY*2 if y is None else y)/s; gx, gy = gx-gx.min(), gy-gy.min(); ix, iy = gx.astype(int), gy.astype(int); fx, fy = gx-ix, gy-iy; fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy); g = r.random((iy.max()+2, ix.max()+2)).astype(np.float32)
        return (g[iy, ix]*(1-fx)+g[iy, ix+1]*fx)*(1-fy)+(g[iy+1, ix]*(1-fx)+g[iy+1, ix+1]*fx)*fy
    def fbm(s, seed): return (vnoise(s, seed)*4+vnoise(s/2, seed+1)*2+vnoise(s/4, seed+2)+vnoise(s/8, seed+3)*.5)/7.5
    def tex(name, hx, rep, con=1., res=22, gray=.35):
        """질감 사진을 바닥에 깔고 색을 맞춘다. rep: 사진 한 장이 덮는 월드 크기."""
        n = max(16, int(rep*res)); a = np.asarray(Image.open(TEX/f"{name}.jpg").convert("RGB").resize((n, n), Image.LANCZOS)).astype(np.float32); a = a/a.mean((0, 1))
        a = a*(1-gray)+(a@np.float32([.3, .59, .11]))[..., None]*gray; a = np.clip(a, .02, 4)**con; a = a/a.mean((0, 1)); c = np.array([int(hx[i:i+2], 16) for i in (1, 3, 5)], np.float32); return a[(np.floor(Y/rep*n).astype(int) % n), (np.floor(X/rep*n).astype(int) % n)]*c
    mixr = lambda a, b, m: a+(b-a)*np.clip(m, 0, 1)[..., None]
    ss = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
    far = np.maximum(abs(X), abs(Y))-WALL; ins = ss(far, .4, -.6)
    # 풀밭: 건물 그림과 밝기·탁한 정도를 맞춘 어두운 올리브색. 안쪽은 사람이 밟아 마르고 흙이 비친다
    G = mixr(tex("leafy_grass", "#565C38", 5, 1.5), tex("sparse_grass", "#504F34", 5, 1.4), ss(fbm(190, 3), .42, .6)); G = mixr(G, tex("withered_grass", "#6E6442", 5, 1.3), ss(fbm(120, 15), .56, .7)*.8); C = mixr(tex("leafy_grass", "#626440", 5, 1.45), tex("withered_grass", "#736848", 5, 1.3), ss(fbm(95, 21), .42, .6)*.85); C = mixr(C, tex("brown_mud_dry", "#6F5D44", 4, 1.2), ss(fbm(58, 25), .55, .68)*.6); G = mixr(G, C, ins)
    G *= (.84+.32*fbm(170, 33))[..., None]
    # 바다와 해변(오른쪽 아래)
    s = (XX-CX)*.52+(YY-CY)*1.0+(fbm(130, 77)-.5)*90; beach = ss(s, 640, 676); G = mixr(G, tex("dirt_floor", "#978560", 5, 1.2), beach); G = mixr(G, tex("dirt_floor", "#6C614A", 5, 1.1), ss(s, 690, 706)); sea = ss(s, 704, 710); deep = mixr(np.broadcast_to(np.float32([76, 104, 102]), G.shape), np.broadcast_to(np.float32([42, 68, 76]), G.shape), ss(s, 710, 800)); wave = np.sin(s*.33+fbm(60, 5)*22)*.5+.5; deep = deep*(1+.1*(vnoise(9, 6, XX, YY*4)-.5))[..., None]+(ss(wave*vnoise(40, 8, XX, YY*3), .62, .8)*16)[..., None]; G = mixr(G, deep, sea); G = mixr(G, np.broadcast_to(np.float32([196, 204, 192]), G.shape), (abs(s-707-4*vnoise(30, 9)) < 2)*.75)
    # 성 밖 밭
    crop = np.zeros(X.shape, bool); wob = (fbm(26, 5)-.5)
    FIELDS = [(-36, -29, 4.2, 3.0, "w"), (-28.5, -39, 3.0, 4.0, "v"), (-37.5, -39.5, 4.0, 3.6, "g"), (31.5, -4, 2.6, 4.2, "v"), (31.5, 6.4, 2.6, 3.8, "w")]
    for fx, fy, hx, hy, k in FIELDS:
        dd = np.maximum(abs(X-fx)-hx, abs(Y-fy)-hy)+wob*.8; m = ss(dd, .15, -.15); crop |= dd < .7; q = ((X-fx)/.62+wob*.35) % 1; soil = tex("farm_soil", "#54402E", 3, 1.3); top = tex("withered_grass", "#7E6C3A", 2, 1.4) if k == "w" else tex("leafy_grass", "#4E5A30" if k == "v" else "#666B3A", 2, 1.6); F = mixr(soil, top*(.75+.5*vnoise(7, 12))[..., None], ss(abs(q-.35), .34, .2)); G = mixr(G, F, m)
    # 길: 거리장으로 폭·가장자리를 정하고 흙·자갈·바퀴 자국을 입힌다
    def dist(lines):
        D = np.full(X.shape, 99., np.float32); E = np.full(X.shape, 99., np.float32)
        for w, line in lines:
            a = np.array(line, np.float32); w = np.broadcast_to(np.asarray(w, np.float32), (len(a),)); lo, hi = a.min(0)-w.max()-1.5, a.max(0)+w.max()+1.5
            cs = np.array([px(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]); x0, y0 = np.maximum(0, (cs.min(0)*K).astype(int)); x1, y1 = (cs.max(0)*K).astype(int)+1; sl = np.s_[y0:y1, x0:x1]; xx, yy = X[sl], Y[sl]
            if not xx.size: continue
            best, edge_ = np.full(xx.shape, 99., np.float32), np.full(xx.shape, 99., np.float32)
            for i, (p, q) in enumerate(zip(a[:-1], a[1:])): d = q-p; t = np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/max(1e-6, float(d@d)), 0, 1); r_ = np.hypot(xx-p[0]-t*d[0], yy-p[1]-t*d[1]); best = np.minimum(best, r_); edge_ = np.minimum(edge_, r_-(w[i]+(w[i+1]-w[i])*t)/2)
            D[sl] = np.minimum(D[sl], edge_); E[sl] = np.minimum(E[sl], best)
        return D, E
    dw, ew = dist([(1.7, spline([a, (np.array(a)+np.array(b))/2+np.array([math.sin(i*2.3), math.cos(i*1.7)])*1.1, b])) for i, (a, b) in enumerate(WILD)]); lair = np.min([np.hypot(X-x, (Y-y)) for x, y in LAIR], 0)-3.3; dw = np.minimum(dw, lair)
    dr, er = dist(LINES); lot = np.full(X.shape, 99., np.float32)
    for k, (x, y) in PLOTS.items(): h = 2.45 if k != "castle" else 3.7; ax, ay = np.maximum(abs(X-x)-h+.8, 0), np.maximum(abs(Y-y)-h+.8, 0); lot = np.minimum(lot, np.hypot(ax, ay)-.8+.55*(vnoise(34, 90+len(k)+int(abs(x*7+y*3)))-.35))
    plaza = np.hypot(X, Y+10.6)-4.9; court = np.maximum(abs(X)-3.6, abs(Y+4.0)-1.4); edge = (fbm(20, 41)-.5)*.75+(fbm(6, 43)-.5)*.75
    dirt = mixr(tex("dirt_floor", "#7C674A", 3.4, 1.5), tex("brown_mud_dry", "#6B563E", 3, 1.3), ss(fbm(50, 51), .45, .65)); road = mixr(tex("dirt_floor", "#A18A64", 3.4, 1.5), tex("brown_mud_dry", "#8E7653", 3, 1.25), ss(fbm(44, 55), .5, .7)*.8)
    G = mixr(G, dirt, ss(lot+edge*1.9, .5, -.5)*.92)  # 건물 터: 다져진 흙마당
    wr = dw+edge*1.7; G = mixr(G, dirt*1.02, ss(wr, .35, -.35)*.95)
    rr = dr+edge*.9; G = mixr(G, G*.72, ss(rr, .55, .1)*(1-ss(rr, .1, -.05))); G = mixr(G, road, ss(rr, .16, -.12)); rut = np.exp(-((er-.36)/.13)**2)*(rr < -.25); G *= (1-.13*rut*(.4+.9*vnoise(24, 61)))[..., None]
    ave = np.minimum(np.minimum(np.where((abs(X) < 1.6) & (Y > -WALL-1) & (Y < 0), abs(X)-1.35, 99), plaza), court)+edge*.55; st = tex("cobblestone_floor_08", "#7D7566", 8.0, 1.05, 30, .92); G = mixr(G, G*.7, ss(ave, .4, .05)*(1-ss(ave, .05, -.05))); G = mixr(G, st, ss(ave, .1, -.12)*(1-.4*ss(fbm(16, 71), .58, .7))); ringp = np.exp(-((plaza+.75)/.14)**2); G *= (1-.22*ringp)[..., None]
    for k, (x, y) in PLOTS.items(): h = 1.75 if k != "castle" else 3.1; G *= (1-.3*ss(np.hypot(np.maximum(abs(X-x-.25)-h, 0), np.maximum(abs(Y-y)-h, 0)), 1.3, 0))[..., None]  # 건물 둘레는 그늘지고 눅눅하다
    lum = G@np.float32([.3, .59, .11]); lo = blur(np.dstack([lum, np.ones_like(lum)]), 5)[..., 0]; G = G*(np.clip(1+(lum-lo)/np.maximum(lo, 8)*.55, .55, 1.6)*(1+.5*np.clip((lum-np.roll(lum, 2, 1))/np.maximum(lo, 8), -.4, .4)))[..., None]  # 왼쪽 빛을 받는 잔요철
    allr = np.minimum(np.minimum(rr, ave), wr); free = (np.minimum(allr, lot) > .02) & (beach < .1) & ~crop
    # 풀포기·들꽃·잔돌
    r = random.Random(8); F1 = free[::K, ::K]; G = G.reshape(H, K, W, K, 3).mean((1, 3)); G = blur(np.dstack([G, np.ones((H, W))]), .55)[..., :3]; ins1 = ins[::K, ::K]; rd1, lot1 = allr[::K, ::K], lot[::K, ::K]
    for _ in range(9000):
        x, y = r.randrange(3, W-4), r.randrange(4, H-3)
        if not F1[y, x]: continue
        near = rd1[y, x] < .9 or lot1[y, x] < .8
        if r.random() > (.75 if near else .3): continue
        k = r.uniform(.72, .86); G[y, x-1:x+2] *= k; q = r.random()
        if q < .8: [G.__setitem__((y-1-j, x+dx), G[y-1-j, x+dx]*r.uniform(1.1, 1.24)) for dx in (-1, 0, 1) for j in range(r.choice((1, 2)))]
        elif q < .9: G[y-1, x:x+2] = np.array([126, 116, 98])*r.uniform(.85, 1.05); G[y, x:x+2] *= .8
        elif q < .96: G[y-2, x] = r.choice([(164, 156, 132), (150, 124, 66), (122, 74, 62), (110, 96, 116)])
    img = Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)).convert("RGBA")
    # ---------- 소품: 숲·바위 ----------
    L = Layer(); r = random.Random(21); placed = []; road1 = (np.minimum(rr, ave)[::K, ::K] < -.1)
    def clear(sx, sy, w, h):
        """나무 뒤로 길이 지나가면 사람이 나무 위에 그려지므로 피한다."""
        return not road1[max(0, sy-h):max(0, sy-2), max(0, sx-w//2):sx+w//2].any()
    def hides(x, y, h, w):
        """건물·소품보다 앞에 선 나무가 그 그림에 가려지지 않도록, 겹치는 자리는 비운다(바닥 그림은 언제나 건물 아래에 깔린다)."""
        sx, sy = px(x, y); B = [(*px(*p), 52, 62, 26, p) if k != "castle" else (*px(*p), 84, 110, 46, p) for k, p in PLOTS.items()]+[(*px(a, b), 24, 34, 12, (a, b)) for _, a, b in PROPS]
        return any(x-y > p[0]-p[1]-.6 and sx+w/2 > a-l and sx-w/2 < a+l and sy > b-u and sy-h < b+d for a, b, l, u, d, p in B)
    wall = []
    def add(p, x, y):
        """성벽보다 앞에 선 나무는 성벽 그림 쪽에 넣어야 나뭇가지가 성벽에 잘리지 않는다."""
        if p[:4] in ("rock", "bush") or not p[:2] in ("cy", "tr", "ol", "pi"): return L.add("d2/"+p, x, y)
        inb = max(abs(x), abs(y)) < WALL; side = "back" if inb and (x < -WALL+7 or y > WALL-7) else "front" if not inb and ((x > WALL and x < WALL+7 and y > -WALL-7) or (y < -WALL and y > -WALL-7 and x < WALL+7)) else None
        if side: wall.append((side, p, round(x, 2), round(y, 2)))
        else: L.add("d2/"+p, x, y)
    far1, crop1, sea1, wr1 = far[::K, ::K], crop[::K, ::K], beach[::K, ::K], wr[::K, ::K]; GROVE = fbm(150, 61)[::K, ::K]+.22*(fbm(46, 71)[::K, ::K]-.5); lp = [px(*p) for p in LAIR]
    for _ in range(5200):  # 성 안: 빈터와 담장 곁에 무리 지어
        x, y = r.uniform(-24, 24), r.uniform(-23.6, 24); sx, sy = map(round, px(x, y)); g = GROVE[sy, sx]+(.12 if max(abs(x), abs(y)) > 21.5 else 0)
        if max(abs(x), abs(y)) > 23.9 or lot1[sy, sx] < .75 or rd1[sy, sx] < .55: continue
        big = g > .55; k = r.choice(["olive_a", "olive_b", "tree_b", "cypress_a", "cypress_b", "tree_a"] if big else ["bush_a", "bush_b", "olive_b", "rock_b"]); h, w = {"cy": (40, 16), "tr": (34, 34), "ol": (28, 28)}.get(k[:2], (12, 14))
        if y < -20 and h > 20 and abs(x) < 4: continue
        if any(math.hypot(x-a, y-b) < (1.7 if big else 2.5) for a, b in placed) or any(math.hypot(x-p[1], y-p[2]) < 2.6 for p in PROPS) or not clear(sx, sy, w, h) or (h > 20 and (hides(x, y, h, w) or min(25-abs(x), 25-abs(y)) < 1.6)) or (not big and r.random() < .72): continue
        placed.append((x, y)); add(k, x, y)
    out = []
    for _ in range(24000):  # 성 밖: 숲 덩어리와 드문 나무
        sx, sy = r.uniform(-20, W+20), r.uniform(-6, H+24); i, j = min(H-1, max(0, int(sy))), min(W-1, max(0, int(sx))); e = max(abs(sx-CX)/(W/2), abs(sy-CY)/(H/2)); g = GROVE[i, j]+max(0, e-.66)*.36
        if (g < .53 and r.random() > .012) or sea1[i, j] > .05 or crop1[i, j] or min(wr1[i, j], rd1[i, j]) < .7 or far1[i, j] < 2.0 or any(((sx-a)/92)**2+((sy-b)/58)**2 < 1 for a, b in lp) or any((sx-a)**2+(2*(sy-b))**2 > 0 and (sx-a)**2+(2*(sy-b))**2 < (23 if g > .6 else 29)**2 for a, b in out): continue
        wx, wy = upx(sx, sy)
        if (abs(wx) < 5.5 and -34 < wy < -WALL) or not clear(int(sx), min(H-1, max(0, int(sy))), 30, 34): continue  # 성문과 큰길은 가리지 않는다
        out.append((sx, sy)); add(r.choice(["pine_a", "pine_a", "pine_b", "tree_a", "pine_b"] if sy < 400 else (["tree_a", "tree_b", "tree_c", "cypress_a"] if g > .55 else ["olive_a", "olive_b", "tree_c", "bush_b"])), *upx(sx, sy))
    for i, (x, y) in enumerate(LAIR): p = [("bones", "campfire"), ("ruins", "rock_a"), ("rock_a", "bones"), ("ruins", "bones"), ("campfire", "rock_b"), ("bones", "ruins"), ("rock_a", "rock_b"), ("ruins", "campfire")][i]; add(p[0], x-2.9, y+1.4); add(p[1], x+1.3, y+3.0)
    for x, y in ((-36, -9), (-28, -31), (31, -26), (37, 7), (33, 28), (-26, 32)): add(r.choice(["rock_a", "rock_b"]), x, y)
    for n, sx, sy in (("crag_a", 96, 70), ("crag_b", 250, 34), ("crag_b", 6, 176), ("crag_a", 1846, 58), ("crag_b", 1690, 26), ("boat", 1800, 960), ("boat", 1560, 1046)): add(n, *upx(sx, sy))
    (OUT/"wall_trees.json").write_text(json.dumps(wall)); note("ground", L.items); img.alpha_composite(L.bake()); q = img.convert("RGB").quantize(240, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); q.save(dst/"ground.png", optimize=True)
# ---------- 스프라이트 붙이기 ----------
CACHE = {}
def tone(a, k, sat): a = a.astype(np.float32); L = (a@np.float32([.3, .59, .11]))[..., None]; return np.clip((L+(a-L)*sat)*k, 0, 255).astype(np.uint8)
def spr(path, lit=""):
    """lit=".e"이면 light.py가 렌더한 저녁빛 그림을 쓴다."""
    if (path, lit) not in CACHE:
        f = OUT/(f"li/{path}{lit}.png" if lit else f"{path}.png"); rgb, body = shrink(f); b = np.array(finish(rgb, body, build_palette([rgb[body]], 32), None, sides="/seg" not in path))
        if path.startswith("d2/"): b[..., :3] = tone(b[..., :3], .84 if path[3:5] in ("tr", "ol", "pi", "cy", "bu") else .9, .86)
        if path.startswith("d2/"): n = np.pad(body, 1); rim = body & ~(n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:]); b[~body] = 0; b[rim, :3] = b[rim, :3]*.62
        else: h, w = body.shape; t = path[3:]; b = np.array(pixelize.ground_in(Image.fromarray(b), len(t), (lambda x: h*.72-4+(w/2-abs(x-w/2))*.1) if t[:3] != "gat" else (lambda x: h*.72-6), .1))
        CACHE[path, lit] = b
    return CACHE[path, lit]
class Layer:
    """소품을 뒤에서 앞으로 쌓는다. 그림자는 시간대마다 달라서 light_sheet.py가 같은 목록(items)으로 따로 굽는다."""
    def __init__(s, items=()): s.items = [tuple(i) for i in items]
    def add(s, path, x, y, z=0, bias=0): s.items.append((round(x-y+bias, 3), path, round(x, 3), round(y, 3), z))
    def bake(s, lit=""):
        o = Image.new("RGBA", (W, H))
        for _, path, x, y, z in sorted(s.items, key=lambda t: t[0]):
            b = spr(path, lit); h, w = b.shape[:2]; sx, sy = px(x, y); x0, y0 = round(sx-w//2), round(sy-round(h*.72)-z); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
            if a1 > a0 and b1 > b0: o.alpha_composite(Image.fromarray(b[b0-y0:b1-y0, a0-x0:a1-x0]), (a0, b0))
        return o
def note(name, items): f = OUT/"place.json"; d = json.loads(f.read_text()) if f.exists() else {}; d[name] = items; f.write_text(json.dumps(d))
def walls(dst):
    trees = json.loads((OUT/"wall_trees.json").read_text())  # ground()가 먼저 만든다
    for t in range(4):
        B, F = Layer(), Layer(); S = [-24+2*i for i in range(25)]
        for a in S: B.add(f"w2/segx_{t}", a, WALL); B.add(f"w2/segy_{t}", -WALL, a); F.add(f"w2/segy_{t}", WALL, a); (F.add(f"w2/segx_{t}", a, -WALL) if abs(a) > 2.4 else None)
        F.add(f"w2/gate_{t}", 0, -WALL, bias=.4); q = 25
        for p in ((-q, q), (-8.4, q), (8.4, q), (-q, -8.4), (-q, 8.4)): B.add(f"w2/tower_{t}", *p, bias=.1)
        for p in ((-q, -q), (q, q), (q, -q), (q, -8.4), (q, 8.4), (-13, -q), (13, -q)): F.add(f"w2/tower_{t}", *p, bias=.6)
        for nm, l in (("back", B), ("front", F)): [l.add("d2/"+p, x, y) for sd, p, x, y in trees if sd == nm]; note(f"{t}_{nm}", l.items); l.bake().save(dst/f"wall_{t}_{nm}.png", optimize=True)
def props(dst):
    for n in {p[0] for p in PROPS}|{"scaffold", "scaffold_c", "lamp"}:
        rgb, body = shrink(OUT/f"d2/{n}.png"); h, w = body.shape; rgb = tone(rgb, .82 if n in ("fountain", "altar", "statue", "ruins") else .92, .62 if n == "fountain" else .85).astype(rgb.dtype)
        im = finish(rgb, body, build_palette([rgb[body]], 32)); (im if "scaffold" in n else pixelize.ground_in(im, len(n), lambda x: h*.72-2)).save(dst/f"prop_{n}.png", optimize=True)
if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True); w = sys.argv[2:] or ["data", "props", "ground", "walls"]
    for f in w: {"data": data, "props": lambda: props(d), "ground": lambda: ground(d), "walls": lambda: walls(d)}[f]()
    print({p.name: p.stat().st_size//1024 for p in sorted(d.glob("*.png"))})
