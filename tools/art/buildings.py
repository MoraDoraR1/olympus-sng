"""건물 스프라이트: 10종 x 3등급 + 빈 터.  blender -b --python buildings.py -- [이름_등급 ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

def pad(t, s=4.0):
    """모든 건물이 공유하는 발판. 등급이 오르면 흙 -> 판석 -> 대리석."""
    if t == 1:
        box(0, 0, -.06, s, s, .1, "dirt", .06); [blob(random.uniform(-s/2, s/2), sg*s/2 if k else random.uniform(-s/2, s/2), 0, random.uniform(.2, .4), "dirt", (1, 1, .1), .2, 1, 2, i) for i, (sg, k) in enumerate([(1, 1), (-1, 1), (1, 1), (-1, 1), (1, 0), (-1, 0)])]
    elif t == 2:
        box(0, 0, 0, s, s, .1, "stoneD", .04); n = round(s/.66)
        for i in range(n):
            for j in range(n): q = s/n; box(-s/2+q*(i+.5), -s/2+q*(j+.5), .03, q-.04, q-.04, .1+.012*((i*7+j*3) % 3), "stoneL" if (i*3+j*5) % 4 else "stone", .025)
    else:
        box(0, 0, 0, s, s, .12, "marble2", .03); box(0, 0, .1, s-.24, s-.24, .12, "marble", .025)
        for sx in (-1, 1):
            for sy in (-1, 1): box(sx*(s/2-.16), sy*(s/2-.16), .1, .3, .3, .3, "marble2", .03); ball(sx*(s/2-.16), sy*(s/2-.16), .48, .11, "gold")
Z = {1: .04, 2: .14, 3: .22}
RF = {1: "thatch", 2: "roof", 3: "blue"}
WL = {1: "mud", 2: "plaster", 3: "marble"}

def field(x, y, z, w, d, crop="wheat", seed=1):
    r = random.Random(seed); box(x, y, z-.02, w, d, .1, "soil", .03); rows = max(2, round(w/.3)); cols = max(2, round(d/.17))
    for i in range(rows):
        for j in range(cols):
            px, py = x-w/2+(i+.5)*w/rows+r.uniform(-.03, .03), y-d/2+(j+.5)*d/cols
            if crop == "wheat": h = r.uniform(.3, .4); cyl(px, py, z+.05, .03, h, "wheat", .055, 6, 0); ball(px, py, z+.08+h, .062, "wheat", (1, 1, 1.7))
            elif j % 2 == 0: blob(px, py, z+.12, .11, "lettuce", (1, 1, .8), .25, 2.5, 2, i*9+j)
def fence(x0, y0, x1, y1, z=0):
    L = math.hypot(x1-x0, y1-y0); n = max(1, round(L/.42))
    for i in range(n+1): t = i/n; box(x0+(x1-x0)*t, y0+(y1-y0)*t, z, .08, .08, .36, "wood", .012)
    for zz in (.14, .27): tube((x0, y0, z+zz), (x1, y1, z+zz), .025, "woodL")
def haybale(x, y, z, r=.26, h=.4, a=0): g = group(x, y, z+r, a); c = None; \
    [setattr(c, "parent", g) for c in (tube((-h/2, 0, 0), (h/2, 0, 0), r, "hay", n=22), tube((-h/2-.01, 0, 0), (h/2+.01, 0, 0), r*.5, "thatchD", n=16))]
def ballista(x, y, z, s=1, m="wood", tip="iron", rz=0):
    g = group(x, y, z, rz, s)
    with into(g):
        box(0, 0, 0, .3, .5, .08, m); box(0, 0, .08, .12, .12, .22, m); tube((0, .42, .36), (0, -.48, .44), .05, m); 
        for sx in (-1, 1): tube((0, -.3, .43), (sx*.46, -.12, .47), .04, m, .025); tube((sx*.46, -.12, .47), (0, .25, .38), .01, "rope", n=5)
        tube((0, .2, .43), (0, -.62, .5), .02, "woodL"); tube((0, -.6, .5), (0, -.78, .515), .05, tip, .003)

def castle(t):
    if t == 1:
        box(0, 0, 0, 5.9, 5.9, .3, "stoneD", .1); box(0, 0, .28, 5.5, 5.5, .18, "dirt", .06); z = .46
        box(0, .5, z, 2.9, 3.1, .5, "stone", .05); box(0, .5, z+.5, 2.8, 3.0, 1.15, "mud", .04)
        for sx in (-1, 1):
            for sy in (-1.0, .5, 2.0): box(sx*1.42, sy, z+.4, .16, .16, 1.3, "woodD", .02)
        for x in (-1.1, -.42, .42, 1.1): cyl(x, -1.75, z, .1, 1.65, "wood", .085)
        box(0, -1.75, z+1.62, 3.0, .2, .14, "woodD", .02); gable(0, .2, z+1.7, 2.9, 4.2, 1.35, "thatch", .22, "mud", ribs=False); [tube((sx*.05, -2.28, z+3.0), (sx*-.4, -2.28, z+3.45), .05, "woodD") for sx in (-1, 1)]
        door(0, -1.02, z, .62, 1.0); window(-.85, -1.02, z+.75); window(.85, -1.02, z+.75); window(1.42, -.2, z+.8, face="+x"); window(1.42, 1.2, z+.8, face="+x"); shield(0, -2.02, z+2.35, .26)
        stairs(0, -3.15, 0, 1.3, 3, .16, .17, "stone")
        for sx in (-1, 1):
            x, y = sx*2.3, -2.2
            for a in (-1, 1):
                for b in (-1, 1): tube((x+a*.4, y+b*.4, .4), (x+a*.32, y+b*.32, 2.3), .065, "wood")
            box(x, y, 2.1, 1.0, 1.0, .1, "woodL", .02); [box(x+a, y+b, 2.2, w, d, .32, "wood", .01) for a, b, w, d in ((0, -.46, 1, .06), (0, .46, 1, .06), (-.46, 0, .06, 1), (.46, 0, .06, 1))]; 
            for a in (-1, 1):
                for b in (-1, 1): tube((x+a*.4, y+b*.4, 2.2), (x+a*.4, y+b*.4, 3.0), .04, "wood")
            hip(x, y, 2.95, .9, .9, .65, "thatch"); flag(x, y, 3.55, .75, "red")
        n = 11
        for i in range(n):
            for (px, py) in ((-2.75+5.5*i/(n-1), 2.72), (2.72, -1.5+4.2*i/(n-1)), (-2.72, -1.5+4.2*i/(n-1))): cyl(px, py, .4, .11, .85, "woodL", n=10); cyl(px, py, 1.25, .11, .2, "woodL", .01, 10, 0)
        return
    g = t == 3; roof = RF[t]; H = 1.5 if not g else 1.85
    box(0, 0, 0, 6.3, 6.3, .5, "stone" if not g else "marble2", .08); box(0, 0, .5, 5.7, 5.7, .4, "marble2" if not g else "marble", .05)
    if g:
        for i in range(14): box(-2.95+i*5.9/13, -3.12, .3, .12, .1, .12, "gold", .01); box(3.12, -2.95+i*5.9/13, .3, .1, .12, .12, "gold", .01)
    stairs(0, -3.75, 0, 2.0 if not g else 2.3, 6, .15, .16, "marble2" if not g else "marble"); z = .9
    for i in range(3 if not g else 5): box(0, .45, z+i*.12, 3.9-i*.2, 4.3-i*.2, .12, "marble", .02)
    z += .36 if not g else .6; cx = 1.5; cy0, cy1 = -1.3, 2.2
    for i in range(6): column(-cx+i*cx*.4, cy0, z, H, .15, "marble", "gold" if g else None)
    for j in range(1, 7):
        for sx in (-1, 1): column(sx*cx, cy0+j*(cy1-cy0)/6, z, H, .15, "marble", "gold" if g else None)
    box(0, .65, z, 2.3, 2.8, H, "plaster" if not g else "marble2", .03); door(0, -.78, z, .7, 1.15, frame="gold", m="door"); window(-.8, -.77, z+.7, .2, .4, frame="marble2"); window(.8, -.77, z+.7, .2, .4, frame="marble2")
    box(0, .45, z+H, 3.5, 3.95, .16, "marble", .02); box(0, .45, z+H+.16, 3.56, 4.0, .16, "blue" if not g else "gold", .01); box(0, .45, z+H+.32, 3.7, 4.15, .1, "marble", .02)
    gable(0, .45, z+H+.42, 3.4, 3.9, 1.05 if not g else 1.2, roof, .2, "marble", gold=True); c = cyl(0, -1.62, z+H+.82, .24, .06, "gold", n=26); c.rotation_euler = (math.pi/2, 0, 0)
    for sx in (-1, 1):
        for y in (-2.55, 2.55):
            x = sx*2.55; h = 2.7 if not g else (3.0 if y < 0 else 3.7); r = .68
            cyl(x, y, 0, r*1.08, .6, "stone" if not g else "marble2", r, 30); cyl(x, y, .5, r, h-.5, "marble2" if not g else "marble", r*.93, 30); cyl(x, y, h-.05, r*1.14, .18, "marble", n=30)
            if g: cyl(x, y, h-.35, r*1.0, .12, "gold", n=30)
            crenels_round(x, y, h+.12, r*1.02, "marble", 9, .24, .22); cyl(x, y, h+.1, r*.78, .5, "plaster" if not g else "marble2", n=26); cone(x, y, h+.6, r*1.02, 1.15 if not g else 1.4, roof); ball(x, y, h+(1.8 if not g else 2.05), .11, "gold")
            if y < 0: flag(x, y, h+(1.8 if not g else 2.05), .8, "blue" if not g else "red")
            window(x, y-r*.97, h*.55, .16, .38, frame="marble2"); window(x+r*.97, y, h*.55, .16, .38, face="+x", frame="marble2")
            if g and y < 0: banner(x-.0, y-r*1.0, 1.0, .36, .9, "blue")
    if g:
        for sx in (-1, 1):
            brazier(sx*1.45, -2.65, .9, 1.25, "gold"); box(sx*1.45, -3.0, 0, .5, .5, 1.0, "marble", .03) if False else None
    else:
        for sx in (-1, 1): brazier(sx*1.3, -2.6, .9, 1.0)

def tavern(t):
    pad(t); z = Z[t]
    if t == 1:
        box(.15, .35, z, 2.4, 1.9, .95, "mud", .04)
        for x in (-1.05, .15, 1.35): box(x, -.62, z, .11, .07, .95, "woodD", .01)
        gable(.15, .35, z+.95, 1.9, 2.4, .95, "thatch", .26, "mud", math.pi/2, ribs=False); door(-.35, -.62, z, .44, .68); window(.75, -.62, z+.38); window(1.37, .35, z+.38, face="+x")
        tube((-1.35, -1.0, z), (-1.35, -1.0, z+1.25), .05, "woodD"); tube((-1.35, -1.0, z+1.2), (-.85, -1.0, z+1.2), .035, "woodD"); box(-1.0, -1.0, z+.72, .46, .06, .4, "woodL", .02); cyl(-1.0, -1.05, z+.83, .08, .17, "gold")
        barrel(1.35, -1.15, z); barrel(.95, -1.35, z); box(-.1, -1.45, z+.26, .8, .36, .06, "woodL", .01); [box(-.1+s*.32, -1.45, z, .07, .3, .27, "wood", .01) for s in (-1, 1)]; cyl(-.2, -1.45, z+.32, .05, .1, "gold"); cyl(.05, -1.5, z+.32, .05, .1, "clay"); return
    r = RF[t]; g = t == 3; h2 = .95
    box(0, .4, z, 2.9, 2.1, 1.05, "stone" if not g else "marble2", .04); box(0, .4, z+1.05, 3.0, 2.2, h2, WL[t], .03)
    if not g:
        for x in (-1.48, -.5, .5, 1.48): box(x, -.72, z+1.05, .11, .07, h2, "woodD", .01)
        for y in (-.68, .4, 1.48): box(1.52, y, z+1.05, .07, .11, h2, "woodD", .01)
        box(0, -.73, z+1.0, 3.06, .08, .12, "woodD", .01); box(1.52, .4, z+1.0, .08, 2.26, .12, "woodD", .01)
    else: box(0, .4, z+1.0, 3.1, 2.3, .1, "gold", .01)
    gable(0, .4, z+2.0, 2.2, 3.0, 1.0 if not g else 1.15, r, .24, WL[t], math.pi/2, gold=g)
    door(-.6, -.68, z, .52, .78, arch=True); window(.25, -.67, z+.4, .3, .34); window(.95, -.67, z+.4, .3, .34)
    for x in (-1.0, 0, 1.0): window(x, -.73, z+1.32, .28, .4, frame="woodD" if not g else "gold")
    for y in (-.1, .9): window(1.5, y, z+1.32, .28, .4, "+x", frame="woodD" if not g else "gold"); window(1.45, y, z+.4, .28, .34, "+x")
    for i in range(8):
        o = box(-.35+i*.235, -1.03, z+.98, .235, .74, .045, ("red" if not g else "purple") if i % 2 else "white", .004); o.rotation_euler[0] = .42
    for x in (-.45, 1.3): tube((x, -1.35, z), (x, -1.35, z+.86), .03, "woodD" if not g else "gold")
    tube((-1.75, -1.35, z), (-1.75, -1.35, z+1.55), .055, "woodD"); tube((-1.75, -1.35, z+1.48), (-1.15, -1.35, z+1.48), .035, "woodD"); cyl(-1.38, -1.32, z+1.05, .24, .06, "woodL" if not g else "gold").rotation_euler = (math.pi/2, 0, 0); cyl(-1.38, -1.42, z+.96, .09, .18, "gold" if not g else "red")
    barrel(1.65, -1.55, z); barrel(1.2, -1.7, z); barrel(1.45, -1.63, z+.42, .17, .36)
    cyl(.15, -1.55, z+.3, .3, .05, "woodL"); cyl(.15, -1.55, z, .05, .3, "wood"); amphora(.15, -1.55, z+.35, .45); [cyl(.15+.42*math.cos(a), -1.55+.42*math.sin(a), z, .1, .2, "wood") for a in (.3, 2.6, 4.4)]
    if g:
        cyl(-1.2, .9, z+2.6, .2, .9, "marble2"); cyl(-1.2, .9, z+3.5, .26, .1, "gold"); flag(1.5, 1.4, z+2.0, 1.5, "purple"); [ball(x, -1.38, z+.8, .07, "win") for x in (-.1, .45, .95)]
        for y in (-.4, .3, 1.0, 1.7): tube((1.9, y, z), (1.9, y, z+1.05), .035, "marble2")
        for i in range(7): blob(1.75, -.4+i*.35, z+1.12, .2, "vine", (1.1, 1, .5), .3, 2, 2, i); grapes(1.92, -.3+i*.33, z+1.02, 1.1)

def barracks(t):
    pad(t); z = Z[t]
    def dummy(x, y): tube((x, y, z), (x, y, z+.7), .045, "wood"); tube((x-.26, y, z+.48), (x+.26, y, z+.48), .035, "wood"); lathe(x, y, z+.28, [(.08, 0), (.13, .1), (.12, .26), (.05, .32)], "hay", 12); ball(x, y, z+.72, .1, "sack"); shield(x-.02, y-.14, z+.42, .12, "red")
    def rack(x, y): 
        box(x, y, z+.42, .9, .07, .06, "wood", .01); [box(x+s*.42, y, z, .07, .07, .5, "wood", .01) for s in (-1, 1)]
        for i in range(4): px = x-.3+i*.2; tube((px, y-.16, z), (px, y+.05, z+1.0), .018, "woodL"); tube((px, y+.05, z+1.0), (px, y+.09, z+1.18), .045, "iron", .003, 6)
    if t == 1:
        def tent(x, y, w, d, h, m, rz=0):
            gg = group(x, y, z, rz)
            with into(gg):
                prism([(-w/2, 0), (w/2, 0), (0, h)], -d/2, d/2, "canvas", .01); W = w/2
                for s in (-1, 1):
                    k = 6
                    for i in range(k): prism([(0, h+.03), (s*(W+.05), 0), (s*(W+.09), 0), (0, h+.08)], -d/2-.04+i*(d+.08)/k, -d/2-.04+(i+1)*(d+.08)/k, m if i % 2 == 0 else "canvas", .003)
                prism([(-w*.16, 0), (w*.16, 0), (0, h*.7)], -d/2-.02, -d/2+.05, "door", 0); tube((0, -d/2-.12, 0), (0, -d/2-.12, h+.22), .035, "wood"); tube((0, d/2+.1, 0), (0, d/2+.1, h+.22), .035, "wood")
        tent(-.55, .75, 1.7, 1.8, 1.25, "red"); tent(1.15, .95, 1.25, 1.4, .95, "red"); rack(1.1, -.7); dummy(-1.25, -1.2); dummy(-.35, -1.35); flag(-1.6, .1, z, 1.75, "red"); shield(.55, -1.45, z+.17, .2); [cyl(1.0+.14*math.cos(i*1.26), -1.45+.14*math.sin(i*1.26), z, .05, .06, "stoneD") for i in range(5)]; lathe(1.0, -1.45, z, [(.09, 0), (.1, .08), (.01, .32)], "fire", 10); return
    g = t == 3; roof = "roof" if not g else "red"; W = WL[t]
    box(0, .75, z, 3.3, 1.7, .6, "stone" if not g else "marble2", .04); box(0, .75, z+.6, 3.2, 1.6, .75 if not g else 1.0, W, .03); H = z+1.35+(.25 if g else 0)
    gable(0, .75, H, 1.6, 3.2, .85, roof, .2, W, math.pi/2, gold=g, ridge=None if g else "roofD")
    door(0, -.1, z, .62, .86, frame="stoneD" if not g else "gold", arch=True)
    for x in (-1.25, -.72, .72, 1.25): shield(x, -.08, z+.92, .2, "red" if x*x > 1 else "blue")
    window(1.62, .75, z+.75, .28, .32, "+x")
    if g:
        for sx in (-1, 1):
            x, y = sx*1.45, .05; box(x, y, z, .95, .95, 2.35, "marble", .04); box(x, y, z+1.5, 1.0, 1.0, .1, "gold", .01); box(x, y, z+2.35, 1.1, 1.1, .14, "marble2", .03); crenels_box(x, y, z+2.49, .95, .95, "marble", .22, .22, .45); banner(x, y-.48, z+.75, .4, 1.0, "red"); window(x+.48, y, z+1.85, .2, .3, "+x", "gold"); flag(x, y, z+2.45, 1.0, "red")
        lathe(0, .05, H+.55, [(.02, 0), (.3, .02), (.3, .06)], "gold", 24)
    else: flag(-1.55, .1, z+1.2, 1.6, "red"); flag(1.55, .1, z+1.2, 1.6, "red")
    dummy(-1.3, -1.35); dummy(-.5, -1.45); rack(1.05, -1.3)
    if g: shield(0, -.2, z+1.55, .3, "red")

def farm(t):
    pad(t); z = Z[t]
    if t == 1:
        field(-.85, -.1, z, 1.75, 3.2, "wheat", 2); box(1.0, .95, z, 1.15, 1.15, .7, "mud", .04); gable(1.0, .95, z+.7, 1.15, 1.15, .75, "thatch", .22, "mud", ribs=False); door(1.0, .37, z, .34, .5); field(1.05, -1.1, z, 1.2, 1.1, "veg", 3); haybale(1.65, .05, z, .2, .3, .5); fence(-1.85, 1.85, 1.85, 1.85, z); fence(-1.85, -1.85, -1.85, 1.85, z); return
    g = t == 3; r = RF[t]
    field(-.9, -.35, z, 1.85, 2.9, "wheat", 5)
    if not g:
        box(.95, .85, z, 1.55, 1.7, 1.0, "plaster", .03); box(.95, .85, z, 1.62, 1.77, .25, "stone", .03); gable(.95, .85, z+1.0, 1.55, 1.7, .85, r, .2, "plaster"); door(.95, -.02, z, .62, .76, m="wood"); [tube((.95-s*.28, -.1, z+.04), (.95+s*.28, -.1, z+.74), .025, "woodL") for s in (-1, 1)]; cyl(.95, -.03, z+1.35, .13, .05, "win").rotation_euler = (math.pi/2, 0, 0); window(1.74, .85, z+.45, .3, .3, "+x")
        field(1.05, -1.2, z, 1.3, 1.0, "veg", 3); haybale(-.1, 1.6, z, .28, .44, .2); haybale(-.6, 1.6, z, .28, .44, .2); haybale(-.35, 1.6, z+.5, .28, .44, .2); amphora(.35, -.3, z, .8); fence(-1.88, -1.85, -1.88, 1.2, z); fence(-1.88, -1.88, .2, -1.88, z); return
    # 그리스식 풍차
    x, y = 1.0, .95; lathe(x, y, z, [(.82, 0), (.72, 1.0), (.62, 1.9), (.62, 1.95)], "marble", 30); cyl(x, y, z+.02, .86, .2, "marble2", n=30); cyl(x, y, z+1.9, .7, .12, "gold", n=30); cone(x, y, z+2.02, .76, .85, "blue"); ball(x, y, z+2.9, .09, "gold")
    door(x, y-.76, z, .4, .66, frame="blueD", arch=True); window(x, y-.68, z+1.3, .2, .28, frame="blueD"); window(x+.7, y, z+1.0, .2, .28, "+x", "blueD")
    hub = Vector((x-.18, y-.98, z+2.05)); tube((x, y, z+2.05), hub, .06, "woodD"); ball(*hub, .1, "gold")
    for i in range(6):
        a = i*math.pi/3+.35; e = hub+Vector((math.cos(a)*1.15, 0, math.sin(a)*1.15)); a2 = a+.42; e2 = hub+Vector((math.cos(a2)*.98, .04, math.sin(a2)*.98)); tube(hub, e, .028, "woodL", n=6); o = mesh([tuple(hub+(e-hub)*.22), tuple(e), tuple(e2*.9+hub*.1)], [(0, 1, 2)]); fin(o, "canvas"); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02
    field(1.05, -1.2, z, 1.35, 1.0, "veg", 3); olive(-.2, 1.55, z, 1.0, 2, "leaf"); haybale(-1.0, 1.6, z, .28, .44, .3); haybale(-1.5, 1.55, z, .28, .44, .1); [amphora(.12+.28*(i % 2), .15+.25*i, z, .75) for i in range(3)]

def logs(x, y, z, n=3, L=1.2, r=.14):
    k = 0
    for lv in range(n):
        for i in range(n-lv): px = x+(i-(n-lv-1)/2)*r*2.05; pz = z+r+lv*r*1.78; tube((px, y-L/2, pz), (px, y+L/2, pz), r, "wood", n=16); [tube((px, y+s*(L/2-.005), pz), (px, y+s*(L/2+.012), pz), r*.86, "woodL", n=16) for s in (-1, 1)]; k += 1
def planks(x, y, z, w=.9, d=.5, n=5, rz=0):
    g = group(x, y, z, rz)
    with into(g):
        for i in range(n): box(0, 0, i*.085, w if i % 2 == 0 else w*.96, d, .07, "woodL" if i % 2 else "thatch", .008)
def saw(x, y, z, r=.42, face=0):
    g = group(x, y, z, face)
    with into(g):
        n = 18; pts = [((r if i % 2 else r*.84)*math.cos(i*math.pi/n), (r if i % 2 else r*.84)*math.sin(i*math.pi/n)) for i in range(2*n)]; prism(pts, -.02, .02, "iron", 0); cyl(0, .05, 0, r*.22, .1, "gold", n=16).rotation_euler = (math.pi/2, 0, 0)
def lumber(t):
    pad(t); z = Z[t]
    def stump(x, y): cyl(x, y, z, .24, .3, "wood", .2); cyl(x, y, z+.3, .185, .02, "woodL"); tube((x+.02, y, z+.3), (x+.32, y-.05, z+.72), .025, "woodL"); box(x+.02, y, z+.3, .1, .05, .16, "iron", .01)
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): tube((.65+sx*.85, .75+sy*.7, z), (.65+sx*.85, .75+sy*.7, z+(1.0 if sy < 0 else 1.45)), .07, "wood")
        fin(mesh([(-.5, -.25, z+.95), (1.8, -.25, z+.95), (1.8, 1.75, z+1.52), (-.5, 1.75, z+1.52), (-.5, -.25, z+1.07), (1.8, -.25, z+1.07), (1.8, 1.75, z+1.64), (-.5, 1.75, z+1.64)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), "thatch", .03)
        logs(.65, .8, z, 3, 1.3, .15); logs(-1.15, -.2, z, 4, 1.9, .16); stump(.55, -1.25); planks(1.4, -1.0, z, .8, .45, 3, .3); return
    g = t == 3; r = RF[t]
    box(.6, .7, z, 2.2, 2.0, .3, "stone" if not g else "marble2", .03); box(.6, .7, z+.3, 2.1, 1.9, .85 if not g else 1.25, "wood", .03); H = z+1.15+(.4 if g else 0)
    for i in range(5): box(.6, -.26, z+.42+i*.16, 2.14, .05, .025, "woodD", 0); box(1.66, .7, z+.42+i*.16, .05, 1.94, .025, "woodD", 0)
    gable(.6, .7, H, 1.9, 2.1, .9, r, .22, "wood", math.pi/2, gold=g); door(-.05, -.27, z, .55, .72, frame="woodL"); window(1.2, -.27, z+.62, .3, .3, frame="woodL"); window(1.67, .7, z+.62, .3, .3, "+x", "woodL")
    logs(-1.25, .55, z, 3 if not g else 4, 2.0, .17 if not g else .15); box(.75, -1.25, z, 1.7, .55, .36, "woodD", .02); box(.75, -1.25, z+.36, 1.8, .62, .06, "woodL", .01); saw(.75, -1.25, z+.46, .4 if not g else .5, 0); tube((.75-.9, -1.36, z+.5), (.75-.15, -1.36, z+.5), .1, "wood", n=14)
    planks(-1.2, -1.35, z, 1.0, .55, 5 if not g else 7, .1)
    if g:
        # 물레방아
        x = 1.98; tube((1.6, .75, z+.8), (2.2, .75, z+.8), .07, "iron"); 
        for i in range(12): a = i*math.pi/6; tube((x+.05, .75, z+.8), (x+.05, .75+.78*math.cos(a), z+.8+.78*math.sin(a)), .025, "woodL", n=6); b = box(0, 0, 0, .34, .24, .04, "wood", .005); b.location = (x+.05, .75+.76*math.cos(a), z+.8+.76*math.sin(a)); b.rotation_euler = (a, 0, 0)
        for dx in (-.12, .2):
            for i in range(24): a, b = i*math.pi/12, (i+1)*math.pi/12; tube((x+dx, .75+.8*math.cos(a), z+.8+.8*math.sin(a)), (x+dx, .75+.8*math.cos(b), z+.8+.8*math.sin(b)), .045, "woodD", n=6)
        flag(-.3, .7, H+.9, .75, "blue")
    else: stump(1.6, -1.6) if False else None

def quarry(t):
    pad(t); z = Z[t]
    def blocks(x, y, layers, m="marble", s=.36):
        for k, n in enumerate(layers):
            for i in range(n): box(x+(i-(n-1)/2)*s*1.12, y, z+k*s*.72, s, s*.8, s*.7, m, .025, random.uniform(-.06, .06))
    def crane(x, y, h, m="wood"):
        box(x, y, z, .55, .55, .12, "woodD", .02); tube((x, y, z), (x, y, z+h), .08, m); tube((x, y, z+h*.62), (x-.95, y-.2, z+h+.18), .055, m); tube((x, y, z+h-.03), (x-.95, y-.2, z+h+.18), .02, "rope"); tube((x-.95, y-.2, z+h+.15), (x-.95, y-.2, z+.75), .013, "rope", n=5); box(x-.95, y-.2, z+.45, .36, .3, .28, "marble", .02); [tube((x-.95+s*.16, y-.2, z+.73), (x-.95, y-.2, z+.92), .01, "rope", n=5) for s in (-1, 1)]
    if t == 1:
        for i, (x, y, r) in enumerate([(.3, .9, .95), (-.75, 1.0, .75), (1.2, .7, .7), (.5, 1.4, .8)]): rock(x, y, z+.3*r, r, i+3, "stone" if i % 2 else "stoneD")
        blocks(-.9, -.85, [3, 1], "stoneL"); blocks(.6, -1.35, [2], "stoneL"); box(1.35, -.6, z+.16, .75, .5, .07, "wood", .01); [cyl(1.35+a*.25, -.6+b*.28, z+.12, .12, .05, "woodD").__setattr__("rotation_euler", (math.pi/2, 0, 0)) for a in (-1, 1) for b in (-1, 1)]; rock(1.3, -.6, z+.33, .2, 3, "stoneL"); rock(1.5, -.55, z+.3, .14, 5, "stoneL")
        tube((-.1, -1.1, z), (.12, -1.0, z+.62), .025, "woodL"); tube((-.12, -.95, z+.55), (.35, -1.05, z+.6), .035, "iron", .01); return
    g = t == 3; rk = "stoneD" if not g else "stoneL"
    for i, (x, y, w, d, h) in enumerate([(-.6, 1.2, 1.5, 1.4, 1.5), (.75, 1.25, 1.4, 1.3, 2.0 if not g else 2.6), (-1.45, .55, .9, 1.2, .9), (1.5, .55, .85, 1.1, 1.1 if not g else 1.6), (.1, .5, 1.2, .8, .7)]):
        o = box(x, y, z, w, d, h, ("stone" if i % 2 else rk) if not g else ("marble" if i % 2 else "marble2"), .07, random.uniform(-.12, .12), .9)
        for k in range(int(h/.42)): box(x, y-d*.44+.0, z+.3+k*.42, w*.9, .04, .03, "stoneD" if not g else "stone", 0, o.rotation_euler[2])
    for i, (x, y, r) in enumerate([(-1.7, 1.6, .4), (1.75, 1.6, .5), (-.2, 1.75, .5)]): rock(x, y, z+.1, r, i+4, "stoneD")
    blocks(-1.05, -.75, [3, 2, 1] if g else [3, 2], "marble"); blocks(-.9, -1.4, [2], "marble"); crane(1.35, -.75, 1.9 if not g else 2.4, "wood")
    if g:
        x, y = .15, -1.45; tube((x-.5, y, z+.17), (x+.65, y, z+.17), .16, "marble", n=20); tube((x-.56, y, z+.17), (x-.5, y, z+.17), .2, "gold", n=20); column(1.65, -1.65, z, .9, .13); [tube((-.6+dx, .42, z), (-.6+dx, .42, z+1.55), .04, "woodL") for dx in (-.5, .5)]; box(-.6, .38, z+.95, 1.25, .3, .06, "woodL", .01); flag(.8, 1.3, z+2.6, .9, "blue")
    else: tube((.1, -1.5, z), (.35, -1.35, z+.62), .025, "woodL"); tube((.1, -1.3, z+.55), (.6, -1.4, z+.6), .035, "iron", .01)

def storage(t):
    pad(t); z = Z[t]
    if t == 1:
        box(.1, .6, z, 2.3, 1.7, .95, "woodL", .03); [box(-1.0+i*.44, -.27, z, .05, .05, .95, "wood", .005) for i in range(6)]; gable(.1, .6, z+.95, 1.7, 2.3, .8, "thatch", .24, "woodL", math.pi/2, ribs=False); door(.1, -.27, z, .85, .72, m="wood")
        crate(-1.3, -1.0, z); crate(-1.0, -1.45, z, .32, .3); crate(-1.25, -1.05, z+.36, .28, .4); [sack(.5+.36*(i % 3), -1.1-.32*(i//3), z, 1, i) for i in range(5)]; amphora(1.6, -.6, z, .9); amphora(1.65, -1.0, z, .8); return
    if t == 2:
        box(0, .6, z, 2.9, 1.9, 1.25, "stoneL", .04); box(0, .6, z, 3.0, 2.0, .28, "stone", .04)
        for x in (-1.35, -.55, .55, 1.35): box(x, -.38, z, .22, .18, 1.25, "stone", .03)
        for y in (-.2, .6, 1.4): box(1.48, y, z, .18, .22, 1.25, "stone", .03)
        gable(0, .6, z+1.25, 1.9, 2.9, .85, "roof", .2, "stoneL", math.pi/2); door(0, -.36, z, .8, .85, m="wood", frame="stoneD", arch=True); [box(0, -.45, z+.2+i*.3, .84, .04, .06, "iron", .005) for i in range(2)]
        crate(-1.4, -1.05, z); crate(-1.05, -1.4, z, .34, .2); crate(-1.35, -1.1, z+.36, .3, .3); [amphora(.7+.32*i, -1.0-.12*(i % 2), z, .95) for i in range(4)]; [sack(.6+.4*i, -1.55, z, 1, i) for i in range(3)]; barrel(-1.55, -1.6, z); return
    cyl(0, .35, z, 1.62, .18, "marble2", n=44); cyl(0, .35, z+.18, 1.5, .14, "marble", n=44); cyl(0, .35, z+.32, 1.28, 1.35, "marble", n=44)
    for i in range(14): a = i*2*math.pi/14+.22; column(1.36*math.cos(a), .35+1.36*math.sin(a), z+.32, 1.3, .095, "marble", "gold")
    cyl(0, .35, z+1.62, 1.55, .16, "marble2", n=44); cyl(0, .35, z+1.78, 1.5, .12, "gold", n=44); cyl(0, .35, z+1.9, 1.32, .22, "marble", n=44); dome(0, .35, z+2.12, 1.28, "blue", 1.1, 40)
    for i in range(12): a = i*math.pi/6; [tube((1.29*math.cos(u*math.pi/16)*math.cos(a), .35+1.29*math.cos(u*math.pi/16)*math.sin(a), z+2.12+1.11*math.sin(u*math.pi/16)), (1.29*math.cos((u+1)*math.pi/16)*math.cos(a), .35+1.29*math.cos((u+1)*math.pi/16)*math.sin(a), z+2.12+1.11*math.sin((u+1)*math.pi/16)), .03, "gold", n=6) for u in range(7)]
    cyl(0, .35, z+3.18, .2, .16, "gold"); ball(0, .35, z+3.46, .17, "gold"); door(0, -.98, z+.3, .6, .95, frame="gold", arch=True); stairs(0, -1.55, z, .9, 3, .1, .12, "marble")
    crate(-1.45, -1.35, z); crate(-1.1, -1.6, z, .3, .3); [amphora(1.0+.3*i, -1.35-.1*(i % 2), z, .95, "gold" if i == 1 else "clay") for i in range(3)]; lathe(1.55, -.95, z, [(.24, 0), (.26, .2), (.24, .3)], "wood", 16); [ball(1.55+random.uniform(-.14, .14), -.95+random.uniform(-.14, .14), z+.34, .07, "gold", (1, 1, .5)) for i in range(12)]

def academy(t):
    pad(t); z = Z[t]
    def scrolls(x, y): box(x, y, z+.34, .75, .4, .06, "woodL", .01); [box(x+a*.3, y, z, .06, .32, .34, "wood", .01) for a in (-1, 1)]; tube((x-.24, y-.05, z+.44), (x+.1, y-.05, z+.44), .045, "canvas"); tube((x-.2, y+.09, z+.44), (x+.18, y+.12, z+.44), .045, "canvas"); box(x+.2, y-.08, z+.4, .2, .16, .05, "red", .005)
    if t == 1:
        box(0, .55, z, 2.9, 2.2, .14, "stone", .03); box(0, 1.35, z+.14, 2.7, .3, 1.2, "mud", .03); 
        for x in (-1.25, -.42, .42, 1.25): cyl(x, -.35, z+.14, .095, 1.2, "wood", .08); cyl(x, .5, z+.14, .08, 1.2, "wood", .07)
        box(0, -.35, z+1.32, 2.9, .18, .12, "woodD", .02); gable(0, .5, z+1.42, 2.0, 2.8, .7, "thatch", .22, "woodL", math.pi/2, ribs=False); scrolls(-.1, -1.2); box(-1.3, -1.25, z, .5, .28, .22, "woodL", .02); box(1.2, -1.2, z, .5, .28, .22, "woodL", .02); box(.0, 1.18, z+.55, 1.1, .05, .6, "black", .01); [box(-.25+.25*i, 1.15, z+.7+.12*(i % 2), .16, .03, .03, "white", 0) for i in range(3)]; return
    g = t == 3; n = 10 if not g else 12; R = 1.3 if not g else 1.42; H = 1.35 if not g else 1.6
    for i in range(3): cyl(0, .3, z+i*.13, R+.42-i*.12, .13, "marble2" if not g else "marble", n=44)
    z2 = z+.39; cyl(0, .3, z2, R*.68, H, "plaster" if not g else "marble2", n=40)
    for i in range(n): a = i*2*math.pi/n+math.pi/n; column(R*math.cos(a), .3+R*math.sin(a), z2, H, .11, "marble", "gold" if g else None)
    cyl(0, .3, z2+H, R+.2, .16, "marble", n=44); cyl(0, .3, z2+H+.16, R+.16, .13, "blue" if not g else "gold", n=44); cyl(0, .3, z2+H+.29, R+.26, .08, "marble", n=44); door(0, .3-R*.7, z2, .46, .85, frame="blueD" if not g else "gold")
    top = z2+H+.37; stairs(0, -1.75, z, .95, 3, .13, .13, "marble2" if not g else "marble")
    if not g: cone(0, .3, top+.03, R+.2, .85, "roof", 40); ball(0, .3, top+.95, .13, "gold")
    else:
        dome(0, .3, top, R+.12, "blue", 1.05, 40); cyl(0, .3, top+1.0, .22, .14, "gold"); s = top+1.62
        for rot in ((0, 0, 0), (math.pi/2, 0, .5), (math.pi/2, 0, 2.1)):
            bpy.ops.mesh.primitive_torus_add(major_radius=.46, minor_radius=.032, major_segments=40, minor_segments=8); o = bpy.context.object; o.location = (0, .3, s); o.rotation_euler = rot; o.data.materials.append(mat("gold")); [setattr(p, "use_smooth", True) for p in o.data.polygons]
        ball(0, .3, s, .19, "glow")
        for sx in (-1, 1): box(sx*1.6, -1.35, z, .42, .42, .5, "marble", .03); ball(sx*1.6, -1.35, z+.78, .17, "marble"); lathe(sx*1.6, -1.35, z+.5, [(.17, 0), (.15, .1), (.07, .16)], "marble", 16)
    if not g: scrolls(1.35, -1.45); box(-1.4, -1.45, z, .55, .3, .22, "marble2", .02)

def defense(t):
    pad(t); z = Z[t]
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): tube((sx*.95, .25+sy*.95, z), (sx*.78, .25+sy*.78, z+1.75), .1, "wood")
        for a, b in (((-.92, -.68), (.8, -.54)), ((.92, -.68), (-.8, -.54))): tube((a[0], a[1], z+.15), (b[0], b[1], z+1.6), .05, "woodL")
        for a, b in ((-.68, 1.05), (1.2, -.55)): tube((.92, a, z+.15), (.8, b, z+1.6), .05, "woodL")
        box(0, .25, z+1.7, 2.05, 2.05, .13, "woodL", .02)
        for i in range(8):
            for px, py in ((-.95+i*.27, -.73), (.98, -.7+i*.27), (-.98, -.7+i*.27)): cyl(px, py, z+1.8, .09, .42, "wood", n=8); cyl(px, py, z+2.22, .09, .14, "wood", .01, 8, 0)
        ballista(0, .3, z+1.83, 1.35); [tube((-1.35+s*.17, -1.55, z), (-1.35+s*.17+.35, -.75, z+1.85), .035, "woodL") for s in (-1, 1)]; [tube((-1.5+.05*i, -1.52+.115*i, z+.2+.26*i), (-1.15+.05*i, -1.52+.115*i, z+.2+.26*i), .025, "woodL") for i in range(6)]; [cyl(1.2+.24*i, -1.3, z, .13, .1, "stoneD") for i in range(2)]; [ball(1.1+.2*(i % 3), -1.35-.2*(i//3), z+.1, .11, "stoneD") for i in range(5)]; return
    g = t == 3; m, m2 = ("stoneL", "stone") if not g else ("marble", "marble2"); H = 2.3 if not g else 2.7
    box(0, .2, z, 2.6, 2.6, .45, m2, .05, 0, .95); box(0, .2, z+.4, 2.2, 2.2, H-.4, m, .05, 0, .95)
    for k in range(4):
        for i in range(3): box(-.7+i*.68+(.2 if k % 2 else 0), -.89, z+.65+k*.42, .4, .05, .17, m2, .01); box(1.09, -.45+i*.68+(.2 if k % 2 else 0), z+.65+k*.42, .05, .4, .17, m2, .01)
    if g: box(0, .2, z+H-.32, 2.2, 2.2, .1, "gold", .01)
    box(0, .2, z+H, 2.5, 2.5, .2, m2, .04); crenels_box(0, .2, z+H+.2, 2.24, 2.24, m, .3, .3, .56); ballista(0, .25, z+H+.2, 1.55 if not g else 1.8, "wood" if not g else "woodD", "iron" if not g else "gold")
    door(0, -.96, z, .55, .85, frame=m2, arch=True); window(-.65, -.9, z+1.55, .13, .38, frame=m2); window(.65, -.9, z+1.55, .13, .38, frame=m2); window(1.08, .2, z+1.55, .13, .38, "+x", m2)
    banner(0, -.9, z+1.2, .5, .95 if not g else 1.15, "red" if not g else "blue"); [ball(1.35+.2*(i % 3)-.2, -1.45-.2*(i//3), z+.1, .11, "stoneD") for i in range(5)]
    for sx in ((-1, 1) if g else ()): cyl(sx*1.5, -1.2, z, .36, 1.35, "marble", .33); cyl(sx*1.5, -1.2, z+1.35, .42, .12, "gold"); crenels_round(sx*1.5, -1.2, z+1.45, .34, "marble", 7, .17, .17); flag(sx*1.5, -1.2, z+1.5, .95, "blue")
    if not g: flag(-.95, 1.15, z+H+.2, 1.1, "red")

def watch(t):
    pad(t); z = Z[t]
    if t == 1:
        for sx in (-1, 1):
            for sy in (-1, 1): tube((sx*.7, .2+sy*.7, z), (sx*.42, .2+sy*.42, z+2.7), .075, "wood")
        for k in range(3):
            s = .66-.09*k; zz = z+.45+k*.75
            for sg in (-1, 1): tube((-s, .2+sg*s, zz), (s, .2+sg*s, zz), .045, "woodL"); tube((sg*s, .2-s, zz), (sg*s, .2+s, zz), .045, "woodL")
            tube((-s, .2-s, zz), (s*.88, .2-s*.88, zz+.72), .035, "woodL"); tube((s, .2-s, zz), (s*.88, .2+s*.88, zz+.72), .035, "woodL")
        box(0, .2, z+2.65, 1.35, 1.35, .1, "woodL", .02); [box(a, .2+b, z+2.75, w, d, .36, "wood", .01) for a, b, w, d in ((0, -.63, 1.32, .06), (0, .63, 1.32, .06), (-.63, 0, .06, 1.32), (.63, 0, .06, 1.32))]
        for sx in (-1, 1):
            for sy in (-1, 1): tube((sx*.56, .2+sy*.56, z+2.7), (sx*.56, .2+sy*.56, z+3.55), .045, "wood")
        hip(0, .2, z+3.5, 1.15, 1.15, .7, "thatch", .2); ball(0, .2, z+3.0, .13, "win"); [tube((-.18+s*.16, -1.35, z), (-.18+s*.16, -.52, z+2.65), .035, "woodL") for s in (-1, 1)]; [tube((-.34, -1.33+.095*i, z+.15+.3*i), (-.02, -1.33+.095*i, z+.15+.3*i), .022, "woodL") for i in range(8)]; [crate(1.25, -.9, z, .34, .2), barrel(1.3, -1.4, z)]; return
    g = t == 3; m, m2 = ("stoneL", "stone") if not g else ("marble", "marble2")
    if not g:
        cyl(0, .2, z, 1.05, .3, m2, n=32); lathe(0, .2, z+.3, [(.86, 0), (.72, 1.3), (.66, 2.6)], m, 32); [cyl(0, .2, z+.95+i*.75, .8-.05*i, .07, m2, n=32) for i in range(2)]
        cyl(0, .2, z+2.9, .92, .16, m2, n=32); crenels_round(0, .2, z+3.06, .82, m, 10, .2, .2); cyl(0, .2, z+3.06, .5, .1, m2)
        for i in range(6): a = i*math.pi/3; cyl(.46*math.cos(a), .2+.46*math.sin(a), z+3.1, .05, .62, "wood")
        cyl(0, .2, z+3.12, .26, .5, "win"); cone(0, .2, z+3.75, .74, .85, "roof"); ball(0, .2, z+4.6, .09, "gold")
        door(0, -.72, z+.25, .42, .72, frame=m2, arch=True); window(0, -.55, z+1.85, .16, .36, frame=m2); window(.77, .2, z+1.5, .16, .36, "+x", m2); [crate(1.3, -1.0, z, .34, .2), amphora(1.45, -1.45, z, .8)]; return
    box(0, .2, z, 2.4, 2.4, .3, m2, .04); box(0, .2, z+.3, 1.9, 1.9, 1.15, m, .04, 0, .94); box(0, .2, z+1.42, 2.05, 2.05, .14, "gold", .02); crenels_box(0, .2, z+1.56, 1.8, 1.8, m, .2, .18, .45)
    lathe(0, .2, z+1.5, [(.68, 0), (.6, 1.2)], m, 8); cyl(0, .2, z+2.7, .78, .13, "gold", n=8); lathe(0, .2, z+2.8, [(.5, 0), (.46, .6)], m2, 28); cyl(0, .2, z+3.4, .66, .12, m, n=28)
    for i in range(8): a = i*math.pi/4; column(.5*math.cos(a), .2+.5*math.sin(a), z+3.52, .62, .055, "marble", "gold")
    lathe(0, .2, z+3.52, [(.26, 0), (.3, .16), (.14, .44), (.01, .62)], "fire", 14); cyl(0, .2, z+4.14, .64, .1, "marble2", n=28); dome(0, .2, z+4.24, .58, "blue", .48); ball(0, .2, z+4.8, .11, "gold")
    door(0, -.77, z+.28, .5, .8, frame="gold", arch=True); window(-.6, -.76, z+.75, .16, .34, frame=m2); window(.6, -.76, z+.75, .16, .34, frame=m2); window(.95, .2, z+.75, .16, .34, "+x", m2); banner(0, -.42, z+1.85, .34, .75, "blue"); [brazier(sx*1.5, -1.45, z, 1.0, "gold") for sx in (-1, 1)]; stairs(0, -1.35, z, .9, 2, .13, .15, "marble")

def empty(t):
    box(0, 0, -.05, 3.7, 3.7, .08, "dirt", .06); [blob(random.uniform(-1.7, 1.7), random.uniform(-1.7, 1.7), .02, random.uniform(.2, .5), "path", (1, 1, .06), .2, 1, 2, i) for i in range(9)]
    P = [(-1.7, -1.7), (1.7, -1.7), (1.7, 1.7), (-1.7, 1.7)]
    for i, (x, y) in enumerate(P):
        cyl(x, y, 0, .065, .5, "woodL", n=8); x2, y2 = P[(i+1) % 4]; pts = [Vector((x+(x2-x)*k/6, y+(y2-y)*k/6, .4-.12*math.sin(k*math.pi/6))) for k in range(7)]; [tube(pts[k], pts[k+1], .022, "rope", n=6) for k in range(6)]
    for i in range(7): tuft(random.uniform(-1.8, 1.8), random.choice([-1.75, 1.75]), 0, 1.4, i)
    rock(1.2, 1.2, .05, .16, 3); planks(-1.0, 1.1, .03, .8, .4, 3, .4)

ALL = {f.__name__: f for f in (castle, tavern, barracks, farm, lumber, quarry, storage, academy, defense, watch)}
if __name__ == "__main__":
    px = int(os.environ.get("PX", "560")); sm = int(os.environ.get("SPP", "40"))
    names = argv() or [f"{n}_{t}" for n in ALL for t in (1, 2, 3)] + ["empty"]
    for nm in names:
        reset(); k, _, t = nm.partition("_")
        (empty(1) if k == "empty" else ALL[k](int(t)))
        big = k == "castle"; stage(11 if big else 7, round(px*11/7) if big else px, .70, sm); shot("buildings/"+nm)
