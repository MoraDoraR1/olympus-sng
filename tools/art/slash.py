"""전투 칼자국: 지나간 방향으로 잔상이 남는 12동작 띠(64px 칸). python3 slash.py ../../assets/ui/slash.webp
칼날 하나가 0.2초쯤 만에 지나가고, 앞선 자리의 잔상은 옅고 가늘어진다."""
import sys, math, numpy as np
from PIL import Image
N, W, K = 12, 64, 4
CUTS = [(0, -2.5, 1, 25, (31, 35)), (5, .55, -1, 27, (33, 31))]  # 시작 칸, 시작 각, 도는 방향, 반지름, 중심
yy, xx = (np.mgrid[0:W*K, 0:W*K]+.5)/K; o = np.zeros((W, W*N, 4), np.uint8)
def blade(c, a0, d, r, sweep, head):
    """head까지 휘두른 초승달: 끝은 두껍고 꼬리는 가늘다."""
    x, y = xx-c[0], (yy-c[1])/.86; q = ((np.arctan2(y, x)-a0)*d) % (2*math.pi); t = (q-(head-sweep))/sweep; inside = (t > 0) & (t < 1) & (q < 5); th = 6.5*np.clip(t, 0, 1)**1.4*np.clip((1-t)*7, 0, 1); return inside*(abs(np.hypot(x, y)-r+th*.35) < th/2)
for f in range(N):
    A = np.zeros((W, W)); C = np.zeros((W, W, 3))
    for s, a0, d, r, c in CUTS:
        for i in range(5, -1, -1):  # 뒤의 것이 먼저 지나간 자리
            k = f-s-i*.55
            if not 0 <= k <= 3.2 or f-s > 5: continue
            m = blade(c, a0, d, r-i*.5, 1.5-i*.1, .7+k*.78).reshape(W, K, W, K).mean((1, 3)) > .42; al = (.95 if i == 0 else .5*(1-i/6))*(1 if f-s < 4 else .5); col = (255, 249, 228) if i == 0 else (240, 206, 150); C[m] = col; A[m] = np.maximum(A[m], al)
        k = f-s-1  # 불티
        if 0 <= k <= 4:
            g = np.random.default_rng(s+3)
            for _ in range(9): a = g.uniform(0, 6.28); v = g.uniform(3, 6); x, y = int(c[0]+math.cos(a)*(5+v*k)), int(c[1]+math.sin(a)*(5+v*k)*.7+k*k*.7); (0 <= x < W-1 and 0 <= y < W) and (A.__setitem__((y, slice(x, x+2)), 1-k*.2), C.__setitem__((y, slice(x, x+2)), (244, 184, 92)))
    o[:, f*W:f*W+W, :3] = C; o[:, f*W:f*W+W, 3] = A*255
Image.fromarray(o).save(sys.argv[1], lossless=True, method=6)
