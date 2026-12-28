"""정복 지도와 침략 화면의 그림을 굽는다. 도시용 렌더(out/b2·d2·w2·li)와 산(peaks.py → out/p2)을 작은 축척으로 다시 조립한다.
python3 worldmap.py <assets/worldmap> [soil|sprites|scenes ...]  (scenes는 뒤에 번호를 붙이면 그 장면만: scenes:3,7)
  soil.webp      땅 질감 10칸(이음새 없는 256x128): game은 이 질감을 지형 함수로 섞어 칠한다(worldmap.js)
  sprites.webp   나무·산·성·행군 부대 등 한 장짜리 그림 모음 + data/worldmap.js(자리표)
  city_01~20.webp 침략 대상 도시 20곳의 전경"""
import sys, json, math, random, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
import pixelize
from pixelize import shrink, finish, build_palette, quant, blur, OUT, SS
import os
TEX = Path(os.environ.get("TEX", OUT/"tex")); ROOT = Path(__file__).resolve().parents[2]; F = np.float32
ss = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
mixr = lambda a, b, m: a+(b-a)*np.clip(m, 0, 1)[..., None]
hx = lambda h: F([int(h[i:i+2], 16) for i in (1, 3, 5)])
# ---------- 땅 질감 ----------
def texture(name, col, w, h, con, gray=.35, relief=.5):
    """질감 사진(이음새 없음)을 바닥에 눕혀(세로 절반) 색을 맞추고, 왼쪽 위 빛을 받는 잔요철을 넣는다."""
    a = np.asarray(Image.open(TEX/f"{name}.jpg").convert("RGB").resize((w, h), Image.BOX)).astype(F); a = blur(np.dstack([a, np.ones((h, w), F)]), .6)[..., :3]; a = a/a.mean((0, 1)); lum = a@F([.3, .59, .11]); a = a*(1-gray)+lum[..., None]*gray; a = np.clip(a, .02, 4)**con; a /= a.mean((0, 1)); lum = a@F([.3, .59, .11])
    big = np.tile(lum, (3, 3)); lo = blur(np.dstack([big, np.ones_like(big)]), 6)[h:2*h, w:2*w, 0]; a = a*(np.clip(1+(lum-lo)*relief, .55, 1.6)*(1+.5*np.clip(lum-np.roll(lum, 2, 1), -.35, .35)))[..., None]; return a*col
SOIL = [("leafy_grass", "#5E6340", 1.3), ("sparse_grass", "#69664A", .85), ("withered_grass", "#7F7350", 1.15), ("grass_path_2", "#4A4F34", .8), ("dirt_floor", "#9A8763", 1.2), ("rock_face_03", "#787061", 1.0), ("brown_mud_dry", "#77654A", .8), ("farm_soil", "#5C4834", 1.0)]
def soil(dst):
    tiles = [texture(n, hx(c), 256, 128, k) for n, c, k in SOIL]; r = np.random.default_rng(4)
    for seed, c, amp in ((1, "#526B66", 5), (2, "#3A5259", 4)):  # 얕은 물, 깊은 물: 가로로 눕는 잔물결
        y, x = np.mgrid[0:128, 0:256]*2*math.pi; q = np.zeros((128, 256)); g = np.random.default_rng(seed)
        for _ in range(26): kx, ky = int(g.integers(-5, 6)), int(g.integers(4, 15)); q += np.sin(x/256*kx+y/128*ky+g.random()*6.3)/(1+abs(ky)/9)
        q /= q.std(); tiles.append(hx(c)+(np.where(q > 1.7, 1.6, 0)+q*.5)[..., None]*amp*F([.9, 1, .95]))
    a = np.clip(np.concatenate(tiles), 0, 255).astype(np.uint8); Image.fromarray(a).quantize(160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB").save(dst/"soil.webp", lossless=True, method=6); print("soil", (dst/"soil.webp").stat().st_size//1024, "KB")
# ---------- 조립 ----------
def org(nm, w, h): return (112, 152) if nm.startswith("b2/castle") else (72, 106) if nm[:2] == "b2" else (100, 118) if nm[:2] == "p2" else (w//2, round(h*.72))
def recolor(a, how):
    """진영색: 기와·깃발의 파랑과 빨강을 바꾼다. how: blue(내 성), red(다른 도시), wall-red, pale, ember"""
    c = a[..., :3].astype(F); r, g, b = c[..., 0], c[..., 1], c[..., 2]; L = c@F([.3, .59, .11])
    if how in ("red", "ember"): m = ss(b-r, 4, 22); t = F([1.52, .86, .62]) if how == "red" else F([1.75, .92, .42]); c = mixr(c, L[..., None]*t, m)
    if how == "blue": m = ss(r-b, 34, 58)*ss(r/np.maximum(g, 1), 1.24, 1.38); c = mixr(c, L[..., None]*F([.72, .98, 1.32]), m)
    if how == "troop": m = ss(r-b, 40, 70)*ss(r/np.maximum(g, 1), 1.55, 1.9); c = mixr(c, L[..., None]*F([.62, .95, 1.5]), m)
    if how == "wall-red": c = c*F([1.12, .74, .62])
    if how == "pale": c = L[..., None]*F([.98, .99, 1.02])*.5+c*.5
    o = a.copy(); o[..., :3] = np.clip(c, 0, 255); return o
RAW = {}
def raw(nm, m, tint=None, flip=False, lit=""):
    k = (nm, m, tint, flip, lit)
    if k not in RAW:
        im = Image.open(OUT/(f"li/{nm}{lit}.png" if lit else f"{nm}.png")).convert("RGBA"); w, h = im.width//SS, im.height//SS; ax, ay = org(nm, w, h)
        if tint: im = Image.fromarray(recolor(np.asarray(im), tint))
        a = np.asarray(im).astype(F); a[..., :3] *= a[..., 3:]/255; q = [Image.fromarray(a[..., i]).resize((round(im.width*m), round(im.height*m)), Image.LANCZOS) for i in range(4)]; a = np.dstack([np.asarray(i) for i in q])  # 가장자리가 검어지지 않도록 미리 곱해서 줄인다
        if flip: a = a[:, ::-1]; ax = w-ax
        RAW[k] = a, ax*SS*m, ay*SS*m
    return RAW[k]
SHD = {}
def shadow(nm, m):
    """낮 그림자(원본의 절반 해상도 또는 sh.png)를 목표 해상도로."""
    if (nm, m) not in SHD:
        f = OUT/f"li/{nm}.s1.png"
        if f.exists(): im = Image.open(f).convert("RGBA").getchannel("A"); s = Image.open(OUT/f"{nm}.png").size; ax, ay = org(nm, s[0]//SS, s[1]//SS); ax, ay, k = (ax+200)/2, (ay+100)/2, 2*m
        else: im = Image.open(OUT/f"{nm}.sh.png").convert("RGBA").getchannel("A"); ax, ay = org(nm, im.width, im.height); k = m
        a = np.asarray(im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.BOX)).astype(F)/255; a = np.clip((a-.05)/.78, 0, 1); SHD[nm, m] = a, ax*k, ay*k
    return SHD[nm, m]
def paste(o, a, x, y, fn):
    x, y = round(x), round(y); h, w = a.shape[:2]; a0, b0, a1, b1 = max(0, x), max(0, y), min(o.shape[1], x+w), min(o.shape[0], y+h)
    if a1 > a0 and b1 > b0: q = o[b0:b1, a0:a1]; q[...] = fn(q, a[b0-y:b1-y, a0-x:a1-x])
over = lambda q, a: a+q*(1-a[..., 3:]/255)
def comp(items, w, h, ax, ay, m, glow=False):
    """items: (이름, x, y[, {t:진영색, f:뒤집기, s:배율, z:높이}]). 결과: 본체 RGBA(4배), 그림자(1배), 불빛 RGB(1배)."""
    o = np.zeros((h*SS, w*SS, 4), F); sh = np.zeros((h, w), F); gl = np.zeros((h, w, 3), F)
    for it in sorted(items, key=lambda t: t[1]-t[2]):
        nm, x, y = it[:3]; k = it[3] if len(it) > 3 else {}; mm = round(m*k.get("s", 1), 3); sx, sy = ax+12*m*(x+y), ay+6*m*(x-y)-k.get("z", 0)
        a, ox, oy = raw(nm, mm, k.get("t"), k.get("f", False)); paste(o, a, sx*SS-ox, sy*SS-oy, over); s, ox, oy = shadow(nm, mm); paste(sh, s, sx-ox, sy-oy, np.maximum)
        g = OUT/f"li/{nm}.g.png"
        if glow and g.exists():
            im = Image.open(g).convert("RGBA"); q = np.asarray(im.resize((max(1, round(im.width*mm)), max(1, round(im.height*mm))), Image.BOX)).astype(F); q = q[..., :3]*(q[..., 3:]/255); bw, bh = Image.open(OUT/f"{nm}.png").size; gx, gy = org(nm, bw//SS, bh//SS); paste(gl, q, sx-(gx+200)*mm, sy-(gy+100)*mm, lambda p, v: p+v)
    a = o[..., 3:]; o[..., :3] = np.where(a > 0, o[..., :3]*255/np.maximum(a, 1e-3), 0); return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)), sh, gl
def pix(im, colors=40, soft=1.25, k=.92, sat=.9, outline=True):
    """합친 그림을 픽셀로 줄인다(pixelize의 건물 처리와 같다)."""
    t = OUT/"px"/f"_wm{os.getpid()}.png"; t.parent.mkdir(exist_ok=True); im.save(t); pixelize.SOFT = soft; rgb, body = shrink(t); t.unlink(); L = (rgb@F([.3, .59, .11]))[..., None]; rgb = np.clip((L+(rgb-L)*sat)*k, 0, 255); b = np.array(finish(rgb, body, build_palette([rgb[body]], min(colors, max(2, int(body.sum())//3))), None, outline))
    n = np.pad(body, 1); rim = body & ~(n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:])
    if not outline: b[rim, :3] = b[rim, :3]*.9
    return b, body
def ring(t, R, tint=None, gate=True, towers=(), gap=()):
    """한 변이 2R인 성벽. gap: 비워 둘 조각 (변, 번호)."""
    k = {"t": tint} if tint else {}; n = round(R); I = []
    for i in range(n):
        a = -R+1+2*i*(R/n)
        for sd, nm, x, y in (("n", "segx", a, R), ("w", "segy", -R, a), ("e", "segy", R, a), ("s", "segx", a, -R)):
            if (sd, i) in gap or (sd == "s" and gate and abs(a) < 2.2): continue
            I.append((f"w2/{nm}_{t}", x, y, k))
    if gate: I.append((f"w2/gate_{t}", 0, -R-.1, k))
    return I+[(f"w2/tower_{t}", x*R*1.01, y*R*1.01, k) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1), *towers)]
# ---------- 지도에 놓는 그림 ----------
CITY = {  # 성 규모 4단계: (성벽 단계, 반지름, 건물)
    1: (0, 6, [("b2/castle_1", 0, .8), ("b2/lumber_1", 3.8, 3.6), ("d2/hay", -4.2, 3), ("d2/well", 4.2, -3)]),
    2: (1, 7, [("b2/castle_2", 0, 1), ("b2/tavern_1", 4.6, 4.4), ("b2/storage_1", -4.6, -3.6), ("d2/market_b", 4.4, -3.6)]),
    3: (2, 8.4, [("b2/castle_3", .2, 1.2), ("b2/tavern_2", 5.6, 5.4), ("b2/storage_2", -5.4, -4.4), ("b2/academy_2", 5.4, -4.2), ("d2/market_a", -5.6, 3.6)]),
    4: (3, 10, [("b2/castle_3", -.4, 2.2), ("b2/academy_3", 6.8, 5.6), ("b2/barracks_3", -6.6, -5.2), ("b2/storage_3", 6.4, -5.2), ("b2/tavern_3", 6.8, .4), ("d2/fountain", 1.4, -5.6), ("d2/statue", -6.6, .4), ("d2/market_c", -6.6, 5.4)])}
CITY |= {  # 같은 규모라도 배치가 다른 성(다른 플레이어에게만 섞어 쓴다)
    "1b": (0, 6, [("b2/castle_1", -.8, 1.4), ("b2/tavern_1", 3.8, -2.8), ("d2/market_a", -4, -3), ("d2/cart", 3.6, 3.8)]),
    "2b": (1, 7, [("b2/castle_2", -.6, 2), ("b2/barracks_1", 4.7, -3), ("b2/farm_1", -4.6, -4.2), ("d2/tree_b", 5.2, 3.6)]),
    "3b": (2, 8.4, [("b2/castle_2", -1.8, 2.6), ("b2/barracks_2", 5.6, -4.6), ("b2/tavern_2", 5.6, 1.4), ("b2/watch_2", -5.8, -3.4), ("d2/altar", .6, -5), ("d2/cypress_a", 6.4, 6.4), ("d2/cypress_b", 4.8, 6.6)]),
    "4b": (3, 10, [("b2/castle_3", 1.4, 3.4), ("b2/watch_3", -6.8, 6.6), ("b2/tavern_3", -6.8, .6), ("b2/academy_3", -6.4, -5.6), ("b2/barracks_3", 6.6, -5.8), ("b2/defense_3", 7.4, .6), ("d2/altar", .6, -5.4), ("d2/cypress_a", 7.8, 7.8)])}
M = .28
def city(t, team):
    wt, R, B = CITY[t]; T = {"t": team}; I = ring(wt, R, T["t"] if wt > 1 else None, towers=((0, 1),) if t in (3, 4) else ((1, 0),) if wt > 1 else ())+[(n, x, y, T if n[:2] == "b2" else {}) for n, x, y in B]
    w, h = round(48*R*M+70), round(24*R*M+92); w += w % 2; ax, ay = w//2, h-round(12*R*M)-22; im, sh, gl = comp(I, w, h, ax, ay, M, True); b, body = pix(im, 56, 1.2, .96, .95)
    # 성터: 다져진 흙과 풀이 섞인 자락. 물 위에 놓이면 작은 섬처럼 보인다
    yy, xx = np.mgrid[0:h, 0:w]; u, v = (xx-ax)/12/M, (yy-ay)/6/M; X, Y = (u+v)/2, (u-v)/2; r = np.random.default_rng(int(str(t)[0])); nz = np.asarray(Image.fromarray(r.random((h//5+2, w//5+2)).astype(F)).resize((w, h), Image.BICUBIC))-.5
    d = (np.maximum(abs(X), 0)**4+np.maximum(abs(Y), 0)**4)**.25-R+nz*3.4; road = np.where(Y < -R, abs(X)-1.5+nz*1.6+np.clip(-Y-R-3.5, 0, 9)*.3, 9); d = np.minimum(d-1.5, road); e = d[..., None]
    tx = lambda n, c: np.tile(texture(n, hx(c), 200, 100, 1.3), (3, 2, 1))[:h, :w]; g = np.where(d[..., None] < -1.4, tx("dirt_floor", "#8E7852"), tx("brown_mud_dry", "#75633F")); al = ss(d, .9, -.7)*245; dark = 1-.55*np.clip(sh, 0, 1)*.8
    o = np.zeros((h, w, 4), F); o[..., :3] = g*dark[..., None]; o[..., 3] = al; s = sh*(al < 200)*118; q = s > al; o[q, :3] = (24, 22, 32); o[q, 3] = s[q]; k = b[..., 3:].astype(F)/255; o = np.dstack([b[..., :3]*k+o[..., :3]*(1-k), np.maximum(b[..., 3], o[..., 3])]); return np.clip(o, 0, 255).astype(np.uint8), ax, ay, gl
def foot(body, n, side=16):
    """산자락이 땅에 녹아들도록 아래와 양옆 가장자리로 갈수록 옅어지는 값(0~1)."""
    h, w = body.shape; yy, xx = np.mgrid[0:h, 0:w]; r = np.random.default_rng(3).random((h, w))*5; low = np.array([np.nonzero(body[:, x])[0].max(initial=0) for x in range(w)]); xs = np.nonzero(body.any(0))[0]
    return np.zeros((h, w)) if not len(xs) else np.minimum(ss(low-yy+r, 0, n), np.minimum(ss(xx-xs[0]+r, 0, side) if xs[0] > 0 else 1, ss(xs[-1]-xx+r, 0, side) if xs[-1] < w-1 else 1))
def single(nm, m, colors=28, k=.84, sat=.86, melt=0, tint=None):
    im = Image.open(OUT/f"{nm}.png"); w0, h0 = im.width//SS, im.height//SS; ax0, ay0 = org(nm, w0, h0); pad = 10; w, h = round(w0*m)+pad*2, round(h0*m)+pad*2; ax, ay = round(ax0*m)+pad, round(ay0*m)+pad; c, sh, _ = comp([(nm, 0, 0, {"t": tint} if tint else {})], w, h, ax, ay, m); b, body = pix(c, colors, 1.1, k, sat, outline=nm[:2] != "p2"); o = b.astype(F)
    if melt:  # 산자락을 땅에 녹인다
        o[..., 3] = np.where(body, o[..., 3]*foot(body, melt), 0)
    s = sh*112; q = o[..., 3] < 8; o[q, :3] = (24, 22, 32); o[q, 3] = np.where(s[q] > 4, s[q], 0); return np.clip(o, 0, 255).astype(np.uint8), ax, ay
DECOR = {**{n: (f"d2/{n}", .5) for n in ("pine_a", "pine_b", "tree_a", "tree_b", "tree_c", "olive_a", "olive_b", "cypress_a", "cypress_b", "bush_a", "bush_b", "rock_a", "rock_b")}, **{n: (f"d2/{n}", .55) for n in ("ruins", "altar", "statue", "campfire")}, "boat": ("d2/boat", .5), "crag_a": ("d2/crag_a", .5), "crag_b": ("d2/crag_b", .5), "farm": ("b2/farm_1", .42), "hut": ("b2/lumber_1", .42), **{f"peak_{c}": (f"p2/peak_{c}", 1.) for c in "abcd"}, **{f"hill_{c}": (f"p2/hill_{c}", .9) for c in "ab"}}
def islet():
    """바다에 놓인 성의 바닥: 모래톱과 풀이 있는 작은 섬."""
    w, h = 190, 96; yy, xx = np.mgrid[0:h, 0:w]; r = np.random.default_rng(9); nz = np.asarray(Image.fromarray(r.random((9, 14)).astype(F)).resize((w, h), Image.BICUBIC))-.5; q = 1-np.hypot((xx-w/2)/86, (yy-h/2)/41)+nz*.24+(r.random((h, w))-.5)*.03
    t = lambda n, c: np.tile(texture(n, hx(c), 256, 128, 1.1), (1, 1, 1))[:h, :w]; g = mixr(t("dirt_floor", "#9A8763"), t("leafy_grass", "#6A6844"), ss(q, .24, .36))*(1-.32*ss(q, .16, .07))[..., None]; g = np.where((q < .06)[..., None], F([146, 160, 146]), g); o = np.zeros((h, w, 4), F); o[..., :3] = g; o[..., 3] = np.where(q > .06, 255, ss(q, -.02, .05)*130); return np.clip(o, 0, 255).astype(np.uint8), w//2, h//2
def spear(t):
    """줄이면서 사라진 창대를 창날 아래로 다시 긋는다."""
    b, ax, ay = t; y, x = np.nonzero((b[..., :3].min(-1) > 165) & (b[..., 3] == 255))
    if len(y): c, y0 = int(np.median(x)), int(y.max())+1; [b.__setitem__((j, c), (104, 78, 52, 255)) for j in range(y0, min(b.shape[0], y0+13)) if b[j, c, 3] < 255]
    return b, ax, ay
def march():
    """행군하는 병사: 앞모습·뒷모습 각 4동작을 한 줄로."""
    T = {}
    for d in "fb":
        for i, f in enumerate((0, 1, 0, 2)):
            for team in ("red", "blue"): T[f"{team}_{d}{i}"] = spear(single(f"folk/soldier-walk_{d}{f}", .62, 22, 1.1, .95, tint="troop" if team == "blue" else None))
    return T
def sprites(dst):
    T = {}
    for n, (p, m) in DECOR.items(): T[n] = single(p, m, 36 if p[:2] == "p2" else 28, .9 if p[:2] in ("p2", "b2") else .84, melt=12 if p[:2] == "p2" else 0)
    T |= march(); T["islet"] = islet()
    for t in CITY:
        for team in ("red",) if "b" in str(t) else ("blue", "red"): b, ax, ay, gl = city(t, team); T[f"{team}_{t}"] = b, ax, ay
        a = np.clip(gl*1.3, 0, 255); q = a.max(-1); q = np.where(q < 5, 0, q); T[f"glow_{t}"] = np.dstack([np.clip(a*255/np.maximum(q, 1)[..., None], 0, 255), q]).astype(np.uint8), ax, ay
    J = {}; R = []
    for n, (b, ax, ay) in T.items(): bb = Image.fromarray(b[..., 3]).point(lambda v: 255 if v > 3 else 0).getbbox(); R.append((n, b[bb[1]:bb[3], bb[0]:bb[2]], ax-bb[0], ay-bb[1]))
    R.sort(key=lambda r: -r[1].shape[0]); W = 1024; x = y = rh = 0
    for n, b, ax, ay in R:
        h, w = b.shape[:2]
        if x+w > W: x, y, rh = 0, y+rh+1, 0
        J[n] = [x, y, w, h, ax, ay]; x += w+1; rh = max(rh, h)
    o = np.zeros((y+rh, W, 4), np.uint8)
    for n, b, _, _ in R: x, y, w, h = J[n][:4]; o[y:y+h, x:x+w] = b
    Image.fromarray(o).save(dst/"sprites.webp", lossless=True, method=6); (ROOT/"data/worldmap.js").write_text("// tools/art/worldmap.py가 만든다. 직접 고치지 말 것(sprites.webp 자리표: x, y, 너비, 높이, 발밑 x, 발밑 y).\nwindow.WORLD_ART = "+json.dumps(J, separators=(",", ":"))+";\n"); print("sprites", o.shape, (dst/"sprites.webp").stat().st_size//1024, "KB")
if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    for a in sys.argv[2:] or ["soil", "sprites", "scenes"]:
        k, _, ids = a.partition(":")
        if k == "scenes": import scenes; scenes.run(d, [int(i) for i in ids.split(",") if i])
        else: {"soil": soil, "sprites": sprites}[k](d)
