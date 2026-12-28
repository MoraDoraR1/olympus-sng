"""침략 화면의 도시 20곳(worldmap.py scenes). 이름마다 땅·건물·분위기가 다르다. 그림 하나는 256x144px, 원점은 (AX, AY).
scene(번호) = 땅 설정 + 놓을 것들(it). 좌표는 도시와 같아 화면으로는 (12(x+y), 6(x-y)) × M, at()을 쓰면 화면 px로 놓는다."""
import math, random, numpy as np
from PIL import Image
import worldmap as wm
from worldmap import comp, pix, ring, texture, hx, ss, mixr, F
W, H, AX, AY, M = 256, 144, 128, 80, .5
def grove(kinds, n, seed, box, avoid=(), gap=1.7, s=1.):
    """box = (x0, y0, x1, y1): 화면 좌표(px). avoid = [(cx, cy, rx, ry)] 화면 타원 안은 비운다. 무리 지어 심는다."""
    r = random.Random(seed); out = []; c = [(r.uniform(box[0], box[2]), r.uniform(box[1], box[3])) for _ in range(max(2, n//6))]
    for _ in range(n*30):
        if len(out) >= n: break
        q = r.choice(c); sx, sy = q[0]+r.gauss(0, 17), q[1]+r.gauss(0, 9)
        if not (box[0] <= sx <= box[2] and box[1] <= sy <= box[3]) or any(((sx-a)/p)**2+((sy-b)/t)**2 < 1 for a, b, p, t in avoid): continue
        u, v = (sx-AX)/12/M, (sy-AY)/6/M; x, y = (u+v)/2, (u-v)/2
        if all(math.hypot(x-a[1], y-a[2]) > gap for a in out): out.append(("d2/"+r.choice(kinds), x, y, {"s": s*r.uniform(.85, 1.1)}))
    return out
def at(nm, sx, sy, **k): u, v = (sx-AX)/12/M, (sy-AY)/6/M; return (nm, (u+v)/2, (u-v)/2, k)  # 화면 px로 놓기
PINE, OLIVE, LEAF, DRYB = ["pine_a", "pine_b", "pine_a"], ["olive_a", "olive_b"], ["tree_a", "tree_b", "tree_c", "pine_b"], ["bush_a", "bush_b", "rock_b", "olive_b"]
MID = (128, 76, 74, 44)  # 도시가 차지하는 가운데
def shift(items, dx=0, dy=0): u, v = dx/12/M, dy/6/M; ax, ay = (u+v)/2, (u-v)/2; return [(i[0], i[1]+ax, i[2]+ay, *i[3:]) for i in items]
def houses(ls, **k): return [("b2/"+n, x, y, dict(k)) for n, x, y in ls]
def scene(i):
    if i == 1: return dict(g="mix", road=1, fields=[(196, 98, 26, 11, "w"), (64, 104, 22, 9, "g")], it=houses([("tavern_1", -2, 2), ("lumber_1", 4.8, 1.2), ("storage_1", -5.5, -3), ("farm_1", 5, -5.5), ("lumber_1", -5, 7)])+[("d2/well", .6, -2.4), ("d2/hay", 2.6, -4.4), ("d2/cart", -2.4, -5.4)]+grove(LEAF, 12, 3, (6, 10, 250, 44), [MID])+grove(DRYB, 9, 4, (6, 60, 250, 138), [MID]))
    if i == 2: return dict(g="grass", road=1, rock=(40, .5), it=[at("p2/peak_a", 44, 52, s=1.5), at("p2/peak_c", 118, 34, s=1.3), at("p2/peak_b", 214, 44, s=1.35)]+shift(ring(0, 5)+houses([("castle_1", 0, .5), ("watch_1", 3.2, -3.2)]), 10, 14)+grove(PINE, 22, 6, (4, 50, 252, 136), [(138, 90, 62, 34)]))
    if i == 3: return dict(g="mix", water=("river", 178, .55, 30), road=1, it=shift(ring(1, 5.6, gate=True), -34, -6)+shift(houses([("castle_2", 0, .6), ("tavern_1", 3.6, 3.4)]), -34, -6)+[at("d2/market_a", 128, 106), at("d2/market_c", 112, 114), at("d2/market_b", 146, 98), at("b2/storage_2", 78, 118), at("d2/boat", 190, 66, s=1.3), at("d2/boat", 172, 104, s=1.3), at("d2/boat", 216, 92, s=1.2), at("d2/boat", 226, 40)]+grove(LEAF, 14, 9, (4, 6, 150, 40), [(94, 70, 70, 40)]))
    if i == 4: return dict(g="dry", road=1, it=[at("p2/hill_a", 128, 84, s=1.7), at("p2/hill_b", 38, 60, s=1.4), at("p2/hill_a", 226, 58, s=1.2)]+shift(houses([("castle_2", 0, 0), ("academy_1", -5, 1.6), ("tavern_1", 5, -1)]), 0, -14)+grove(OLIVE, 46, 12, (2, 14, 254, 140), [(128, 62, 58, 32), (112, 116, 16, 30)], 2.0))
    if i == 5: return dict(g="dry", road=2, rock=(200, .8), it=[at("p2/peak_b", 34, 74, s=1.9), at("p2/peak_c", 66, 32, s=1.6), at("p2/peak_a", 226, 78, s=1.8), at("p2/peak_c", 190, 30, s=1.4), at("d2/crag_a", 62, 118), at("d2/crag_b", 208, 130)]+shift([("w2/segx_2", x, 0) for x in (-7, -5, -3.2, 3.2, 5, 7)]+[("w2/gate_2", 0, 0), ("w2/tower_2", -4.4, 0), ("w2/tower_2", 4.4, 0)], -2, 10)+shift(houses([("defense_2", -2.2, 5), ("tavern_2", 3, 5.4)]), -2, 10)+grove(DRYB, 8, 2, (60, 90, 200, 138), [(118, 92, 60, 24)]))
    if i == 6: return dict(g="dry", road=1, fence=1, it=[at("p2/hill_b", 40, 44, s=1.6), at("p2/hill_a", 206, 38, s=1.6), at("d2/crag_b", 232, 104, s=.9)]+houses([("tavern_1", 0, 1.4), ("farm_2", 5.6, -2), ("watch_1", -4.6, 5), ("lumber_1", -5, -2.6)])+[("d2/hay", 2, -4.4), ("d2/hay", 3.4, -5.6), ("d2/hay", -1.6, -6), ("d2/well", -1.8, -2.6), at("d2/campfire", 172, 108)]+grove(DRYB, 16, 5, (4, 40, 252, 138), [MID]))
    if i == 7: return dict(g="grass", road=1, fields=[(46, 100, 40, 17, "v"), (206, 104, 42, 17, "v"), (222, 48, 28, 13, "v"), (32, 48, 26, 12, "v")], it=ring(1, 5.6)+houses([("castle_2", 0, .8), ("storage_2", 3.6, -3), ("tavern_1", -3.6, 3.4)])+grove(["cypress_a", "cypress_b"], 16, 8, (4, 14, 252, 134), [(128, 78, 60, 40), (46, 100, 34, 14), (206, 104, 36, 14)], 2.4))
    if i == 8: return dict(g="dry", water=("sea", 150, .35, 0), cliff=1, it=[at("d2/crag_a", 158, 74, s=1.3), at("d2/crag_b", 120, 118, s=1.2), at("d2/crag_a", 196, 38, s=1.1), at("d2/crag_b", 78, 134, s=1.0)]+shift(ring(1, 4.6), -46, -14)+shift(houses([("defense_2", -1.4, 1), ("tavern_2", 1.8, -2)]), -46, -14)+[at("b2/watch_3", 148, 60, s=1.2), at("d2/boat", 222, 108, s=1.2)]+grove(OLIVE+["cypress_a"], 14, 3, (4, 8, 120, 130), [(82, 64, 58, 36)]))
    if i == 9: return dict(g="wood", road=1, it=ring(0, 6)+houses([("castle_1", 0, .8), ("lumber_3", 3.6, -3.4), ("lumber_2", -4, 3.4)])+grove(PINE, 74, 21, (0, 6, 256, 142), [(128, 78, 66, 38), (92, 118, 22, 26)], 1.35))
    if i == 10: return dict(g="mix", road=1, plaza=(128, 84, 56, 26), it=houses([("academy_3", 0, .6)], s=1.75)+[("d2/altar", 0, -6.4, {"s": 1.2})]+[at("d2/statue", x, y, s=1.15) for x, y in ((80, 78), (96, 92), (164, 104), (182, 92))]+[at("d2/ruins", 34, 92, s=1.2), at("d2/ruins", 220, 66, s=1.2), at("b2/tavern_2", 58, 52), at("b2/tavern_1", 204, 122)]+grove(["cypress_a", "cypress_b", "olive_a"], 26, 14, (4, 10, 252, 136), [(128, 74, 72, 42)], 1.9))
    if i == 11: return dict(g="dry", road=1, rock=(150, 1.), it=[at("p2/peak_c", 62, 44, s=1.6), at("p2/peak_d", 206, 40, s=1.6), at("d2/crag_a", 228, 92, s=1.2)]+houses([("quarry_3", -1.4, 4.4), ("quarry_2", 5.8, 0), ("tavern_1", -5, -2.4), ("lumber_1", 1, -4.4), ("storage_2", 5.8, -7)])+[("d2/cart", -1.8, -3.4), ("d2/cart", 3.6, -4.4), at("d2/rock_a", 70, 118, s=1.5), at("d2/rock_b", 188, 130, s=1.6), at("d2/crag_b", 24, 112)]+grove(DRYB, 9, 8, (4, 70, 250, 138), [MID]))
    if i == 12: return dict(g="dry", road=1, track=(178, 104, 58, 24), it=shift(ring(1, 5.4)+houses([("castle_2", 0, .8), ("barracks_2", 3.2, -3)]), -36, -14)+[at("b2/barracks_3", 206, 66), at("d2/hay", 164, 100), at("d2/hay", 176, 106), at("d2/statue", 190, 102, s=1.3), at("d2/cart", 236, 116), at("d2/campfire", 134, 124)]+grove(DRYB+["olive_a"], 16, 17, (4, 8, 252, 138), [(92, 62, 66, 38), (178, 104, 64, 28)]))
    if i == 13: return dict(g="mix", road=1, it=ring(2, 7, towers=((0, 1), (1, 0), (-1, 0)))+houses([("barracks_3", -2.6, 3), ("defense_3", 3.2, 3), ("defense_3", -3.4, -3.4), ("barracks_2", 3.4, -2.6)])+[("d2/statue", .2, -2, {"s": 1.5})]+grove(LEAF, 20, 23, (2, 8, 254, 138), [(128, 78, 74, 42)]))
    if i == 14: return dict(g="grass", road=1, fields=[(44, 48, 38, 18, "w"), (208, 44, 40, 17, "w"), (48, 108, 40, 17, "w"), (212, 112, 38, 17, "w"), (128, 18, 40, 12, "w")], it=houses([("castle_2", 0, 1), ("farm_3", 6.8, 1.6), ("farm_3", -6.4, -1.6), ("storage_3", 2.6, -5.6), ("storage_2", -4.6, 6)])+[("d2/hay", -2, -5), ("d2/hay", -.6, -6), ("d2/cart", .8, -4.2)]+grove(["cypress_a", "tree_b", "olive_a"], 9, 4, (6, 8, 250, 138), [(128, 78, 60, 34), (44, 48, 38, 18), (208, 44, 40, 17), (48, 108, 40, 17), (212, 112, 38, 17)]))
    if i == 15: return dict(g="wood", water=("isle", 0, 0, 0), fog=.62, it=ring(2, 5.6)+houses([("castle_2", 0, .8), ("watch_2", 3.4, -3), ("tavern_2", -3.4, 3.2)])+[at("d2/boat", 40, 104, s=1.2), at("d2/boat", 226, 82, s=1.1)]+grove(PINE, 30, 12, (0, 4, 256, 26))+grove(PINE, 9, 13, (0, 128, 60, 143)))
    if i == 16: return dict(g="red", road=1, it=ring(2, 7, "wall-red", towers=((0, 1), (1, 0)))+houses([("castle_2", 0, 1.4), ("barracks_2", 4, -3.4), ("barracks_3", -4, -3.4)])+[at("d2/campfire", 60, 112, s=1.2), at("d2/campfire", 200, 118, s=1.2), at("d2/bones", 44, 92, s=1.3), at("d2/crag_b", 26, 40), at("d2/crag_a", 234, 36)]+grove(["rock_a", "rock_b", "bush_b"], 12, 9, (4, 60, 252, 138), [(128, 78, 74, 42)]))
    if i == 17: return dict(g="mix", water=("sea", 176, .5, 0), storm=1, it=shift(ring(3, 5.6), -40, -12)+shift(houses([("castle_3", 0, .8, )], t="red")+houses([("storage_3", 3.6, -3)]), -40, -12)+[at("b2/watch_3", 160, 56, s=1.25), at("d2/crag_a", 158, 78, s=.9), at("d2/boat", 152, 116, s=1.4), at("d2/boat", 204, 86, s=1.4), at("d2/boat", 232, 122, s=1.2), at("d2/crag_b", 214, 34, s=.8)]+grove(PINE, 12, 5, (2, 4, 130, 132), [(88, 66, 64, 38)]))
    if i == 18: G = [("w", 0), ("w", 1), ("n", 5), ("n", 3), ("e", 2), ("e", 5), ("s", 1), ("s", 5), ("w", 4)]; return dict(g="ash", rock=(180, .8), crack=1, it=ring(2, 7, "pale", gap=G)[:-3]+houses([("castle_2", -1, 1.6)], t="pale")+[at("d2/ruins", x, y, s=s) for x, y, s in ((96, 96, 1.6), (164, 98, 1.8), (182, 64, 1.5), (36, 100, 1.5), (222, 116, 1.6), (128, 116, 1.5))]+[at("d2/bones", 70, 116, s=2.4), at("d2/bones", 206, 88, s=1.8), at("d2/crag_a", 30, 46, s=1.2), at("d2/crag_b", 230, 40, s=1.2), at("d2/statue", 150, 84, s=2.2, t="pale")])
    if i == 19: T = "ember"; return dict(g="red", road=2, embers=1, plaza=(116, 104, 26, 12), it=ring(3, 7.4, towers=((0, 1), (1, 0), (-1, 0)))+houses([("castle_3", -.4, 1.8)], t=T, s=1.12)+houses([("academy_3", 4.8, 2), ("barracks_3", -4.6, -3.6)], t=T)+[("d2/altar", .4, -3.8, {"s": 1.2}), at("d2/campfire", 52, 104, s=1.5), at("d2/campfire", 208, 106, s=1.5), at("d2/campfire", 84, 130, s=1.5)]+grove(["cypress_a", "cypress_b"], 14, 8, (4, 8, 252, 138), [(128, 76, 78, 46)]))
    if i == 20: return dict(g="grass", road=2, plaza=(128, 88, 60, 27), gold=1, it=[at("p2/peak_a", 58, 32, s=1.7), at("p2/peak_b", 200, 30, s=1.8), at("p2/peak_a", 130, 18, s=1.5)]+shift(ring(3, 8.4, towers=((0, 1), (1, 0), (-1, 0), (.5, 1), (1, .5)))+houses([("castle_3", -.6, 2.4)], s=1.18)+houses([("academy_3", 5.4, 4.2), ("tavern_3", 5.6, -1), ("storage_3", 5.2, -5.4), ("barracks_3", -5.4, -4.6), ("academy_3", -5.6, .4)])+[("d2/fountain", 1.2, -4.6), ("d2/statue", -1.4, -5.8), ("d2/statue", 3, -5.8), ("d2/market_a", -5.4, 5.4)], 0, 14)+grove(["cypress_a", "pine_a", "olive_a", "cypress_b"], 20, 31, (2, 44, 254, 142), [(128, 92, 86, 50)]))
BASE = dict(mix=("#666A46", "#7B7050"), grass=("#5F653F", "#6C6E46"), dry=("#7F7350", "#8D7A54"), wood=("#4B5136", "#575B3C"), red=("#7C5A42", "#8C6A4C"), ash=("#66635E", "#77706A"))
def noise(r, n, w=W, h=H): return np.asarray(Image.fromarray(r.random((h*2//n+3, w//n+3)).astype(F)).resize((w, h), Image.BICUBIC), F)
def tile(n, c, k=1.1): a = texture(n, hx(c), 256, 128, k); return np.tile(a, (2, 1, 1))[:H, :W]
def ground(s, i):
    r = np.random.default_rng(i*7+1); yy, xx = np.mgrid[0:H, 0:W].astype(F); n1, n2, n3 = noise(r, 60), noise(r, 22), noise(r, 5); jt = (n2-.5)*1.1+(n3-.5)*.7; a, b = BASE[s["g"]]
    G = mixr(tile("leafy_grass" if s["g"] in ("grass", "mix", "wood") else "withered_grass", a), tile("withered_grass" if s["g"] != "red" else "dirt_floor", b), ss(n1*.7+n2*.3, .42, .62)); G = mixr(G, tile("brown_mud_dry", "#77654A" if s["g"] not in ("ash", "red") else "#5E5550", .8), ss(n2, .66, .84)*.5)
    if "rock" in s: G = mixr(G, tile("rock_face_03", "#7C7363"), ss(n1+jt*.4, .55, .8)*s["rock"][1])
    U, V = (xx-AX)/12/M, (yy-AY)/6/M; X, Y = (U+V)/2, (U-V)/2; yard = np.hypot((xx-128)/76, (yy-78)/42)+jt*.18; G = mixr(G, tile("dirt_floor", "#8A7552" if s["g"] != "ash" else "#6C645C"), ss(yard, 1.0, .78)*.72)
    for cx, cy, rx, ry, k in s.get("fields", ()):  # 비탈을 따라 눕는 이랑
        u, v = (xx-cx)/rx, (yy-cy)/ry; m = ss(abs(u)+abs(v)+jt*.06, 1.02, .96) if k != "v" else ss(np.maximum(abs(u), abs(v))+jt*.05, 1.0, .94); q = ((xx/12-yy/6)/2/M*1.25+jt*.05) % 1; row = ss(abs(q-.5), .36, .16); soil = tile("farm_soil", "#6E5539"); crop = tile("withered_grass", "#A28A4A") if k == "w" else tile("leafy_grass", "#4F6234" if k == "v" else "#6B733E"); f = mixr(soil, crop*(.8+.4*n3)[..., None], row if k == "v" else .55+.45*row); G = mixr(G, f, m)
    if s.get("road"):
        dx = (X+.5*np.sin(Y*.35)+jt*.5) if s["road"] == 1 else X+jt*.4; m = ss(abs(dx), 1.5 if s["road"] == 1 else 1.9, .9)*(Y < -3); G = mixr(G, G*.78, ss(abs(dx), 2.0, 1.4)*(Y < -3)); G = mixr(G, tile("dirt_floor", "#9C8660"), m)
    if "track" in s: cx, cy, rx, ry = s["track"]; d = np.hypot((xx-cx)/rx, (yy-cy)/ry); G = mixr(G, tile("dirt_floor", "#A38E68"), ss(abs(d-.86)+jt*.08, .2, .1))
    if "plaza" in s: cx, cy, rx, ry = s["plaza"]; d = np.hypot((xx-cx)/rx, (yy-cy)/ry)+jt*.03; G = mixr(G, tile("cobblestone_floor_08", "#8D8575", 1.05), ss(d, 1.0, .95))
    if s.get("crack"): c = abs(noise(r, 30)-.5)+abs(noise(r, 9)-.5)*.12; G = mixr(G, np.broadcast_to(F([40, 34, 44]), G.shape), ss(c, .028, .01))
    G = G*(.86+.28*n1)[..., None]*(1-.16*ss(np.hypot((xx-128)/170, (yy-76)/100), .7, 1.2))[..., None]
    if "water" in s:
        k, p, slope, wd = s["water"]; side = xx+(yy-72)*slope+jt*14
        d = (abs(side-p)-wd) if k == "river" else (p-side) if k == "sea" else (1.0-np.hypot((xx-128)/88, (yy-82)/44)-jt*.05)*60 if k == "isle" else 0; d = -d if k == "isle" else d
        if k == "isle": d = np.minimum(-d*-1, 99); d = np.where(yy < 24+jt*9, abs(yy-24-jt*9), -d) if False else -np.maximum(np.minimum(d, yy-26-jt*8), -99); d = np.where((xx < 66) & (yy > 122), np.maximum(d, (yy-124)-(xx-60)*.4+jt*6), d)
        sea = 1.0 if s.get("storm") else 0; wat = mixr(np.broadcast_to(hx("#4F6A67" if not sea else "#465A62"), G.shape), np.broadcast_to(hx("#34505A" if not sea else "#2B3B46"), G.shape), ss(-d, 4, 40)); wv = np.sin(yy*(1.15 if not sea else .75)+xx*.12+noise(r, 14)*(9 if sea else 7)); wat = wat*(1+(.05+.05*sea)*wv)[..., None]; crest = ss(wv*noise(r, 7), .5 if sea else .66, .8)*(34 if sea else 16); wat = wat+crest[..., None]
        G = mixr(G, tile("dirt_floor", "#A18C66"), ss(d, 7, 2)*(0 if s.get("cliff") else 1)); G = np.where((d < 0)[..., None], wat, G); G = mixr(G, np.broadcast_to(F([176, 186, 172]), G.shape), ss(abs(d+.6+jt*1.4), 1.5, .4)*(.8 if sea else .5))
    return G
def bake(i, dst):
    s = scene(i); r = np.random.default_rng(i); G = ground(s, i)
    for it in sorted((t for t in s["it"] if t[0][:2] == "p2"), key=lambda t: t[1]-t[2]):  # 산과 언덕은 뒤에서부터 하나씩, 산자락을 땅에 녹이며 깐다
        im, sh, _ = comp([it], W, H, AX, AY, M); c, body = pix(im, 48, 1.2, .95, .95, outline=False); G = mixr(G*(1-.42*np.clip(sh, 0, 1))[..., None], c[..., :3].astype(F), wm.foot(body, 16, 10)*body)
    im, sh, gl = comp([t for t in s["it"] if t[0][:2] != "p2"], W, H, AX, AY, M, True); G = G*(1-.5*np.clip(sh, 0, 1))[..., None]; b, body = pix(im, 64, 1.2, .95, .95); o = np.where(b[..., 3:] == 255, b[..., :3], G).astype(F); yy, xx = np.mgrid[0:H, 0:W].astype(F)
    if s.get("fog"): f = noise(r, 46)*.6+noise(r, 20)*.4; o = mixr(o, np.broadcast_to(F([176, 182, 176]), o.shape), np.clip(ss(f, .3, .85)*(.35+.65*ss(abs(yy-60), 18, 70))+ss(yy, 34, 0)*.45, 0, 1)*s["fog"])
    if s.get("storm"):
        o = o*F([.66, .72, .84]); m = np.zeros((H, W), F)
        for _ in range(150): x, y, l = r.integers(0, W), r.integers(-10, H), r.integers(5, 12); q = np.arange(l); a, c = y+q, x-(q*.45).astype(int); k = (a >= 0) & (a < H) & (c >= 0); m[a[k], c[k]] = .26
        o = mixr(o, np.broadcast_to(F([190, 204, 214]), o.shape), m); o = o+gl*.8
    if s["g"] == "ash": o = o*F([.88, .84, .94])
    if s.get("embers"):
        o = o*F([1.0, .87, .76])+gl*.55
        for _ in range(60): x, y = int(r.normal(128, 60)), int(r.uniform(4, H-4)); (o.__setitem__((y, x), F([246, 176, 84])*r.uniform(.7, 1)) if 0 <= x < W else None)
    if s.get("gold"): k = ss((W-xx)*.6+(H-yy)*.9, 120, 270)*.2; o = o*(1+k[..., None]*F([1.1, .9, .5])); c = noise(r, 34)*.6+noise(r, 12)*.4; o = mixr(o, np.broadcast_to(F([214, 210, 198]), o.shape), ss(c, .5, .8)*ss(yy, 46, 8)*.75)
    a = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); a.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB").save(dst/f"city_{i:02d}.webp", lossless=True, method=6); return (dst/f"city_{i:02d}.webp").stat().st_size
def run(dst, ids): print("scenes", sum(bake(i, dst) for i in ids or range(1, 21))//1024, "KB")
