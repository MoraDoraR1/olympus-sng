"""렌더한 물건 아이콘(out/items)을 가로 띠로 굽는다: python3 items_sheet.py <렌더 폴더> <assets/ui>
몬스터·건물과 같은 톤으로 색을 누르고 붓 자국처럼 결을 뭉갠 뒤, 밝은 바탕과 어두운 바탕 어디서나 보이도록 짙은 가장자리를 두른다."""
import sys, glob, os, json, numpy as np, cv2
src, out = sys.argv[1:3]; names = ["hero"]+sorted(os.path.basename(f)[:-4] for f in glob.glob(src+"/*.png") if not f.endswith((".n.png", ".z.png")))
def medal(px):  # 영웅 메뉴: 완성된 영웅 일러스트(제우스)의 얼굴을 메달로 자른다
    W = 512; f = cv2.resize(cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "picked/hero_face.png")), (W, W), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; y, x = np.mgrid[:W, :W]; r = np.hypot(x-W/2+.5, y-W/2+.5)/(W*.465)
    ring = np.float32([.25, .5, .72])*(1.05-.35*y/W)[..., None]; f = np.where((r > .87)[..., None], ring, f); f = np.where(((r > .85) & (r < .885) | (r > .975))[..., None], np.float32([.09, .12, .16]), f); a = (r <= 1).astype(np.float32); return cv2.resize(np.dstack([f, a]), (px, px), interpolation=cv2.INTER_AREA)
def one(n, px):
    if n == "hero": return medal(px)
    im = cv2.imread(f"{src}/{n}.png", -1); im = (im/257 if im.dtype == np.uint16 else im).astype(np.float32); a = im[..., 3]/255; ys, xs = np.where(a > .1); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    s = max(y1-y0, x1-x0); W = 512; k = W*.93/s; M = np.float32([[k, 0, W/2-k*(x0+x1)/2], [0, k, W/2-k*(y0+y1)/2]]); pm = np.dstack([im[..., :3]*a[..., None], im[..., 3]]); pm = cv2.warpAffine(pm, M, (W, W), flags=cv2.INTER_LINEAR if k > 1 else cv2.INTER_AREA)
    a = np.clip(pm[..., 3]/255, 0, 1); rgb = pm[..., :3]/np.maximum(a, 1e-3)[..., None]; fill = cv2.inpaint(np.clip(rgb, 0, 255).astype(np.uint8), (a < .5).astype(np.uint8), 3, cv2.INPAINT_TELEA) if px > 60 else np.clip(rgb, 0, 255).astype(np.uint8)
    f = cv2.pyrMeanShiftFiltering(fill, 7, 13); f = cv2.addWeighted(f, .75, fill, .25, 0).astype(np.float32)/255
    g = f.mean(2, keepdims=True); f = g+(f-g)*.8; f = np.clip((f-.5)*1.08+.49, 0, 1); f *= np.float32([.94, .985, 1.0])  # 채도를 누르고 살짝 데운다
    d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); rim = np.clip(1-d/(W/px*1.5), 0, 1)[..., None]; f = f*(1-.6*rim)+np.float32([.09, .12, .16])*.6*rim
    pm = np.dstack([f*a[..., None], a]); pm = cv2.resize(pm, (px, px), interpolation=cv2.INTER_AREA); a = pm[..., 3:]; return np.dstack([pm[..., :3]/np.maximum(a, 1e-3), a])
for px in (96, 48): cv2.imwrite(f"{out}/items{px}.webp", (np.clip(np.hstack([one(n, px) for n in names]), 0, 1)*255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])

# 기호는 Phosphor Icons(MIT)의 단색 도형을 마스크로 써서 글자색을 그대로 따른다
PH = {"check": "check-bold", "x": "x-bold", "plus": "plus-bold", "minus": "minus-bold", "up": "arrow-fat-up-fill", "down": "arrow-down-bold", "refresh": "arrow-clockwise-bold", "back": "arrow-u-up-left-bold", "help": "question-bold", "gear": "gear-six-fill", "lock": "lock-simple-fill",
      "warn": "warning-fill", "menu": "list-bold", "pin": "map-pin-fill", "clover": "clover-fill", "target": "target-bold", "chart": "chart-bar-fill", "person": "user-fill", "door": "sign-out-bold", "dice": "dice-five-fill", "save": "floppy-disk-fill", "scope": "binoculars-fill", "sun": "sun-fill",
      "sprout": "plant-fill", "hands": "handshake-fill", "star": "star-fill", "spark": "sparkle-fill", "paw": "paw-print-fill", "clock": "clock-fill", "heart": "heart-fill", "fog": "clock-countdown-fill"}
if len(sys.argv) > 3:  # 셋째 인자: @iconify-json/ph/icons.json
    g = json.load(open(sys.argv[3]))["icons"]; enc = lambda b: "data:image/svg+xml," + ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 256 256'>"+b.replace('"', "'")+"</svg>").replace("%", "%25").replace("#", "%23").replace("<", "%3C").replace(">", "%3E")
    css = f"""/* tools/art/items_sheet.py가 만든 파일 — 직접 고치지 말 것
   물건 아이콘(그림 띠)과 기호 아이콘(글자색을 따르는 단색). 크기는 어느 쪽이든 --sz 하나로 정한다 */
.ic {{ display: inline-block; flex: none; width: var(--sz, 20px); height: var(--sz, 20px); vertical-align: calc(var(--sz, 20px) * -.24); font-size: 0; font-style: normal; overflow: hidden; background: var(--sheet, url("items48.webp")) calc(var(--i) * var(--sz, 20px) * -1) 0 / calc({len(names)} * var(--sz, 20px)) var(--sz, 20px) no-repeat; }}
.ic-lg, #dock .ic, .res[data-res] .ic, .hud-tools .btn-tool .ic, .modal h2 .ic, .inv-item-icon .ic, .quest-icon .ic, .mail-icon .ic, .tutorial-visual .ic, .rb-clash .ic, .rb-result-icon .ic, .battle-clash .ic {{ --sheet: url("items96.webp"); }}
"""
    css += "".join(f".ic-{n}{{--i:{i}}}" for i, n in enumerate(names))+"\n"+",".join(f".ic-{n}" for n in PH)+"{background:currentColor;-webkit-mask:var(--g) center/contain no-repeat;mask:var(--g) center/contain no-repeat}\n"+"\n".join(f'.ic-{n}{{--g:url("{enc(g[k]["body"])}")}}' for n, k in PH.items())+"\n"
    open(f"{out}/icons.css", "w").write(css)
print(len(names), *names)
