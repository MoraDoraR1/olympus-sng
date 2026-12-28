"""light.py 렌더를 게임이 얹는 빛 그림으로 굽는다: 그림자(_s0 새벽, _s1 낮, _s2 저녁), 저녁 측면광(_e), 밤 불빛(_g).
python3 light_sheet.py <assets 폴더> [buildings|ground|walls ...]  → assets/light/*.webp, data/citylight.js(그림 상자 좌표). city.py가 만든 place.json이 필요하다."""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
import pixelize, city
from pixelize import shrink, finish, build_palette, ground_in, OUT
LI = OUT/"li"; PAD = 200; S = 2  # 그림자는 절반 해상도
INK = ((26, 26, 50), (20, 18, 32), (44, 22, 58))  # 그림자 색: 새벽은 푸르게, 저녁은 보랏빛으로(따뜻한 빛과 맞선다)
W, H = city.W, city.H
_sh, _gl = {}, {}
def size(nm): w, h = Image.open(OUT/f"{nm}.png").size; w, h = w//4, h//4; return w, h, *((112, 152) if "castle" in nm else (72, 106) if nm[:2] == "b2" else (w//2, round(h*.72)))
def shade(nm, i):
    """그림자 농도(0~1)와 원점 위치. 멀어질수록 옅어지게 하고 먼지 같은 잔값은 지운다."""
    if (nm, i) not in _sh: _, _, ax, ay = size(nm); a = np.asarray(Image.open(LI/f"{nm}.s{i}.png").convert("RGBA")).astype(np.float32)[..., 3]/255; h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w]; a = a*np.clip((np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy))-6)/22, 0, 1); _sh[nm, i] = np.clip((a-.05)/.78, 0, 1), (ax+PAD)/S, (ay+PAD//2)/S
    return _sh[nm, i]
def glow(nm):
    if nm not in _gl:
        f = LI/f"{nm}.g.png"
        if not f.exists(): _gl[nm] = None
        else: _, _, ax, ay = size(nm); a = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32); a = a[..., :3]*(a[..., 3:]/255); _gl[nm] = (a, ax+PAD, ay+PAD//2)
    return _gl[nm]
def shade_img(a, i): o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = INK[i]; o[..., 3] = np.clip(a, 0, 1)*255; return Image.fromarray(o)
def glow_img(a):
    """불빛은 '더하는 빛'이라 가장 밝은 채널을 투명도로 바꾼다."""
    a = np.clip(a*1.25, 0, 255); m = a.max(-1); m = np.where(m < 5, 0, m); o = np.zeros((*m.shape, 4), np.uint8); o[..., :3] = np.clip(a*255/np.maximum(m, 1)[..., None], 0, 255); o[..., 3] = m; return Image.fromarray(o)
def crop(im, ax, ay, k):
    """빈 둘레를 잘라내고 (원점 기준 x, y, 너비, 높이)를 게임 px로 돌려준다."""
    b = im.getchannel("A").point(lambda v: 255 if v > 4 else 0).getbbox()
    if not b: return None, None
    return im.crop(b), [round((b[0]-ax)*k), round((b[1]-ay)*k), (b[2]-b[0])*k, (b[3]-b[1])*k]
def save(im, dst, name, **k): im.save(dst/f"{name}.webp", method=6, **({"quality": 72, "alpha_quality": 78} | k))
def scene(items, i):
    """배치 목록 전체의 그림자를 한 장으로. 겹쳐도 두 번 어두워지지 않게 가장 짙은 값을 쓴다."""
    o = np.zeros((H//S, W//S), np.float32)
    for nm, x, y in items:
        a, ax, ay = shade(nm, i); sx, sy = city.px(x, y); x0, y0 = round(sx/S-ax), round(sy/S-ay); h, w = a.shape; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W//S, x0+w), min(H//S, y0+h)
        if a1 > a0 and b1 > b0: q = o[b0:b1, a0:a1]; np.maximum(q, a[b0-y0:b1-y0, a0-x0:a1-x0], out=q)
    return o
def lights(items):
    o = np.zeros((H, W, 3), np.float32)
    for nm, x, y in items:
        g = glow(nm)
        if not g: continue
        a, ax, ay = g; sx, sy = city.px(x, y); x0, y0 = round(sx-ax), round(sy-ay); h, w = a.shape[:2]; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
        if a1 > a0 and b1 > b0: o[b0:b1, a0:a1] += a[b0-y0:b1-y0, a0-x0:a1-x0]
    return o
def buildings(dst):
    pixelize.SOFT = 1.6; T = {}
    for f in sorted((LI/"b2").glob("*.e.png")):
        n = f.name[:-6]; nm = "b2/"+n; w, h, ax, ay = size(nm); T[n] = m = {"s": []}
        for i in range(3): a, sx, sy = shade(nm, i); im, box = crop(shade_img(a, i), sx, sy, S); save(im, dst, f"{n}_s{i}"); m["s"].append(box)
        rgb, body = shrink(f); im = finish(rgb, body, build_palette([rgb[body]], 40)); r = 44 if n[:6] == "castle" else 24; save(ground_in(im, sum(map(ord, n)), lambda x: ay+r-abs(x-ax)/2-14), dst, n+"_e", lossless=True)
        g = glow(nm)
        if g: im, box = crop(glow_img(g[0]), g[1], g[2], 1); save(im, dst, n+"_g"); m["g"] = box
    fires = json.loads((LI/"fires.json").read_text())
    for n, m in T.items(): m.update({"f": fires[n]} if n in fires else {})
    return T
def ground(dst):
    P = json.loads((OUT/"place.json").read_text())["ground"]; items = [(p, x, y) for _, p, x, y, _ in P]; props = [("d2/"+n, x, y) for n, x, y in city.PROPS]+[("d2/lamp", *p) for p in city.LAMPS]; pixelize.SOFT = 1.3
    body = np.asarray(city.Layer(P).bake().getchannel("A").resize((W//S, H//S), Image.BOX)).astype(np.float32)/255
    for i in range(3): save(shade_img(scene(items+props, i)*(1-.72*body), i), dst, f"ground_s{i}")
    save(city.Layer(P).bake(".e"), dst, "trees_e", quality=82, alpha_quality=100); save(glow_img(lights(props+[f for f in items if "campfire" in f[0]])), dst, "ground_g")
def walls(dst):
    P = json.loads((OUT/"place.json").read_text()); pixelize.SOFT = 1.3; lit = []
    for t in range(4):
        B, F = P[f"{t}_back"], P[f"{t}_front"]; items = [(p, x, y) for _, p, x, y, _ in B+F]
        for i in range(3): save(shade_img(scene(items, i), i), dst, f"wall_{t}_s{i}")
        for k, l in (("back", B), ("front", F)): save(city.Layer(l).bake(".e"), dst, f"wall_{t}_{k}_e", quality=84, alpha_quality=100)
        g = lights(items); lit.append(int(g.max() > 8)); save(glow_img(g), dst, f"wall_{t}_g") if lit[-1] else None
    return lit
if __name__ == "__main__":
    A = Path(sys.argv[1]); dst = A/"light"; dst.mkdir(exist_ok=True); js = city.ROOT/"data/citylight.js"; T = json.loads(js.read_text().split("=", 1)[1].rstrip(";\n ")) if js.exists() else {}
    for w in sys.argv[2:] or ["buildings", "ground", "walls"]:
        if w == "buildings": T.update(buildings(dst))
        elif w == "ground": ground(dst)
        else: T["gate"] = walls(dst)
        if w != "ground": js.write_text("// tools/art/light_sheet.py가 만든다. 직접 고치지 말 것(그림자·불빛 그림의 자리: 원점 기준 x, y, 너비, 높이).\nwindow.CITY_LIGHT = "+json.dumps(T, separators=(",", ":"))+";\n")
    print(sum(p.stat().st_size for p in dst.glob("*"))//1024, "KB")
