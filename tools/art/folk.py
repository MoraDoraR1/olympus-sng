"""거리의 작은 사람들: 걷기 + 건물에 맞는 일하는 동작. blender -b --python folk.py -- [인물 ...]
키가 건물 문과 비슷한 약 17px. 인물마다 동작 × 앞(f)·뒤(b) × 3동작을 렌더하고 folk_sheet.py가 한 장으로 묶는다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
W, H, AX, AY, PPU_ = 44, 46, 22, 37, 1.2
def arms(b, R, L=None):
    for s, p in (("R", R), ("L", L)):
        if not p: continue
        g = 1 if s == "L" else -1; (u, l) = p; b.aim(f"upperarm01.{s}", (g*u[0], u[1], u[2]), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (g*l[0], l[1], l[2]), f"wrist.{s}").grip(s)
def lean(b, a): [b.turn(n, x=a/3) for n in ("spine05", "spine03", "spine01")]
def stance(b, w=.22, f=.18):
    for s, g in (("L", 1), ("R", -1)): b.aim(f"upperleg01.{s}", (g*w, -f*g, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (g*w*.6, .1-f*g*.4, -1), f"foot.{s}")
def tool(p, d, kind):
    d = Vector(d).normalized(); e = p+d*6.2; limb([p-d*2.2, e], [.34, .32], "#7A5636", 3, 8, spl=False); q = d.orthogonal() if abs(d.x) > .9 else Vector((1, 0, 0)).cross(d).normalized()
    if kind == "hammer": limb([e-q*1.5, e+q*1.5], [1.0, 1.0], "#6B5A4A", 3, 10, spl=False)
    if kind == "axe": limb([e-q*.4, e+q*2.2], [.5, 1.3], "#C4CBD0", 3, 8, flat=.35, up=(1, 0, 0), spl=False)
    if kind == "pick": limb([e-q*2.8-d*.9, e, e+q*2.8-d*.9], [.18, .5, .18], "#AEB6BC", 12, 8)
    if kind == "hoe": limb([e, e+q*1.9], [.55, .9], "#A9B0B4", 3, 8, flat=.4, up=(1, 0, 0), spl=False)
def swing(b, i):
    stance(b)
    if i == 0: lean(b, -10); arms(b, ((.45, -.35, .85), (-.35, .25, 1)), ((.45, -.35, .85), (-.35, .25, 1))); return (0, .8, .6)
    if i == 1: lean(b, 8); arms(b, ((.35, -1, .15), (-.35, -.7, .6)), ((.35, -1, .15), (-.35, -.7, .6))); return (0, -.45, .9)
    lean(b, 34); arms(b, ((.3, -.75, -.65), (-.3, -.9, -.4)), ((.3, -.75, -.65), (-.3, -.9, -.4))); return (0, -.85, -.5)
def pose(b, act, i):
    """동작의 자세를 잡고, 몸을 만든 뒤 손에 물건을 쥐여 주는 함수를 돌려준다."""
    mid = lambda: (b.hand("R")[0]+b.hand("L")[0])/2
    if act == "walk": walk(b, (0, 1, -1)[i], stride=.55); return lambda: None
    if act == "carry":
        walk(b, (0, 1, -1)[i], "L", .5); arms(b, ((.5, -.2, .6), (-.2, .1, 1))); return lambda: blob(*(b.pos("shoulder01.R")+Vector((.4, .3, 2.6))), 2.4, "#B79A6A", (1.5, 1, .9), .12, 1.2, 2, 3)
    if act in ("hammer", "chop", "pick", "hoe"): d = swing(b, i); return lambda: tool(mid(), d, {"chop": "axe"}.get(act, act))
    if act == "cheer": stance(b); u = ((.7, -.2, .5), (.1, -.1, 1)) if i == 0 else ((.45, -.1, 1), (.15 if i == 1 else .6, 0, 1)); arms(b, u, u); return lambda: None
    if act == "talk": stance(b, .12, .1); arms(b, (((.25, 0, -1), (0, -.35, -1)), ((.35, -.6, -.6), (.5, -.9, .3)), ((.5, -.5, -.4), (.7, -.6, .6)))[i], (((.25, 0, -1), (0, -.35, -1)), ((.25, 0, -1), (0, -.4, -1)), ((.5, -.5, -.5), (.6, -.7, .3)))[i]); return lambda: None
    if act == "drink": stance(b, .15, .1); arms(b, (((.3, -.4, -.9), (-.1, -1, .2)), ((.4, -.7, .5), (.1, -.5, 1)), ((.45, -.7, -.1), (-.5, -.3, 1)))[i], ((.4, .1, -1), (-.5, -.6, -.5))); return lambda: lathe(*(b.hand("R")[0]+Vector((0, -.2, .1))), [(.55, 0), (.85, .7), (.8, 1.5)], "#C98A4E", 10)
    if act in ("guard", "salute"):
        stance(b, .14, .06); up = Vector((0, -.05, 1)); b.turn("head", z=(0, 32, -32)[i] if act == "guard" else 0); arms(b, ((.55, -.35, -.9), (.15, -.9, .25)) if act == "guard" or i == 0 else ((.5, -.45, .3 if i == 1 else .9), (.05, -.3, 1)), ((.35, -.1, -1), (-.1, -.9, -.2)))
        return lambda: spear_(b, up)
    if act == "drill":
        stance(b, .2, (.15, .5, .15)[i]); lean(b, (0, 14, 0)[i]); arms(b, (((.45, .55, -.5), (0, -1, .1)), ((.2, -.95, -.1), (0, -1, .05)), ((.5, -.2, .6), (0, -.6, .7)))[i], ((.3, -.55, -.8), (-.4, -.9, .3))); return lambda: spear_(b, Vector(((0, -1, .08), (0, -1, .02), (0, -.75, .65))[i]))
    if act == "bow":
        stance(b, .25, .1); arms(b, (((.4, -.5, -.8), (-.6, -.7, -.2)), ((.9, -.1, .25), (-.7, -.75, .1)), ((1, .25, .2), (-.3, -.6, .5)))[i], ((.15, -1, (-.45, .12, .12)[i]), (.05, -1, (-.3, .15, .15)[i])))
        def f():
            p = b.hand("L")[0]; r = b.hand("R")[0]; q = Vector((0, -.15, 1)); limb([p+q*4.4+Vector((0, 1.7, 0)), p+q*2, p+Vector((0, -.3, 0)), p-q*2, p-q*4.4+Vector((0, 1.7, 0))], [.3, .5, .55, .5, .3], "#B07A42", 16, 8); a, c = p+q*4.4+Vector((0, 1.7, 0)), p-q*4.4+Vector((0, 1.7, 0)); m = r if i == 1 else (a+c)/2; [limb([x, m], [.09, .09], "#EFE4C8", 3, 5, spl=False) for x in (a, c)]
            if i == 1: limb([r, p+(p-r).normalized()*2.6], [.26, .26], "#EFE4C8", 3, 5, spl=False)
        return f
def spear_(b, up): p = b.hand("R")[0]; up = up.normalized(); limb([p-up*6, p+up*9], [.3, .28], "#8A623C", 3, 8, spl=False); horn_([p+up*8.6, p+up*11.6], .7, "#DCE6EC")
def person(act, i, tunic_, L=3.8, hair=("#4C2F1C", "#6A452B"), sex="male", skin_="#BD8259", hem=None, belt_="#5A3B22", hat=None, old=False, long=False):
    b = Body(sex=sex, muscle=.6, bulk=1.05, weight=.5, prop=.6, height=.5); b.size("head", 1.42); after = pose(b, act, i); o = b.build(skin(skin_, MALE if sex == "male" else FEM, cav=.8)); m = skin(tunic_, cav=.7, var=.06, scale=2, rough=.85)
    tunic(b, m, L, belt_, hem, .2 if long else .16, not long); hc, u, bk, sd = head_axes(b); locks(b, list(hair), .7 if sex == "male" else 1.6, 12, r=.5)
    if sex == "female": ball(*(hc+bk*1.7+u*.3), .95, hair[1])
    if hat:
        with into(frame(hc+u*.75, u)): lathe(0, 0, 0, [(3.0, -.25), (3.05, -.05), (1.5, .4), (1.3, 1.3), (.02, 1.7)], hat, 20)
    if old: limb([hc-u*.9-bk*1.2, hc-u*2.4-bk*1.6], [.9, .3], hair[1], 6, 10)
    after(); return b
def soldier(act, i, cloth="#9C3B30"):
    b = hero_body(bulk=1.2, weight=.55, height=.55); b.size("head", 1.3); after = pose(b, act, i)
    if act == "walk": arms(b, ((.45, -.3, -1), (.2, -1, .15)))
    b.build(skin("#BD8259", MALE, cav=.8)); tunic(b, cloth, 3.6, None, None); b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder", "pelvis")) and abs(c[0]) < 2.2, .42, "#A5773F", .16, smooth=1, cuts=[(b.pos("neck01")+Vector((0, 0, -.2)), (0, -.1, 1))])
    hc, u, bk, sd = head_axes(b); limb([hc-u*1.1+bk*.3, hc-u*.2+bk*.15, hc+u*.7+bk*.1, hc+u*1.45+bk*.1], [1.4, 1.6, 1.5, .4], "#B08246", 16, 16); limb([hc-u*.9-bk*1.2, hc+u*.25-bk*1.5], [.5, .6], "#2A1B17", 6, 10, flat=.5, up=bk)
    if act != "bow": limb([hc-bk*1.3+u*1.35, hc-bk*.4+u*2.4, hc+bk*.9+u*2.3, hc+bk*1.9+u*.9, hc+bk*1.9-u*.8], [.5, .95, 1.0, .85, .4], "#A63A2E", 20, 10, flat=.6, up=sd)
    after()
    if act == "walk": spear_(b, Vector((0, -.06, 1)))
    if act in ("walk", "guard", "drill", "salute"):
        q = b.hand("L")[0]
        with into(frame(q+Vector((.3, -.5, .3)), (0, 0, 1))): aspis(2.9, "#7E3A2E", "#B08246", lambda r: ball(0, -1.0, 0, .8, "#C9A25A", (1, .4, 1)))
CAST = {
    "worker": (("walk", "carry", "hammer", "chop", "pick", "cheer", "drink"), lambda a, i: person(a, i, "#D0BC92", belt_="#6A3A22")),
    "mason": (("walk", "carry", "hammer", "cheer", "drink"), lambda a, i: person(a, i, "#87929A", hair=("#2E211A", "#463127"), skin_="#A8714C")),
    "farmer": (("walk", "carry", "hoe", "cheer"), lambda a, i: person(a, i, "#97A05C", hat="#CDAE68")),
    "lady": (("walk", "talk", "cheer"), lambda a, i: person(a, i, "#8593A2", 9.4, ("#3E2417", "#5C3825"), "female", "#C9946F", None, "#B08A4A", long=True)),
    "maid": (("walk", "talk", "cheer"), lambda a, i: person(a, i, "#C08B4E", 9.4, ("#5A3A20", "#7A5230"), "female", "#BD8762", None, "#7A3B2C", long=True)),
    "scholar": (("walk", "talk"), lambda a, i: person(a, i, "#D8CDB6", 9.4, ("#9C968E", "#C4BDB2"), "male", "#BE8B66", None, "#7A4E63", None, True, True)),
    "soldier": (("walk", "drill", "guard", "salute", "bow"), soldier),
}
if __name__ == "__main__":
    for n in shard([f"{k}-{a}_{d}{i}" for k in (argv() or CAST) for a in CAST[k][0] for d in "fb" for i in range(3)]):
        k, r = n.split("-"); a, d, i = r[:-3], r[-2], int(r[-1]); begin(PPU_); CAST[k][1](a, i); finish(f"folk/{n}", W, H, AX, AY, 0 if d == "f" else 180, PPU_, 24)
