"""렌더 결과(SS배 크기)를 픽셀아트로 바꾼다: 축소 → 공용 팔레트 → 1px 외곽선 → 단색 그림자.
python3 pixelize.py <그룹> <출력 폴더> [--colors N] [--no-shadow] [--no-outline]   (그룹 = out/ 아래 폴더 이름)
팔레트는 palettes/<이름>.json 으로 고정해 두고 재사용한다(--palette 이름, --rebuild 로 다시 뽑음)."""
import sys, os, json, argparse, numpy as np
from PIL import Image
from pathlib import Path
HERE = Path(__file__).parent; OUT = Path(os.environ.get("ART_OUT", HERE/"out")); SS = 4
INK = (54, 36, 34); SHADOW = (34, 44, 40, 92)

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
def shrink(f, sharp=.3):
    a = np.asarray(Image.open(f).convert("RGBA")).astype(float); h, w = a.shape[0]//SS, a.shape[1]//SS; a = a.reshape(h, SS, w, SS, 4); al = a[..., 3:]/255
    s = al.sum((1, 3)); rgb = (a[..., :3]*al).sum((1, 3))/np.maximum(s, 1e-6); cov = s[..., 0]/(SS*SS); body = cov > .5
    if sharp:  # 본체 안에서만 살짝 선명하게
        m = body[..., None].astype(float); num = np.zeros_like(rgb); den = np.zeros_like(m)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): num += np.roll(rgb*m, (dy, dx), (0, 1)); den += np.roll(m, (dy, dx), (0, 1))
        rgb = np.where(den > 0, rgb+sharp*(rgb-num/np.maximum(den, 1)), rgb)
    return grade(np.clip(edges(Path(f), rgb, body), 0, 255)), body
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
    if shadow is not None: o[(shadow > .28) & ~body] = SHADOW
    o[body, :3] = quant(rgb, pal)[body]; o[body, 3] = 255
    if outline:
        n = np.zeros_like(body); n[1:] |= body[:-1]; n[:-1] |= body[1:]
        if sides: n[:, 1:] |= body[:, :-1]; n[:, :-1] |= body[:, 1:]
        o[n & ~body] = (*INK, 255)
    return Image.fromarray(o)
def load_palette(name): return np.array([[int(h[i:i+2], 16) for i in (1, 3, 5)] for h in json.loads((HERE/f"palettes/{name}.json").read_text())])
def save_palette(name, pal): p = HERE/f"palettes/{name}.json"; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(sorted("#%02X%02X%02X" % tuple(c) for c in pal)))
def save_png(im, dst):
    dst.parent.mkdir(parents=True, exist_ok=True); im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(dst, optimize=True) if False else im.save(dst, optimize=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("group"); a.add_argument("dst"); a.add_argument("--palette", default="world"); a.add_argument("--colors", type=int, default=72); a.add_argument("--rebuild", action="store_true"); a.add_argument("--no-shadow", action="store_true"); a.add_argument("--no-outline", action="store_true"); a.add_argument("--only", default="")
    a = a.parse_args()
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
        if f.stem in lock: im.paste(Image.open(HERE/f"picked/{f.name}"), tuple(lock[f.stem]))  # 사용자가 고른 그림은 픽셀 그대로 쓴다
        save_png(im, dst); tot += dst.stat().st_size
    print(len(fs), "files", tot//1024, "KB")
