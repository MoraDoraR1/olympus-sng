"""배경 소품과 성벽 조각(몬스터 그림체).  blender -b --python decor2.py -- [이름 ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build2 import *
MT["waterN"] = ("rock_face_03", "#5F8A8C", 1.2, .1, .5, 0, 0)
def broad(x, y, s, seed, m="leafN"):
    """넓은잎나무: 갈라진 줄기 위에 크고 작은 잎 덩어리."""
    rd = random.Random(seed); top = Vector((x+rd.uniform(-.1, .1), y, .75*s)); beam((x, y, -.03), top, .1*s, "barkN", .07*s, .05)
    for i in range(6): a = i*1.047+seed; k = rd.uniform(.28, .42)*s; p = top+Vector((k*math.cos(a), k*math.sin(a), rd.uniform(.2, .55)*s)); beam(top, p, .045*s, "barkN", .02*s, .02); leaves(*p, .34*s*rd.uniform(.85, 1.2), m, int(190*s*s)+60, (1, 1, .85), seed*9+i, .085*s)
    leaves(top.x, top.y, top.z+.75*s, .42*s, m, int(260*s*s)+60, (1, 1, .85), seed*9+7, .085*s)
def pineN(h, seed):
    rd = random.Random(seed); beam((0, 0, -.03), (0, 0, h*.9), .085, "barkN", .03); n = 6
    for i in range(n): t = i/(n-1); r = (.62-.5*t)*h/2.6; [leaves(r*.5*math.cos(a+i), r*.5*math.sin(a+i), h*(.3+.68*t), r*.62, "leafC", int(120*(1-t*.6)), (1, 1, .55), seed*7+i*5+j, .08) for j, a in enumerate((0, 1.57, 3.14, 4.71))]
def fountain():
    drum(0, 0, 0, 1.3, .34, "ashlarL", amp=.03, n=36); cyl(0, 0, .2, 1.1, .16, rm("waterN"), n=36, bev=0); wear(lathe(0, 0, .3, [(.32, 0), (.17, .15), (.15, .75), (.22, .85)], rm("lime"), 18), .02, .3, 0, 2); wear(lathe(0, 0, 1.12, [(.2, 0), (.6, .16), (.65, .24)], rm("lime"), 26), .02, .3, 0, 1); cyl(0, 0, 1.28, .55, .08, rm("waterN"), n=24, bev=0); wear(lathe(0, 0, 1.3, [(.13, 0), (.1, .4), (.16, .5), (.08, .62)], rm("bronzeN"), 14), 0, 0, 0)
    for i in range(6): a = i*math.pi/3+.3; tube((.5*math.cos(a), .5*math.sin(a), 1.32), (.82*math.cos(a), .82*math.sin(a), .38), .025, "#B9D2D2", .045, 6)
def altarN():
    B(0, 0, 0, 2.0, 2.0, .16, "limeD", amp=.04); B(0, 0, .15, 1.55, 1.55, .15, "lime", amp=.04); B(0, 0, .3, .8, .8, .55, "ashlarL", amp=.03); B(0, 0, .84, .95, .95, .12, "lime", amp=.03); lathe(0, 0, .95, [(.2, 0), (.22, .12), (.1, .34), (.01, .5)], "fireN", 10); [pillar(sx*.68, sy*.68, .3, 1.35 if (sx, sy) != (1, -1) else .7, .1, "lime", 10) for sx in (-1, 1) for sy in (-1, 1)]
def ruinsN(): pillar(-.6, .3, 0, 1.5, .16, "limeD", 10); C(.5, .3, 0, .17, .6, "limeD"); beam((.05, -.5, .16), (1.05, -.25, .16), .16, "limeD", amp=.04); B(-.6, -.55, 0, .5, .35, .25, "limeD", .4, amp=.05); boulder(1.0, .6, .02, .22, 2, "limeD"); scatter(9, -1, -.8, 1.1, .7, 0, (.03, .08), 3)
def bonesN():
    m = "clothN"; ball(0, 0, .16, .19, rm(m), (1, 1, .85)); [ball(s*.07-.02, -.15, .17, .045, rm("dark")) for s in (-1, 1)]; [beam(a, b, .035, m, amp=.01) for a, b in (((.25, .1, .05), (.62, -.12, .05)), ((-.5, .1, .04), (-.2, .3, .04)))]
    for i in range(4): a = .5+i*.13; [beam((a, .35, .02), (a+.02, .35+s*.16, .2), .02, m, .01, 0) for s in (-1, 1)]
def camp(): [boulder(.34*math.cos(i*1.047), .34*math.sin(i*1.047), .04, .1, i, "limeD") for i in range(6)]; [beam((.24*math.cos(a), .24*math.sin(a), .05), (-.1*math.cos(a), -.1*math.sin(a), .22), .05, "timberD", amp=.01) for a in (0, 2.1, 4.2)]; lathe(0, 0, .1, [(.12, 0), (.15, .12), (.07, .3), (.01, .48)], "fireN", 10)
def wellN(): drum(0, 0, 0, .5, .45, "rubble", amp=.06, n=20); cyl(0, 0, .36, .36, .1, rm("dark"), n=18, bev=0); [beam((s*.46, 0, .3), (s*.46, 0, 1.25), .055, "timber", amp=.01) for s in (-1, 1)]; beam((-.55, 0, 1.15), (.55, 0, 1.15), .05, "timber", amp=0); tube((0, 0, 1.15), (0, 0, .75), .014, rm("sackN")); C(0, 0, .58, .1, .17, "plank"); tiled(0, 0, 1.24, .7, .95, .35, "timber", over=.12, rz=math.pi/2, seed=3, sag=.02)
def benchN(): B(0, 0, .22, 1.0, .34, .1, "limeD", amp=.02, lv=3); [B(s*.36, 0, 0, .15, .28, .24, "limeD", amp=.02, lv=2) for s in (-1, 1)]
def stallN(m, seed):
    B(0, .1, 0, 1.4, .75, .5, "plank", amp=.02); rd = random.Random(seed); [blob(-.5+.2*i, -.1+.2*(i % 2)+rd.uniform(-.03, .03), .55, .11, rm(("clayN", "hayN", "leafN")[i % 3]), (1, 1, .9), .1, 2, 2, i) for i in range(6)]; [beam((x, y, 0), (x, y, 1.45 if y > 0 else 1.2), .04, "timber", amp=0) for x in (-.74, .74) for y in (-.45, .55)]; v = []; f = []; n = 9
    for j in range(n+1):
        for i in range(n+1): a, b = i/n, j/n; v.append((-.85+1.7*a, -.6+1.3*b, 1.18+.27*b-.07*math.sin(a*math.pi*2)**2))
    for j in range(n):
        for i in range(n): q = j*(n+1)+i; f.append((q, q+1, q+n+2, q+n+1))
    o = mesh(v, f); o.data.materials.append(rm(m)); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .03; [setattr(p, "use_smooth", True) for p in o.data.polygons]; jar(.95, -.3, 0, .8); chest(-.95, -.25, 0, .3, .2)
def boatN():
    n = 14; v = []; f = []
    for i in range(n+1): t = i/n*2-1; w = .5*(1-abs(t)**2.4)+.02; zz = .42+.5*abs(t)**3; v += [(t*1.9, -w, zz), (t*1.7, 0, .05+.3*abs(t)**3), (t*1.9, w, zz)]
    for i in range(n): a, b = 3*i, 3*i+3; f += [(a, b, b+1, a+1), (a+1, b+1, b+2, a+2), (a, a+2, b+2, b)]
    o = mesh(v, f); o.data.materials.append(rm("plank")); beam((0, 0, .3), (0, 0, 2.5), .05, "timber", amp=0); beam((-.05, -.8, 2.25), (-.05, .8, 2.2), .035, "timber", amp=0); g = group(.02, 0, 2.2, math.pi/2)
    with into(g): cloth(0, 0, 0, 1.4, 1.3, "clothN", seed=3, tatter=.05)
def crag(s):
    """바위산 자락: 갈라진 바위 덩어리와 비탈의 관목."""
    rd = random.Random(s)
    for i, (x, y, r, h) in enumerate([(0, .6, 2.4, 3.4), (2.0, .1, 1.7, 2.3), (-2.1, .5, 1.8, 2.5), (.9, -1.2, 1.2, 1.2), (-1.0, -1.1, 1.3, 1.4), (3.2, -.6, 1.0, .9), (-3.2, -.4, 1.0, 1.0)]): boulder(x+rd.uniform(-.3, .3), y, h*.12, r, i+s*3, "rockN", (.95, .85, h/r*.62))
    [bushT(rd.uniform(-3, 3), rd.uniform(-2.2, -1.4), 0, rd.uniform(.22, .36), i+s) for i in range(5)]; [boulder(rd.uniform(-3.6, 3.6), rd.uniform(-2.6, -1.8), .02, rd.uniform(.15, .3), i) for i in range(6)]
DECOR = {
    "cypress_a": lambda: cypressT(0, 0, 0, 2.5, 1), "cypress_b": lambda: cypressT(0, 0, 0, 2.0, 4), "olive_a": lambda: oliveT(0, 0, 0, 1.3, 1), "olive_b": lambda: oliveT(0, 0, 0, 1.1, 5), "tree_a": lambda: broad(0, 0, 1.45, 2), "tree_b": lambda: broad(0, 0, 1.2, 7), "tree_c": lambda: broad(0, 0, 1.6, 12, "leafO"),
    "pine_a": lambda: pineN(2.9, 1), "pine_b": lambda: pineN(2.3, 2), "rock_a": lambda: (boulder(0, 0, .12, .45, 2), boulder(.5, -.2, .05, .2, 5)), "rock_b": lambda: (boulder(0, 0, .08, .3, 4), boulder(.4, .1, .04, .18, 6)), "bush_a": lambda: (bushT(0, 0, 0, .34, 1), bushT(.35, .1, 0, .24, 3)), "bush_b": lambda: (bushT(0, 0, 0, .32, 8, "leafO"), bushT(-.3, .15, 0, .22, 5)),
    "fountain": fountain, "altar": altarN, "statue": lambda: statueN(0, 0, 0, 1.25, "bronzeN"), "ruins": ruinsN, "bones": bonesN, "campfire": camp, "well": wellN, "bench": benchN, "boat": boatN, "lamp": lambda: torch(0, 0, 0, 1.15), "market_a": lambda: stallN("clothR", 1), "market_b": lambda: stallN("clothN", 2), "market_c": lambda: stallN("clothB", 3), "crag_a": lambda: crag(1), "crag_b": lambda: crag(4),
    "cart": lambda: cartN(0, 0, 0, .5, lambda: [sackT(-.25+.25*i, 0, .36, .9, i) for i in range(3)]), "hay": lambda: hayheap(0, 0, 0, .5, 2),
    # 증축 공사: 건물 앞에 겹쳐 놓는 비계와 자재
    "scaffold": lambda: scaffold(1.7, 1.75, 2.3), "scaffold_c": lambda: scaffold(2.6, 2.65, 2.9),
}
def scaffold(w, d, h):
    """앞(-y)과 옆(+x) 두 면을 감싸는 통나무 비계."""
    rd = random.Random(5)
    for a in np.linspace(-w, w, 4): beam((a, -d, 0), (a+rd.uniform(-.04, .04), -d, h+rd.uniform(.1, .35)), .045, "timberL", amp=0)
    for a in np.linspace(-d, d, 4)[1:]: beam((w, a, 0), (w, a+rd.uniform(-.04, .04), h+rd.uniform(.1, .35)), .045, "timberL", amp=0)
    for k in (.36, .72, 1.0): zz = h*k; beam((-w-.15, -d, zz), (w+.15, -d, zz+rd.uniform(-.03, .03)), .035, "timberL", amp=0); beam((w, -d-.15, zz), (w, d+.15, zz+rd.uniform(-.03, .03)), .035, "timberL", amp=0)
    for k in (.38, .74): B(0, -d-.12, h*k, 2*w, .3, .05, "plank", amp=.015, lv=3); B(w+.12, 0, h*k, .3, 2*d, .05, "plank", amp=.015, lv=3)
    beam((-w, -d, .1), (-w+2*w/3, -d, h*.36), .028, "timber", amp=0); beam((w, d*.33, .1), (w, d, h*.36), .028, "timber", amp=0); [beam((-w*.55+s*.13, -d-.75, 0), (-w*.55+s*.13, -d-.1, h*.42), .028, "timberL", amp=0) for s in (-1, 1)]; [beam((-w*.55-.13, -d-.75+.65*i/6, h*.42*i/6), (-w*.55+.13, -d-.75+.65*i/6, h*.42*i/6), .02, "timberL", amp=0) for i in range(1, 6)]
# ---------- 성벽 조각: 등급 0(측량 말뚝) 1(목책) 2(석벽) 3(대리석) ----------
WH = {1: 1.35, 2: 1.5, 3: 1.75}
def seg(t):  # 길이 2, x축 방향
    if t == 0: [beam((x, 0, 0), (x, 0, .5), .055, "timber", amp=0) for x in (-.5, .5)]; tube((-1, 0, .4), (1, 0, .4), .02, rm("sackN")); return
    h = WH[t]; rd = random.Random(t*7+len(M))
    if t == 1:
        for i in range(8): x = -1+(i+.5)*2/8; q = h+rd.uniform(-.12, .12); beam((x, 0, -.03), (x+rd.uniform(-.02, .02), 0, q), .135, "barkN", .125, .03); tube((x, 0, q), (x, 0, q+.22), .125, rm("timberL"), .01, 8)
        beam((-1, -.15, .8), (1, -.15, .8), .05, "timberD", amp=0); beam((-1, .15, .8), (1, .15, .8), .05, "timberD", amp=0); return
    m = "ashlar" if t == 2 else "ashlarL"; o = B(0, 0, -.05, 2.0, .85, .45, "rubble" if t == 2 else "ashlar", amp=0, bev=0); wear(o, .06, .5, 0, 4); o = B(0, 0, .38, 2.0, .68, h-.38, m, bev=0); wear(o, .04, .5, 0, 4); B(0, 0, h, 2.0, .82, .1, "limeD", amp=0, bev=0); [B(-.75+i*.5, s*.3, h+.09, .3, .2, .26, m, amp=.03, lv=2) for i in range(4) for s in (-1, 1)]
def wtower(t):
    if t == 0: beam((0, 0, 0), (0, 0, .9), .09, "timber"); pennon(0, 0, .3, .8, "clothR", .35); return
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): beam((sx*.62, sy*.62, 0), (sx*.5, sy*.5, 2.0), .1, "barkN", .08)
        [beam((-.6, s*.58, .3), (.55, s*.52, 1.7), .045, "timber", amp=0) for s in (-1, 1)]; [beam((s*.58, -.6, .3), (s*.52, .55, 1.7), .045, "timber", amp=0) for s in (-1, 1)]; B(0, 0, 1.95, 1.5, 1.5, .1, "plank", amp=.02, lv=3); [B(a, b, 2.05, w, d, .34, "plank", amp=.015, lv=2) for a, b, w, d in ((0, -.7, 1.46, .07), (0, .7, 1.46, .07), (-.7, 0, .07, 1.46), (.7, 0, .07, 1.46))]; [beam((sx*.6, sy*.6, 2.0), (sx*.6, sy*.6, 2.85), .045, "timber", amp=0) for sx in (-1, 1) for sy in (-1, 1)]; thatched(0, 0, 2.75, 1.2, 1.2, .6, "timber", over=.2, seed=4, sag=.02); return
    m = "ashlar" if t == 2 else "ashlarL"; h = 2.4 if t == 2 else 2.8
    if t == 2: drum(0, 0, -.05, 1.05, .5, "rubble", 1.0, .08); drum(0, 0, .4, .92, h-.4, m, .82, .05); drum(0, 0, h, 1.02, .15, "limeD", amp=.03); merlons(0, 0, h+.13, 0, m, .24, .28, 10, .86); pennon(0, 0, h+.1, 1.0, "clothR", .45)
    else: B(0, 0, -.05, 1.9, 1.9, .5, "ashlar", taper=.95, amp=.06); B(0, 0, .4, 1.65, 1.65, h-.4, m, taper=.95, amp=.05); B(0, 0, h, 1.8, 1.8, .15, "limeD", amp=.03); merlons(0, 0, h+.13, 1.5, m, .26, .28, 4); pennon(0, 0, h+.1, 1.1, "clothB", .45)
    opening(0, -.86 if t == 2 else -.8, h*.55, .14, .36, shut=False); opening(.86 if t == 2 else .8, 0, h*.55, .14, .36, "+x", shut=False)
def wgate(t):  # 너비 4.4, x축 방향 벽의 문. 바깥쪽이 -y
    if t == 0: [beam((s*1.5, 0, 0), (s*1.5, 0, 1.8), .1, "barkN") for s in (-1, 1)]; beam((-1.75, 0, 1.6), (1.75, 0, 1.62), .08, "timber"); B(0, -.05, 1.05, 1.3, .06, .42, "plank", amp=.01, lv=2); return
    if t == 1:
        for s in (-1, 1):
            [beam((s*1.75+a*.42, b*.42, 0), (s*1.75+a*.4, b*.4, 2.4), .12, "barkN", .1) for a in (-1, 1) for b in (-1, 1)]; B(s*1.75, 0, .1, .8, .8, 1.9, "plank", amp=.02, lv=3); B(s*1.75, 0, 2.0, 1.15, 1.15, .1, "plank", amp=.02, lv=3); thatched(s*1.75, 0, 2.7, .95, .95, .5, "timber", over=.18, seed=4+s, sag=.02); [beam((s*1.75+a*.45, b*.45, 2.0), (s*1.75+a*.45, b*.45, 2.8), .045, "timber", amp=0) for a in (-1, 1) for b in (-1, 1)]
        B(0, 0, 1.85, 2.7, .4, .28, "timberD", amp=.03); [B(s*1.05, -.55, 0, .1, .95, 1.6, "plank", amp=.015, lv=2) for s in (-1, 1)]; aspisN(0, -.24, 2.0, .24); return
    m = "ashlar" if t == 2 else "ashlarL"; h = 2.6 if t == 2 else 3.1
    for s in (-1, 1): B(s*1.75, 0, -.05, 1.35, 1.45, .5, "rubble" if t == 2 else "ashlar", amp=.06); B(s*1.75, 0, .4, 1.18, 1.28, h-.4, m, taper=.96, amp=.05); B(s*1.75, 0, h, 1.32, 1.42, .14, "limeD", amp=.03); merlons(s*1.75, 0, h+.12, 1.08, m, .24, .28, 4); opening(s*1.75, -.62, h*.62, .14, .36, shut=False); pennon(s*1.75, 0, h+.1, 1.1, "clothR" if t == 2 else "clothB", .45)
    B(0, 0, 1.75, 2.4, .9, h-2.15, m, amp=.04); B(0, 0, h-.42, 2.4, 1.0, .1, "limeD", amp=.02); [B(-.8+i*.4, -.38, h-.33, .24, .2, .24, m, amp=.02, lv=2) for i in range(5)]
    for i in range(9): a = i*math.pi/8; b = B(0, 0, 0, .28, .95, .3, "limeD", amp=.02, lv=2); b.location = (1.0*math.cos(a), 0, .85+.92*math.sin(a)); b.rotation_euler[1] = -a+math.pi/2
    [B(s*1.0, -.68, 0, .12, .9, 1.6, "plank", amp=.015, lv=2) for s in (-1, 1)]; aspisN(0, -.52, h-.95 if t == 3 else h-.72, .26, "clothR" if t == 2 else "clothB")
def piece(nm):
    k, t = nm.rsplit("_", 1); t = int(t); f = {"segx": seg, "segy": seg, "tower": wtower, "gate": wgate}[k]; before = set(bpy.data.objects); f(t)
    if k == "segy":
        g = group(0, 0, 0, math.pi/2)
        for o in set(bpy.data.objects)-before-{g}:
            if o.parent is None: o.parent = g
SIZE = {"boat": (80, 80), "crag_a": (200, 140), "crag_b": (200, 140), "fountain": (72, 72), "altar": (76, 76), "ruins": (64, 60), "scaffold": (144, 144), "scaffold_c": (256, 216), "tree_c": (72, 80), "tree_a": (72, 80), "pine_a": (64, 72), "statue": (56, 64), "cypress_a": (56, 64)}
ORG = {"scaffold": (72, 106), "scaffold_c": (112, 152)}
if __name__ == "__main__":
    for nm in shard(argv() or list(DECOR)+[f"{k}_{t}" for t in range(4) for k in ("segx", "segy", "tower", "gate")]):
        reset(); IM.clear(); CL.clear()
        if nm in DECOR: DECOR[nm](); w, h = SIZE.get(nm, (56, 56)); stage(w, h, *ORG.get(nm, (w//2, round(h*.72)))); shot("d2/"+nm)
        else: piece(nm); w, h = (128, 124) if nm.startswith("gate") else (76, 96); stage(w, h, w//2, round(h*.72)); shot("w2/"+nm)
