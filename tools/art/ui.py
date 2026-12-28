"""UI 틀과 시트를 만든다: 9분할 패널·버튼·명패, 미앤더 띠, 아이콘 시트(+icons.css), 유닛 걷기 시트.
python3 ui.py <아이콘24 폴더> <아이콘16 폴더> <유닛 폴더> <assets 폴더>   (앞의 세 폴더는 pixelize.py 결과)"""
import sys, numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
I24, I16, UN, AS = map(Path, sys.argv[1:5]); UI = AS/"ui"; UI.mkdir(parents=True, exist_ok=True); (AS/"units").mkdir(exist_ok=True)
hx = lambda h: tuple(int(h[i:i+2], 16) for i in range(1, len(h), 2))+((255,) if len(h) == 7 else ())
INK = "#2A1B22"
def frame(n, rings, fill, cut=2, name=None):
    """n×n 정사각형. rings=[(왼쪽 위 색, 오른쪽 아래 색), ...] 바깥부터 1px씩. cut=모서리를 깎는 계단 수."""
    im = Image.new("RGBA", (n, n)); p = im.load()
    for y in range(n):
        for x in range(n):
            a, b = min(x, n-1-x), min(y, n-1-y)
            if a+b < cut: continue
            k = min(a, b, a+b-cut) if a+b-cut < min(a, b) else min(a, b); lt = (x+y) < n-1
            p[x, y] = hx(rings[k][0 if lt else 1]) if k < len(rings) else hx(fill)
    if name: im.save(UI/f"{name}.png", optimize=True)
    return im
# 창: 잉크 → 금 테 → 짙은 나무 → 안쪽 그림자 → 양피지
for nm, fill, sh in (("panel", "#F6E8CB", "#DCC59A"), ("panel_d", "#3B2F36", "#2A2028")):
    im = frame(32, [(INK, INK), ("#F4C95A", "#B9812E"), ("#D49A3C", "#8F5D25"), ("#6B4330", "#5A3626"), (INK, INK), (sh, sh)], fill, 3); d = ImageDraw.Draw(im)
    for x, y in ((3, 3), (28, 3), (3, 28), (28, 28)): d.rectangle([x-1, y-1, x+1, y+1], hx("#F4C95A")); d.point((x, y), hx("#FFF0B8")); 
    im.save(UI/f"{nm}.png", optimize=True)
# 안쪽 카드(목록 칸)
frame(12, [("#C9AC7A", "#E9D5AA"), ("#EFDDB6", "#EFDDB6")], "#EFDDB6", 1, "card"); frame(12, [("#241A21", "#54434B"), ("#30262C", "#30262C")], "#30262C", 1, "card_d")
# 버튼: 위쪽 하이라이트, 아래쪽 두께. 눌림(_p)은 두께가 사라진다
def button(name, hi, base, lo, edge):
    for pr in (0, 1):
        im = Image.new("RGBA", (16, 16)); p = im.load()
        for y in range(16):
            for x in range(16):
                a, b = min(x, 15-x), min(y, 15-y)
                if a+b < 2: continue
                c = INK if (a == 0 or b == 0 or a+b == 2) else None
                if not c: c = (lo if y == 1 else base) if pr else (hi if y == 1 or (a == 1 and y < 12) and x < 8 else edge if y >= 13 else lo if y == 12 else base)
                p[x, y] = hx(c)
        im.save(UI/f"{name}{'_p' if pr else ''}.png", optimize=True)
button("btn", "#FFE9A0", "#F2BE4B", "#DE9F34", "#A8691F"); button("btn_red", "#F79A84", "#D0483E", "#B5372F", "#7C2224"); button("btn_blue", "#9CD2F5", "#4687C4", "#3570AB", "#234C7D"); button("btn_gray", "#F3E6CB", "#D3BE98", "#BDA47A", "#8A7050"); button("btn_green", "#C2EE94", "#6CB24A", "#559839", "#356A26")
# HUD 버튼(어두운 나무)과 명패
button("btn_dark", "#8A6A5E", "#54404A", "#46343E", "#2F2129")
frame(12, [("#1E141B", "#1E141B"), ("#7C6350", "#5A4538")], "#33262EE8", 1, "plaque"); frame(12, [(INK, INK), ("#FFE48C", "#C98E30")], "#F0B63F", 1, "badge"); frame(12, [(INK, INK), ("#BFEBFF", "#3E7FB8")], "#5AA6DC", 1, "badge_b"); frame(12, [(INK, INK), ("#FFB7A0", "#93302C")], "#D0483E", 1, "badge_r")
frame(8, [("#1A1117", "#6A5349"), ("#241A20", "#241A20")], "#241A20", 1, "gauge")
# 그리스 미앤더 띠(가로로 반복)
K = ["11111110", "10000010", "10111010", "10101010", "10001010", "11111011"]; im = Image.new("RGBA", (8, 6)); [im.putpixel((x, y), hx("#E9B949") if K[y][x] == "1" else hx("#6B4330")) for y in range(6) for x in range(8)]; im.save(UI/"meander.png", optimize=True)
im = Image.new("RGBA", (16, 16)); r = np.random.default_rng(4).random((16, 16)); [im.putpixel((x, y), hx("#3A2C35") if r[y, x] < .82 else hx("#3F313A") if r[y, x] < .93 else hx("#35272F")) for y in range(16) for x in range(16)]; im.save(UI/"wood.png", optimize=True)
# 양피지 결
im = Image.new("RGBA", (32, 32)); r = np.random.default_rng(9).random((32, 32)); [im.putpixel((x, y), hx("#F6E8CB") if r[y, x] < .93 else hx("#F1E0BD")) for y in range(32) for x in range(32)]; im.save(UI/"paper.png", optimize=True)
# 선택한 땅을 두르는 마름모 테두리(4×4 부지 = 96×48)
def pad(name, w, col):
    h = w//2; im = Image.new("RGBA", (w+8, h+6)); p = im.load(); cx, cy = (w+8)/2, (h+6)/2
    for y in range(h+6):
        for x in range(w+8):
            q = abs(x+.5-cx)/(w/2+3)+abs(y+.5-cy)/(h/2+1.5)
            if .955 < q <= 1.0: p[x, y] = hx(col)
            elif q <= .955: p[x, y] = hx(col)[:3]+(38,)
    im.save(UI/f"{name}.png", optimize=True)
pad("pad", 96, "#FFF3B0"); pad("pad_castle", 156, "#FFF3B0")
# 아이콘 시트: 가로 한 줄, 순번은 icons.css의 --i
names = sorted(p.stem for p in I24.glob("*.png"))
for n, d in ((24, I24), (16, I16)):
    im = Image.new("RGBA", (n*len(names), n)); [im.paste(Image.open(d/f"{k}.png"), (i*n, 0)) for i, k in enumerate(names)]; im.quantize(256, method=Image.Quantize.FASTOCTREE).save(UI/f"icons{n}.png", optimize=True)
(UI/"icons.css").write_text("/* tools/art/ui.py가 만든 파일 — 직접 고치지 말 것 */\n"+"".join(f".ic-{k}{{--i:{i}}}" for i, k in enumerate(names))+"\n")
kinds = sorted({p.stem[:-3] for p in UN.glob("*.png")})
for k in kinds:
    im = Image.new("RGBA", (28*4, 34*2)); [im.paste(Image.open(UN/f"{k}_{d}{f}.png"), (c*28, r*34)) for r, d in enumerate("fb") for c, f in enumerate((0, 1, 0, 2))]; im.save(AS/f"units/{k}.png", optimize=True)
print(len(names), "icons", kinds, sum(p.stat().st_size for p in UI.glob("*"))//1024, "KB")
