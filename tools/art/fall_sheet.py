"""쓰러지는 동작(fall.py)을 괴물마다 한 줄짜리 띠로 묶는다. python3 fall_sheet.py <저장소 폴더> [이름 ...]
assets/monsters/fall/<이름>.webp, assets/folk/soldier_fall.webp, 칸 크기·발 위치 표 data/falls.js"""
import sys, re, json, numpy as np
from pathlib import Path
from PIL import Image
from pixelize import shrink, finish, build_palette, OUT
ROOT = Path(sys.argv[1]); N = 7; ANCHOR = {84: (42, 44), 300: (164, 142), 344: (208, 142), 368: (196, 194)}
def strip(names, dst, colors, sharp):
    """names: 줄마다 렌더 이름. 모든 칸을 같은 크기로 잘라 붙이고 [칸 폭, 칸 높이, 발 x, 발 y]를 돌려준다."""
    F = [[OUT/f"fall/{n}-{i}.png" for i in range(N)] for n in names]; D = [[shrink(f, sharp) for f in r] for r in F]
    pal = build_palette([rgb[b] for r in D for rgb, b in r], colors); I = []
    for r, d in zip(F, D):
        for f, (rgb, body) in zip(r, d): I.append(finish(rgb, body, pal, np.asarray(Image.open(f.with_suffix(".sh.png")).convert("RGBA"))[..., 3]/255))
    B = [i.getbbox() for i in I]; x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B); W = I[0].width; ax, ay = ANCHOR[W]
    if x0 <= 0 or y0 <= 0 or x1 >= W or y1 >= I[0].height: print("잘림", dst.name, (x0, y0, x1, y1), I[0].size)
    w, h = x1-x0, y1-y0; im = Image.new("RGBA", (w*N, h*len(names))); [im.paste(i.crop((x0, y0, x1, y1)), (k % N*w, k//N*h)) for k, i in enumerate(I)]
    dst.parent.mkdir(parents=True, exist_ok=True); im.save(dst, lossless=True, method=6, exact=False); return [w, h, ax-x0, ay-y0]
if __name__ == "__main__":
    js = ROOT/"data/falls.js"; T = json.loads(re.search(r"\{.*\}", js.read_text(), re.S)[0]) if js.exists() else {}
    for k in sys.argv[2:] or sorted({p.stem.rsplit("-", 1)[0] for p in (OUT/"fall").glob("*-6.png") if not p.stem.startswith("soldier")})+["soldier"]:
        T[k] = strip(["soldier_af", "soldier_ab", "soldier_bf", "soldier_bb"], ROOT/"assets/folk/soldier_fall.webp", 28, .45) if k == "soldier" else strip([k], ROOT/f"assets/monsters/fall/{k}.webp", 40, .3)
    js.write_text("// 쓰러지는 동작 그림의 칸 크기와 발 위치 [폭, 높이, 발 x, 발 y] — tools/art/fall_sheet.py가 만든다\nwindow.FALLS = {"+", ".join(f'"{k}": {json.dumps(v)}' for k, v in sorted(T.items()))+"};\n")
    print(sum(p.stat().st_size for p in (ROOT/"assets/monsters/fall").glob("*.webp"))//1024, "KB")
