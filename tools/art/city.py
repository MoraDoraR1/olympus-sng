"""도시 지형(ground.png)과 성벽 4단계(wall_{0..3}_{back,front}.png)를 조립한다.
python3 city.py <출력 폴더>   — decor/walls 렌더가 out/ 에 있어야 한다.
좌표계: 월드 (x, y) → 화면 (CX + 12(x+y), CY + 6(x-y)). 건물 칸 중심은 CELL 값의 조합."""
import sys, json, math, random, numpy as np
from PIL import Image
from pathlib import Path
from pixelize import shrink, finish, load_palette, OUT, SHADOW, INK
W, H, CX, CY = 1600, 900, 800, 456
CELL = [-16.2, -8.8, 0, 8.8, 16.2]; LANES = [-12.5, -4.95, 4.95, 12.5]; WALL = 21; LOT = 2.95  # 건물 발판은 반폭 2, 마당은 반폭 LOT
FREE = {(2, 2), (2, 1), (2, 0), (1, 2), (1, 3), (2, 3)}  # 건물이 들어가지 않는 칸(성·광장·성문길·숲)
PAL = load_palette("world")
def px(x, y): return CX+12*(x+y), CY+6*(x-y)
YY, XX = np.mgrid[0:H, 0:W]; U, V = (XX+.5-CX)/12, (YY+.5-CY)/6; X, Y = (U+V)/2, (U-V)/2  # 각 픽셀의 월드 좌표
def vnoise(scale, seed):
    r = np.random.default_rng(seed); gx, gy = XX/scale, YY*2/scale; ix, iy = gx.astype(int), gy.astype(int); fx, fy = gx-ix, gy-iy; fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)
    g = r.random((iy.max()+2, ix.max()+2)); return (g[iy, ix]*(1-fx)+g[iy, ix+1]*fx)*(1-fy)+(g[iy+1, ix]*(1-fx)+g[iy+1, ix+1]*fx)*fy
def fbm(s, seed): return (vnoise(s, seed)*4+vnoise(s/2, seed+1)*2+vnoise(s/4, seed+2))/7
RND = np.random.default_rng(11).random((H, W)); CHK = ((XX//1+YY//1) % 2 == 0)
C = {k: np.array([int(v[i:i+2], 16) for i in (1, 3, 5)]) for k, v in dict(g0="#8CBF57", g1="#7DB04B", g2="#9ECB66", g3="#6A9C41", l0="#9BCB62", l1="#8DBF56", l2="#B0D878", sand="#E8D3A0", sand2="#D6BB84", sand3="#F3E3B8", edge="#A98A58", cob="#CFC4B0", cob2="#B3A792", cob3="#E3DAC8", w0="#3FA3C4", w1="#5BBAD4", w2="#2F87AE", w3="#C9F0F2", dirt="#C79A66", dirt2="#AC8052", foam="#F2FCFA").items()}
G = np.zeros((H, W, 3), int); inside = np.maximum(abs(X), abs(Y)) < WALL; far = np.maximum(abs(X), abs(Y))-WALL
# 잔디: 바깥은 짙은 들판, 성벽 안은 손질된 밝은 잔디
n = fbm(170, 3); n2 = fbm(60, 9); G[:] = C["g0"]; m = n+.12*(n2-.5); G[m > .56] = C["g2"]; G[(m > .53) & (m <= .56) & CHK] = C["g2"]; G[m < .44] = C["g1"]; G[(m < .47) & (m >= .44) & CHK] = C["g1"]
G[inside] = C["l0"]; k = fbm(90, 21); G[inside & (k > .58)] = C["l2"]; G[inside & (k > .55) & (k <= .58) & CHK] = C["l2"]; G[inside & (k < .42)] = C["l1"]; G[inside & (k < .45) & (k >= .42) & CHK] = C["l1"]
def paint(mask, base, hi, lo, edge=None, seed=1, p=(.05, .05)):
    r = np.random.default_rng(seed).random((H, W)); G[mask] = base; G[mask & (r < p[0])] = hi; G[mask & (r > 1-p[1])] = lo
    if edge is not None:
        up = np.zeros_like(mask); up[1:] = mask[:-1]; dn = np.zeros_like(mask); dn[:-1] = mask[1:]; G[mask & ~dn] = edge  # 아래쪽 가장자리만 어둡게
        s = np.zeros_like(mask); s[:-1] = mask[1:]; G[mask & ~up] = hi
wob = (fbm(26, 5)-.5)*.5
# 바깥 길: 성문에서 왼쪽 아래로, 그리고 야생 공터로 이어지는 오솔길
def seg_d(ax, ay, bx, by): dx, dy = bx-ax, by-ay; t = np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy), 0, 1); return np.hypot(X-ax-t*dx, Y-ay-t*dy)
def upx(sx, sy): u, v = (sx-CX)/12, (sy-CY)/6; return (u+v)/2, (u-v)/2
LAIR = [upx(CX+a, CY+b) for a, b in ((-452, -172), (-300, -262), (-452, 176), (-296, 266), (452, -172), (300, -262), (452, 176), (296, 266))]  # 몬스터 자리 0~3 왼쪽, 4~7 오른쪽
d = seg_d(0, -WALL, 0, -60)+wob*1.3; out = ~inside
for a, b in (((0, -30), LAIR[2]), ((0, -27), LAIR[3]), (LAIR[2], LAIR[0]), (LAIR[0], LAIR[1]), (LAIR[3], upx(CX-120, CY+306)), (upx(CX-120, CY+306), upx(CX+90, CY+284)), (upx(CX+90, CY+284), LAIR[7]), (LAIR[7], LAIR[6]), (LAIR[6], LAIR[4]), (LAIR[4], LAIR[5])): d = np.minimum(d, seg_d(*a, *b)+wob*1.6+.55)
paint(out & (d < 1.35), C["sand"], C["sand3"], C["sand2"], C["edge"], 2)
for i, (lx, ly) in enumerate(LAIR): r = np.hypot(X-lx, Y-ly)+(fbm(30, 40+i)-.5)*2.4; paint(r < 3.0, C["dirt"], C["sand2"], C["dirt2"], C["dirt2"], 50+i, (.06, .08))
# 성 밖 밭과 포도원(칸 좌표 중심, 반폭): 이랑을 월드 축에 맞춰 칠한다
FIELDS = [(-31, -25, 3.6, 2.4, "wheat"), (-23.5, -33.5, 2.6, 3.4, "vine"), (-31.5, -33.8, 3.6, 3.2, "green"), (27, -2.6, 2.2, 3.4, "vine"), (27, 5.2, 2.2, 3.0, "wheat")]; crop = np.zeros((H, W), bool)
TONE = dict(wheat=("#E9BC4E", "#F6D978", "#C08A34", "#8E6A34"), vine=("#5E9A3C", "#86C050", "#8A5F3E", "#6E4A32"), green=("#8CC454", "#B4DE70", "#A27448", "#7E5838"))
for fx, fy, hx, hy, kind in FIELDS:
    m = (abs(X-fx) < hx) & (abs(Y-fy) < hy); crop |= (abs(X-fx) < hx+.7) & (abs(Y-fy) < hy+.7); c0, c1, c2, c3 = [np.array([int(v[i:i+2], 16) for i in (1, 3, 5)]) for v in TONE[kind]]; q = ((X-fx)/.62) % 1; G[m] = c2; G[m & (q < .62)] = c0; G[m & (q < .26)] = c1; G[m & (q > .62) & (q < .74)] = c3; G[m & (q < .62) & (RND > .86)] = c1; G[m & (q < .62) & (RND < .1)] = c2
    if kind == "vine": G[m & (q < .5) & (RND > .955)] = (150, 78, 150)
    e = m & ((abs(X-fx) > hx-.12) | (abs(Y-fy) > hy-.12)); G[e] = (122, 88, 56)
# 바다(오른쪽 아래 끝)와 해변
s = (XX-CX)*.52+(YY-CY)*1.0+(fbm(120, 77)-.5)*70; beach = s > 560; paint(beach, C["sand"], C["sand3"], C["sand2"], None, 7); sea = s > 590; G[sea] = C["w1"]; G[s > 612] = C["w0"]; G[(s > 604) & (s <= 612) & CHK] = C["w0"]; G[s > 670] = C["w2"]; G[(s > 660) & (s <= 670) & CHK] = C["w2"]; G[(s > 590) & (s < 593)] = C["foam"]; G[(s > 598) & (s < 600) & (vnoise(18, 5) > .45)] = C["w3"]
r = random.Random(5)
for _ in range(150):
    x, y = r.randrange(W-12), r.randrange(H)
    if s[y, x] > 618: L = r.choice([3, 4, 6, 8]); G[y, x:x+L] = C["w3"] if r.random() < .5 else C["w1"]
# 건물마다 딸린 마당: 밝은 잔디 + 낮은 산울타리 테두리
LOTS = [(i, j) for i in range(5) for j in range(5) if (i, j) not in FREE]; yard = np.zeros((H, W), bool)
for i, j in LOTS:
    ax, ay = abs(X-CELL[i]), abs(Y-CELL[j]); a = np.maximum(ax, ay); m = a < LOT; yard |= m; G[m] = C["l2"]; G[m & (RND < .05)] = C["l0"]; G[m & (a > LOT-.2)] = C["g3"]; hi = m & (a > LOT-.2) & ((Y-CELL[j] > LOT-.2) | (X-CELL[i] < -LOT+.2)); G[hi] = C["g1"]
# 성벽 안 거리와 광장
rd = np.zeros((H, W), bool)
for c in LANES: L = 13.25 if abs(c) > 6 else 12.5; rd |= (abs(X-c) < .75) & (abs(Y) < L); rd |= (abs(Y-c) < .75) & (abs(X) < (13.25 if abs(c) > 6 else 16.7))
for i, j in LOTS:  # 건물 앞(-y)에서 거리까지 잇는 디딤길
    y0 = CELL[j]-2; tgt = [l for l in LANES if l < y0]
    if tgt: rd |= (abs(X-CELL[i]) < .5) & (Y < y0) & (Y > tgt[-1]) & ((abs(CELL[i]) < 13) | (abs(tgt[-1]) < 6))
    if not tgt or (abs(CELL[i]) > 13 and abs(tgt[-1]) > 6): l = min(LANES, key=lambda q: abs(q-CELL[i])); rd |= (abs(Y-CELL[j]) < .5) & ((X-CELL[i])*(X-l) < 0)
ave = (abs(X) < 1.5) & (Y < -3) & (Y > -WALL-.6); plaza = np.hypot(X, Y+8.8) < 3.3; court = (abs(X) < 4.2) & (abs(Y) < 4.2)
paint(rd & ~ave & ~plaza, C["sand"], C["sand3"], C["sand2"], C["edge"], 3)
def cobble(mask, seed, sz=.62):
    ax, ay = X/sz, Y/sz; ax = ax+.5*(np.floor(ay) % 2); fx, fy = ax % 1, ay % 1; r2 = np.random.default_rng(seed).random((80, 80)); v = r2[np.floor(ay).astype(int) % 80, np.floor(ax).astype(int) % 80]
    G[mask] = C["cob"]; G[mask & (v > .72)] = C["cob3"]; G[mask & (v < .22)] = C["cob2"]; G[mask & ((fx < .13) | (fy < .13))] = C["cob2"]; dn = np.zeros_like(mask); dn[:-1] = mask[1:]; G[mask & ~dn] = (120, 108, 92)
cobble(ave | plaza | court, 4)
ring = plaza & (abs(np.hypot(X, Y+8.8)-2.95) < .16); G[ring] = (196, 132, 88)
# 풀포기·작은 꽃
free = ~(yard | crop | rd | ave | plaza | court | beach | (d < 1.6)); r = random.Random(8)
for _ in range(2300):
    x, y = r.randrange(2, W-3), r.randrange(3, H-2)
    if not free[y-2:y+1, x-1:x+3].all(): continue
    c = C["g3"] if not inside[y, x] else C["g1"]
    if r.random() < .72: G[y, x] = c; G[y-1, x-1] = c; G[y-1, x+1] = c; G[y-2, x+2 if r.random() < .5 else x-1] = C["g2"] if not inside[y, x] else C["l2"]
    else: q = r.choice([(250, 246, 235), (245, 200, 80), (226, 110, 100), (190, 150, 230)]); G[y, x] = q; G[y+1, x] = c
img = Image.fromarray(G.astype(np.uint8)).convert("RGBA")
# ---------- 소품 ----------
CACHE = {}
def spr(path):
    if path not in CACHE:
        f = OUT/f"{path}.png"; rgb, body = shrink(f); sh = np.asarray(Image.open(OUT/f"{path}.sh.png").convert("RGBA"))[..., 3]/255; b = np.asarray(finish(rgb, body, PAL, None, sides="/seg" not in path)); CACHE[path] = (b, (sh > .28) & (b[..., 3] == 0))
    return CACHE[path]
class Layer:
    """본체와 그림자를 따로 모아 그림자가 겹쳐 두 번 어두워지지 않게 한다."""
    def __init__(s): s.b = Image.new("RGBA", (W, H)); s.sh = np.zeros((H, W), bool); s.items = []
    def add(s, path, x, y, z=0, bias=0): s.items.append((x-y+bias, path, x, y, z))
    def bake(s):
        for _, path, x, y, z in sorted(s.items, key=lambda t: t[0]):
            b, sh = spr(path); h, w = sh.shape; sx, sy = px(x, y); x0, y0 = round(sx-w//2), round(sy-round(h*.72)-z); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
            if a1 <= a0 or b1 <= b0: continue
            s.sh[b0:b1, a0:a1] |= sh[b0-y0:b1-y0, a0-x0:a1-x0]; s.b.alpha_composite(Image.fromarray(b[b0-y0:b1-y0, a0-x0:a1-x0]), (a0, b0))
        o = np.zeros((H, W, 4), np.uint8); o[s.sh] = SHADOW; o = Image.fromarray(o); o.alpha_composite(s.b); return o
L = Layer(); add = lambda p, *a, **k: L.add("decor/"+p, *a, **k); r = random.Random(21)
add("fountain", 0, -8.8); [add("cypress_a" if i % 2 else "cypress_b", sx*2.3, y) for i, y in enumerate((-14.2, -16.0, -17.8)) for sx in (-1, 1)]; [add("lamp", sx*1.8, y) for y in (-13.2, -19.3) for sx in (-1, 1)]
[add("bench", sx*3.7, -10.6) for sx in (-1, 1)]; add("market_a", -3.3, -7.2); add("market_b", 3.4, -7.0); add("lamp", -2.6, -11.2); add("lamp", 2.6, -11.2); add("flowers_b", 3.4, -13.6); add("flowers_a", -3.4, -13.6)
# 성 뒤 신성한 숲(세 칸)
add("altar", -8.8, 8.8); add("statue", -8.8, .4); add("statue", -.4, 8.8); add("well", -8.8, -1.8) if False else None
for x, y, p in ((-10.8, 10.8, "cypress_a"), (-7.0, 10.6, "olive_a"), (-10.9, 7.2, "olive_a"), (-6.9, 6.8, "bush_a"), (-10.6, 2.0, "tree_b"), (-7.2, 2.2, "bush_b"), (-10.6, -1.8, "cypress_b"), (-7.0, -1.9, "flowers_a"), (1.8, 10.6, "tree_b"), (-2.0, 7.0, "bush_b"), (1.9, 7.0, "flowers_b"), (-2.0, 10.7, "cypress_b"), (-8.9, 11.1, "flowers_b"), (-5.9, 8.9, "flowers_a")): add(p, x, y)
# 마당 귀퉁이 나무: 건물에 가려지지 않는 왼쪽(-x,-y)·오른쪽(+x,+y) 모서리에만
for k, (i, j) in enumerate(LOTS):
    x, y = CELL[i], CELL[j]; add(("olive_b", "cypress_b", "bush_a", "tree_b")[k % 4], x-2.5, y-2.5); add(("bush_b", "flowers_a", "olive_b", "flowers_b", "cypress_b")[k % 5], x+2.5, y+2.5); add(("flowers_b", "bush_a", "flowers_a")[k % 3], x+2.45, y-2.45)
# 사거리 가로등과 성벽 안쪽 둘레
for a in (-12.5, -4.95, 4.95, 12.5):
    for b in (-12.5, -4.95, 4.95, 12.5):
        if abs(a) > 6 or abs(b) > 6: add("lamp", a+1.0, b-1.0)
for i, t in enumerate((-17.5, -14, -9, -4, 1, 6, 10, 14, 17.8)): add(("tree_b", "olive_b", "cypress_b", "bush_a")[i % 4], -20.0, t); add(("cypress_b", "bush_b", "olive_b", "tree_b")[i % 4], t, 20.0); (add(("bush_a", "flowers_a", "bush_b")[i % 3], 20.0, t), add(("flowers_b", "bush_b", "flowers_a")[i % 3], t, -20.0) if abs(t) > 3 else None)
# 바깥: 길·공터·바다를 피해 숲을 뿌린다
lair_px = [px(*p) for p in LAIR]; near = lambda sx, sy, R: any(((sx-a)/R)**2+((sy-b)/(R*.62))**2 < 1 for a, b in lair_px); placed = []
def ok(sx, sy, gap):
    if not (0 <= sx < W and 0 <= sy < H): return True
    i, j = int(sy), int(sx); return not beach[i, j] and not crop[i, j] and d[i, j] > 1.9 and far[i, j] > 1.7 and not near(sx, sy, 80) and all((sx-a)**2+(2*(sy-b))**2 > gap**2 for a, b in placed)
GROVE = fbm(150, 61)+.22*(fbm(46, 71)-.5)  # 숲 덩어리: 값이 큰 곳에만 빽빽하게, 나머지는 드문드문
for _ in range(16000):
    sx, sy = r.uniform(-20, W+20), r.uniform(-10, H+20); e = max(abs(sx-CX)/(W/2), abs(sy-CY)/(H/2)); g = GROVE[min(H-1, max(0, int(sy))), min(W-1, max(0, int(sx)))]+max(0, e-.62)*.34
    if g < .53 and r.random() > .012 or not ok(sx, sy, 19 if g > .6 else 24): continue
    placed.append((sx, sy)); u, v = (sx-CX)/12, (sy-CY)/6; north = sy < 330; add(r.choice(["pine_a", "pine_a", "pine_b", "tree_a", "pine_b"] if north else (["tree_a", "tree_b", "tree_a", "cypress_a"] if g > .53 else ["olive_a", "olive_b", "tree_a"])), (u+v)/2, (u-v)/2)
for i, (lx, ly) in enumerate(LAIR): p = [("bones", "campfire"), ("ruins", "rock_a"), ("rock_a", "bones"), ("ruins", "bones"), ("campfire", "rock_b"), ("bones", "ruins"), ("rock_a", "rock_b"), ("ruins", "campfire")][i]; add(p[0], lx-2.7, ly+1.3); add(p[1], lx+1.2, ly+2.8)
for x, y in ((-30, -8), (-24, -26), (26, -22), (31, 6), (28, 24), (-22, 27)): add(r.choice(["rock_a", "rock_b"]), x, y)
add("mountain_b", *upx(1390, 14)); add("boat", *upx(1500, 800)); add("boat", *upx(1290, 872)); add("mountain_a", *upx(80, 46)); add("mountain_b", *upx(240, 20)); add("mountain_b", *upx(-6, 140)); add("mountain_a", *upx(1530, 34))
out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True); img.alpha_composite(L.bake()); q = img.convert("RGB").quantize(220, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); q.save(out_dir/"ground.png", optimize=True)
# ---------- 성벽 ----------
for t in range(4):
    B, F = Layer(), Layer(); S = [-20+2*i for i in range(21)]
    for a in S: B.add(f"walls/segx_{t}", a, WALL); B.add(f"walls/segy_{t}", -WALL, a); F.add(f"walls/segy_{t}", WALL, a); (F.add(f"walls/segx_{t}", a, -WALL) if abs(a) > 2.4 else None)
    [F.add(f"walls/segx_{t}", a, -WALL) for a in (-3, 3)]
    F.add(f"walls/gate_{t}", 0, -WALL, bias=.4); q = .01
    B.add(f"walls/tower_{t}", -WALL, WALL); [B.add(f"walls/tower_{t}", *p, bias=.1) for p in ((-7, WALL), (7, WALL), (-WALL, -7), (-WALL, 7))]; [F.add(f"walls/tower_{t}", *p, bias=.6) for p in ((-WALL, -WALL), (WALL, WALL), (WALL, -WALL), (WALL, -7), (WALL, 7), (-11, -WALL), (11, -WALL))]
    for nm, l in (("back", B), ("front", F)): l.bake().save(out_dir/f"wall_{t}_{nm}.png", optimize=True)
json.dump({"w": W, "h": H, "cx": CX, "cy": CY, "cell": CELL, "lairs": [[round(a), round(b)] for a, b in lair_px]}, open(out_dir/"layout.json", "w")); print({p.name: p.stat().st_size//1024 for p in out_dir.glob("*.png")})
