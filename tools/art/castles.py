"""정복 맵·침략용 성 4단계 × 진영색(blue=내 성, red=다른 도시, dark=NPC 성). blender -b --python castles.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
TEAM = dict(blue=("blue", "blueD", "#2F74B5"), red=("roof", "roofD", "#C9413A"), dark=("#6B4C8C", "#4E3569", "#7C4FA8"))
def tower(x, y, z, r, h, wall, roof, rh=1.0, fl=None): cyl(x, y, z, r, h, wall, r*.94); crenels_round(x, y, z+h-.06, r*1.02, wall, 8, .24, .26); (cone(x, y, z+h+.05, r*1.1, rh, roof, ribs=False), window(x, y-r*.96, z+h*.55, .2, .32)); (flag(x, y, z+h+rh, .8, fl, .55) if fl else None)
def c1(R, F):
    cyl(0, 0, 0, 2.5, .16, "dirt", 2.35, 40)
    for i in range(26):
        a = i*2*math.pi/26
        if abs(a-1.5*math.pi) > .3: x, y = 2.05*math.cos(a), 2.05*math.sin(a); cyl(x, y, .1, .2, .85, "wood"); cyl(x, y, .95, .2, .28, "woodL", .01)
    box(0, .35, .1, 1.7, 1.5, 1.1, "wood"); gable(0, .35, 1.2, 1.7, 1.5, 1.0, R, .22, "woodL"); door(0, -.42, .1, .5, .75)
    for x in (-.75, .75): cyl(x, -1.95, .1, .16, 1.5, "woodD"); flag(x, -1.95, 1.5, .7, F, .45)
def c2(R, F):
    cyl(0, 0, 0, 2.6, .16, "grassD", 2.5, 40); box(0, 0, .1, 3.4, 3.4, 1.0, "stone", .06); crenels_box(0, 0, 1.1, 3.4, 3.4, "stone", .32, .3, .6); box(0, .2, .1, 1.7, 1.7, 2.5, "stoneL", .05); crenels_box(0, .2, 2.6, 1.8, 1.8, "stoneL", .3, .3, .55); hip(0, .2, 2.65, 1.3, 1.3, .95, R, .1)
    window(-.4, -.68, 1.6); window(.4, -.68, 1.6); door(0, -1.74, .1, .7, .85, arch=True); [tower(sx*1.65, -1.65, 0, .42, 1.5, "stone", R, .8) for sx in (-1, 1)]; flag(0, .2, 3.5, .9, F, .6)
def c3(R, F):
    cyl(0, 0, 0, 2.95, .18, "grassD", 2.85, 44); box(0, 0, .1, 4.1, 4.1, 1.15, "stoneL", .06); crenels_box(0, 0, 1.25, 4.1, 4.1, "stoneL", .32, .3, .6); box(0, .5, .1, 2.3, 2.0, 2.4, "plaster", .05); gable(0, .5, 2.5, 2.3, 2.0, 1.15, R, .2)
    [tower(sx*2.0, sy*2.0, 0, .55, 2.0+(.5 if sy > 0 else 0), "stoneL", R, 1.05, F if sx*sy > 0 else None) for sy in (1, -1) for sx in (-1, 1)]; door(0, -2.1, .1, .85, .95, arch=True); [banner(sx*.95, -2.07, .3, .42, .8, F) for sx in (-1, 1)]; [window(x, -.52, 1.75, .26, .4) for x in (-.6, 0, .6)]
def c4(R, F):
    cyl(0, 0, 0, 3.15, .2, "marble2", 3.05, 48); box(0, 0, .15, 4.4, 4.4, 1.2, "marble", .06); crenels_box(0, 0, 1.35, 4.4, 4.4, "marble", .32, .3, .6); box(0, 0, 1.2, 4.44, 4.44, .1, "gold", .01); box(0, .4, .15, 2.7, 2.4, 1.9, "marble2", .05); box(0, .4, 2.05, 2.1, 1.9, 1.3, "marble", .04)
    [column(x, -.75, 2.05, 1.3, .13) for x in (-.8, -.27, .27, .8)]; gable(0, .2, 3.35, 2.2, 2.2, .95, R, .18, "marble", gold=True)
    [tower(sx*2.15, sy*2.15, 0, .62, 2.5+(.6 if sy > 0 else 0), "marble", R, 1.25, F) for sy in (1, -1) for sx in (-1, 1)]; door(0, -2.26, .15, .95, 1.05, "-y", "gold", arch=True); [banner(sx*1.05, -2.22, .35, .46, .85, F) for sx in (-1, 1)]; [brazier(sx*.75, -2.7, .1, .9) for sx in (-1, 1)]
if __name__ == "__main__":
    for n in shard(argv() or [f"{t}_{i}" for t in TEAM for i in range(1, 5)]):
        t, i = n.split("_"); reset(); R, RD, F = TEAM[t]; globals()[f"c{i}"](R, F); stage(80, 88, 40, 64, samples=20, ppu=PPU*.58); shot(f"castles/{n}")
