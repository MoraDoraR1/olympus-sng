"""지도 위를 걷는 작은 사람들(진군 병사, 시민, 고양이). blender -b --python units.py -- [종류 ...]
종류마다 앞모습(f: 화면 왼쪽 아래로 걷기)·뒷모습(b: 오른쪽 위로 걷기) × 3동작(0 서기, 1·2 걸음). 좌우 반대 방향은 게임에서 뒤집어 쓴다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
SKIN = "#E9B98C"
def person(step, top, hair, legs="#C98F62", long=False, skin=SKIN):
    for s in (-1, 1): a = .3*step*s; tube((s*.13, 0, .42), (s*.13, -a, .04), .085, legs); ball(s*.13, -a-.03, .05, .095, "woodD")
    if long: cyl(0, 0, .06, .3, .72, top, .16)
    else: cyl(0, 0, .3, .27, .5, top, .19)
    ball(0, 0, .8, .19, top); ball(0, 0, 1.08, .26, skin); ball(0, .06, 1.16, .27, hair, (1, 1, .85)); [ball(s*.1, -.235, 1.07, .035, "black") for s in (-1, 1)]
def arm(s, step, top, skin=SKIN, up=0): a = -.22*step*s; tube((s*.24, 0, .8), (s*.32, a-up*.3, .52+up*.3), .075, top); ball(s*.33, a-up*.32, .48+up*.32, .075, skin)
def hoplite(k):
    person(k, "#B8403A", "bronze"); lathe(0, 0, .98, [(.29, 0), (.29, .16), (.2, .3), (.01, .36)], "#E8A93E", 20); [ball(0, -.2+.09*i, 1.38+.05*math.sin(i*.6), .09, "red", (.7, 1, 1.3)) for i in range(6)]
    arm(1, k, "#B8403A"); tube((.36, -.1, .05), (.36, -.1, 1.75), .03, "woodL"); cyl(.36, -.1, 1.72, .06, .2, "#DCE6EC", .01); shield(-.3, -.26, .66, .3, "#2F6FC0")
def farmer(k): person(k, "#8FA858", "#7A4B2A"); arm(1, k, "#8FA858"); arm(-1, k, "#8FA858"); cyl(0, 0, 1.24, .42, .05, "thatch"); cyl(0, 0, 1.27, .24, .16, "thatch", .16)
def lady(k): person(k, "#7F9BD8", "#5A3423", long=True); arm(1, k, "#7F9BD8"); arm(-1, k, "#7F9BD8"); ball(0, .22, 1.1, .16, "#5A3423"); amphora(0, 0, 1.36, .72)
def noble(k): person(k, "#F1E9DA", "#C9C2B8", long=True); arm(1, k, "#F1E9DA"); tube((-.24, -.12, .9), (.22, -.2, .4), .08, "#8E4FA8"); tube((.36, -.12, .05), (.36, -.12, 1.0), .03, "woodD"); ball(0, -.19, .97, .13, "#E4DED2")
def cat(k):
    m = "#38323F"; o = ball(0, .1, .3, .2, m, (.85, 1.5, .85)); ball(0, -.26, .44, .19, m); [cone(s*.1, -.24, .56, .08, .16, m, 8, False) for s in (-1, 1)]; [ball(s*.08, -.43, .46, .035, "#F4C93E") for s in (-1, 1)]
    [tube((s*.1, y, .24), (s*.1, y+.14*k*s*t, .02), .05, m) for s in (-1, 1) for y, t in ((-.1, 1), (.32, -1))]; tube((0, .38, .36), (.06*k, .62, .72), .045, m)
K = dict(hoplite=hoplite, farmer=farmer, lady=lady, noble=noble, cat=cat)
if __name__ == "__main__":
    for n in shard([f"{k}_{d}{i}" for k in (argv() or K) for d in "fb" for i in range(3)]):
        k, d, i = n[:-3], n[-2], int(n[-1]); reset(); g = group(0, 0, 0, math.pi if d == "b" else 0)
        with into(g): K[k]((0, 1, -1)[i])
        stage(28, 34, 14, 27, samples=24); shot(f"units/{n}")
