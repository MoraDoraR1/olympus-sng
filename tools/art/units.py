"""지도 위를 걷는 작은 사람들(진군 병사, 시민, 고양이). blender -b --python units.py -- [종류 ...]
몬스터와 같은 인체·재질을 쓴다(자연스러운 비율, 살짝 뭉개진 질감).
종류마다 앞모습(f: 화면 왼쪽 아래로 걷기)·뒷모습(b: 오른쪽 위로 걷기) × 3동작(0 서기, 1·2 걸음). 좌우 반대 방향은 게임에서 뒤집어 쓴다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monsters import *
W, H, AX, AY, PPU_ = 48, 52, 22, 43, 1.95
def walk(b, k, arms="LR", stride=.42):
    for s, g in (("L", 1), ("R", -1)):
        f = stride*k*g; b.aim(f"upperleg01.{s}", (g*.05, -f, -1), f"lowerleg01.{s}").aim(f"lowerleg01.{s}", (g*.02, -f+(.5 if f < 0 else .06), -1), f"foot.{s}")
        if s in arms: b.aim(f"upperarm01.{s}", (g*.3, f*.9+.05, -1), f"lowerarm01.{s}").aim(f"lowerarm01.{s}", (g*.08, f*.7-.35, -1), f"wrist.{s}").grip(s, 40, 10)
def tunic(b, m, L, belt_="#6B4A2B", hem=None, flare=.14, sleeve=True):
    R = hips(b, 1.6, .2); b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder", "pelvis", "root")+(("upperarm01",) if sleeve else ())) and abs(c[0]) < 3.4, .2, m, .16, smooth=2, cuts=[(b.pos("neck01")+Vector((0, 0, -.1)), (0, -.1, 1)), (R[0]+Vector((0, 0, -.4)), (0, 0, -1))]); skirt(hips(b, 1.6, .4), L, m, hem, flare=flare, folds=8, amp=.1)
    if belt_: belt(R, belt_, .5, .32, None)
def hoplite(k):
    b = hero_body(bulk=1.3, weight=.55, height=.55); b.size("head", 1.16); walk(b, k, "", .4); b.aim("upperarm01.R", (-.6, -.3, -1), "lowerarm01.R").aim("lowerarm01.R", (-.3, -1, .15), "wrist.R").grip("R"); up = Vector((0, -.06, 1)); b.align("R", up); b.aim("upperarm01.L", (.6, -.35, -1), "lowerarm01.L").aim("lowerarm01.L", (-.1, -1, .25), "wrist.L").grip("L")
    b.build(skin("#BD8259", MALE, cav=1.1)); tunic(b, "#A5362F", 3.6, None, "gold"); b.shell(lambda c, d: d.startswith(("spine", "breast", "clavicle", "shoulder", "pelvis")) and abs(c[0]) < 2.2, .42, "bronze", .16, smooth=1, cuts=[(b.pos("neck01")+Vector((0, 0, -.3)), (0, -.1, 1)), (hips(b, 1.2)[0], (0, 0, -1))])
    for s in "LR": b.shell(lambda c, d, s=s: d.startswith("lowerleg") and d.endswith("."+s), .16, "bronze", .12, smooth=1)
    hc, u, bk, sd = head_axes(b); limb([hc-u*1.1+bk*.3, hc-u*.2+bk*.15, hc+u*.7+bk*.1, hc+u*1.45+bk*.1], [1.25, 1.42, 1.3, .3], "bronze", 20, 18); limb([hc-u*.9-bk*1.05, hc+u*.25-bk*1.3], [.42, .5], "#2A1B17", 6, 10, flat=.5, up=bk)
    limb([hc-bk*1.3+u*1.25, hc-bk*.4+u*2.2, hc+bk*.9+u*2.1, hc+bk*1.9+u*.9, hc+bk*1.9-u*.8], [.4, .8, .85, .75, .3], "#B8352C", 26, 10, flat=.55, up=sd)
    p, a = b.hand("R"); limb([p-up*8.5, p+up*10], [.24, .22], "woodL", 3, 8, spl=False); horn_([p+up*9.6, p+up*12.2], .55, "#DCE6EC"); q, _ = b.hand("L")
    with into(frame(q+Vector((.3, -.5, .3)), (0, 0, 1))): aspis(3.3, "#2F5F9E", "gold", lambda r: ball(0, -1.0, 0, .8, "gold", (1, .4, 1)))
def farmer(k):
    b = Body(muscle=.7, bulk=1.05, weight=.5, prop=.5, height=.5); b.size("head", 1.18); walk(b, k); b.build(skin("#B87C54", MALE, cav=1.1)); eyes(b); tunic(b, "#8A9A54", 3.8); hc, u, bk, sd = head_axes(b); locks(b, ["#4C2F1C", "#6A452B"], .6, 14, r=.4)
    with into(frame(hc+u*.75, u)): lathe(0, 0, 0, [(2.7, -.25), (2.75, -.05), (1.35, .3), (1.2, 1.1), (.7, 1.45), (.02, 1.5)], "#D6B462", 26); lathe(0, 0, 0, [(1.4, .3), (1.42, .6), (1.25, .65)], "#8A5A30", 26)
    p, a = b.hand("R"); limb([p+Vector((0, .3, .4)), p+Vector((0, 0, -.6))], [.6, .5], "#7C5632", 4, 10, spl=False); lathe(p.x, p.y, p.z-3.0, [(1.0, 0), (1.35, .9), (1.4, 1.9), (1.2, 1.9), (1.1, 1.5)], "#A9773F", 16); [ball(p.x+x, p.y+y, p.z-1.0, .55, "#C0563A" if x > 0 else "#D9B04A") for x, y in ((-.5, 0), (.5, .3), (0, -.6))]
def lady(k):
    b = Body(sex="female", muscle=.5, weight=.42, prop=.9, height=.5); b.size("head", 1.18); walk(b, k, "L", .13); b.aim("upperarm01.R", (-.75, -.15, .7), "lowerarm01.R").aim("lowerarm01.R", (.45, -.05, 1), "wrist.R").grip("R", 20); b.build(skin("#C9946F", FEM, cav=1.0)); eyes(b); m = skin("#6F8DC4", cav=.7, var=.06, scale=2, rough=.8); tunic(b, m, 9.4, "gold", "gold", .19, False); hc, u, bk, sd = head_axes(b); locks(b, ["#3E2417", "#5C3825"], .7, 18, 1.7, r=.42); ball(*(hc+bk*1.5+u*.2), .8, mat_fur("#5C3825"))
    lathe(hc.x, hc.y, hc.z+1.1, [(.45, 0), (.6, .2), (1.6, 1.4), (1.5, 2.2), (.7, 2.9), (.6, 3.4), (.95, 3.7)], "clay", 20); lathe(hc.x, hc.y, hc.z+1.1, [(1.62, 1.3), (1.64, 1.6), (1.58, 1.9)], "#3A2620", 20)
def noble(k):
    b = Body(muscle=.55, weight=.6, prop=.5, height=.5); b.size("head", 1.18); walk(b, k, "L", .13); b.aim("upperarm01.R", (-.6, -.3, -1), "lowerarm01.R").aim("lowerarm01.R", (-.35, -1, .1), "wrist.R").grip("R"); up = Vector((0, -.05, 1)); b.align("R", up); o = b.build(skin("#BE8B66", MALE, cav=1.1)); eyes(b); m = skin("#DDD3BE", cav=.8, var=.05, scale=2, rough=.85); tunic(b, m, 9.4, None, "#7A4390", .19); c = b.pos("spine02")
    limb([b.pos("shoulder01.L")+Vector((.6, .2, .9)), c+Vector((.6, -1.9, .4)), c+Vector((-1.2, -1.9, -2.2)), hips(b, 1.6)[0]+Vector((-2.6, 0, -.3))], [.75, .8, .8, .6], "#7A4390", 24, 10, flat=.4, up=(0, -1, .2)); gr = ["#9C968E", "#C4BDB2"]; locks(b, gr, .5, 18, r=.38); beard(b, gr, 1.5, 200)(o); p, a = b.hand("R"); limb([p-up*8, p+up*4.5], [.24, .26], "#6B4A2B", 3, 8, spl=False); ball(*(p+up*4.8), .5, "gold")
def cat(k):
    f = 30*k; o, J = beast(1.75, {"FrontShoulder_L": (f, 0, 0), "FrontShoulder_R": (-f, 0, 0), "BackLeg1_L": (-f, 0, 0), "BackLeg1_R": (f, 0, 0)}, m=skin("#3B343E", cav=.7, var=.12)); n = J["Neck1"][0]; h = n+Vector((0, -1.0, 1.0)); limb([n+Vector((0, .9, -.3)), n+Vector((0, -.4, .4)), h], [1.1, .95, .8], "#3B343E", 14, 12); ball(*h, 1.15, "#3B343E", (1, .95, .9)); [horn_([h+Vector((g*.65, .1, .5)), h+Vector((g*1.0, .1, 2.5))], .72, "#3B343E") for g in (-1, 1)]; [ball(*(h+Vector((g*.45, -.95, .15))), .26, glow("#E8C24A", .6)) for g in (-1, 1)]
    t = J["Tail1"][0]; limb([t, t+Vector((0, 1.6, .5)), t+Vector((.4*k, 2.4, 2.4)), t+Vector((.8*k, 2.2, 4.0))], [.45, .38, .34, .3], "#3B343E", 24, 10)
K = dict(hoplite=hoplite, farmer=farmer, lady=lady, noble=noble, cat=cat)
if __name__ == "__main__":
    for n in shard([f"{k}_{d}{i}" for k in (argv() or K) for d in "fb" for i in range(3)]):
        k, d, i = n[:-3], n[-2], int(n[-1]); begin(PPU_); K[k]((0, 1, -1)[i]); finish(f"units/{n}", W, H, AX, AY, 0 if d == "f" else 180, PPU_, 32)
