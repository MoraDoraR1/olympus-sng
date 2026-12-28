"""건물 스프라이트(몬스터 그림체). blender -b --python build2.py -- [이름_등급 ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real import *
KIND = {2: "clay", 3: "slate"}
W1 = {2: "rubble", 3: "ashlarL"}; W2 = {2: "stucco", 3: "limeW"}; ACC = {2: "clothR", 3: "clothB"}
MT["cliff"] = ("rock_face_03", "#A89A82", 1.6, .5, 1.2, .5, .2); MT["cliffW"] = ("rock_face_03", "#A79C88", 1.7, .45, 1.0, .45, .1)
MT["limeW"] = ("rock_face_03", "#D3C8B2", 2.2, .2, .5, .45, .06)
def pad(t, pts, seed=1, m=None):
    """마당 흙바닥은 지형 그림(city.py)이 칠한다. 3등급만 문 앞에 닳은 판석을 몇 장 깐다."""
    if t < 3: return
    rd = random.Random(seed)
    for i in range(9): B(rd.uniform(-1.5, 1.5), rd.uniform(-2.1, -.9), -.03, rd.uniform(.42, .7), rd.uniform(.36, .5), .07, "limeD", rd.uniform(-.25, .25), amp=.03, bev=.03, lv=3)
turf = lambda *a, **k: None  # 풀포기도 지형 쪽에서 그린다(외곽선이 붙으면 낙서처럼 보인다)
YP = [(-2.15, -2.15), (2.15, -2.15), (2.15, 2.1), (-2.15, 2.1)]

def hipside(W, h, seed, kind="clay"):
    """네 면 지붕의 한 면(-y 쪽): 기와를 삼각형으로 자른다."""
    rd = random.Random(seed); base = [lin(c) for c in TILE[kind]]; vs = []; fs = []; cs = []; L = math.hypot(W, h); V = Vector((0, -W, -h)).normalized(); N_ = Vector((0, -h, W)).normalized(); n = 5; a = .14
    for j in range(n):
        v0 = L*j/n; half = W*(j+1)/n; m = max(1, round(2*half/a))
        for i in range(m):
            u = -half+(i+.5)*2*half/m; col = rd.choice(base); k = rd.uniform(.7, 1.2); b = len(vs)
            for e in (0, 1):
                vv = v0+e*L/n*1.12; uu = u*(1 if e else j/(j+1) if j else .2)
                for q in range(4): t = math.pi*q/3; vs.append(tuple(Vector((uu-math.cos(t)*a*.5*(1 if e else .9), 0, h))+V*vv+N_*(math.sin(t)*.05+(.03 if e == 0 else 0)+rd.uniform(0, .008))))
            for q in range(3): fs.append((b+q, b+q+1, b+q+5, b+q+4)); cs.append([x*k for x in col])
            fs.append((b+4, b+5, b+6, b+7)); cs.append([x*k*.45 for x in col])
    b = len(vs); vs += [(0, 0, h-.01), (-W, -W, -.01), (W, -W, -.01)]; fs.append((b, b+1, b+2)); cs.append([x*.4 for x in base[2]]); o = mesh(vs, fs); paintmesh(o, cs); o.data.materials.append(rm("tileN", True)); beam((0, 0, h+.02), (-W, -W, .02), .05, "clayN")


def tower(x, y, w, h, seed, kind="clay", m="ashlar", foot=1.0, win=True, roof=True):
    """네모 망루: 아래가 넓은 돌벽, 나무 난간, 네 면 기와지붕."""
    if foot: B(x, y, 0, w*1.12, w*1.12, foot, "rubble", taper=.94, amp=.09, size=.5, bev=.07)
    B(x, y, max(0, foot-.05), w, w, h-foot+.05, m, taper=.95, amp=.05); B(x, y, h, w*1.1, w*1.1, .14, "limeD", amp=.03, bev=.02)
    for a in (-1, 1):
        for b in (-1, 1): B(x+a*w*.44, y+b*w*.44, h+.14, .16, .16, .62, "timber", amp=.01, lv=2)
        B(x+a*w*.46, y, h+.14, .07, w*.9, .3, "plank", amp=.01, lv=2); B(x, y+a*w*.46, h+.14, w*.9, .07, .3, "plank", amp=.01, lv=2)
    if roof:
        with into(group(x, y, h+.72)):
            for k in range(4):
                with into(group(0, 0, 0, k*math.pi/2)): hipside(w*.5+.22, .62, seed+k, kind)
            B(0, 0, .52, .2, .2, .16, "clayN" if kind == "clay" else "bronzeN", amp=.02, lv=2)
    if win: opening(x, y-w*.485, h*.62, .16, .36, shut=False); opening(x+w*.485, y, h*.62, .16, .36, "+x", shut=False)
def castle(t):
    if t == 1:  # 흙 둔덕 위의 나무 울타리와 초가 큰집
        B(0, .1, -.1, 6.0, 5.8, .55, "mudN", taper=.93, amp=.16, size=.8, bev=.14, lv=5); z = .42; yard([(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)], "earth", z+.03, 3)
        [boulder(x, y, .1, r, i) for i, (x, y, r) in enumerate([(-2.9, -2.5, .4), (2.9, -2.6, .42), (3.0, .8, .34), (-2.95, 1.0, .33), (1.7, -3.0, .28), (3.0, 2.6, .36)])]
        B(-.1, .6, z, 2.7, 3.1, .5, "rubble", amp=.07); B(-.1, .6, z+.48, 2.6, 3.0, .95, "daub", amp=.06); thatched(-.1, .25, z+1.42, 2.6, 3.9, 1.35, "daub", seed=3, sag=.1)
        for x in (-1.25, -.5, .3, 1.05): beam((x, -1.55, z), (x, -1.55, z+1.45), .085, "timber")
        beam((-1.45, -1.55, z+1.46), (1.25, -1.55, z+1.44), .075, "timberD"); doorway(-.1, -.96, z, .66, 1.1, ajar=True, frame="timber"); opening(1.21, .2, z+.75, .26, .34, "+x"); opening(1.21, 1.35, z+.75, .26, .34, "+x"); aspisN(-.1, -1.68, z+1.95, .24, "clothR")
        rd = random.Random(4)
        for i in range(13):
            q = -2.6+5.2*i/12
            for x, y in ((q, 2.62), (2.62, q if i > 3 else None), (-2.62, q if i > 3 else None)):
                if y is None: continue
                h = rd.uniform(.95, 1.2); beam((x, y, z-.1), (x+rd.uniform(-.03, .03), y, z+h), .12, "barkN", .1); tube((x, y, z+h), (x, y, z+h+.2), .1, rm("timberL"), .008, 8)
        for x, y in ((-2.15, -1.9), (2.15, -1.9)):
            for a in (-1, 1):
                for b in (-1, 1): beam((x+a*.42, y+b*.42, z-.1), (x+a*.34, y+b*.34, z+2.0), .065, "timber"); beam((x+a*.36, y+b*.36, z+1.9), (x+a*.36, y+b*.36, z+2.75), .045, "timber", amp=0)
            B(x, y, z+1.8, 1.0, 1.0, .1, "plank", amp=.02, lv=3); [B(x+a, y+b, z+1.9, w, d, .3, "plank", amp=.01, lv=2) for a, b, w, d in ((0, -.46, 1, .06), (0, .46, 1, .06), (-.46, 0, .06, 1), (.46, 0, .06, 1))]; thatched(x, y, z+2.65, .75, .8, .5, "timber", over=.2, seed=int(x)+9, sag=.02); pennon(x, y, z+3.1, .8, "clothR", .42)
        steps(-.05, -3.15, 0, 1.5, 3, .15, .22, "limeD"); [torch(s*1.05-.1, -2.3, z, .85) for s in (-1, 1)]; jar(1.35, -1.9, z, .8); sackT(1.45, -1.45, z, 1, 3); plankpile(-1.55, -.3, z, .8, .4, 4, 1.4); [turf(x, y, 0, .5, 50, i) for i, (x, y) in enumerate([(-3.1, -1.4), (3.2, -1.6), (3.2, 1.9), (-1.6, -3.1)])]; return
    g = t == 3; K = KIND[t]; C2 = ACC[3]
    # 바위 언덕 위에 쌓은 성채: 옹벽·계단·신전·망루
    B(0, .1, -.1, 6.0, 5.8, 1.0, "rubble" if not g else "ashlar", taper=.95, amp=.14 if not g else .08, size=.7, bev=.12, lv=5); B(0, .1, .85, 5.75, 5.55, .1, "flag", amp=.05, bev=.03, lv=4)
    for i, (x, y, r) in enumerate([(-3.0, -2.4, .62), (-2.2, -3.05, .42), (-3.05, -.6, .45), (3.05, -2.7, .6), (2.35, -3.1, .4), (3.15, .4, .55), (3.1, 1.6, .42), (3.0, 2.7, .6), (-3.1, 1.3, .5), (1.75, -3.15, .3), (3.2, -1.2, .36)]): boulder(x, y, .1*r, r*(1 if not g else .82), i+3)
    steps(0, -3.75, 0, 1.75 if not g else 2.05, 7, .135, .16, "limeD" if not g else "lime"); z = .95
    for s in (-1, 1): B(s*(1.12 if not g else 1.28), -3.2, 0, .34, 1.25, .72, "ashlar", amp=.04); (statueN(s*1.28, -3.4, .72, .8) if g else None)
    m0 = "lime" if not g else "marbleW"
    for i in range(3 if not g else 4): B(-.1, .35, z+i*.13, 3.5-i*.2, 4.3-i*.2, .13, m0, amp=.03, bev=.02)
    z2 = z+(.39 if not g else .52); H = 1.75 if not g else 2.0; x0 = -.1; cx = 1.3; y0, y1 = -1.45, 2.15; n = 5 if not g else 6
    B(x0, .55, z2, 2.0, 2.7, H, "ashlarL", amp=.03); doorway(x0, -.8, z2, .62, 1.25, m="plank" if not g else "bronzeN")
    for i in range(n): pillar(x0-cx+i*cx*2/(n-1), y0, z2, H, .155 if not g else .15, m0)
    for j in range(1, 7):
        for s in (-1, 1): pillar(x0+s*cx, y0+j*(y1-y0)/6, z2, H, .15, m0)
    B(x0, .35, z2+H, 3.0, 4.0, .2, m0, amp=.03, bev=.02); B(x0, .35, z2+H+.2, 2.92, 3.92, .17, "limeD" if not g else m0, amp=.03, bev=.02); fr = "clothB" if not g else "bronzeN"
    for i in range(9): B(x0-1.32+i*.33, -1.62, z2+H+.22, .13, .05, .14, fr, amp=0, bev=.005, lv=1)
    for i in range(12): B(x0+1.47, -1.5+i*.335, z2+H+.22, .05, .13, .14, fr, amp=0, bev=.005, lv=1)
    B(x0, .35, z2+H+.37, 3.2, 4.15, .08, m0, amp=.025, bev=.015, lv=3); tiled(x0, .35, z2+H+.44, 3.0, 4.0, 1.0, m0, K, over=.14, seed=4, sag=.06); o = cyl(x0, -1.67, z2+H+.8, .2, .05, rm("bronzeN"), n=20); o.rotation_euler = (math.pi/2, 0, 0)
    if g: [wear(lathe(x0+dx, -1.78, z2+H+q, [(.06, 0), (.13, .12), (.05, .26), (.1, .36), (.01, .5)], rm("bronzeN"), 10), 0, 0, 0) for dx, q in ((0, 1.45), (-1.62, .42), (1.62, .42))]
    mt = "ashlar" if not g else "ashlarL"; tower(-2.25, 2.05, 1.25, 4.1 if not g else 4.8, 11, K, mt); tower(2.35, -1.95, 1.1, 2.75 if not g else 3.2, 21, K, mt)
    if g: tower(2.35, 2.35, 1.1, 3.9, 41, K, mt); tower(-2.4, -1.95, 1.0, 2.3, 51, K, mt)
    B(2.25, 1.0 if g else 1.35, .9, 1.15, 1.7 if g else 2.1, 1.05, "daub" if not g else "limeW", amp=.04); tiled(2.25, 1.0 if g else 1.35, 1.95, 1.15, 1.7 if g else 2.1, .5, "daub" if not g else "limeW", K, over=.15, seed=31); opening(2.83, .9, 1.35, .22, .34, "+x"); (opening(2.83, 1.85, 1.35, .22, .34, "+x") if not g else None); doorway(2.25, .15 if g else .29, .95, .4, .82)
    cloth(2.35, -2.53, 2.2 if not g else 2.6, .42, .95 if not g else 1.2, C2, seed=2); cloth(-2.25, 1.4, 3.3 if not g else 4.0, .4, 1.0 if not g else 1.3, C2, seed=5); [torch(s*1.05-.1, -2.0, .95, .8) for s in (-1, 1)]
    if g: cloth(-2.4, -2.48, 1.8, .4, .8, C2, seed=7); cypressT(-2.45, -.3, .92, 1.9, 2); cypressT(-2.45, .75, .92, 1.7, 5); bushT(1.55, -2.2, .92, .22, 5, "leafO")
    else: oliveT(-2.35, -1.75, .92, .85, 3); bushT(-2.4, .2, .92, .24, 5, "leafO"); jar(1.45, -2.25, .95, .8); jar(1.7, -2.05, .95, .65)
    [turf(x, y, z_, .5, 50, i) for i, (x, y, z_) in enumerate([(-3.2, -1.6, 0), (3.3, -2.0, 0), (3.35, 2.2, 0), (-1.7, -3.3, 0), (-2.2, -2.4, .93)][:4 if g else 5])]

def signpost(x, y, z, m="bronzeN"): beam((x, y, z), (x+.02, y, z+1.55), .05, "timberD"); beam((x, y, z+1.42), (x+.55, y, z+1.42), .035, "timberD", amp=0); B(x+.35, y, z+.98, .44, .05, .34, "plank", amp=.01, lv=2); o = cyl(x+.35, y-.03, z+1.15, .11, .03, rm(m), n=14); o.rotation_euler = (math.pi/2, 0, 0)
def table(x, y, z): B(x, y, z+.32, .85, .42, .06, "plank", amp=.015, lv=2); [B(x+s*.32, y, z, .07, .3, .32, "timber", amp=.01, lv=2) for s in (-1, 1)]; [cyl(x+dx, y+dy, z+.38, .045, .1, rm("clayN"), n=10) for dx, dy in ((-.2, .05), (.12, -.08), (.28, .08))]; [cyl(x+dx, y-.4, z, .1, .2, rm("timber"), n=10) for dx in (-.25, .25)]
def pergola(x0, x1, y0, y1, z, h=1.2, seed=0):
    for x in np.linspace(x0+.15, x1-.15, 3): beam((x, y0, z), (x+.02, y0, z+h), .045, "timber")
    beam((x0, y0, z+h), (x1, y0, z+h-.03), .045, "timber"); [beam((x, y0-.2, z+h+.02), (x+.02, y1, z+h+.1), .03, "timberL", amp=.01) for x in np.linspace(x0+.1, x1-.1, 8)]; n = max(4, round((x1-x0)/.28))
    for i in range(n): leaves(x0+.15+i*.28, (y0+y1)/2-.25+.35*math.sin(i*2.1+seed), z+h+.16, .22, "leafN", 110, (1.2, 1.3, .5), i+seed*9, .08)
def tavern(t):
    pad(t, YP, 3); z = .04
    if t == 1:
        B(.1, .65, z, 2.6, 1.9, .4, "rubble", amp=.07); B(.1, .65, z+.38, 2.5, 1.8, .8, "daub", amp=.06); thatched(.1, .65, z+1.16, 1.8, 2.5, 1.0, "daub", rz=math.pi/2, seed=5); doorway(-.35, -.28, z, .52, .96, ajar=True, frame="timber"); opening(.7, -.27, z+.55, .28, .32); opening(1.36, .6, z+.55, .28, .32, "+x"); pergola(-1.5, .5, -1.4, -.3, z, 1.15, 2)
        signpost(-1.95, -1.55, z); table(-.6, -.95, z); cask(1.35, -.95, z); cask(1.72, -1.15, z); cask(1.4, -1.4, z, .17, .36); jar(1.95, -.5, z, .9); sackT(.85, -1.5, z, 1, 3); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -1.0, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); bushT(-1.8, 1.4, z, .28, 4); return
    g = t == 3; K, w1, w2 = KIND[t], W1[t], W2[t]; h2 = 1.05 if not g else 1.2
    # ㄱ자 2층 여관: 본채 + 낮은 부엌채, 포도 덩굴 그늘막
    B(-.1, .75, z, 2.7, 1.7, 1.25, w1, amp=.06 if not g else .03); B(-.1, .75, z+1.25, 2.72, 1.72, h2, w2, amp=.05); (None if g else [B(x, -.1, z+1.2, .1, .1, 1.1, "timberD", amp=.015, lv=2) for x in (-1.4, .05, 1.2)]); B(-.1, -.11, z+1.2, 2.76, .1, .11, "timber" if not g else "limeD", amp=.02, lv=3); B(1.26, .75, z+1.2, .1, 1.76, .11, "timber" if not g else "limeD", amp=.02, lv=3)
    tiled(-.1, .75, z+1.23+h2, 1.72, 2.72, .72, w2, K, over=.24, rz=math.pi/2, seed=5, sag=.09 if not g else .05)
    B(1.55, -.35, z, 1.05, 1.5, 1.05, w2, amp=.05); tiled(1.55, -.35, z+1.05, 1.05, 1.5, .45, w2, K, over=.17, seed=8, sag=.05); B(1.2, 1.2, z+1.5+h2, .3, .3, .75, "rubble", amp=.05, lv=3); doorway(1.5, -1.12, z, .42, .84, ajar=True); opening(2.08, -.3, z+.5, .26, .32, "+x")
    doorway(-.55, -.12, z, .5, .98, ajar=True); opening(.4, -.12, z+.5, .28, .34); [opening(x, -.13, z+1.55, .26, .4) for x in (-.95, -.3, .65)]; opening(1.27, .85, z+1.55, .28, .4, "+x")
    if g:
        [pillar(x, -1.3, z, 1.2, .09, "marbleW", 10) for x in (-1.45, -.75, -.05, .65)]; B(-.4, -1.3, z+1.2, 2.4, .2, .12, "marbleW", amp=.02, lv=3); B(-.4, -.7, z+1.22, 2.4, 1.2, .08, "plank", amp=.02, lv=3); [leaves(-1.4+i*.3, -1.15+.2*math.sin(i*2.1), z+1.42, .2, "leafN", 100, (1.2, 1.1, .55), i, .08) for i in range(8)]; cloth(-1.05, -.16, z+2.25, .36, .75, "clothP", seed=4); statueN(2.0, 1.75, z, .7, "marbleW")
    else: pergola(-1.65, .9, -1.35, -.1, z)
    signpost(-1.95, -1.65, z); table(-.75, -1.0 if not g else -1.75, z); cask(1.75, -1.55, z); cask(1.3, -1.72, z); cask(2.02, -1.2, z, .17, .38); jar(-1.75, -.35, z, 1.0); jar(-1.95, -.1, z, .8); sackT(.95, -1.45, z, 1, 3); bushT(-1.85, 1.6, z, .26, 4); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -1.0, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7)

def sheaves(x, y, z, n=3): [lathe(x+i*.32, y+.12*(i % 2), z, [(.09, 0), (.05, .16), (.12, .36), (.02, .4)], rm("hayN"), 9) for i in range(n)]
def hayheap(x, y, z, r=.5, seed=1): o = blob(x, y, z+r*.55, r, rm("hayN"), (1, 1, 1.1), .14, 1.5, 4, seed); wear(o, .1, .12, 0, 1)
def veg(x, y, z, nx=5, ny=3, seed=0): B(x, y, -.02, nx*.27, ny*.32, .1, "soilN", amp=.05, lv=4); [leaves(x+(i-(nx-1)/2)*.25, y+(j-(ny-1)/2)*.3, z+.13, .1, "leafN", 34, (1, 1, .8), seed+i*5+j, .07) for i in range(nx) for j in range(ny)]
def farm(t):
    pad(min(t, 2), [(-.1, -2.2), (2.2, -2.1), (2.2, 2.1), (-.1, 2.1)], 4); z = .04
    B(-1.05, -.2, -.05, 2.1, 3.9, .1, "soilN", amp=.05, bev=.03, lv=5); grain(-1.05, -.05, z, 2.0, 3.6, 5, cut=lambda x, y: y < -1.35 and x > -1.2); sheaves(-.75, -1.65, z)
    palisade(-2.1, -2.15, -2.1, 1.9, 0, .42, 2); palisade(-2.1, -2.15, .1, -2.2, 0, .42, 3); turf(2.25, -1.9, 0, .35, 40, 5); turf(-2.2, .4, 0, .3, 40, 8); turf(.6, 2.2, 0, .4, 40, 9); veg(1.35, -1.35, z)
    if t == 1:
        B(1.15, .95, z, 1.4, 1.4, .3, "rubble", amp=.07); B(1.15, .95, z+.28, 1.3, 1.3, .75, "daub", amp=.06); thatched(1.15, .95, z+1.0, 1.3, 1.3, .85, "daub", seed=6); doorway(1.05, .28, z, .46, .86, ajar=True, frame="timber"); opening(1.82, .9, z+.5, .24, .28, "+x"); hayheap(.3, 1.7, z, .42, 3); jar(.35, -.25, z, .85); sackT(1.85, -.25, z, 1, 2); cartN(.45, -.75, z, .4); return
    g = t == 3; K, w1, w2 = KIND[t], W1[t], W2[t] if t == 3 else "daub"
    if not g:
        B(1.15, .85, z, 1.55, 1.75, .5, w1, amp=.07); B(1.15, .85, z+.48, 1.5, 1.7, .85, w2, amp=.05); tiled(1.15, .85, z+1.32, 1.5, 1.7, .68, w2, K, over=.2, seed=6, sag=.08); doorway(1.0, -.03, z, .62, .98, ajar=True); opening(1.92, .75, z+.62, .28, .34, "+x"); opening(1.05, .0, z+1.42, .2, .22, shut=False)
        B(1.98, 1.75, z, .5, .7, .75, "rubble", amp=.05); [beam((.1, y, z), (.1, y, z+.95), .045, "timber") for y in (.1, 1.5)]; beam((.1, .0, z+.95), (.1, 1.6, z+.93), .04, "timber")
        with into(group(.2, .8, z+1.02)): o = B(0, 0, 0, .52, 1.75, .07, "hayN", amp=.06); o.rotation_euler = (0, -.5, 0)
        [blob(.28+.05*i, .5+.5*i, z+.18, .24, rm("hayN"), (1, 1, .85), .2, 2, 3, i) for i in range(2)]; oliveT(-1.95, 2.0, 0, .75, 6)
    else:  # 둥근 돌 풍차와 큰 곳간
        x, y = 1.35, 1.15; drum(x, y, z, .86, 2.3, "limeW", .68); drum(x, y, z, .92, .3, "rubble", .9); roundroof(x, y, z+2.3, [(.02, .85), (.45, .38), (.86, -.04)], K, 7); doorway(x, y-.83, z, .4, .86); opening(x, y-.74, z+1.45, .18, .26, shut=False); opening(x+.78, y, z+1.0, .18, .26, "+x", shut=False); hub = Vector((x-.25, y-1.12, z+2.3)); beam((x, y, z+2.35), hub, .07, "timberD", amp=0)
        for i in range(8):
            a = i*math.pi/4+.25; e = hub+Vector((math.cos(a)*1.2, 0, math.sin(a)*1.2)); a2 = a+.42; e2 = hub+Vector((math.cos(a2)*.95, .05, math.sin(a2)*.95)); beam(hub, e, .024, "timberL", amp=0)
            if i % 2 == 0: o = mesh([tuple(hub+(e-hub)*.22), tuple(e), tuple(e2)], [(0, 1, 2)]); o.data.materials.append(rm("clothN")); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .025
        B(.35, 1.75, z, .9, .7, .8, w2, amp=.05); tiled(.35, 1.75, z+.8, .9, .7, .4, w2, K, over=.12, seed=9, sag=.03); hayheap(.25, .45, z, .4, 3)
    jar(.35, -.35, z, .85); jar(.12, -.5, z, .7); sackT(1.75, -.35, z, 1, 2); sackT(2.02, -.25, z, .9, 5)

def barracks(t):
    pad(t, [(-2.2, -2.2), (2.2, -2.2), (2.2, 2.1), (-2.2, 2.1)], 7); z = .04
    def dummy(x, y, s): beam((x, y, z), (x+.03, y, z+.95), .045, "timber"); beam((x-.3, y, z+.68), (x+.3, y, z+.66), .032, "timber", amp=0); o = lathe(x, y, z+.38, [(.08, 0), (.15, .12), (.15, .34), (.06, .42)], rm("hayN"), 12); wear(o, .05, .15, 0, 1); blob(x, y, z+.94, .115, rm("sackN"), (1, 1, 1.1), .1, 2, 2, s); aspisN(x-.03, y-.18, z+.56, .15, "clothR")
    def rack(x, y):
        B(x, y, z+.52, 1.0, .07, .06, "timber", amp=.01, lv=2); [B(x+s*.45, y, z, .07, .07, .62, "timber", amp=.01, lv=2) for s in (-1, 1)]
        for i in range(5): px = x-.35+i*.17; beam((px, y-.23, z), (px+.02, y+.05, z+1.25), .018, "timberL", amp=0); tube((px+.02, y+.05, z+1.25), (px+.03, y+.1, z+1.45), .04, rm("ironN"), .004, 6)
    B(-.3, -1.35, z-.02, 2.6, 1.25, .05, "soilN", amp=.03, lv=4)
    if t == 1:  # 가죽·아마포 천막 진영
        def tent(x, y, w, d, h, m, seed):
            with into(group(x, y, z)):
                for s in (-1, 1):
                    v = []; f = []; n = 8
                    for j in range(n+1):
                        for i in range(n+1): a, b_ = i/n, j/n; sag = .09*math.sin(a*math.pi)*math.sin(b_*math.pi)+.03*math.sin(b_*9+seed); v.append((s*(w/2*a-sag*.6), -d/2+d*b_, h*(1-a)-sag*.6+.02))
                    for j in range(n):
                        for i in range(n): q = j*(n+1)+i; f.append((q, q+1, q+n+2, q+n+1))
                    o = mesh(v, f); o.data.materials.append(rm(m)); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .03; [setattr(p, "use_smooth", True) for p in o.data.polygons]
                [wear(prism([(-w/2+.05, 0), (w/2-.05, 0), (0, h-.05)], e*(d/2-.08)-.02, e*(d/2-.08)+.02, rm("clothN"), 0), .03, .3, 0, 3) for e in (-1, 1)]; prism([(-w*.13, 0), (w*.13, 0), (0, h*.72)], -d/2+.02, -d/2+.05, rm("dark"), 0); beam((0, -d/2-.03, 0), (0, -d/2-.03, h+.16), .035, "timber", amp=0); beam((0, d/2, 0), (0, d/2, h+.16), .035, "timber", amp=0); beam((0, -d/2-.15, h), (0, d/2+.12, h), .03, "timber", amp=0); [tube((s*w*.25, e*d*.5, h*.5), (s*w*.72, e*d*.62, 0), .01, rm("sackN"), n=4) for s in (-1, 1) for e in (-1, 1)]
        tent(-.95, .85, 1.75, 1.9, 1.45, "clothN", 1); tent(1.05, 1.0, 1.45, 1.6, 1.2, "clothR", 2); dummy(-1.2, -1.35, 1); dummy(-.35, -1.5, 2); rack(1.35, -.65); pennon(-2.0, -.4, z, 1.8, "clothR", seed=3); [boulder(1.3+.17*math.cos(i*1.05), -1.55+.17*math.sin(i*1.05), z+.03, .075, i) for i in range(6)]; [beam((1.3+.12*math.cos(a), -1.55+.12*math.sin(a), z), (1.3-.04*math.cos(a), -1.55-.04*math.sin(a), z+.22), .025, "timberD", amp=0) for a in (0, 2, 4)]; lathe(1.3, -1.55, z+.06, [(.07, 0), (.08, .06), (.01, .26)], "fireN", 8); chest(1.95, -1.1, z, .34, .3); turf(-2.2, .8, 0, .35, 40, 3); turf(2.3, -1.7, 0, .35, 40, 4); turf(-.6, -2.3, 0, .4, 40, 5); return
    g = t == 3; K, w1, w2 = KIND[t], W1[t], W2[t]; up = .0 if not g else .25
    B(-.1, 1.05, z, 3.4, 1.5, .55, w1, amp=.07 if not g else .03); B(-.1, 1.05, z+.53, 3.32, 1.44, .95+up, w2, amp=.05); tiled(-.1, 1.05, z+1.47+up, 1.44, 3.32, .62, w2, K, over=.2, rz=math.pi/2, seed=9, sag=.1 if not g else .05)
    for x in (-1.6, -.85, -.1, .65, 1.4): (beam((x, -.15, z), (x, -.15, z+1.12), .065, "timber") if not g else pillar(x, -.15, z, 1.15, .1, "marbleW", 10))
    beam((-1.75, -.15, z+1.14), (1.55, -.15, z+1.12), .055, "timber") if not g else B(-.1, -.15, z+1.14, 3.3, .2, .12, "marbleW", amp=.02, lv=3); shingles((-1.8, .38, z+1.42+up*.3), (1, 0, 0), (0, -.78, -.28), 3.4, .83, K, 12, .05, .15, .2)
    doorway(-.1, .33, z, .56, 1.0, ajar=True); [aspisN(x, .28, z+.72, .2, m) for x, m in ((-1.3, "clothR"), (-.78, "clothB"), (.58, "clothR"), (1.1, "clothR"))]; opening(1.57, 1.1, z+.72, .26, .32, "+x")
    def turret(x, y, h, m="ashlar"): B(x, y, z, .85, .85, h, m, taper=.94, amp=.05); B(x, y, z+h, .95, .95, .12, "limeD", amp=.03, lv=3); merlons(x, y, z+h+.1, .72, m, .2, .22); pennon(x, y, z+h+.1, 1.15, "clothR"); opening(x, y-.42, z+h*.68, .13, .32, shut=False); opening(x+.41, y, z+h*.68, .13, .32, "+x", shut=False)
    turret(1.75, 1.75, 2.35 if not g else 2.9, "ashlar" if not g else "ashlarL")
    if g: turret(-1.75, 1.75, 2.9, "ashlarL"); cloth(-.1, -.28, z+1.1, .5, .75, "clothR", seed=6); statueN(-1.9, -.75, z, .75)
    dummy(-1.15, -1.35, 1); dummy(-.35, -1.5, 2); rack(1.35, -1.25); aspisN(1.0, -1.62, z+.2, .2, "clothB"); chest(1.95, -.6, z, .36, .3); chest(1.9, -1.0, z, .3, .1); (None if g else pennon(-1.95, -.5, z, 1.75, "clothR", seed=3)); turf(-2.2, .8, 0, .35, 40, 3); turf(2.3, -1.7, 0, .35, 40, 4); turf(-.6, -2.3, 0, .4, 40, 5); (None if g else bushT(-1.95, 1.9, 0, .27, 8, "leafO"))

def lumber(t):
    pad(min(t, 2), YP, 11); z = .04
    def stump(x, y): C(x, y, z, .26, .3, "barkN", .22); cyl(x, y, z+.3, .2, .015, rm("timberL"), n=14); beam((x+.02, y, z+.32), (x+.36, y-.06, z+.78), .028, "timberL", amp=0); B(x+.02, y, z+.3, .14, .05, .18, "ironN", amp=0, lv=1)
    def chips(n, x0, y0, x1, y1): rd = random.Random(n); [B(rd.uniform(x0, x1), rd.uniform(y0, y1), z+.01, rd.uniform(.05, .12), .04, .02, "timberL", rd.uniform(0, 3), amp=0, bev=0, lv=1) for _ in range(n)]
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): beam((.75+sx*.95, .8+sy*.75, z), (.75+sx*.95, .8+sy*.75, z+(1.15 if sy < 0 else 1.6)), .075, "barkN")
        beam((-.35, .05, z+1.15), (1.85, .05, z+1.13), .055, "timber"); beam((-.35, 1.55, z+1.6), (1.85, 1.55, z+1.58), .055, "timber"); lean_thatch(.75, .8, z+1.44, 2.5, 2.1, .55, 4)
        logpile(.75, .85, z, 3, 1.4, .15, 2); logpile(-1.3, .5, z, 4, 1.9, .16, 3); stump(.4, -1.2); chips(16, -.3, -1.7, 1.1, -.8); plankpile(1.45, -1.1, z, .85, .45, 4, .3)
        beam((-1.6, -1.45, z+.12), (-.5, -1.75, z+.12), .13, "barkN", amp=.04); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); return
    g = t == 3; K = KIND[t]
    # 앞이 트인 제재소: 돌 기단, 나무 기둥, 기와지붕 아래 톱질 틀
    B(.55, .9, z, 2.9, 1.9, .22, "rubble" if not g else "ashlarL", amp=.05); z1 = z+.2; h = 1.25 if not g else 1.5
    for x in (-.75, .55, 1.85): [beam((x, y, z1), (x, y, z1+h), .08, "timber") for y in (.08, 1.7)]
    B(.55, 1.72, z1, 2.6, .1, h, "plank", amp=.03, lv=4); B(1.86, 1.2, z1, .1, 1.0, h, "plank", amp=.03, lv=4); beam((-.95, .08, z1+h), (2.05, .08, z1+h), .07, "timber"); [beam((x, .08, z1+h*.62), (x+s*.35, .08, z1+h), .04, "timber", amp=0) for x in (-.75, .55, 1.85) for s in (-1, 1)]
    tiled(.55, .9, z1+h+.04, 1.75, 2.7, .72, "plank", K, over=.24, rz=math.pi/2, seed=5, sag=.1 if not g else .05); logpile(1.2, 1.1, z1, 2, 1.0, .14, 4); B(-.05, .75, z1+.38, 1.1, .16, .1, "timber", amp=.02, lv=2); [beam((-.05+s*.45, .55, z1), (-.05+s*.45, .8, z1+.42), .04, "timber", amp=0) for s in (-1, 1)]
    logpile(-1.6, .45, z, 4 if g else 3, 2.0, .16, 3); stump(1.35, -1.05); chips(26, -.6, -1.7, 1.7, -.6); plankpile(-.25, -1.45, z, 1.05, .5, 6 if not g else 8, .08); plankpile(1.65, -1.75, z, .75, .4, 4, .5); beam((-1.7, -1.35, z+.13), (-1.0, -1.75, z+.13), .14, "barkN", amp=.04)
    if g: crane(-.95, -.55, z, 2.0, -.85, -.35, "timberL"); pennon(2.0, .0, z1+h, 1.2, "clothB")
    turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); (bushT(-1.9, 1.85, z, .28, 4))

def quarry(t):
    pad(min(t, 2), YP, 13, "earth"); z = .02; m = {1: "rockN", 2: "cliff", 3: "cliffW"}[t]
    if t == 1:
        for i, (x, y, r) in enumerate([(.1, 1.1, 1.05), (-1.1, 1.2, .8), (1.3, 1.0, .85), (.6, 1.7, .9), (-1.7, .6, .5), (1.8, .3, .45)]): boulder(x, y, .25*r, r, i+3)
        blocks(-1.1, -.55, z, [3, 2], "limeD", .4, 2); blocks(.35, -1.0, z, [2], "limeD", .4, 3); cartN(1.35, -1.1, z, .4, lambda: [boulder(-.2+.25*i, .02, .46, .15, i, "limeD") for i in range(3)]); scatter(22, -1.9, -1.9, 1.9, .2, z, (.03, .1), 4); beam((-.35, -1.6, z), (-.1, -1.45, z+.72), .028, "timberL", amp=0); beam((-.42, -1.35, z+.66), (.18, -1.58, z+.7), .035, "ironN", .012, 0)
        turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); return
    g = t == 3
    # 층층이 잘라 낸 암벽: 곧은 절단면과 거친 원석이 섞인다
    for i, (x, y, w, d, h) in enumerate([(-.7, 1.35, 1.7, 1.4, 1.5), (.75, 1.45, 1.5, 1.3, 2.05), (-1.6, .8, 1.0, 1.4, .95), (1.6, .8, .95, 1.4, 1.15), (.05, .65, 1.3, .8, .7)]):
        h *= 1.0 if not g else 1.28; o = B(x, y, z-.05, w, d, h, m, random.uniform(-.06, .06), .93, amp=.12, size=.45, bev=.05, lv=5)
        for k in range(1, int(h/.36)): B(x, y-d*.46, z+k*.36, w*.93, .05, .035, "limeD", o.rotation_euler[2], amp=.01, lv=2)
    for i, (x, y, r) in enumerate([(-1.75, 1.75, .6), (1.85, 1.75, .62), (.0, 2.0, .7), (-2.0, .2, .36), (2.05, -.05, .36)]): boulder(x, y, .1, r, i+4, "rockN" if not g else "limeD")
    blocks(-1.05, -.7, z, [3, 2, 1] if g else [3, 2], m, .4, 2); blocks(-.9, -1.45, z, [2], m, .4, 5); crane(1.35, -.7, z, 1.95 if not g else 2.3, load=m); scatter(24, -1.9, -1.9, 1.9, .1, z, (.03, .09), 4, "limeD"); beam((.1, -1.75, z), (.32, -1.6, z+.72), .028, "timberL", amp=0); beam((.02, -1.5, z+.66), (.6, -1.72, z+.7), .035, "ironN", .012, 0)
    [beam((-.25+dx, .1, z), (-.25+dx, .15, z+1.45), .04, "timberL", amp=0) for dx in (0, .85)]; B(.18, .22, z+.95, 1.1, .3, .06, "plank", amp=.015, lv=2); [beam((-.55+q*.0, .0, z+.12+i*.22), (-.3, .0, z+.12+i*.22), .018, "timberL", amp=0) for q in (0,) for i in range(4)]
    if g: o = pillar(1.75, -1.75, z, .95, .16, m); beam((-.1, -2.0, z+.17), (.9, -1.95, z+.17), .16, m, amp=.02); pennon(.9, 1.5, z+2.5, 1.0, "clothB")
    turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7)

def storage(t):
    pad(t, YP, 17); z = .04
    if t == 1:
        [boulder(x, y, z+.05, .16, i) for i, (x, y) in enumerate([(-1.1, -.1), (1.3, -.1), (1.3, 1.4), (-1.1, 1.4), (.1, -.1)])]; B(.1, .65, z+.18, 2.6, 1.8, .12, "timber", amp=.02); B(.1, .65, z+.28, 2.4, 1.6, .95, "plank", amp=.03); [beam((x, -.17, z+.2), (x, -.17, z+1.25), .06, "timberD") for x in (-1.1, -.35, .55, 1.3)]; [beam((1.32, y, z+.2), (1.32, y, z+1.25), .06, "timberD") for y in (.65, 1.45)]; thatched(.1, .65, z+1.2, 1.6, 2.4, .9, "plank", rz=math.pi/2, seed=7); doorway(.1, -.17, z+.25, .7, .85, ajar=True, frame="timberD")
        chest(-1.45, -.85, z, .4, .1); chest(-1.0, -1.25, z, .34, .4); chest(-1.4, -.9, z+.36, .3, .5); [sackT(.6+.36*(i % 3), -1.0-.36*(i//3), z, 1.1, i) for i in range(6)]; jar(1.85, -.7, z, 1.0); jar(1.95, -1.15, z, .85); jar(1.7, 1.9, z, .8); B(.1, -.55, z, .75, .5, .14, "timber", amp=.02, lv=2); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.3, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); return
    g = t == 3; K = KIND[t]; w = "ashlar" if not g else "ashlarL"; H = 1.3 if not g else 1.6
    B(0, .8, z, 3.3, 2.1, .28, "rubble" if not g else "ashlar", amp=.05); B(0, .8, z+.25, 3.1, 1.95, H, w, amp=.05); [B(x, -.2, z, .26, .24, H*.95, "ashlar", taper=.85, amp=.04) for x in (-1.45, -.62, .62, 1.45)]; [B(1.6, y, z, .22, .26, H*.95, "ashlar", taper=.85, amp=.04) for y in (.0, .8, 1.6)]
    tiled(0, .8, z+H+.24, 1.95, 3.1, .82, w, K, over=.2, rz=math.pi/2, seed=9, sag=.09 if not g else .05); doorway(0, -.19, z+.02, .82, 1.08, m="plank" if not g else "bronzeN"); [opening(x, -.18, z+1.0, .22, .26, shut=False) for x in (-1.03, 1.03)]; opening(1.56, .4, z+1.0, .22, .26, "+x", shut=False); opening(1.56, 1.2, z+1.0, .22, .26, "+x", shut=False)
    if g:
        B(0, .8, z+H+.75, 1.3, .8, .55, w, amp=.03); tiled(0, .8, z+H+1.28, .8, 1.3, .38, w, K, over=.14, rz=math.pi/2, seed=19, sag=.03); [opening(x, .39, z+H+.92, .16, .2, shut=False) for x in (-.4, 0, .4)]; [pillar(s*.72, -.75, z, 1.25, .11, "marbleW", 12) for s in (-1, 1)]; tiled(0, -.45, z+1.25, 1.6, .75, .4, "marbleW", K, over=.1, seed=29, sag=.02); cloth(-1.03, -.36, z+.95, .32, .6, "clothB", seed=3)
    chest(-1.55, -1.0, z, .42, .1); chest(-1.1, -1.4, z, .36, .4); chest(-1.5, -1.05, z+.38, .32, .5); [jar(.85+.36*i, -1.1-.14*(i % 2), z, 1.05) for i in range(4)]; [sackT(.65+.4*i, -1.7, z, 1.1, i) for i in range(3)]; cask(-1.8, -1.65, z); B(0, -.62 if not g else -1.15, z-.01, .95, .55, .1, "limeD", amp=.02, lv=3); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.3, 0, .3, 30, 6); turf(.2, -2.25, 0, .4, 40, 7)

def academy(t):
    pad(t, YP, 19); z = .04
    def scrolls(x, y): B(x, y, z+.36, .8, .42, .06, "plank", amp=.01, lv=2); [B(x+a*.32, y, z, .06, .32, .36, "timber", amp=.01, lv=2) for a in (-1, 1)]; beam((x-.26, y-.05, z+.46), (x+.08, y-.05, z+.46), .045, "clothN", amp=0); beam((x-.2, y+.09, z+.46), (x+.18, y+.12, z+.46), .045, "clothN", amp=0); B(x+.24, y-.06, z+.42, .2, .16, .05, "clothR", amp=0, lv=1)
    def bench(x, y, rz=0): B(x, y, z+.2, .75, .28, .08, "limeD", rz, amp=.02, lv=3); [B(x+s*.27*math.cos(rz), y+s*.27*math.sin(rz), z, .1, .24, .2, "limeD", rz, amp=.02, lv=2) for s in (-1, 1)]
    if t == 1:  # 짚 지붕 아래 열린 강당
        B(0, .7, z, 3.1, 2.2, .16, "rubble", amp=.05); z1 = z+.15; B(0, 1.6, z1, 2.8, .24, 1.2, "daub", amp=.05); B(-1.35, 1.1, z1, .2, 1.1, 1.2, "daub", amp=.05)
        for x in (-1.3, -.45, .45, 1.3): beam((x, -.2, z1), (x, -.2, z1+1.22), .085, "timber"); beam((x, .7, z1), (x, .7, z1+1.22), .07, "timber")
        beam((-1.5, -.2, z1+1.23), (1.5, -.2, z1+1.21), .07, "timberD"); thatched(0, .7, z1+1.24, 1.95, 2.8, .85, "daub", over=.24, rz=math.pi/2, seed=9); scrolls(-.35, -1.1); bench(1.2, -1.1, .2); bench(-1.45, -1.5, -.2); bench(.7, -1.75); B(.2, 1.42, z1+.45, 1.1, .05, .6, "dark", amp=0, lv=1); oliveT(-1.9, .1, 0, .8, 5); jar(1.75, -.4, z, .8); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); return
    g = t == 3; K = KIND[t]; m = "lime" if not g else "marbleW"; R = 1.35 if not g else 1.45; H = 1.45 if not g else 1.65; cy = .5; n = 11 if not g else 13
    for i in range(3): drum(0, cy, z+i*.12, R+.42-i*.13, .13, "limeD" if not g else m, amp=.03, n=40)
    z1 = z+.36; drum(0, cy, z1, R*.68, H, W2[t], amp=.03)
    for i in range(n): a = i*2*math.pi/n+math.pi/n-math.pi/2; pillar(R*math.cos(a), cy+R*math.sin(a), z1, H, .12, m, 12)
    drum(0, cy, z1+H, R+.18, .17, m, amp=.02, n=40); drum(0, cy, z1+H+.16, R+.13, .14, "clothB" if not g else "bronzeN", amp=.01, n=40); drum(0, cy, z1+H+.29, R+.24, .08, m, amp=.02, n=40); doorway(0, cy-R*.68, z1, .46, .95); top = z1+H+.36
    if not g: roundroof(0, cy, top, [(.03, .85), (.8, .45), (R+.28, -.04)], K, 5)
    else:
        q = [(max(.03, (R+.1)*math.sin(a)), 1.05*math.cos(a)) for a in np.linspace(.05, math.pi/2, 9)]; roundroof(0, cy, top, q, K, 5, knob=False); drum(0, cy, top+1.0, .24, .14, "bronzeN", amp=0, n=16); s = top+1.6
        for rot in ((0, 0, 0), (math.pi/2, 0, .5), (math.pi/2, 0, 2.1)): bpy.ops.mesh.primitive_torus_add(major_radius=.42, minor_radius=.035, major_segments=32, minor_segments=8); o = bpy.context.object; o.location = (0, cy, s); o.rotation_euler = rot; o.data.materials.append(rm("bronzeN"))
        ball(0, cy, s, .15, rm("bronzeN")); statueN(-1.75, -1.2, z, .8, "marbleW"); statueN(1.75, -1.2, z, .8, "marbleW")
    steps(0, cy-R-.85, z, 1.0, 3, .12, .14, "limeD" if not g else m); (scrolls(1.35, -1.55) if not g else bench(1.1, -1.75, .1)); bench(-1.35, -1.55, -.15); cypressT(-1.95, 1.75, 0, 1.9, 3); bushT(1.95, 1.75, 0, .28, 6, "leafO"); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.3, 0, .3, 30, 6); turf(.4, -2.25, 0, .4, 40, 7)

def shots_(x, y, z, n=6): [boulder(x+.2*(i % 3), y-.2*(i//3), z+.1, .11, i, "limeD", (1, 1, 1)) for i in range(n)]
def defense(t):
    pad(min(t, 2), YP, 23); z = .04
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): beam((sx*1.05, .4+sy*1.0, z), (sx*.85, .4+sy*.82, z+1.9), .11, "barkN", .09)
        for a, b in (((-1.0, -.58), (.85, -.42)), ((1.0, -.58), (-.85, -.42))): beam((a[0], a[1], z+.15), (b[0], b[1], z+1.7), .055, "timber", amp=0)
        for a, b in ((-.58, 1.2), (1.38, -.4)): beam((1.02, a, z+.15), (.88, b, z+1.7), .055, "timber", amp=0)
        B(0, .4, z+1.82, 2.2, 2.1, .13, "plank", amp=.03); rd = random.Random(2)
        for i in range(8):
            for px, py in ((-1.0+i*.285, -.62), (1.05, -.55+i*.285), (-1.05, -.55+i*.285)): h = rd.uniform(.4, .5); beam((px, py, z+1.9), (px, py, z+1.9+h), .1, "barkN", .09, 0); tube((px, py, z+1.9+h), (px, py, z+2.05+h), .09, rm("timberL"), .008, 7)
        ballistaN(0, .45, z+1.95, 1.3); [beam((-1.5+s*.18, -1.75, z), (-1.05+s*.18, -.65, z+2.0), .035, "timberL", amp=0) for s in (-1, 1)]; [beam((-1.68+.06*i, -1.72+.155*i, z+.2+.27*i), (-1.28+.06*i, -1.72+.155*i, z+.2+.27*i), .024, "timberL", amp=0) for i in range(7)]; shots_(1.1, -1.25, z); chest(.4, -1.5, z, .36, .3); pennon(1.0, 1.35, z+1.9, 1.3, "clothR"); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); return
    g = t == 3; m = "ashlar" if not g else "ashlarL"; H = 2.35 if not g else 2.8
    B(0, .45, z, 2.75, 2.75, .7, "rubble", taper=.93, amp=.1, size=.5, bev=.08, lv=5); B(0, .45, z+.66, 2.35, 2.35, H-.66, m, taper=.95, amp=.06, lv=5); B(0, .45, z+H, 2.55, 2.55, .2, "limeD", amp=.04); merlons(0, .45, z+H+.18, 2.2, m, .34, .34, 5); ballistaN(0, .5, z+H+.2, 1.45 if not g else 1.65)
    doorway(0, -.86, z, .56, 1.0); [opening(x, -.7, z+1.55, .13, .4, shut=False) for x in (-.7, .7)]; opening(1.16, .4, z+1.55, .13, .4, "+x", shut=False); cloth(0, -.72, z+H-.05, .52, .95, ACC[t], seed=3); B(0, -1.05, z-.01, .9, .45, .12, "limeD", amp=.02, lv=3)
    if g:
        for s in (-1, 1): drum(s*1.62, -1.15, z, .42, 1.5, m, .38, .04, 20); drum(s*1.62, -1.15, z+1.5, .48, .12, "limeD", amp=.02, n=20); merlons(s*1.62, -1.15, z+1.6, 0, m, .18, .2, 7, .36); torch(s*1.62, -1.15, z+1.6, .5)
        pennon(-.95, 1.4, z+H+.2, 1.5, "clothB")
    else: pennon(-.95, 1.4, z+H+.2, 1.3, "clothR"); chest(-1.55, -1.3, z, .38, .2); cask(-1.7, -1.75, z)
    shots_(1.2 if not g else .7, -1.5 if not g else -1.7, z); boulder(-1.85, 1.6, .05, .32, 4); boulder(1.85, 1.7, .05, .36, 6); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.3, 0, .3, 30, 6); turf(.4, -2.25, 0, .4, 40, 7)

def watch(t):
    pad(min(t, 2), YP, 29); z = .04
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): beam((sx*.8, .4+sy*.8, z), (sx*.46, .4+sy*.46, z+2.95), .085, "barkN", .07)
        for k in range(3):
            s = .74-.1*k; zz = z+.5+k*.8
            for sg in (-1, 1): beam((-s, .4+sg*s, zz), (s, .4+sg*s, zz), .048, "timber", amp=0); beam((sg*s, .4-s, zz), (sg*s, .4+s, zz), .048, "timber", amp=0)
            beam((-s, .4-s, zz), (s*.88, .4-s*.88, zz+.78), .036, "timberL", amp=0); beam((s, .4-s, zz), (s*.88, .4+s*.88, zz+.78), .036, "timberL", amp=0)
        B(0, .4, z+2.9, 1.5, 1.5, .1, "plank", amp=.02, lv=3); [B(a, .4+b, z+3.0, w, d, .36, "plank", amp=.015, lv=2) for a, b, w, d in ((0, -.7, 1.46, .06), (0, .7, 1.46, .06), (-.7, 0, .06, 1.46), (.7, 0, .06, 1.46))]
        [beam((sx*.62, .4+sy*.62, z+2.95), (sx*.62, .4+sy*.62, z+3.9), .05, "timber", amp=0) for sx in (-1, 1) for sy in (-1, 1)]; thatched(0, .4, z+3.8, 1.25, 1.3, .7, "timber", over=.2, seed=4, sag=.03); [beam((-.2+s*.17, -1.45, z), (-.2+s*.17, -.35, z+2.95), .035, "timberL", amp=0) for s in (-1, 1)]; [beam((-.38, -1.42+.1*i, z+.15+.27*i), (-.02, -1.42+.1*i, z+.15+.27*i), .024, "timberL", amp=0) for i in range(10)]
        chest(1.35, -.9, z, .36, .2); cask(1.45, -1.45, z); torch(-1.4, -1.2, z, .9); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.8, 0, .3, 30, 6); turf(.4, -2.2, 0, .4, 40, 7); boulder(-1.6, 1.4, .05, .35, 3); return
    g = t == 3; K = KIND[t]; m = "ashlar" if not g else "ashlarL"
    if not g:  # 위로 갈수록 좁아지는 둥근 돌탑
        drum(0, .4, z, 1.2, .55, "rubble", 1.08, .1); drum(0, .4, z+.5, .98, 2.6, m, .74, .06, 32); drum(0, .4, z+3.05, .98, .16, "limeD", amp=.03); merlons(0, .4, z+3.18, 0, m, .22, .24, 11, .84); [beam((.55*math.cos(a), .4+.55*math.sin(a), z+3.2), (.55*math.cos(a), .4+.55*math.sin(a), z+3.95), .055, "timber", amp=0) for a in [i*math.pi/3 for i in range(6)]]; lathe(0, .4, z+3.2, [(.24, 0), (.28, .16), (.1, .34), (.01, .55)], "fireN", 10); roundroof(0, .4, z+3.9, [(.03, .75), (.45, .36), (.86, -.03)], K, 3)
        doorway(0, -.72, z, .46, .95); opening(0, -.5, z+2.0, .16, .38, shut=False); opening(.83, .4, z+1.6, .16, .38, "+x", shut=False); chest(1.45, -1.0, z, .36, .2); jar(1.65, -1.45, z, .85); cloth(-.02, -.56, z+1.85, .34, .7, "clothR", seed=5)
    else:  # 3단 등대: 네모 기단, 팔각 몸통, 둥근 등불방
        B(0, .4, z, 2.6, 2.6, .4, "rubble", taper=.95, amp=.08, bev=.07, lv=5); B(0, .4, z+.36, 2.1, 2.1, 1.35, m, taper=.94, amp=.05, lv=5); B(0, .4, z+1.7, 2.2, 2.2, .14, "limeD", amp=.03); merlons(0, .4, z+1.82, 1.9, m, .22, .22, 5); drum(0, .4, z+1.8, .74, 1.35, m, .64, .03, 8); drum(0, .4, z+3.15, .82, .13, "limeD", amp=.02, n=8); drum(0, .4, z+3.26, .52, .4, m, amp=.03, n=20); drum(0, .4, z+3.64, .68, .1, "limeD", amp=.02, n=24)
        [pillar(.52*math.cos(a), .4+.52*math.sin(a), z+3.72, .7, .07, "marbleW", 8) for a in [i*math.pi/4 for i in range(8)]]; lathe(0, .4, z+3.72, [(.24, 0), (.28, .16), (.12, .42), (.01, .62)], "fireN", 12); drum(0, .4, z+4.4, .68, .1, "marbleW", amp=.02, n=24); roundroof(0, .4, z+4.5, [(.03, .5), (.4, .34), (.66, -.02)], K, 3)
        doorway(0, -.66, z+.2, .5, .95, m="bronzeN"); [opening(x, -.6, z+.95, .15, .34, shut=False) for x in (-.65, .65)]; opening(.98, .4, z+.95, .15, .34, "+x", shut=False); cloth(0, -.3, z+2.95, .36, .85, "clothB", seed=5); [torch(s*1.55, -1.35, z, 1.0) for s in (-1, 1)]; steps(0, -1.25, z, .9, 2, .12, .18)
    boulder(-1.75, 1.6, .05, .35, 3); boulder(1.8, 1.7, .05, .3, 6); turf(2.2, .9, 0, .35, 40, 5); turf(-2.1, -.3, 0, .3, 30, 6); turf(.4, -2.25, 0, .4, 40, 7)

def empty(t):
    P = [(-1.65, -1.65), (1.65, -1.65), (1.65, 1.65), (-1.65, 1.65)]; rd = random.Random(3)
    for i, (x, y) in enumerate(P):
        beam((x, y, 0), (x+rd.uniform(-.05, .05), y, .55), .055, "timber"); x2, y2 = P[(i+1) % 4]; pts = [Vector((x+(x2-x)*k/6, y+(y2-y)*k/6, .42-.14*math.sin(k*math.pi/6))) for k in range(7)]; [tube(pts[k], pts[k+1], .02, rm("sackN"), n=5) for k in range(6)]
    scatter(16, -1.6, -1.6, 1.6, 1.6, .02, (.03, .08), 5); plankpile(-.9, .9, .03, .95, .45, 4, .4); blocks(.9, .95, .03, [2], "limeD", .34, 4); [turf(rd.uniform(-1.7, 1.7), rd.uniform(-1.7, 1.7), .02, .3, 26, i) for i in range(7)]; beam((.5, -.5, .03), (1.0, -.35, .06), .03, "timberL", amp=0)

ALL = {f.__name__: f for f in (castle, tavern, barracks, farm, lumber, quarry, storage, academy, defense, watch)}
if __name__ == "__main__":
    for nm in shard(argv() or [f"{n}_{t}" for n in ALL for t in (1, 2, 3)]+["empty"]):
        reset(); IM.clear(); CL.clear(); k, _, t = nm.partition("_"); (empty(1) if k == "empty" else ALL[k](int(t))); stage(*((256, 216, 112, 152) if k == "castle" else (144, 144, 72, 106))); shot("b2/"+nm)
