"""렌더 결과(SS배 크기)를 픽셀아트로 바꾼다: 축소 → 공용 팔레트 → 1px 외곽선 → 가장자리가 번지는 그림자.
건물·성벽·소품의 그림자는 여기서 넣지 않는다(시간대마다 달라지므로 light_sheet.py가 따로 굽는다).
python3 pixelize.py <그룹> <출력 폴더> [--colors N] [--no-shadow] [--no-outline]   (그룹 = out/ 아래 폴더 이름)
팔레트는 palettes/<이름>.json 으로 고정해 두고 재사용한다(--palette 이름, --rebuild 로 다시 뽑음)."""
import sys, os, json, argparse, numpy as np
from PIL import Image
from pathlib import Path
HERE = Path(__file__).parent; OUT = Path(os.environ.get("ART_OUT", HERE/"out")); SS = 4
INK = (54, 36, 34); SHADOW = (24, 22, 32); SHADE = 118

def to_lab(c):
    c = np.asarray(c, float)/255; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
    l = np.cbrt(c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]]))
    return l @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])
def grade(rgb, sat=1.16, con=1.08):
    g = rgb.mean(-1, keepdims=True); t = np.clip((118-g)/118, 0, 1); u = np.clip((g-168)/87, 0, 1); rgb = rgb*(1+t*np.array([-.10, -.13, .13]))*(1+u*np.array([.03, .005, -.06]))  # 그늘은 보랏빛, 밝은 곳은 따뜻하게
    g = rgb.mean(-1, keepdims=True); return np.clip(((g+(rgb-g)*sat)-128)*con+128, 0, 255)
def edges(f, rgb, body):
    """깊이·면 방향으로 안쪽 윤곽선(뒤쪽 면을 어둡게)과 윗모서리 하이라이트를 넣는다."""
    zf, nf = f.with_name(f.stem+".z.png"), f.with_name(f.stem+".n.png")
    if not zf.exists(): return rgb
    z = np.asarray(Image.open(zf)).astype(float); z = (z if z.ndim == 2 else z[..., 0]); z = z/(65535 if z.max() > 255 else 255)*40; h, w = body.shape
    n = np.asarray(Image.open(nf).convert("RGB")).astype(float)/127.5-1; c = SS//2; z = np.where(body, np.median(z.reshape(h, SS, w, SS).transpose(0, 2, 1, 3).reshape(h, w, -1), -1), 99); n = n[c::SS, c::SS]
    dark = np.zeros((h, w)); lit = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):  # q = 이웃
        zq = np.roll(z, (dy, dx), (0, 1)); nq = np.roll(n, (dy, dx), (0, 1)); bq = np.roll(body, (dy, dx), (0, 1)) & body; dd = z-zq  # >0 이면 이웃이 더 앞
        dark = np.maximum(dark, np.where(bq, np.clip((dd-.38)/.5, 0, 1), 0)); lit |= bq & (abs(dd) < .22) & ((n*nq).sum(-1) < .72) & (n[..., 2] > nq[..., 2]+.25)
    k = dark[..., None]; rgb = rgb*(1-k*np.array([.42, .46, .36])); lit = lit & (dark < .1); return np.where(lit[..., None], np.minimum(255, rgb*1.13+12), rgb)
def blur(a, s):
    r = int(3*s)+1; k = np.exp(-np.arange(-r, r+1)**2/(2*s*s)); k /= k.sum()
    for ax in (0, 1): a = sum(w*np.roll(a, i-r, ax) for i, w in enumerate(k))
    return a
SOFT = False  # 건물: 안쪽 윤곽선·모서리 하이라이트·선명화를 빼고 살짝 번지게 해 질감이 뭉개지도록 한다
def shrink(f, sharp=.3):
    a = np.asarray(Image.open(f).convert("RGBA")).astype(float)
    if SOFT:
        q = a.copy(); q[..., :3] *= q[..., 3:]/255; q = blur(q, SOFT); a[..., :3] = q[..., :3]*255/np.maximum(q[..., 3:], 1e-3); sharp = 0
    h, w = a.shape[0]//SS, a.shape[1]//SS; a = a.reshape(h, SS, w, SS, 4); al = a[..., 3:]/255
    s = al.sum((1, 3)); rgb = (a[..., :3]*al).sum((1, 3))/np.maximum(s, 1e-6); cov = s[..., 0]/(SS*SS); body = cov > .5
    if sharp:  # 본체 안에서만 살짝 선명하게
        m = body[..., None].astype(float); num = np.zeros_like(rgb); den = np.zeros_like(m)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): num += np.roll(rgb*m, (dy, dx), (0, 1)); den += np.roll(m, (dy, dx), (0, 1))
        rgb = np.where(den > 0, rgb+sharp*(rgb-num/np.maximum(den, 1)), rgb)
    return grade(np.clip(rgb if SOFT else edges(Path(f), rgb, body), 0, 255), *((1.04, 1.06) if SOFT else ())), body
def build_palette(samples, k, seed=1):
    r = np.random.default_rng(seed); x = np.concatenate(samples); x = x[r.choice(len(x), min(len(x), 60000), replace=False)]; lab = to_lab(x)*np.array([1, 1.5, 1.5])
    c = lab[r.choice(len(lab), k, replace=False)]
    for _ in range(24):
        d = ((lab[:, None]-c[None])**2).sum(-1).argmin(1)
        for i in range(k): m = d == i; c[i] = lab[m].mean(0) if m.any() else lab[r.integers(len(lab))]
    d = ((lab[:, None]-c[None])**2).sum(-1).argmin(1); return np.array([x[d == i].mean(0) if (d == i).any() else x[0] for i in range(k)]).round().astype(int)
def quant(rgb, pal):
    L = to_lab(pal)*np.array([1, 1.5, 1.5]); X = to_lab(rgb.reshape(-1, 3))*np.array([1, 1.5, 1.5]); out = np.empty(len(X), int)
    for i in range(0, len(X), 20000): out[i:i+20000] = ((X[i:i+20000, None]-L[None])**2).sum(-1).argmin(1)
    return pal[out].reshape(rgb.shape)
def finish(rgb, body, pal, shadow=None, outline=True, sides=True):
    h, w = body.shape; o = np.zeros((h, w, 4), np.uint8)
    if shadow is not None: q = blur(np.dstack([np.where(body, 1, shadow), np.ones_like(shadow)]), .8)[..., 0]; q = np.clip((q-.06)*1.1, 0, 1)*SHADE; m = ~body & (q > 3); o[m, :3] = SHADOW; o[m, 3] = q[m]
    o[body, :3] = quant(rgb, pal)[body]; o[body, 3] = 255
    if outline:
        n = np.zeros_like(body); n[1:] |= body[:-1]; n[:-1] |= body[1:]
        if sides: n[:, 1:] |= body[:, :-1]; n[:, :-1] |= body[:, 1:]
        o[n & ~body] = (*INK, 255)
    return Image.fromarray(o)
def ground_in(im, seed, line, tuft=.28):
    """건물 밑단을 땅에 앉힌다: 먹선 대신 제 색을 어둡게 한 선, 그 아래 번지는 접지 그림자, 밑동을 덮는 풀과 흙.
    line(x): 그 열에서 '땅에 닿은 밑단'으로 볼 가장 높은 y. 이보다 위에서 끝나는 것(깃발·처마)은 건드리지 않는다."""
    a = np.array(im); r = np.random.default_rng(seed); h, w = a.shape[:2]; ink = (a[..., 3] == 255) & (a[..., :3] == INK).all(-1); body = (a[..., 3] == 255) & ~ink; o = a.copy()
    for x in range(1, w-1):
        ys = np.nonzero(body[:, x])[0]
        if not len(ys) or ys[-1] < line(x): continue
        y = ys[-1]; c = a[y, x, :3].astype(float); o[y+1:, x][ink[y+1:, x]] = 0; g = r.random()
        for j, al in enumerate((205, 128, 74, 34)):  # 접지 그림자: 아래로 갈수록 옅다
            if y+1+j < h and (j < 2 or g > .25*j-.3): o[y+1+j, x] = (*(np.array([34, 27, 20])*.8+c*.2*(j == 0)).astype(int), max(al, int(o[y+1+j, x, 3])))
        if g > 1-tuft:  # 밑동을 덮는 풀포기·흙
            k = np.array([(74, 76, 44), (88, 84, 50), (104, 88, 60), (62, 66, 40)][r.integers(4)])*r.uniform(.85, 1.15)
            for j in range(r.integers(1, 4)): o[y+1-j, x] = (*np.clip(k*(.8+.16*j), 0, 255).astype(int), 255)
    for y in range(1, h-1):  # 옆선이 땅에 닿는 곳도 먹선을 누그러뜨린다
        for x in range(1, w-1):
            if ink[y, x] and o[y, x, 3] == 255 and y >= line(x)-4: q = a[y, x-1] if body[y, x-1] else a[y, x+1]; o[y, x, :3] = (q[:3]*.5).astype(int) if q[3] == 255 else o[y, x, :3]
    return Image.fromarray(o)
def load_palette(name): return np.array([[int(h[i:i+2], 16) for i in (1, 3, 5)] for h in json.loads((HERE/f"palettes/{name}.json").read_text())])
def save_palette(name, pal): p = HERE/f"palettes/{name}.json"; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(sorted("#%02X%02X%02X" % tuple(c) for c in pal)))
def save_png(im, dst):
    dst.parent.mkdir(parents=True, exist_ok=True); im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(dst, optimize=True) if False else im.save(dst, optimize=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("group"); a.add_argument("dst"); a.add_argument("--palette", default="world"); a.add_argument("--seat", action="store_true", help="건물 밑단을 땅에 앉힌다"); a.add_argument("--colors", type=int, default=72); a.add_argument("--rebuild", action="store_true"); a.add_argument("--no-shadow", action="store_true"); a.add_argument("--no-outline", action="store_true"); a.add_argument("--only", default=""); a.add_argument("--soft", type=float, default=0)
    a = a.parse_args(); SOFT = a.soft
    if a.group == "PALETTE":  # python3 pixelize.py PALETTE <이름> --colors N : 여러 그룹을 합쳐 공용 팔레트를 새로 뽑는다
        S = []
        for g, k in {"world": (("buildings", 9000), ("decor", 2500), ("walls", 1500), ("monsters", 9000), ("castles", 1500))}[a.dst]:
            for f in sorted((OUT/g).glob("*.png")):
                if f.stem.count(".") == 0: rgb, body = shrink(f); x = rgb[body]; S.append(x[np.random.default_rng(1).choice(len(x), min(len(x), max(200, k//8)), replace=False)])
        save_palette(a.dst, build_palette(S, a.colors)); sys.exit()
    fs = sorted(p for p in (OUT/a.group).glob("*.png") if p.stem.count(".") == 0 and (not a.only or p.stem in a.only.split(","))); data = {f: shrink(f) for f in fs}
    own = a.palette == "own"  # 스프라이트마다 자기 색 40개(몬스터: 살짝 뭉개진 자연스러운 색을 살린다)
    if not own and (a.rebuild or not (HERE/f"palettes/{a.palette}.json").exists()): save_palette(a.palette, build_palette([d[0][d[1]] for d in data.values()], a.colors))
    pal = None if own else load_palette(a.palette); tot = 0; lock = json.loads((HERE/"picked/offsets.json").read_text()) if own else {}
    for f, (rgb, body) in data.items():
        sh = f.with_name(f.stem+".sh.png"); s = np.asarray(Image.open(sh).convert("RGBA"))[..., 3]/255 if sh.exists() and not a.no_shadow else None
        dst = Path(a.dst)/f.name; im = finish(rgb, body, build_palette([rgb[body]], 40) if own else pal, s, not a.no_outline)
        if f.stem in lock:  # 사용자가 고른 그림은 픽셀 그대로 쓴다(그림자만 부드러운 것으로 바꾼다)
            k = np.array(Image.open(HERE/f"picked/{f.name}").convert("RGBA")); x, y = lock[f.stem]; k[k[..., 3] < 250] = 0; g = np.array(finish(rgb, body, pal if pal is not None else build_palette([rgb[body]], 40), s, not a.no_outline)); g[g[..., 3] == 255] = 0; im = Image.fromarray(g); im.alpha_composite(Image.fromarray(k), (x, y))
        if a.seat: cx, cy, r = (112, 152, 44) if f.stem.startswith("castle") else (72, 106, 24); im = ground_in(im, sum(map(ord, f.stem)), lambda x: cy+r-abs(x-cx)/2-14)
        save_png(im, dst); tot += dst.stat().st_size
    print(len(fs), "files", tot//1024, "KB")
