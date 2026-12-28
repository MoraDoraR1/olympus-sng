"""작은 사람들 렌더를 인물별 한 장(열 4 = 동작 순서, 행 = 동작 × 앞/뒤)으로 묶고 행 번호 표를 돌려준다. python3 folk_sheet.py <assets 폴더>"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image
from pixelize import shrink, finish, build_palette, OUT
import re
SEQ = {"walk": (0, 1, 0, 2), "carry": (0, 1, 0, 2), "hammer": (0, 1, 2, 2), "chop": (0, 1, 2, 2), "pick": (0, 1, 2, 2), "hoe": (0, 1, 2, 2), "drill": (0, 1, 1, 2), "bow": (0, 1, 1, 2), "guard": (0, 1, 0, 2), "salute": (0, 1, 2, 2), "talk": (0, 1, 2, 1), "drink": (0, 1, 2, 0), "cheer": (0, 1, 2, 1)}
def sheets(dst):
    dst = Path(dst); dst.mkdir(parents=True, exist_ok=True); fs = {}; rows = {}
    for f in sorted((OUT/"folk").glob("*.png")):
        m = re.fullmatch(r"(\w+)-(\w+)_([fb])(\d)", f.stem)
        if m: fs.setdefault(m[1], {}).setdefault(m[2], {})[m[3]+m[4]] = f
    for k, acts in fs.items():
        acts = {a: v for a, v in acts.items() if len(v) == 6}; order = sorted(acts, key=lambda a: list(SEQ).index(a)); d = {a: {q: shrink(f, .45) for q, f in v.items()} for a, v in acts.items()}
        pal = build_palette([rgb[b] for v in d.values() for rgb, b in v.values()], 28); h, w = next(iter(d[order[0]].values()))[1].shape; im = Image.new("RGBA", (w*4, h*2*len(order))); rows[k] = {a: i*2 for i, a in enumerate(order)}
        for i, a in enumerate(order):
            for j, q in enumerate("fb"):
                for c, n in enumerate(SEQ[a]): rgb, body = d[a][q+str(n)]; sh = np.asarray(Image.open(acts[a][q+str(n)].with_suffix(".sh.png")).convert("RGBA"))[..., 3]/255; im.paste(finish(rgb, body, pal, sh), (c*w, (i*2+j)*h))
        im.save(dst/f"{k}.png", optimize=True)
    return rows
def units(src, dst):  # 전투 창에 서는 병사: 열 4 = 걸음, 행 2 = 앞/뒤
    for k in sorted({p.stem[:-3] for p in src.glob("*.png")}):
        im = Image.new("RGBA", (48*4, 52*2)); [im.paste(Image.open(src/f"{k}_{d}{f}.png"), (c*48, r*52)) for r, d in enumerate("fb") for c, f in enumerate((0, 1, 0, 2))]; im.save(dst/f"{k}.png", optimize=True)
if __name__ == "__main__":
    print(json.dumps(sheets(Path(sys.argv[1])/"folk")))
    if len(sys.argv) > 2: units(Path(sys.argv[2]), Path(sys.argv[1])/"units")
