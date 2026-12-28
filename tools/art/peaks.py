"""정복 지도와 침략 그림에 쓰는 산·언덕. ./render.sh peaks.py [이름...] → out/p2 (굽기는 worldmap.py)"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real import *
import numpy as np
# 이름: (씨앗, 반지름, 높이, 가로세로 비, 눈 덮인 정도, 풀이 올라오는 높이)
KIND = {"peak_a": (3, 5.0, 6.4, (1, .8), .75, .16), "peak_b": (11, 4.6, 5.0, (.8, 1), .25, .24), "peak_c": (23, 4.2, 4.2, (1, .72), 0, .3), "peak_d": (37, 3.4, 3.3, (.9, .8), 0, .34), "hill_a": (51, 3.8, 1.7, (1, .8), 0, .9), "hill_b": (67, 3.0, 1.25, (.85, 1), 0, .95)}
def fbm(p, o=5): return sum(noise.noise(p*2**i+Vector((i*9.1, 0, 0)))*.5**i for i in range(o))
def ridge(p, o=5): return sum((1-abs(noise.noise(p*2**i+Vector((i*5.3, 1.7, 0)))*1.9))**2*.5**i for i in range(o))/1.94
def peak(nm):
    s, R, H, sq, snow, green = KIND[nm]; n = 190; off = Vector((s*3.7, s*1.9, s)); hill = nm[:4] == "hill"; Z = np.zeros((n+1, n+1)); XY = np.linspace(-R*1.12, R*1.12, n+1)
    for j, y in enumerate(XY):
        for i, x in enumerate(XY):
            a = math.atan2(y, x); q = math.hypot(x/sq[0], y/sq[1])/R*(1+.22*fbm(Vector((math.cos(a)*1.3, math.sin(a)*1.3, s)), 3)); f = max(0, 1-q); p = Vector((x, y, 0))/R*1.35+off
            Z[j, i] = H*(f**.9*(.72+.4*fbm(p, 4)) if hill else f**1.12*(.38+.86*ridge(p))) - (.06 if f <= 0 else 0)
    v = [(x, y, float(Z[j, i])) for j, y in enumerate(XY) for i, x in enumerate(XY)]; f = []; c = []; g = np.array(np.gradient(Z, XY[1]-XY[0])); steep = np.hypot(g[0], g[1]); top = Z.max()
    for j in range(n):
        for i in range(n):
            if Z[j:j+2, i:i+2].max() <= 0: continue
            a = j*(n+1)+i; f.append((a, a+1, a+n+2, a+n+1)); z = Z[j, i]/top; w = .13*fbm(Vector((v[a][0], v[a][1], 5))*1.6, 3); k = min(1, max(0, (green+w-z)/.09))*min(1, max(.0, (1.5 if hill else 1.15)-steep[j, i]*(.5 if hill else .42)+w*2))
            sn = min(1, max(0, (z-(1-snow*.62)+w)/.07))*min(1, max(0, 2.3-steep[j, i]*.72)) if snow else 0; m = 1+w*1.4; r = np.array([1.05, 1.0, .95])*m; r = r*(1-k)+np.array([.62, .68, .36])*m*k; r = r*(1-sn)+np.array([1.9, 1.95, 2.05])*sn; c.append(tuple(map(float, r)))
    o = mesh(v, f); paintmesh(o, c); o.data.materials.append(rm("rockN", True))
    for p in o.data.polygons: p.use_smooth = True
    rd = random.Random(s); cr = 0
    while cr < (5 if hill else 9):  # 산자락의 바위
        a = rd.uniform(0, 6.28); q = rd.uniform(.72, 1.0)*R; x, y = q*math.cos(a)*sq[0], q*math.sin(a)*sq[1]; i, j = (int((t/(R*1.12)+1)/2*n) for t in (x, y)); boulder(x, y, max(0, Z[j, i])+.02, rd.uniform(.12, .34), cr+s); cr += 1
if __name__ == "__main__":
    for nm in shard(argv() or list(KIND)): reset(); IM.clear(); CL.clear(); peak(nm); stage(200, 176, 100, 118, samples=24); shot("p2/"+nm)
