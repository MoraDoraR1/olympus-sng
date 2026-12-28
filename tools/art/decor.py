"""배경 소품과 성벽 조각.  blender -b --python decor.py -- [이름 ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

def pine(x, y, h, seed):
    cyl(x, y, 0, .09, .4, "woodD", n=8); [cone(x, y, .3+i*h*.24, (.62-.15*i)*h/2.2, h*.42, "cypress", 12, False) for i in range(3)]
def fountain():
    cyl(0, 0, 0, 1.25, .3, "marble2", n=36); cyl(0, 0, .3, 1.32, .1, "marble", n=36); cyl(0, 0, .2, 1.1, .21, "water", n=36, bev=0); lathe(0, 0, .3, [(.3, 0), (.16, .15), (.14, .7), (.2, .8)], "marble", 20); lathe(0, 0, 1.08, [(.2, 0), (.62, .16), (.66, .22)], "marble", 28); cyl(0, 0, 1.22, .56, .09, "water", n=28, bev=0); lathe(0, 0, 1.25, [(.12, 0), (.09, .4), (.14, .5)], "marble", 14); ball(0, 0, 1.88, .15, "gold")
    for i in range(6): a = i*math.pi/3+.3; tube((.5*math.cos(a), .5*math.sin(a), 1.25), (.85*math.cos(a), .85*math.sin(a), .42), .035, "#D9F5FA", .05, 6)
def altar():
    box(0, 0, 0, 1.9, 1.9, .16, "marble2", .03); box(0, 0, .16, 1.5, 1.5, .14, "marble", .03); box(0, 0, .3, .8, .8, .55, "marble2", .03); box(0, 0, .85, .95, .95, .1, "marble", .02); lathe(0, 0, .95, [(.2, 0), (.24, .14), (.12, .4), (.01, .62)], "fire", 12)
    for sx in (-1, 1):
        for sy in (-1, 1): column(sx*.66, sy*.66, .3, 1.35, .09)
def statue():
    box(0, 0, 0, .8, .8, .55, "marble2", .03); box(0, 0, .55, .9, .9, .08, "marble", .02); lathe(0, 0, .63, [(.24, 0), (.18, .35), (.24, .75), (.12, .92)], "marble", 14); ball(0, 0, 1.68, .15, "marble"); tube((.2, 0, 1.4), (.42, -.1, 1.75), .05, "marble"); tube((.42, -.1, .7), (.42, -.1, 2.1), .025, "gold"); shield(-.2, -.16, 1.1, .2, "gold", c="marble")
def ruins():
    column(-.6, .3, 0, 1.5, .15, "stoneL"); cyl(.5, .3, 0, .15, .6, "stoneL"); tube((.1, -.5, .15), (1.1, -.25, .15), .15, "stoneL", n=16); box(-.6, -.55, 0, .5, .35, .25, "stoneL", .03, .4); rock(1.0, .6, .05, .22, 2)
def bones():
    ball(0, 0, .16, .19, "#EFE6D2", (1, 1, .85)); [ball(s*.07-.02, -.15, .17, .045, "black") for s in (-1, 1)]; tube((.25, .1, .05), (.62, -.12, .05), .035, "#EFE6D2"); tube((-.5, .1, .04), (-.2, .3, .04), .03, "#EFE6D2"); [ball(*p, .055, "#EFE6D2") for p in ((.25, .1, .05), (.62, -.12, .05), (-.5, .1, .04), (-.2, .3, .04))]
def campfire():
    for i in range(6): a = i*math.pi/3; rock(.34*math.cos(a), .34*math.sin(a), .04, .1, i)
    for i in range(3): a = i*2.1; tube((.24*math.cos(a), .24*math.sin(a), .05), (-.1*math.cos(a), -.1*math.sin(a), .22), .05, "wood")
    lathe(0, 0, .1, [(.12, 0), (.17, .14), (.09, .34), (.01, .55)], "fire", 12)
def well():
    cyl(0, 0, 0, .45, .4, "stone", n=22); cyl(0, 0, .3, .34, .11, "water", n=20, bev=0); [tube((s*.42, 0, .3), (s*.42, 0, 1.15), .05, "wood") for s in (-1, 1)]; gable(0, 0, 1.1, .7, .95, .4, "roof", .1, "wood", math.pi/2, ribs=False); tube((0, 0, 1.1), (0, 0, .65), .012, "rope"); cyl(0, 0, .52, .09, .14, "wood")
def bench(): box(0, 0, .22, 1.0, .34, .09, "marble", .02); [box(s*.36, 0, 0, .14, .28, .24, "marble2", .01) for s in (-1, 1)]
def flowers(m):
    r = random.Random(3)
    for i in range(11): flower(r.uniform(-.5, .5), r.uniform(-.5, .5), 0, m if i % 3 else "gold", 1.7)
    [tuft(r.uniform(-.5, .5), r.uniform(-.5, .5), 0, 1.3, i) for i in range(5)]
def bush(s): blob(0, 0, .25, .38, "leaf", (1, 1, .8), .2, 2, 3, s); blob(.3, .12, .2, .27, "leaf", (1, 1, .8), .2, 2, 3, s+3)
def lamp():
    cyl(0, 0, 0, .13, .12, "stone"); cyl(0, 0, .1, .045, 1.15, "iron", n=10); box(0, 0, 1.22, .22, .22, .28, "win", .02); hip(0, 0, 1.5, .2, .2, .16, "blue", .06)
def hedge(ax):
    g = group(0, 0, 0, 0 if ax == "x" else math.pi/2)
    with into(g): [blob(-.42+i*.42, 0, .13, .24, "leaf", (1, .85, .95), .16, 2.2, 2, i) for i in range(3)]
def market(m):
    box(0, .1, 0, 1.3, .7, .5, "woodL", .02); [ball(-.45+.18*i, -.12+.16*(i % 2), .56, .1, ("red", "gold", "leaf")[i % 3]) for i in range(6)]; [tube((x, y, 0), (x, y, 1.35), .035, "wood") for x in (-.68, .68) for y in (-.35, .5)]
    for i in range(7): o = box(-.63+i*.21, .02, 1.3, .21, 1.25, .05, m if i % 2 else "white", .004); o.rotation_euler[0] = .28
def boat():
    pts = 14; v = []; f = []
    for i in range(pts+1): t = i/pts*2-1; w = .5*(1-abs(t)**2.4)+.02; zz = .42+.5*abs(t)**3; v += [(t*1.9, -w, zz), (t*1.7, 0, .05+.3*abs(t)**3), (t*1.9, w, zz)]
    for i in range(pts): a, b = 3*i, 3*i+3; f += [(a, b, b+1, a+1), (a+1, b+1, b+2, a+2), (a, a+2, b+2, b)]
    fin(mesh(v, f), "wood"); tube((0, 0, .3), (0, 0, 2.5), .05, "woodD"); tube((-.05, -.75, 2.2), (-.05, .75, 2.2), .035, "woodD"); o = box(.05, 0, .95, .05, 1.35, 1.2, "canvas", .01); box(.08, 0, 1.3, .05, 1.36, .22, "blue", .005); flag(0, 0, 2.45, .4, "blue", .3)
def mountain(s):
    for i, (x, y, r, h) in enumerate([(0, 0, 3.4, 4.6), (2.6, -.6, 2.4, 3.0), (-2.7, .3, 2.5, 3.2)]):
        o = lathe(x, y, -.1, [(r, 0), (r*.62, h*.36), (r*.3, h*.7), (.05, h)], "stone", 9)
        for v in o.data.vertices: n = noise.noise_vector(v.co*.7+Vector((i*3, s*5, 0))); v.co += n*.55
        for p in o.data.polygons: p.use_smooth = False
        o.modifiers.clear(); lathe(x, y, -.1+h*.66, [(r*.37, 0), (r*.2, h*.16), (.05, h*.37)], "snow", 9).modifiers.clear() if i == 0 else None
DECOR = {
    "cypress_a": lambda: cypress(0, 0, 0, 2.0, 1), "cypress_b": lambda: cypress(0, 0, 0, 1.6, 4), "olive_a": lambda: olive(0, 0, 0, 1.45, 1), "olive_b": lambda: olive(0, 0, 0, 1.2, 5), "tree_a": lambda: olive(0, 0, 0, 1.7, 2, "leaf"), "tree_b": lambda: olive(0, 0, 0, 1.35, 7, "leaf"),
    "pine_a": lambda: pine(0, 0, 2.2, 1), "pine_b": lambda: pine(0, 0, 1.7, 2), "rock_a": lambda: rock(0, 0, .15, .45, 2), "rock_b": lambda: (rock(0, 0, .1, .3, 4), rock(.4, .1, .05, .18, 6)), "bush_a": lambda: bush(1), "bush_b": lambda: bush(8),
    "fountain": fountain, "altar": altar, "statue": statue, "ruins": ruins, "bones": bones, "campfire": campfire, "well": well, "bench": bench, "flowers_a": lambda: flowers("white"), "flowers_b": lambda: flowers("red"), "boat": boat, "lamp": lamp, "hedge_x": lambda: hedge("x"), "hedge_y": lambda: hedge("y"), "market_a": lambda: market("red"), "market_b": lambda: market("blue"), "mountain_a": lambda: mountain(1), "mountain_b": lambda: mountain(4),
}
# ---------- 성벽 조각: 등급 0(측량 말뚝) 1(목책) 2(석벽) 3(대리석) ----------
WH = {1: 1.15, 2: 1.35, 3: 1.55}
def seg(t):  # 길이 2, x축 방향
    if t == 0: [cyl(x, 0, 0, .06, .45, "woodL", n=8) for x in (-.5, .5)]; tube((-1, 0, .36), (1, 0, .36), .025, "rope"); return
    h = WH[t]
    if t == 1:
        for i in range(9): x = -1+(i+.5)*2/9; cyl(x, 0, 0, .125, h-.05+.08*(i % 2), "wood" if i % 3 else "woodL", n=9); cyl(x, 0, h-.05+.08*(i % 2), .125, .2, "woodL", .01, 9, 0)
        box(0, -.14, .75, 2, .07, .1, "woodD", .01); box(0, .14, .75, 2, .07, .1, "woodD", .01); return
    m, m2 = ("stoneL", "stone") if t == 2 else ("marble", "marble2")
    box(0, 0, 0, 2.0, .74, .28, m2, 0); box(0, 0, .25, 2.0, .6, h-.25, m, 0)
    for k in range(2):
        for i in range(3): box(-.72+i*.66+(.3 if k else 0)-.05, -.3, .42+k*.36, .4, .04, .17, m2, .01); box(-.72+i*.66+(.3 if k else 0)-.05, .3, .42+k*.36, .4, .04, .17, m2, .01)
    box(0, 0, h, 2.0, .74, .1, m2 if t == 2 else "gold", 0)
    for i in range(4):
        for s in (-1, 1): box(-.75+i*.5, s*.27, h+.1, .27, .18, .24, m, .02)
def tower(t):
    if t == 0: cyl(0, 0, 0, .09, .8, "woodL", n=8); flag(0, 0, .5, .55, "red", .3); return
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): tube((sx*.55, sy*.55, 0), (sx*.45, sy*.45, 1.75), .1, "wood")
        box(0, 0, 1.7, 1.35, 1.35, .1, "woodL", .02); [box(a, b, 1.8, w, d, .32, "wood", .01) for a, b, w, d in ((0, -.62, 1.3, .07), (0, .62, 1.3, .07), (-.62, 0, .07, 1.3), (.62, 0, .07, 1.3))]; [tube((sx*.52, sy*.52, 1.8), (sx*.52, sy*.52, 2.5), .05, "wood") for sx in (-1, 1) for sy in (-1, 1)]; hip(0, 0, 2.45, 1.1, 1.1, .7, "thatch"); return
    m, m2 = ("stoneL", "stone") if t == 2 else ("marble", "marble2"); h = 2.1 if t == 2 else 2.4
    cyl(0, 0, 0, .92, .35, m2, n=30); cyl(0, 0, .3, .8, h-.3, m, .74, 30); cyl(0, 0, h, .92, .14, m2 if t == 2 else "gold", n=30); crenels_round(0, 0, h+.12, .8, m, 9, .24, .22); cyl(0, 0, h+.1, .6, .4, m2, n=26); cone(0, 0, h+.5, .8, .95 if t == 2 else 1.15, "roof" if t == 2 else "blue", 26); ball(0, 0, h+(1.5 if t == 2 else 1.7), .09, "gold"); window(0, -.78, 1.15, .15, .35, frame=m2); window(.78, 0, 1.15, .15, .35, "+x", m2)
def gate(t):  # 너비 4.4, x축 방향 벽에 있는 문. 바깥쪽이 -y
    if t == 0: [(cyl(s*1.5, 0, 0, .1, 1.7, "woodL", n=8)) for s in (-1, 1)]; tube((-1.7, 0, 1.55), (1.7, 0, 1.55), .08, "woodL"); box(0, -.05, 1.0, 1.3, .06, .42, "woodL", .02); return
    if t == 1:
        for s in (-1, 1): box(s*1.75, 0, 0, .9, .9, 2.1, "wood", .03); box(s*1.75, 0, 2.1, 1.05, 1.05, .1, "woodL", .02); hip(s*1.75, 0, 2.2, .85, .85, .6, "thatch"); flag(s*1.75, 0, 2.75, .7, "red")
        box(0, 0, 1.75, 2.7, .4, .3, "woodD", .02); [box(s*1.0, -.5, 0, .1, .95, 1.5, "wood", .01) for s in (-1, 1)]; shield(0, -.22, 1.9, .24); return
    m, m2 = ("stoneL", "stone") if t == 2 else ("marble", "marble2"); h = 2.3 if t == 2 else 2.7; rf = "roof" if t == 2 else "blue"
    for s in (-1, 1): box(s*1.75, 0, 0, 1.15, 1.25, h, m, .04); box(s*1.75, 0, 0, 1.25, 1.35, .3, m2, .03); box(s*1.75, 0, h, 1.3, 1.4, .13, m2 if t == 2 else "gold", .02); crenels_box(s*1.75, 0, h+.13, 1.12, 1.22, m, .24, .22, .5); banner(s*1.75, -.63, .85, .42, 1.05, "red" if t == 2 else "blue"); flag(s*1.75, 0, h+.1, 1.1, "red" if t == 2 else "blue"); window(s*1.75+.58, 0, 1.4, .15, .35, "+x", m2)
    box(0, 0, 1.55, 2.4, .9, h-2.0, m, .02); box(0, 0, h-.47, 2.4, 1.0, .1, m2 if t == 2 else "gold", .01); [box(-.8+i*.4, -.36, h-.37, .22, .2, .22, m, .02) for i in range(5)]
    for i in range(9): a = i*math.pi/8; b = box(0, 0, 0, .26, .94, .3, m2, .02); b.location = (1.0*math.cos(a), 0, .75+.88*math.sin(a)); b.rotation_euler[1] = -a+math.pi/2
    [box(s*.98, -.62, 0, .12, .85, 1.45, "wood", .02) for s in (-1, 1)]; shield(0, -.5, h-1.0 if t == 2 else h-.95, .24, "red" if t == 2 else "blue")
def piece(nm):
    k, t = nm.rsplit("_", 1); t = int(t); f = {"segx": seg, "segy": seg, "tower": tower, "gate": gate}[k]; before = set(bpy.data.objects); f(t)
    if k == "segy":
        g = group(0, 0, 0, math.pi/2)
        for o in set(bpy.data.objects)-before-{g}:
            if o.parent is None: o.parent = g
SIZE = {"boat": (80, 80), "mountain_a": (180, 130), "mountain_b": (180, 130), "fountain": (64, 64), "altar": (72, 72), "ruins": (64, 56)}
if __name__ == "__main__":
    names = argv() or list(DECOR)+[f"{k}_{t}" for t in range(4) for k in ("segx", "segy", "tower", "gate")]
    for nm in shard(names):
        reset()
        if nm in DECOR: DECOR[nm](); w, h = SIZE.get(nm, (56, 56)); stage(w, h, w//2, round(h*.72)); shot("decor/"+nm)
        else: piece(nm); w, h = (120, 112) if nm.startswith("gate") else (72, 88); stage(w, h, w//2, round(h*.72)); shot("walls/"+nm)
