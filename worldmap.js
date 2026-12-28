// 정복 지도 — 지형·성·행군 부대를 도시와 같은 시점의 픽셀 그림으로 그린다. 좌표·규칙은 서버가 정하고, 지형은 장식이다.
// 그림은 tools/art/worldmap.py가 만든다(assets/worldmap/soil.webp, sprites.webp, data/worldmap.js).
window.WorldMap = (() => {
  "use strict";
  const ART = window.WORLD_ART;
  const TW = 56, TH = 28;            // 한 칸의 그림 크기(px). 땅을 비스듬히 내려다보므로 세로가 절반이다
  const CHUNK = 256, STEP = 8;       // 땅은 256px 조각으로 나눠 칠한다. 지형 함수는 8px마다 계산해 사이를 잇는다
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const ramp = (v, a, b) => clamp((v - a) / (b - a), 0, 1);
  let W = 200, H = 200;
  let field, viewport, canvas, ctx, labels, chip, hooks = {};
  let soil = null, sheet = null, slash = null;
  let tiles = [], me = null, squads = [], routes = [], levels = new Map(), picked = null, hover = null;
  const cam = { x: 100, y: 100, k: 0, vx: 0, vy: 0, to: null };
  let vw = 0, vh = 0, dirty = true, running = false, last = 0, drawn = 0, clashes = [];

  // ---------- 지형 함수: 좌표만 넣으면 누구에게나 같은 땅이 나온다 ----------
  const RND = (() => { let s = 20260; const a = new Float32Array(65536); for (let i = 0; i < a.length; i++) { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; a[i] = ((t ^ (t >>> 14)) >>> 0) / 4294967296; } return a; })();
  const hash = (x, y, n = 0) => RND[((x * 157 + y * 8191 + n * 24593) ^ (y * 31 + n * 7)) & 65535];
  function noise(x, y) {
    const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), p = ((j & 255) << 8), q = (((j + 1) & 255) << 8), c = i & 255, d = (i + 1) & 255;
    return (RND[p | c] * (1 - u) + RND[p | d] * u) * (1 - v) + (RND[q | c] * (1 - u) + RND[q | d] * u) * v;
  }
  const fbm = (x, y) => noise(x, y) * 0.54 + noise(x * 2.13 + 7.7, y * 2.13 + 3.1) * 0.29 + noise(x * 4.4 + 1.9, y * 4.4 + 8.3) * 0.17;
  const F = new Float32Array(4);
  // F = [높이, 습기, 산세, 강까지의 거리(칸)]
  function terrain(u, v) {
    const edge = Math.min(u, v, W - u, H - v);
    let h = fbm(u / 23 + 11, v / 23 + 4);
    h -= ramp(7 - edge + (noise(u / 5, v / 5) - 0.5) * 8, 0, 11) * 0.42;
    const r = 1 - Math.abs(noise(u / 26 + 60, v / 21 + 33) * 2 - 1 + (noise(u / 8 + 9, v / 8 + 5) - 0.5) * 0.34);
    F[0] = h;
    F[1] = fbm(u / 12 + 90, v / 12 + 47);
    F[2] = ramp(r, 0.84, 0.97) * ramp(h, 0.43, 0.52) * ramp(noise(u / 14 + 3, v / 14 + 71), 0.28, 0.5);
    F[3] = Math.abs(noise(u / 44 + 140, v / 44 + 17) + (noise(u / 9 + 31, v / 9 + 77) - 0.5) * 0.11 + (noise(u / 3.4, v / 3.4 + 40) - 0.5) * 0.02 - 0.5) * 75 + F[2] * 3; // 크게 굽이치는 등고선 하나를 강줄기로 쓴다
    return F;
  }
  const SEA = 0.352;
  const wet = (u, v) => { terrain(u, v); return F[0] < SEA || F[3] < 0.42; };

  // ---------- 땅 칠하기 ----------
  const SH = 128, SW = 256;
  const G1 = 0, G2 = 1, DRY = 2, WOOD = 3, SAND = 4, ROCK = 5, MUD = 6, SHOAL = 8, DEEP = 9;
  const chunks = new Map();
  const GR = new Uint8Array(65536).map((_, i) => RND[i] * 255);
  function paint(cx, cy) {
    const n = CHUNK / STEP + 1, L = new Float32Array(n * n * 5), px = new ImageData(CHUNK, CHUNK), o = px.data, S = soil;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = (cx * CHUNK + i * STEP) / TW, v = (cy * CHUNK + j * STEP) / TH, q = (j * n + i) * 5;
      const f0 = terrain(u + 0.35, v + 0.5)[0] + F[2] * 0.12;
      terrain(u, v);
      L[q] = F[0]; L[q + 1] = F[1]; L[q + 2] = F[2]; L[q + 3] = F[3];
      L[q + 4] = clamp(1 + (f0 - F[0] - F[2] * 0.12) * 4.2, 0.74, 1.24) * (0.88 + 0.24 * noise(u / 3.1 + 20, v / 3.1)); // 왼쪽 위에서 드는 빛
    }
    let r = 0, g = 0, b = 0;
    const lay = (kind, at, m) => { if (m <= 0) return; const p = (kind * SH * SW + at) * 4; if (m >= 1) { r = S[p]; g = S[p + 1]; b = S[p + 2]; } else { r += (S[p] - r) * m; g += (S[p + 1] - g) * m; b += (S[p + 2] - b) * m; } };
    const X0 = cx * CHUNK, Y0 = cy * CHUNK;
    for (let y = 0; y < CHUNK; y++) {
      const j = (y / STEP) | 0, fy = (y % STEP) / STEP, wy = Y0 + y;
      for (let x = 0; x < CHUNK; x++) {
        const i = (x / STEP) | 0, fx = (x % STEP) / STEP, q = (j * n + i) * 5, q2 = q + n * 5, wx = X0 + x;
        const a = (1 - fx) * (1 - fy), c = fx * (1 - fy), d = (1 - fx) * fy, e = fx * fy;
        const at = ((wy & 127) << 8) | (wx & 255);
        // 경계를 들쭉날쭉하게: 굵은 떨림(4px)과 잔 떨림(1px)
        const jt = (GR[(((wy >> 1) & 255) << 8) | ((wx >> 2) & 255)] + GR[((wy & 255) << 8) | (wx & 255)] * 0.6) / 408 - 0.5;
        const h = L[q] * a + L[q + 5] * c + L[q2] * d + L[q2 + 5] * e + jt * 0.012;
        const m = L[q + 1] * a + L[q + 6] * c + L[q2 + 1] * d + L[q2 + 6] * e + jt * 0.05;
        const mt = L[q + 2] * a + L[q + 7] * c + L[q2 + 2] * d + L[q2 + 7] * e + jt * 0.22;
        const rv = L[q + 3] * a + L[q + 8] * c + L[q2 + 3] * d + L[q2 + 8] * e + jt * 0.24;
        let s = L[q + 4] * a + L[q + 9] * c + L[q2 + 4] * d + L[q2 + 9] * e;
        lay(G1, at, 1);
        lay(G2, at, ramp(m, 0.53, 0.47));
        lay(DRY, at, ramp(m, 0.44, 0.37) * 0.92);
        lay(WOOD, at, ramp(m, 0.555, 0.6) * 0.9);
        lay(MUD, at, ramp(mt, 0.12, 0.34) * 0.55);
        lay(ROCK, at, ramp(mt, 0.34, 0.6) * 0.85);
        const shore = Math.min((h - jt * 0.012 - SEA) * 42, rv - jt * 0.24 - 0.42) + (GR[(((wy >> 1) & 255) << 8) | ((wx >> 3) & 255)] / 255 - 0.5) * 0.16 + jt * 0.05; // 물가에서 떨어진 정도(칸)
        if (shore < 1.1) {
          lay(SAND, at, ramp(shore, h - SEA < 0.03 ? 0.95 : 0.3, 0.02));
          if (shore < 0.12) { const k = 0.72 + ramp(shore, 0, 0.12) * 0.28; r *= k; g *= k; b *= k; } // 젖은 모래
          if (shore < 0) { s = 0.97 + (s - 1) * 0.25; lay(SHOAL, at, 1); lay(DEEP, at, ramp((SEA - h) * 42, 0.7, 2.6)); if (shore > -0.07) { r = r * 0.62 + 56; g = g * 0.62 + 62; b = b * 0.62 + 56; } }
        }
        const p = (y * CHUNK + x) * 4;
        o[p] = r * s; o[p + 1] = g * s; o[p + 2] = b * s; o[p + 3] = 255;
      }
    }
    const cv = document.createElement("canvas");
    cv.width = cv.height = CHUNK;
    cv.getContext("2d").putImageData(px, 0, 0);
    return cv;
  }
  let budget = 0;
  function chunk(cx, cy) {
    const key = cx + "," + cy;
    let c = chunks.get(key);
    if (c) { chunks.delete(key); chunks.set(key, c); return c; } // 최근에 쓴 것을 뒤로
    if (budget <= 0) return null;
    budget--;
    c = paint(cx, cy);
    chunks.set(key, c);
    if (chunks.size > 90) chunks.delete(chunks.keys().next().value);
    return c;
  }

  // ---------- 지형 위의 산·숲·유적 ----------
  const props = new Map();
  const pick = (a, r) => a[Math.min(a.length - 1, (r * a.length) | 0)];
  function propsOf(x, y) {
    const key = y * 1000 + x;
    let out = props.get(key);
    if (out) return out;
    out = [];
    const put = (n, u, v) => out.push([n, Math.round(u * TW), Math.round(v * TH)]);
    terrain(x + 0.5, y + 0.5);
    const h = F[0], m = F[1], mt = F[2], rv = F[3], q = hash(x, y, 1);
    if (h < SEA) { if (h < SEA - 0.03 && q < 0.012) put("boat", x + 0.5, y + 0.5); }
    else {
      let top = true;
      if (mt > 0.3 && rv > 1.6) {
        for (let j = -1; j <= 1 && top; j++) for (let i = -1; i <= 1; i++) if ((i || j) && hash(x + i, y + j, 1) > q) { top = false; break; }
        if (top) put(mt > 0.86 ? pick(["peak_a", "peak_b"], hash(x, y, 2)) : mt > 0.58 ? pick(["peak_b", "peak_c", "peak_d"], hash(x, y, 2)) : pick(["peak_d", "hill_a", "crag_a", "crag_b", "hill_b"], hash(x, y, 2)), x + 0.2 + hash(x, y, 3) * 0.6, y + 0.2 + hash(x, y, 4) * 0.6);
      } else if (mt > 0.06 && q < 0.07) put(pick(["hill_a", "hill_b", "crag_b"], hash(x, y, 2)), x + 0.5, y + 0.5);
      else if (q > 0.9952) put(pick(["ruins", "altar", "statue", "ruins"], hash(x, y, 2)), x + 0.5, y + 0.5);
      for (let i = 0; i < 7; i++) {
        const u = x + hash(x, y, 10 + i), v = y + hash(x, y, 20 + i), c = hash(x, y, 30 + i), k = hash(x, y, 40 + i);
        terrain(u, v);
        const w = F[1] + (noise(u * 1.3, v * 1.3) - 0.5) * 0.1;
        if (F[0] < SEA + 0.012 || F[3] < 0.75) continue;
        if (F[2] > 0.3) { const g = noise(u / 2.6 + 80, v / 2.6 + 12); if (c < (g > 0.62 ? 0.42 : 0.025)) put(k < 0.22 ? pick(["rock_a", "rock_b"], k / 0.22) : pick(["pine_a", "pine_b"], (k - 0.22) / 0.78), u, v); continue; }
        if (w > 0.56) { if (c < ramp(w, 0.55, 0.62) * 0.95) put(F[0] > 0.52 ? pick(["pine_a", "pine_b", "pine_a", "tree_a"], k) : pick(["tree_a", "tree_b", "tree_c", "pine_b", "tree_a"], k), u, v); }
        else if (w < 0.44) { if (c < 0.035 + (noise(u / 2.2 + 50, v / 2.2) > 0.68 ? 0.4 : 0)) put(pick(["olive_a", "olive_b", "cypress_a", "olive_a", "bush_b", "olive_b"], k), u, v); }
        else if (c < 0.05) put(pick(["bush_a", "bush_b", "rock_b", "tree_c", "cypress_b", "tree_b"], k), u, v);
      }
    }
    if (props.size > 9000) props.clear();
    props.set(key, out);
    return out;
  }
  const BIG = /^(peak|hill|crag|farm|hut)/;
  // 성 앞뒤로는 산과 나무를 비운다(성과 이름표가 가려지지 않게)
  function blocked(n, x, y, near) {
    return near.some((t) => {
      const dx = (x - t.px) / TW, dy = (y - t.py) / TH, w = t.wide / TW / 2;
      if (BIG.test(n)) { const half = ART[n][2] / TW / 2; return Math.abs(dx) < w + half * 0.72 && dy > -1.4 && dy < ART[n][5] / TH + 0.9; }
      return Math.abs(dx) < w + 0.25 && dy > -w * 0.9 && dy < w + 1.1;
    });
  }

  // ---------- 성 ----------
  const tierOf = (lv) => clamp(Math.floor((lv - 1) / 5) + 1, 1, 4);
  function castleOf(t) {
    const mine = !!me && t.x === me.x && t.y === me.y, lv = mine ? me.level : levels.get(t.nickname) || 0, tier = tierOf(lv || 6);
    const art = mine ? `blue_${tier}` : `red_${tier}${hash(t.x, t.y, 7) < 0.5 ? "" : "b"}`;
    return { ...t, mine, lv, tier, art, px: (t.x + 0.5) * TW, py: (t.y + 0.5) * TH, wide: ART[art][2] };
  }
  const castles = () => tiles.map(castleOf);
  let town = [];

  // ---------- 화면 ----------
  const ratio = () => window.devicePixelRatio || 1;
  const css = () => cam.k / ratio();            // 그림 1px이 화면에서 차지하는 크기
  function fitZoom() { const w = viewport.clientWidth, h = viewport.clientHeight; return Math.max(1, Math.round(clamp(Math.min(w / (TW * 6.6), h / (TH * 7.5)), 1, 2) * ratio())); }
  function resize() {
    if (!viewport || !viewport.clientWidth || !viewport.clientHeight) return;
    if (!cam.k) cam.k = fitZoom();
    const s = css();
    vw = Math.ceil(viewport.clientWidth / s) + 2;
    vh = Math.ceil(viewport.clientHeight / s) + 2;
    canvas.width = back.width = vw;
    canvas.height = back.height = vh;
    canvas.style.width = vw * s + "px";
    canvas.style.height = vh * s + "px";
    ctx.imageSmoothingEnabled = bctx.imageSmoothingEnabled = false;
    dirty = true;
    placeLabels();
  }
  function zoom(d) {
    const r = ratio(), step = Math.max(1, Math.round(r / 2));
    cam.k = clamp(cam.k + d * step, Math.max(1, Math.round(r)), Math.round(4 * r));
    resize(); moved();
  }
  const back = document.createElement("canvas"), bctx = back.getContext("2d", { alpha: false });
  function origin() { return [cam.x * TW - viewport.clientWidth / css() / 2, cam.y * TH - viewport.clientHeight / css() / 2]; }
  function draw(name, x, y, g = bctx) { const a = ART[name]; g.drawImage(sheet, a[0], a[1], a[2], a[3], x - a[4], y - a[5], a[2], a[3]); }

  let bx = 0, by = 0;
  function still(ox, oy) {
    bx = ox; by = oy; dirty = false;
    budget = chunks.size ? 3 : 99;
    for (let j = Math.floor(oy / CHUNK); j * CHUNK < oy + vh; j++) for (let i = Math.floor(ox / CHUNK); i * CHUNK < ox + vw; i++) {
      const c = chunk(i, j);
      if (c) bctx.drawImage(c, i * CHUNK - ox, j * CHUNK - oy);
      else { bctx.fillStyle = "#5d5f42"; bctx.fillRect(i * CHUNK - ox, j * CHUNK - oy, CHUNK, CHUNK); dirty = true; }
    }
    const near = town.filter((t) => t.px > ox - 240 && t.px < ox + vw + 240 && t.py > oy - 160 && t.py < oy + vh + 260), list = [];
    const x0 = Math.max(0, Math.floor(ox / TW) - 2), x1 = Math.min(W - 1, Math.ceil((ox + vw) / TW) + 2), y0 = Math.max(0, Math.floor(oy / TH) - 1), y1 = Math.min(H - 1, Math.ceil((oy + vh) / TH) + 5);
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) for (const p of propsOf(x, y)) if (!near.length || !blocked(p[0], p[1], p[2], near)) list.push(p);
    near.forEach((t) => {
      if (wet(t.x + 0.5, t.y + 0.5)) list.push(["islet", t.px, t.py - 60, t.py]); // 물 위의 성은 작은 섬에 앉힌다
      list.push([t.art, t.px, t.py]);
      const side = hash(t.x, t.y, 5) < 0.5 ? -1 : 1, fx = t.px + side * (t.wide / 2 + 16), fy = t.py + 10 + hash(t.x, t.y, 6) * 10; // 성 밖의 밭
      if (!wet(fx / TW, fy / TH) && F[2] < 0.3) list.push(["farm", Math.round(fx), Math.round(fy)]);
    });
    list.sort((a, b) => a[2] - b[2]);
    for (const p of list) draw(p[0], p[1] - ox, (p[3] || p[2]) - oy); // p[3]: 앞뒤 순서와 그리는 자리가 다를 때
  }

  // ---------- 움직이는 것 ----------
  function glints(now, ox, oy) {
    for (let y = Math.max(0, Math.floor(oy / TH)); y * TH < oy + vh && y < H; y++) for (let x = Math.max(0, Math.floor(ox / TW)); x * TW < ox + vw && x < W; x++) for (let i = 0; i < 2; i++) {
      const p = hash(x, y, 60 + i), a = Math.sin(now / 900 + p * 40);
      if (a < 0.72) continue;
      const u = x + hash(x, y, 64 + i), v = y + hash(x, y, 68 + i);
      if (!lakes(u, v)) continue;
      ctx.fillStyle = `rgba(214,226,214,${((a - 0.72) * 1.3).toFixed(2)})`;
      ctx.fillRect(Math.round(u * TW - ox), Math.round(v * TH - oy), 3 + ((p * 4) | 0), 1);
    }
  }
  const lakeMemo = new Map();
  function lakes(u, v) { const k = ((u * 64) | 0) * 100000 + ((v * 64) | 0); let q = lakeMemo.get(k); if (q === undefined) { if (lakeMemo.size > 20000) lakeMemo.clear(); terrain(u, v); q = F[0] < SEA - 0.006 || (F[3] < 0.3 && F[0] >= SEA); lakeMemo.set(k, q); } return q; }

  const INK = { attack: ["#C25A40", "#3E1C14"], reinforce: ["#86A9B8", "#1E3440"] };
  function trail(p, now, ox, oy) {
    const a = [(p.originX + 0.5) * TW - ox, (p.originY + 0.5) * TH - oy], b = [(p.targetX + 0.5) * TW - ox, (p.targetY + 0.5) * TH - oy], home = p.phase === "returning", [s, e] = home ? [b, a] : [a, b];
    const d = Math.hypot(e[0] - s[0], e[1] - s[1]) || 1, ux = (e[0] - s[0]) / d, uy = (e[1] - s[1]) / d, [c, dark] = INK[p.kind] || INK.attack, flow = calm.matches ? 0 : now / 26;
    const gate = (x, y) => { const t = town.find((c) => c.x === x && c.y === y), w = t ? t.wide / 2 + 6 : 12; return 1 / Math.hypot(ux / w, uy / (w * 0.6)); }; // 성벽 밖에서 시작하고 성벽 앞에서 끝난다
    const from = gate(p.originX, p.originY), to = gate(p.targetX, p.targetY);
    for (let q = home ? to : from, end = d - (home ? from : to); q < end; q += 8) {
      const x = Math.round(s[0] + ux * q), y = Math.round(s[1] + uy * q);
      if (x < -6 || y < -6 || x > vw + 6 || y > vh + 6) continue;
      const w = (((q - flow) % 64) + 64) % 64; // 밝은 점이 가는 방향으로 흐른다
      ctx.globalAlpha = home ? 0.55 : 0.9;
      ctx.fillStyle = dark; ctx.fillRect(x - 1, y, 4, 2);
      ctx.fillStyle = w < 9 ? "#F6E3BE" : c; ctx.fillRect(x - 1, y - 1, 3, 2);
    }
    ctx.globalAlpha = 1;
  }
  const RANK = [[-19, 1], [-9, 6], [1, 11], [-8, -6], [11, 4], [2, -11], [13, -7]];
  function squad(s, now, ox, oy) {
    const p = spot(s), x = Math.round(p.x * TW - ox), y = Math.round(p.y * TH - oy);
    if (x < -40 || y < -40 || x > vw + 40 || y > vh + 40) return;
    const sea = wet(p.x, p.y), right = p.dx >= 0;
    const one = (n, a, b, flip) => { ctx.save(); ctx.translate(x + a, y + b); if (flip) ctx.scale(-1, 1); draw(n, 0, 0, ctx); ctx.restore(); };
    if (sea) { const q = Math.round(Math.sin(now / 500)); one("boat", -12, q, !right); one("boat", 12, 6 - q, !right); }
    else {
      const backs = p.dy < 0;
      RANK.map(([a, b], i) => [a, b, i]).sort((m, n) => m[1] - n[1]).forEach(([a, b, i]) => one(`${s.enemy ? "red" : "blue"}_${backs ? "b" : "f"}${calm.matches ? 0 : (((now / 140) | 0) + i) & 3}`, a, b, backs ? !right : right));
    }
    ctx.fillStyle = "#33241d"; ctx.fillRect(x, y - 27, 1, 24);
    pennant(x + 1, y - 27, now, s.enemy ? ["#A8402F", "#7C2B21"] : ["#3F6B94", "#2C4C6C"], 9, 6);
  }
  function pennant(x, y, now, [c, d], w, h) { for (let i = 0; i < w; i++) { const q = calm.matches ? 0 : Math.round(Math.sin(now / 170 - i * 0.8) * (i / w) * 1.4), t = Math.max(1, Math.round(h * (1 - (i / w) * 0.55))); ctx.fillStyle = (i + ((now / 170) | 0)) % 5 < 2 ? d : c; ctx.fillRect(x + i, y + q + ((h - t) >> 1), 1, t); } }
  // 돌아오는 길과 회군은 남은 시간으로 자리를 정한다
  function spot(s) {
    const total = Math.max(1000, s.arriveAt - s.departAt), k = s.phase === "returning" ? clamp((s.returnArriveAt - Date.now()) / total, 0, 1) : clamp((Date.now() - s.departAt) / total, 0, 1), dx = s.targetX - s.originX, dy = s.targetY - s.originY, d = s.phase === "returning" ? -1 : 1;
    const len = Math.hypot(dx, dy) || 1, k2 = clamp(k, Math.min(0.5, 1 / len), Math.max(0.5, 1 - 1 / len)); // 성 안에 파묻히지 않게 문 앞에서 멈춘다
    return { x: s.originX + 0.5 + dx * k2, y: s.originY + 0.5 + dy * k2, dx: dx * d, dy: dy * d };
  }
  function shield(t, now, ox, oy) {
    const x = t.px - ox, y = t.py - oy, r = t.wide / 2 + 2, hgt = r * 0.72, beat = calm.matches ? 0.5 : 0.5 + 0.5 * Math.sin(now / 1100 + t.x);
    const g = ctx.createRadialGradient(x, y - hgt * 0.1, r * 0.55, x, y - hgt * 0.1, r);
    g.addColorStop(0, "rgba(150,196,204,0)"); g.addColorStop(0.82, `rgba(158,204,210,${0.1 + beat * 0.05})`); g.addColorStop(1, `rgba(206,232,226,${0.3 + beat * 0.14})`);
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.ellipse(x, y, r, hgt, 0, Math.PI, 0); ctx.ellipse(x, y, r, r * 0.5, 0, 0, Math.PI); ctx.fill();
    ctx.fillStyle = `rgba(222,238,228,${0.35 + beat * 0.3})`;
    for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2; ctx.fillRect(Math.round(x + Math.cos(a) * r), Math.round(y + Math.sin(a) * r * 0.5), 2, 1); }
  }
  function marker(x, y, ox, oy, color, grow) {
    const a = Math.round(x * TW - ox) - grow, b = Math.round(y * TH - oy) - grow, w = TW + grow * 2, h = TH + grow * 2;
    [[a, b, 1, 1], [a + w, b, -1, 1], [a, b + h, 1, -1], [a + w, b + h, -1, -1]].forEach(([p, q, i, j]) => { ctx.fillStyle = "rgba(20,16,12,.55)"; ctx.fillRect(p - (i < 0 ? 9 : 0), q + (j < 0 ? 0 : 1), 9, 2); ctx.fillStyle = color; ctx.fillRect(p - (i < 0 ? 9 : 0), q - (j < 0 ? 1 : 0), 9, 2); ctx.fillRect(p - (i < 0 ? 2 : 0), q - (j < 0 ? 6 : 0), 2, 6); });
  }
  // 전투 순간: 지나간 방향으로 잔상이 남는 칼자국(tools/art/slash.py)을 성 위에 몇 번 겹쳐 그린다
  const CUTS = [[0, -6, -26], [0.28, 14, -12], [0.62, -16, -8], [0.95, 2, -20]];
  function clash(c, now, ox, oy) {
    const t = (now - c.at) / 1000, x = Math.round((c.x + 0.5) * TW - ox), y = Math.round((c.y + 0.5) * TH - oy);
    CUTS.forEach(([at, dx, dy], i) => {
      const f = Math.floor((t - at) * 13);
      if (f < 0 || f > 11 || !slash) return;
      ctx.save(); ctx.translate(x + dx, y + dy); if (i % 2) ctx.scale(-1, 1);
      ctx.drawImage(slash, f * 64, 0, 64, 64, -32, -32, 64, 64);
      ctx.restore();
    });
    return t < 2;
  }

  // 구름 그늘
  let cloud = null;
  function clouds(now, ox, oy, amount) {
    if (!cloud) {
      cloud = document.createElement("canvas"); cloud.width = 256; cloud.height = 128;
      const g = cloud.getContext("2d"), d = g.createImageData(256, 128), wrap = (x, y, f) => { const a = x / 256, b = y / 128; return (noise(a * f, b * f) * (1 - a) + noise((a - 1) * f, b * f) * a) * (1 - b) + (noise(a * f, (b - 1) * f) * (1 - a) + noise((a - 1) * f, (b - 1) * f) * a) * b; };
      for (let y = 0; y < 128; y++) for (let x = 0; x < 256; x++) { const p = (y * 256 + x) * 4; d.data[p] = 22; d.data[p + 1] = 26; d.data[p + 2] = 40; d.data[p + 3] = ramp(wrap(x, y, 5) * 0.65 + wrap(x, y, 11) * 0.35, 0.5, 0.64) * 255; }
      g.putImageData(d, 0, 0);
    }
    const w = 1024, h = 512, t = calm.matches ? 0 : now / 90, sx = (((ox - t) % w) + w) % w, sy = (((oy - t * 0.2) % h) + h) % h;
    ctx.globalAlpha = amount; ctx.imageSmoothingEnabled = true;
    for (let y = -sy; y < vh; y += h) for (let x = -sx; x < vw; x += w) ctx.drawImage(cloud, x, y, w, h);
    ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = false;
  }

  function frame(now) {
    if (!running) return;
    requestAnimationFrame(frame);
    const dt = Math.min(50, now - last); last = now;
    if (cam.to) { const k = 1 - Math.pow(0.0018, dt / 420); cam.x += (cam.to.x - cam.x) * k; cam.y += (cam.to.y - cam.y) * k; if (Math.hypot(cam.to.x - cam.x, cam.to.y - cam.y) < 0.02) { cam.x = cam.to.x; cam.y = cam.to.y; cam.to = null; } moved(); }
    else if (!drag && Math.hypot(cam.vx, cam.vy) > 0.0004) { cam.x += cam.vx * dt; cam.y += cam.vy * dt; const f = Math.pow(0.0045, dt / 1000); cam.vx *= f; cam.vy *= f; moved(); }
    if (!sheet || !soil || !vw) return;
    const [fx, fy] = origin(), ox = Math.floor(fx), oy = Math.floor(fy), shift = ox !== bx || oy !== by, act = clashes.length > 0;
    canvas.style.transform = `translate(${(-(fx - ox) * css()).toFixed(2)}px, ${(-(fy - oy) * css()).toFixed(2)}px)`;
    if (!shift && !dirty && !act && now - drawn < (calm.matches ? 1000 : 55)) return; // 가만히 있을 때는 초당 18번이면 충분하다
    drawn = now;
    if (shift || dirty) still(ox, oy);
    const jolt = act && !calm.matches ? Math.round(Math.sin(now / 17) * 2 * Math.max(0, 1 - (now - clashes[0].at) / 700)) : 0;
    ctx.drawImage(back, jolt, 0);
    const sky = window.CitySky && window.CitySky.light ? window.CitySky.light() : { tint: [255, 252, 244], night: 0, dusk: 0, dawn: 0 };
    glints(now, ox, oy);
    routes.forEach((p) => trail(p, now, ox, oy));
    squads.forEach((s) => squad(s, now, ox, oy));
    clouds(now, ox, oy, 0.2 - sky.night * 0.08);
    const near = town.filter((t) => t.px > ox - 100 && t.px < ox + vw + 100 && t.py > oy - 80 && t.py < oy + vh + 90);
    ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = `rgb(${sky.tint.map(Math.round)})`; ctx.fillRect(0, 0, vw, vh);
    const lit = Math.min(1, sky.night + sky.dusk * 0.5 + sky.dawn * 0.3);
    if (lit > 0.02) { ctx.globalCompositeOperation = "lighter"; near.forEach((t) => { ctx.globalAlpha = lit * (0.9 + 0.1 * Math.sin(now / 130 + t.x * 9)); draw("glow_" + t.art.replace(/^\w+_/, ""), t.px - ox, t.py - oy, ctx); }); ctx.globalAlpha = 1; }
    ctx.globalCompositeOperation = "source-over";
    const wall = Date.now();
    near.forEach((t) => { if (t.protectedUntil > wall) shield(t, now, ox, oy); });
    if (hover && !drag) marker(hover.x, hover.y, ox, oy, "rgba(236,232,216,.6)", 0);
    if (picked) marker(picked.x, picked.y, ox, oy, "#F3E6B8", 2 + Math.round(1 + Math.sin(now / 260)));
    clashes = clashes.filter((c) => clash(c, now, ox, oy));
    if (squads.length) placeSquads();
  }

  // ---------- 이름표: 성마다 누를 수 있는 단추 하나 ----------
  let shownKey = "";
  function placeLabels() {
    if (!labels || !cam.k) return;
    const s = css(), left = cam.x * TW * s - viewport.clientWidth / 2, top = cam.y * TH * s - viewport.clientHeight / 2;
    labels.style.transform = `translate(${-left.toFixed(1)}px, ${-top.toFixed(1)}px)`;
    const b = view(), list = town.filter((t) => t.x >= b.x0 - 2 && t.x <= b.x1 + 2 && t.y >= b.y0 - 2 && t.y <= b.y1 + 4), now = Date.now();
    const key = cam.k + "|" + list.map((t) => [t.x, t.y, t.nickname, t.lv, t.protectedUntil > now, t.art]).join(";") + "|" + squads.map((q) => q.id);
    if (key === shownKey) return;
    shownKey = key;
    const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.at : null;
    labels.textContent = "";
    list.forEach((t) => {
      const a = ART[t.art], e = document.createElement("button"), safe = t.protectedUntil > now;
      e.type = "button"; e.className = "wm-castle" + (t.mine ? " me" : "") + (safe ? " protected" : ""); e.dataset.x = t.x; e.dataset.y = t.y; e.dataset.at = t.x + "," + t.y;
      e.style.cssText = `left:${((t.px - a[2] * 0.42) * s).toFixed(1)}px;top:${((t.py - a[5] * 0.9) * s).toFixed(1)}px;width:${(a[2] * 0.84 * s).toFixed(1)}px;height:${(a[3] * 0.92 * s).toFixed(1)}px`;
      const n = document.createElement("span"); n.className = "wm-name"; n.textContent = t.nickname || "";
      if (t.lv) { const l = document.createElement("small"); l.textContent = "Lv." + t.lv; n.prepend(l, " "); }
      e.setAttribute("aria-label", `${t.mine ? "내 성 " : ""}${t.nickname || ""} (${t.x}, ${t.y})${safe ? " 보호 중" : ""}`);
      e.appendChild(n); labels.appendChild(e);
      if (focus === e.dataset.at) e.focus({ preventScroll: true });
    });
    squads.forEach((q) => { const e = document.createElement("div"); e.className = "wm-squad" + (q.enemy ? " enemy" : ""); e.dataset.id = q.id; labels.appendChild(e); });
    placeSquads();
  }
  function placeSquads() {
    const s = css();
    squads.forEach((q) => { const e = labels.querySelector(`.wm-squad[data-id="${q.id}"]`); if (!e) return; const p = spot(q), text = q.label(); if (e.textContent !== text) e.textContent = text; e.style.transform = `translate(${(p.x * TW * s).toFixed(1)}px, ${((p.y * TH - 32) * s).toFixed(1)}px) translate(-50%, -100%)`; });
  }

  // ---------- 조작 ----------
  function limit() { cam.x = clamp(cam.x, 0, W); cam.y = clamp(cam.y, 0, H); }
  function moved() { limit(); placeLabels(); if (hooks.move) hooks.move(); }
  const tileAt = (e) => { const r = viewport.getBoundingClientRect(), s = css(); return { x: Math.floor(cam.x + (e.clientX - r.left - r.width / 2) / s / TW), y: Math.floor(cam.y + (e.clientY - r.top - r.height / 2) / s / TH) }; };
  const inside = (t) => t.x >= 0 && t.y >= 0 && t.x < W && t.y < H;
  let drag = null;
  const fingers = new Map();
  function setup() {
    viewport.addEventListener("pointerdown", (e) => {
      if (!me || e.button > 0) return;
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
      cam.to = null; cam.vx = cam.vy = 0;
      if (fingers.size === 2) { const [a, b] = [...fingers.values()]; drag = { far: true, pinch: Math.hypot(a[0] - b[0], a[1] - b[1]), k: cam.k }; return; }
      drag = { x: e.clientX, y: e.clientY, t: performance.now(), far: false, sx: e.clientX, sy: e.clientY };
    });
    window.addEventListener("pointermove", (e) => {
      if (!drag || !fingers.has(e.pointerId)) return;
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
      if (drag.pinch) { const [a, b] = [...fingers.values()]; if (!b) return; const r = ratio(), k = clamp(Math.round(drag.k * Math.hypot(a[0] - b[0], a[1] - b[1]) / drag.pinch), Math.max(1, Math.round(r)), Math.round(4 * r)); if (k !== cam.k) { cam.k = k; resize(); moved(); } return; }
      if (!drag.far && Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy) < 6) return;
      if (!drag.far) { drag.far = true; viewport.classList.add("dragging"); }
      const s = css(), dx = (drag.x - e.clientX) / s / TW, dy = (drag.y - e.clientY) / s / TH, now = performance.now(), dt = Math.max(1, now - drag.t);
      cam.x += dx; cam.y += dy; cam.vx = cam.vx * 0.6 + (dx / dt) * 0.4; cam.vy = cam.vy * 0.6 + (dy / dt) * 0.4;
      drag.x = e.clientX; drag.y = e.clientY; drag.t = now;
      moved();
    });
    const up = (e) => {
      if (!fingers.delete(e.pointerId) || !drag) return;
      if (fingers.size) { const [a] = [...fingers.values()]; drag = { x: a[0], y: a[1], sx: a[0], sy: a[1], t: performance.now(), far: true }; cam.vx = cam.vy = 0; return; }
      if (calm.matches || performance.now() - drag.t > 90 || drag.pinch) cam.vx = cam.vy = 0;
      setup.far = drag.far; drag = null; viewport.classList.remove("dragging");
    };
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", up);
    viewport.addEventListener("click", (e) => {
      if (setup.far && e.detail) { setup.far = false; return; } // 끌어 옮긴 뒤에 따라오는 클릭
      if (!me) return;
      const c = e.target.closest(".wm-castle"), t = c ? { x: +c.dataset.x, y: +c.dataset.y } : tileAt(e);
      if (inside(t) && hooks.pick) hooks.pick(t.x, t.y);
    });
    viewport.addEventListener("wheel", (e) => { if (!me) return; e.preventDefault(); const now = performance.now(); if (now - (setup.wheel || 0) < 130) return; setup.wheel = now; zoom(e.deltaY < 0 ? 1 : -1); }, { passive: false });
    viewport.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch" || !me || drag) { hover = null; chip.hidden = true; return; }
      const t = tileAt(e); hover = inside(t) ? t : null; chip.hidden = !hover;
      if (hover) { const r = viewport.getBoundingClientRect(); chip.textContent = `${t.x}, ${t.y}`; chip.style.transform = `translate(${e.clientX - r.left + 16}px, ${e.clientY - r.top + 18}px)`; }
    });
    viewport.addEventListener("pointerleave", () => { hover = null; chip.hidden = true; });
    viewport.addEventListener("keydown", (e) => { const d = { ArrowLeft: [-2, 0], ArrowRight: [2, 0], ArrowUp: [0, -2], ArrowDown: [0, 2] }[e.key]; if (!d || !me) return; e.preventDefault(); const a = cam.to || cam; center(a.x + d[0], a.y + d[1], true); });
  }
  function center(x, y, smooth) {
    x = clamp(x, 0, W); y = clamp(y, 0, H); cam.vx = cam.vy = 0;
    if (smooth && !calm.matches && Math.hypot(x - cam.x, y - cam.y) < 45) { cam.to = { x, y }; return; }
    cam.to = null; cam.x = x; cam.y = y; moved();
  }
  const half = () => (cam.k && viewport ? [viewport.clientWidth / css() / TW / 2, viewport.clientHeight / css() / TH / 2] : [7, 7]);
  function view() { const [a, b] = half(); return { x0: cam.x - a, y0: cam.y - b, x1: cam.x + a, y1: cam.y + b }; }

  // 작은 지도의 땅: 같은 지형 함수를 칸마다 한 점으로 찍는다
  function minimap(c) {
    c.width = W; c.height = H;
    const g = c.getContext("2d"), d = g.createImageData(W, H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      terrain(x + 0.5, y + 0.5);
      let q = F[0] < SEA ? [58, 84, 90] : F[3] < 0.5 ? [82, 108, 104] : F[2] > 0.3 ? [122, 114, 98] : F[1] > 0.565 ? [68, 78, 50] : F[1] < 0.43 ? [134, 120, 82] : [98, 102, 66];
      const s = 0.9 + 0.2 * hash(x, y, 9), p = (y * W + x) * 4;
      d.data[p] = q[0] * s; d.data[p + 1] = q[1] * s; d.data[p + 2] = q[2] * s; d.data[p + 3] = 255;
    }
    g.putImageData(d, 0, 0);
  }

  function load() {
    if (load.on) return;
    load.on = true;
    const get = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
    get("assets/worldmap/soil.webp").then((i) => { const c = document.createElement("canvas"); c.width = i.width; c.height = i.height; const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(i, 0, 0); soil = g.getImageData(0, 0, i.width, i.height).data; dirty = true; }).catch(() => { load.on = false; });
    get("assets/ui/slash.webp").then((i) => { slash = i; }).catch(() => {});
    get("assets/worldmap/sprites.webp").then((i) => { sheet = i; dirty = true; }).catch(() => { load.on = false; });
  }
  return {
    init(o) {
      ({ field, viewport } = o); hooks = o;
      canvas = document.createElement("canvas"); canvas.className = "wm-canvas"; ctx = canvas.getContext("2d", { alpha: false });
      labels = document.createElement("div"); labels.className = "wm-labels";
      chip = document.createElement("div"); chip.className = "wm-chip"; chip.hidden = true;
      field.append(canvas, labels, chip);
      setup();
      new ResizeObserver(resize).observe(viewport);
    },
    // 화면이 열려 있는 동안만 그린다
    run(on) { if (on && !running) { load(); running = true; last = performance.now(); resize(); requestAnimationFrame(frame); } else if (!on) { running = false; fingers.clear(); drag = null; } },
    world(w, h, mine) { if (w && h && (w !== W || h !== H)) { W = w; H = h; chunks.clear(); props.clear(); lakeMemo.clear(); dirty = true; } me = mine; },
    sync(d) {
      tiles = d.tiles; levels = d.levels; routes = d.routes; squads = d.squads;
      const next = castles(), key = (a) => a.map((t) => t.x + "," + t.y + t.art).join(";");
      if (key(next) !== key(town)) dirty = true;
      town = next; placeLabels();
    },
    select(t) { picked = t; },
    clash(x, y) { clashes.push({ x, y, at: performance.now() }); },
    center, view, zoom, resize, minimap, camera: cam,
  };
})();
