// 지도 위 실시간 전투 — 판정은 game.js가 1초마다 내리고, 여기서는 그 결과(beat)를 병사와 몬스터의 동작으로 옮긴다.
// 전투마다 캔버스 한 장을 몬스터 발밑에 맞춰 도시 지도 위에 올린다. 게임 상태는 읽지도 바꾸지도 않는다.
window.BattleStage = (() => {
  "use strict";
  const W = 420, H = 330, OX = 210, OY = 214; // 캔버스 크기와 몬스터 발이 놓이는 자리
  const CELL_W = 44, CELL_H = 46, ACT = { walk: 0, drill: 2, bow: 4, guard: 6, salute: 8 }; // assets/folk/soldier.png의 행
  // 싸우는 방식: 몸으로 덮치기, 내려찍기, 날아서 덮치기, 화살, 독, 석화 눈빛, 불, 벼락, 어둠
  const STYLE = {
    satyr: "lunge", empusa: "lunge", karkinos: "lunge", minotaur: "slam", cyclops: "slam", gigantes: "slam", cronus: "slam", harpy: "swoop", griffin: "swoop", centaur: "arrow",
    lamia: "venom", echidna: "venom", hydra: "venom", gorgon: "gaze", medusa: "gaze", cerberus: "fire", typhon: "fire", uranus: "bolt", chaos: "dark",
  };
  const DUR = { lunge: 520, slam: 620, swoop: 760, arrow: 480, venom: 560, gaze: 700, fire: 720, bolt: 620, dark: 600 };
  const STRIKE = { lunge: 230, slam: 330, swoop: 380, arrow: 200, venom: 220, gaze: 240, fire: 220, bolt: 260, dark: 220 }; // 공격이 나가는 순간
  // 자리: 앞사람부터. 병사가 적으면 앞의 몇 자리만 쓴다. 셋째 값이 1이면 궁수
  const POST = [[-34, 39], [27, 41], [-60, 26], [55, 27], [-4, 45], [-98, 22, 1], [94, 24, 1], [-78, 6], [76, 4], [-114, 2, 1], [-20, 56], [42, 55], [112, 6, 1], [-82, 42]];

  // 쓰러지는 동작(assets/monsters/fall, 7칸)의 칸마다 머무는 시간(ms). 셋째·넷째 칸이 무릎을 꿇고 버티는 순간이다
  const FALL = {
    man: [90, 80, 300, 230, 80, 70], back: [80, 80, 70, 70, 70, 70],
    biped: [170, 120, 520, 420, 110, 90], heavy: [220, 170, 680, 520, 140, 110], bird: [150, 110, 110, 90, 260, 110], snake: [180, 140, 420, 340, 130, 110],
    quad: [180, 130, 460, 420, 130, 110], crab: [180, 130, 430, 330, 140, 130], heads: [230, 230, 230, 230, 230, 260], void: [240, 200, 170, 140, 120, 110],
  };
  const DEATH = { satyr: "biped", minotaur: "biped", empusa: "biped", cyclops: "heavy", gigantes: "heavy", cronus: "heavy", uranus: "heavy", harpy: "bird", karkinos: "crab", hydra: "heads", chaos: "void", centaur: "quad", griffin: "quad", cerberus: "quad" };
  const fallOf = (key) => FALL[DEATH[key] || "snake"], sum = (l) => l.reduce((a, b) => a + b, 0);
  const fallAt = (list, t) => { let i = 0; while (i < list.length && t >= list[i]) t -= list[i++]; return i; };

  let layer = null, last = 0, soldier = null, soldierFall = null, slash = null;
  const fights = new Map(), foes = {};
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const rand = (a, b) => a + Math.random() * (b - a), pick = (l) => l[Math.floor(Math.random() * l.length)], clamp = (v) => Math.max(0, Math.min(1, v));
  const ease = (t) => t * t * (3 - 2 * t);
  const load = (src) => { const i = new Image(); i.src = src; return i; };
  const canvas = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });

  // 몬스터 그림을 몸과 그림자로 나눈다(그림자는 반투명) — 뛰어오르거나 넘어질 때 그림자는 땅에 남는다
  function foeArt(key) {
    if (foes[key]) return foes[key];
    const art = (foes[key] = { ready: false }), img = load(`assets/monsters/${key}.png`);
    img.onload = () => {
      const w = img.width, h = img.height, big = w > 200;
      const cut = (fn) => { const c = canvas(w, h), x = c.getContext("2d"); x.drawImage(img, 0, 0); const d = x.getImageData(0, 0, w, h); for (let i = 0; i < d.data.length; i += 4) fn(d.data, i); x.putImageData(d, 0, 0); return c; };
      let x0 = w, x1 = 0, y0 = h;
      art.body = cut((d, i) => { if (d[i + 3] < 230) d[i + 3] = 0; else { const p = i / 4, x = p % w, y = (p / w) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; } });
      art.shade = cut((d, i) => { if (d[i + 3] >= 230) d[i + 3] = 90; d[i] = d[i + 1] = 16; d[i + 2] = 12; });
      art.flash = cut((d, i) => { if (d[i + 3] < 230) d[i + 3] = 0; else { d[i] = 255; d[i + 1] = 244; d[i + 2] = 220; } });
      Object.assign(art, { w, h, big, ax: big ? 112 : 84, ay: big ? 150 : 112, half: (x1 - x0) / 2, mid: (x0 + x1) / 2 - (big ? 112 : 84) });
      art.tall = art.ay - y0;
      art.fall = load(`assets/monsters/fall/${key}.webp`);
      art.ready = true;
    };
    return art;
  }

  // ---------- 전투 하나 ----------
  function open(o) {
    const cv = canvas(W, H), el = document.createElement("div");
    cv.className = "fight-canvas";
    cv.style.cssText = `left:${o.x - OX}px;top:${o.y - OY}px`;
    el.className = "fight-ui";
    el.style.cssText = `left:${o.x}px;top:${o.y}px`;
    el.innerHTML = `<div class="fight-bar foe"><span><b></b><em></em></span><i><u></u><u></u></i></div><div class="fight-bar army"><span><b></b><em></em></span><i><u></u><u></u></i></div>`;
    const glow = document.createElement("div"); // 밤에는 병사들이 든 횃불이 싸움터를 비춘다
    glow.className = "fight-glow";
    glow.style.cssText = `left:${o.x}px;top:${o.y}px`;
    layer.append(cv, glow, el);
    const art = foeArt(o.art), k = o.big ? 1.22 : 1, now = performance.now(), from = o.from;
    const troop = (p, i) => {
      const bow = !!p[2];
      const hx = Math.round(p[0] * k + rand(-4, 4)), hy = Math.round(p[1] * (o.big ? 1.12 : 1) + rand(-3, 3));
      return { hx, hy, bow, x: from[0] * 64 + rand(-16, 16), y: from[1] * 64 + rand(-9, 9), delay: rand(0, 220) + i * 25, speed: rand(0.13, 0.17), clock: rand(0, 400), kx: 0, ky: 0, act: "walk" };
    };
    const f = { o, cv, el, glow, x: cv.getContext("2d"), art, born: now, foe: o.foe, army: o.army, todo: [], bits: [], shots: [], marks: [], beams: [], kick: 0, kickX: 0, flash: 0, shake: 0, hit: null, state: "fight",
      troops: POST.slice(0, o.crowd).map(troop) };
    // 전투 중간에 들어왔으면 이미 쓰러진 만큼 빼고 자리에 세운다
    if (o.elapsed > 1) { f.born = now - 2000; f.troops.forEach((s) => { s.x = s.hx; s.y = s.hy; s.delay = 0; }); }
    f.troops.sort(() => Math.random() - 0.5).slice(standing(f)).forEach((s) => { s.gone = true; });
    fights.set(o.key, f);
    bars(f, o);
    if (!last) { last = performance.now(); requestAnimationFrame(loop); }
    return f;
  }
  const standing = (f) => (f.army <= 0 ? 0 : Math.max(1, Math.ceil(f.troops.length * f.army - 0.01)));
  const alive = (f) => f.troops.filter((s) => !s.gone && !s.dead);
  const later = (f, ms, fn) => f.todo.push({ at: performance.now() + ms, fn });
  function bars(f, o) {
    const [a, b] = f.el.children, tall = f.art.tall || (o.big ? 130 : 96);
    a.style.top = `${-Math.round(tall + 12)}px`;
    b.style.top = `${o.big ? 92 : 84}px`;
    const set = (box, name, note, v) => {
      const [t, bar] = box.children;
      if (t.firstChild.textContent !== name) t.firstChild.textContent = name;
      if (t.lastChild.textContent !== note) t.lastChild.textContent = note;
      bar.children[0].style.width = bar.children[1].style.width = `${(clamp(v) * 100).toFixed(1)}%`;
      bar.classList.toggle("low", v < 0.3);
    };
    set(a, o.name, o.time, o.foe);
    set(b, o.squad, o.men, o.army);
    const sky = window.CitySky && CitySky.light();
    f.glow.style.opacity = sky ? Math.max(sky.night, sky.dusk * 0.35).toFixed(2) : 0;
  }
  function float(f, x, y, html, cls) {
    const n = document.createElement("div");
    n.className = `fight-pop ${cls}`;
    n.style.left = `${Math.round(x)}px`;
    n.style.top = `${Math.round(y)}px`;
    n.innerHTML = html;
    f.el.appendChild(n);
    setTimeout(() => n.remove(), 1300);
  }

  // ---------- 튀는 것들 ----------
  function spray(f, x, y, n, cols, o = {}) {
    for (let i = 0; i < n; i++) {
      const a = o.dir === undefined ? rand(0, 6.28) : o.dir + rand(-0.6, 0.6), v = rand(0.3, 1) * (o.v || 0.09);
      f.bits.push({ x: x + rand(-2, 2), y: y + rand(-2, 2), vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.8 - (o.up || 0), g: o.g === undefined ? 0.00022 : o.g, t: 0, life: rand(0.6, 1) * (o.life || 420), c: pick(cols), s: Math.random() < (o.fat || 0.3) ? 2 : 1 });
    }
  }
  function ring(f, x, y, r, cols = ["#A8926E", "#8E7A5A", "#C4B086"]) {
    for (let i = 0; i < 46; i++) { const a = rand(0, 6.28), v = r / 420 * rand(0.35, 1.15), q = rand(4, 14); f.bits.push({ x: x + Math.cos(a) * q, y: y + Math.sin(a) * q * 0.5, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.5, g: -0.00002, drag: 0.94, t: 0, life: rand(300, 780), c: pick(cols), s: pick([1, 1, 2, 2, 3]) }); }
  }
  const SPARK = ["#FFF3CF", "#F2D98C", "#D98E45"], BLOOD = ["#7E2A20", "#A8402E", "#5C1D18"], FIRE = ["#FFE9A8", "#F2A53C", "#D9622B", "#8E3320"], VENOM = ["#B9D86A", "#7FA83C", "#4E7430"], NIGHT = ["#C9A6E8", "#7A4FA8", "#3B2459"], SKYBOLT = ["#F4F7FF", "#BBD0F2", "#7C98CC"];
  const bodyAt = (f, side = rand(-1, 1)) => [(f.art.mid || 0) + side * (f.art.half || 34) * 0.55, -(f.art.tall || 90) * rand(0.22, 0.6)];
  const headAt = (f) => [(f.art.mid || 0) * 0.6, -(f.art.tall || 90) * 0.74];

  // ---------- 한 박자(1초): 부대가 먼저 치고 몬스터가 되받는다 ----------
  function beat(key, e) {
    const f = fights.get(key);
    if (!f || f.state !== "fight") return;
    f.foe = e.foe;
    f.army = e.army;
    if (calm.matches || document.hidden || !f.art.ready) { fall(f, []); return; }
    const men = alive(f), wait = performance.now() - f.born < 900 ? 420 : 0;
    men.forEach((s) => {
      if (!s.bow && Math.random() < 0.3) return; // 모두 한꺼번에 찌르지 않는다
      later(f, wait + rand(0, s.bow ? 240 : 420), () => (s.dead || f.state !== "fight" ? null : s.bow ? shoot(f, s) : thrust(f, s)));
    });
    later(f, wait + 300, () => {
      const [x, y] = [(f.art.mid || 0) + rand(-16, 16), -(f.art.tall || 90) * (e.crit ? 0.62 : rand(0.34, 0.5))];
      float(f, x, y, `${e.crit && e.hero ? `<small>${e.hero}</small>` : ""}${e.hitFoe.toLocaleString()}`, e.crit ? "crit" : "dealt");
      if (!e.crit) return;
      f.marks.push({ x: f.art.mid || 0, y: -(f.art.tall || 90) * 0.42, t0: performance.now(), mir: Math.random() < 0.5 });
      f.shake = performance.now() + 140;
      later(f, 110, () => { hurt(f, rand(-1, 1), 6); spray(f, ...bodyAt(f), 16, SPARK, { v: 0.16 }); });
    });
    if (e.foe > 0) later(f, wait + rand(430, 520), () => f.state === "fight" && attack(f, e));
  }
  function thrust(f, s) {
    s.atk = performance.now();
    later(f, 170, () => { const side = Math.sign(s.hx) * rand(0.2, 1); hurt(f, -side, 2); spray(f, ...bodyAt(f, side), 5, Math.random() < 0.5 ? SPARK : BLOOD, { v: 0.1 }); });
  }
  function shoot(f, s) {
    s.atk = performance.now();
    later(f, 230, () => { const [x, y] = bodyAt(f); f.shots.push({ kind: "arrow", x0: s.x + Math.sign(-s.hx) * 6, y0: s.y - 20, x1: x, y1: y, arc: 26, t0: performance.now(), ms: 260, hit: () => { hurt(f, 0, 1); spray(f, x, y, 4, SPARK, { v: 0.08 }); } }); });
  }
  function hurt(f, dir, px) { f.kick = performance.now(); f.kickX = dir * px; if (px > 4) f.flash = f.kick + 70; }

  function attack(f, e) {
    const men = alive(f);
    if (!men.length) return;
    const kind = STYLE[f.o.art] || "lunge", strong = e.strong, main = pick(men.filter((s) => !s.bow).length ? men.filter((s) => !s.bow) : men);
    const wide = strong || kind === "slam" || kind === "fire" ? 4 : 2;
    const prey = [...men].sort((a, b) => Math.hypot(a.hx - main.hx, a.hy - main.hy) - Math.hypot(b.hx - main.hx, b.hy - main.hy)).slice(0, wide);
    f.hit = { kind, t0: performance.now(), x: main.x, y: main.y, strong };
    const land = (ms) => later(f, ms, () => {
      if (e.lost) float(f, main.x, main.y - 34, e.lost, strong ? "ouch strong" : "ouch");
      prey.forEach((s) => { const d = Math.hypot(s.x, s.y) || 1, p = strong ? 15 : 9; s.kx = s.x / d * p; s.ky = s.y / d * p * 0.7; s.knock = performance.now(); });
      fall(f, prey);
    });
    const t = STRIKE[kind], [hx, hy] = headAt(f);
    if (kind === "slam") later(f, t, () => { const x = main.x * 0.55, y = Math.max(14, main.y * 0.6); ring(f, x, y, strong ? 74 : 50); spray(f, x, y, 14, ["#6E5238", "#8C6C48", "#A8926E"], { up: 0.12, v: 0.1 }); f.shake = performance.now() + (strong ? 260 : 170); land(30); });
    else if (kind === "lunge" || kind === "swoop") later(f, t, () => { spray(f, main.x, main.y - 14, 9, BLOOD, { v: 0.13 }); spray(f, main.x, main.y, 6, ["#A8926E", "#8E7A5A"], { up: 0.05 }); f.marks.push({ x: main.x * 0.86, y: main.y - 18, t0: performance.now(), mir: main.x > 0, foe: true }); land(0); });
    else if (kind === "gaze") later(f, t, () => { prey.forEach((s) => f.beams.push({ s, x: hx, y: hy, t0: performance.now(), ms: 330 })); later(f, 200, () => prey.forEach((s) => { s.stone = performance.now() + 900; spray(f, s.x, s.y - 14, 6, ["#C2B8A2", "#8E8472"]); })); land(200); });
    else if (kind === "bolt") later(f, t, () => { prey.slice(0, 2).forEach((s) => { const path = []; let x = s.x + rand(-20, 20); for (let y = -OY; y < s.y - 6; y += 13) { path.push([x, y]); x += rand(-9, 9) + (s.x - x) * 0.22; } path.push([s.x, s.y]); f.beams.push({ path, t0: performance.now(), ms: 170 }); ring(f, s.x, s.y, 26, SKYBOLT); spray(f, s.x, s.y - 4, 12, SKYBOLT, { v: 0.15 }); }); f.shake = performance.now() + 150; land(20); });
    else if (kind === "fire") { for (let i = 0; i < 15; i++) later(f, t + i * 20, () => { const a = Math.atan2(main.y - 8 - hy, main.x - hx); spray(f, hx, hy, 5, FIRE, { dir: a, v: 0.42, g: -0.00004, life: 400, fat: 0.8 }); }); later(f, t + 230, () => prey.forEach((s) => { s.burn = performance.now() + 800; })); land(t + 230); }
    else { const n = strong ? 3 : kind === "arrow" ? 1 : 2; prey.slice(0, n).forEach((s, i) => later(f, t + i * 70, () => f.shots.push({ kind, x0: hx, y0: hy, x1: s.x, y1: s.y - (kind === "arrow" ? 14 : 4), arc: kind === "venom" ? 34 : kind === "arrow" ? 10 : 0, t0: performance.now(), ms: 280, hit: () => { if (kind === "venom") { spray(f, s.x, s.y, 14, VENOM, { up: 0.06 }); f.marks.push({ pool: true, x: s.x, y: s.y + 2, t0: performance.now() }); } else if (kind === "dark") { ring(f, s.x, s.y, 24, NIGHT); spray(f, s.x, s.y - 10, 12, NIGHT, { v: 0.12 }); } else spray(f, s.x, s.y - 14, 6, BLOOD); } }))); land(t + 290); }
  }
  // 부대 체력만큼만 서 있게 한다. 방금 맞은 병사부터 쓰러진다
  function fall(f, prey) {
    let n = alive(f).length - standing(f);
    for (const s of [...prey, ...alive(f)]) { if (n <= 0) break; if (s.dead || s.gone) continue; s.dead = performance.now(); s.back = Math.random() < 0.4; n--; }
  }

  // ---------- 끝 ----------
  function end(key, r) {
    const f = fights.get(key);
    if (!f) return false;
    if (f.state !== "fight") return true;
    f.state = r.win ? "win" : "lose";
    f.foe = r.foe; f.army = r.army;
    f.over = performance.now();
    const stay = r.win && f.o.raid ? 2200 : 0; // 보스 보상은 읽을 시간을 더 준다
    f.down = r.win && !calm.matches ? sum(fallOf(f.o.art)) : 400; // 몬스터가 완전히 쓰러지기까지
    f.leave = f.over + (r.win ? f.down + 2300 + stay : 250);
    f.close = f.over + (r.win ? f.down + 4200 + stay : 3400);
    f.done = r.done;
    f.todo = [];
    fall(f, []);
    bars(f, { ...f.o, foe: r.foe, army: r.army, time: "", men: r.men });
    f.el.classList.add("over");
    const plate = document.createElement("div");
    plate.className = `fight-end ${f.state}`;
    plate.style.top = `${-Math.round((f.art.tall || 100) + 10)}px`;
    plate.innerHTML = `<b>${r.win ? "승리" : "패배"}</b>${r.html ? `<span>${r.html}</span>` : ""}`;
    setTimeout(() => f.el.appendChild(plate), r.win ? f.down + 120 : 250);
    if (r.win) { hurt(f, 1, 5); spray(f, ...bodyAt(f), 24, SPARK, { v: 0.18 }); f.shake = f.over + 180; if (!calm.matches) collapse(f); back(f); }
    else later(f, 500, () => { f.hit = { kind: "roar", t0: performance.now(), x: 0, y: 1 }; });
    return true;
  }
  // 쓰러지는 몸을 피해 병사들이 물러선다
  function back(f) { later(f, f.down * 0.55, () => alive(f).forEach((s) => { s.hx = Math.round(s.hx * 1.1 + Math.sign(s.hx) * 16); if (s.hy > 18) s.hy += f.o.big ? 8 : 15; })); }
  // 쓰러지는 동안 땅과 몸에서 이는 것: 무릎이 닿는 먼지, 넘어지는 충격, 흩어지는 깃털·돌·별
  function collapse(f) {
    const key = f.o.art, kind = DEATH[key] || "snake", ms = fallOf(key), at = (i) => sum(ms.slice(0, i)), big = f.o.big ? 1.3 : 1;
    const thud = (t, x, y, r, shake) => later(f, t, () => { ring(f, x, y, r * big); if (shake) f.shake = performance.now() + shake; });
    if (kind === "biped" || kind === "heavy") { thud(at(2), -6, 8, 26, 60); thud(at(3), 0, 8, 32, 80); }
    if (kind === "quad") { thud(at(2), -14, 10, 28, 60); thud(at(3), 4, 8, 34, 70); }
    if (kind === "snake") thud(at(3), -4, 10, 30, 60);
    if (kind === "crab") { thud(at(2), 24, 12, 30, 70); thud(at(4), 0, 10, 56, 150); }
    if (kind === "heads") ms.forEach((_, i) => thud(at(i) + 130, [30, -34, 48, -50, 16, -4][i], [16, 14, 8, 10, 22, 24][i], 24, 70));
    if (kind === "bird") for (let i = 0; i < 4; i++) later(f, i * 110, () => spray(f, ...bodyAt(f), 7, ["#82697A", "#C2A99B", "#4B3A46"], { v: 0.07, g: 0.00005, life: 1300, fat: 0.7 }));
    if (key === "griffin") later(f, at(4), () => spray(f, 10, -20, 18, ["#D6C6A8", "#A5845A", "#EADFC6"], { v: 0.08, up: 0.05, g: 0.00005, life: 1500, fat: 0.7 }));
    if (kind === "void") { later(f, at(2), () => { f.suck = performance.now(); }); later(f, f.down, () => { ring(f, 0, -58, 110, NIGHT); spray(f, 0, -58, 46, NIGHT, { v: 0.24, g: 0, life: 800, fat: 0.6 }); f.shake = performance.now() + 240; }); return; }
    if (key === "uranus") { for (let i = 0; i < 12; i++) later(f, f.down - 200 + i * 95, () => spray(f, rand(-24, 24), rand(-70, -4), 7, SKYBOLT, { v: 0.02, up: 0.045, g: -0.00004, life: 1500, fat: 0.4 })); return; }
    if (kind === "heads" || kind === "crab") return;
    thud(at(5), -14, 14, kind === "heavy" ? 84 : 62, kind === "heavy" ? 240 : 150);
    if (key === "gigantes") later(f, at(5), () => spray(f, -14, 6, 30, ["#8D8172", "#6E6558", "#A79C8A"], { v: 0.14, up: 0.1, life: 900, fat: 0.9 }));
  }
  function close(f) { fights.delete(f.o.key); f.cv.remove(); f.glow.remove(); f.el.remove(); if (f.done) f.done(); }

  // 지금 진행 중인 전투 목록을 맞춘다(1초마다). 사라진 전투는 끝 연출이 없으면 바로 걷는다
  function sync(list) {
    const keys = new Set(list.map((o) => o.key));
    fights.forEach((f, key) => { if (f.state === "fight" && !keys.has(key)) { f.done = null; close(f); } });
    list.forEach((o) => {
      let f = fights.get(o.key);
      if (f && (f.o.id !== o.id || f.state !== "fight")) { f.done = null; close(f); f = null; }
      if (!f) f = open(o);
      f.o = o;
      bars(f, o);
    });
  }

  // ---------- 그리기 ----------
  function pose(f, now) { // 몬스터 몸의 이번 순간 자세
    const p = { x: 0, y: 0, lift: 0, sx: 1, sy: 1, a: 1, ghost: 0 }, k = (now - f.kick) / 200;
    if (k < 1) { p.x += f.kickX * (1 - ease(k)); p.ghost = Math.abs(f.kickX) > 4 ? 1 - k : 0; }
    p.sy += Math.sin(now / 420) * 0.006;
    if (f.hit) {
      const kind = f.hit.kind, t = now - f.hit.t0, T = DUR[kind] || 700, S = STRIKE[kind] || 200, d = Math.hypot(f.hit.x, f.hit.y) || 1, ux = f.hit.x / d, uy = f.hit.y / d;
      if (t > T) f.hit = null;
      else {
        const up = clamp(t / (S - 90)), go = clamp((t - S + 90) / 90), back = ease(clamp((t - S) / (T - S)));
        if (kind === "slam") { p.lift = 13 * ease(up) * (1 - go); p.sy += 0.05 * up * (1 - go) - 0.13 * go * (1 - back); p.sx += 0.07 * go * (1 - back); p.x = ux * 7 * go * (1 - back); p.y = uy * 5 * go * (1 - back); }
        else if (kind === "swoop") { p.lift = 30 * ease(up) * (1 - go) + 10 * Math.sin(back * 3.14); const r = (-0.12 * up * (1 - go) + 0.62 * go * (1 - back)); p.x = ux * d * r; p.y = uy * d * r; p.ghost = go * (1 - back); }
        else if (kind === "lunge") { const r = -7 * ease(up) * (1 - go) + Math.min(30, d * 0.42) * go * (1 - back); p.x = ux * r; p.y = uy * r; p.sy += -0.05 * up * (1 - go); p.ghost = go * (1 - back); }
        else if (kind === "roar") { p.lift = 9 * Math.abs(Math.sin(t / 110)) * (1 - t / T); p.sy += 0.05 * Math.sin(t / 60) * (1 - t / T); }
        else { const r = -5 * ease(up) * (1 - go) + 5 * go * (1 - back); p.x = ux * r; p.y = uy * r * 0.6; p.sy += 0.05 * up * (1 - go) - 0.03 * go * (1 - back); }
      }
    }
    const age = now - f.born;
    if (f.o.raid && age < 760) { const t = age / 760; p.x -= (1 - ease(t)) * 84; p.y += (1 - ease(t)) * 30; p.lift += Math.abs(Math.sin(t * 9.4)) * 9 * (1 - t * 0.5); p.a = clamp(t * 3); if (Math.floor(t * 3) !== f.step) { f.step = Math.floor(t * 3); ring(f, p.x, p.y + 4, 34); f.shake = now + 90; } }
    if (f.state === "win" && calm.matches) p.a = 1 - clamp((now - f.over - 900) / 900);
    if (f.state === "lose" && f.o.raid) { const t = clamp((now - f.over - 1500) / 1500); p.x -= t * 70; p.y += t * 26; p.lift += Math.abs(Math.sin(t * 12)) * 5; p.a = 1 - clamp(t * 1.6 - 0.6); }
    return p;
  }
  function drawFoe(f, now) {
    const { art, x } = f, p = pose(f, now);
    if (!art.ready || p.a <= 0) return;
    if (f.state === "win" && !calm.matches) return drawFall(f, now);
    const put = (img, dx, dy, a) => { x.globalAlpha = a; x.save(); x.translate(Math.round(OX + p.x + dx), Math.round(OY + p.y - p.lift + dy)); x.scale(p.sx, p.sy); x.drawImage(img, -art.ax, -art.ay); x.restore(); x.globalAlpha = 1; };
    x.globalAlpha = p.a * (1 - clamp(p.lift / 60));
    x.drawImage(art.shade, Math.round(OX + p.x - art.ax), Math.round(OY + p.y - art.ay));
    x.globalAlpha = 1;
    // 지나온 자리에 짧게 남는 잔상
    const from = f.was || p;
    if (p.ghost > 0.05) { const gx = from.x - p.x, gy = (from.y - from.lift) - (p.y - p.lift); put(art.body, gx * 1.6, gy * 1.6, 0.16 * p.ghost); put(art.body, gx * 0.8, gy * 0.8, 0.32 * p.ghost); }
    f.was = p.ghost > 0.05 && f.was ? { x: from.x + (p.x - from.x) * 0.45, y: from.y + (p.y - from.y) * 0.45, lift: from.lift + (p.lift - from.lift) * 0.45 } : { x: p.x, y: p.y, lift: p.lift };
    put(art.body, 0, 0, p.a);
    if (now < f.flash) put(art.flash, 0, 0, 0.3);
  }
  function drawFall(f, now) { // 무릎을 꿇거나 무너져 내리는 몬스터
    const { art, x } = f, key = f.o.art, c = window.FALLS && FALLS[key], t = now - f.over, ms = fallOf(key), n = fallAt(ms, t), end = f.down;
    if (!c || !art.fall.complete || !art.fall.width) { x.globalAlpha = 1 - clamp((t - 300) / 700); x.drawImage(art.body, OX - art.ax, OY - art.ay); x.globalAlpha = 1; return; }
    const star = key === "uranus", a = key === "chaos" ? 1 - clamp((t - end) / 90) : 1 - clamp((t - end - (star ? 0 : 1500)) / (star ? 1300 : 1000));
    if (a <= 0) return;
    let dx = 0, dy = 0;
    if (t < 170) dx = Math.round(Math.sin(t / 14) * 2); // 마지막 일격에 몸이 떨린다
    const hold = n === 2 || n === 3; // 버티는 동안 숨이 가쁘다
    if (hold && DEATH[key] !== "void" && DEATH[key] !== "heads") dy = Math.sin(t / 75) > 0.35 ? 1 : 0;
    if (DEATH[key] === "bird") dy -= Math.round(34 * (1 - ease(clamp(t / sum(ms.slice(0, 4)))))) * (t > 60 ? 1 : t / 60);
    if (n === 6 && t < end + 90 && DEATH[key] !== "void" && !star) dy = -2; // 땅에 부딪혀 한 번 튄다
    x.globalAlpha = a;
    x.drawImage(art.fall, c[0] * n, 0, c[0], c[1], Math.round(OX + dx - c[2]), Math.round(OY + dy - c[3]), c[0], c[1]);
    x.globalAlpha = 1;
  }
  function drawMan(f, s, now, dt) {
    if (s.gone || !soldier.complete) return;
    const x = f.x;
    let act = "guard", frame = 0, bk = 1, mir = s.hx > 0 ? 1 : 0, a = 1, dx = 0, dy = 0;
    const steps = (ms) => Math.floor((now + s.clock) / ms) % 4;
    if (s.dead) {
      const t = now - s.dead, c = window.FALLS && FALLS.soldier;
      a = 1 - clamp((t - 3000) / 900);
      if (a <= 0 || !c) { s.gone = true; return; }
      const list = FALL[s.back ? "back" : "man"], n = fallAt(list, t), slide = ease(clamp(t / 260));
      x.save();
      x.translate(Math.round(OX + s.x + s.kx * slide), Math.round(OY + s.y + s.ky * slide + ((n === 2 || n === 3) && Math.sin(t / 60) > 0.4 ? 1 : 0)));
      if (mir) x.scale(-1, 1);
      x.globalAlpha = a;
      if (soldierFall.complete) x.drawImage(soldierFall, c[0] * n, c[1] * ((s.back ? 2 : 0) + 1), c[0], c[1], -c[2], -c[3], c[0], c[1]);
      x.restore();
      if (!s.fell && n >= 5) { s.fell = true; spray(f, s.x + s.kx, s.y + s.ky, 7, ["#A8926E", "#8E7A5A"], { up: 0.03, v: 0.05 }); }
      return;
    }
    if (f.leave && now > f.leave) { // 물러난다: 온 길로 뛰어가며 옅어진다
      const v = (f.state === "lose" ? 0.1 : 0.06) * dt;
      s.x += f.o.from[0] * v; s.y += f.o.from[1] * v;
      bk = f.o.from[1] < 0 ? 1 : 0; mir = bk === (f.o.from[0] > 0 ? 1 : 0) ? 0 : 1;
      a = 1 - clamp((now - f.leave - 700) / 900);
      cell(s.x, s.y, "walk", steps(f.state === "lose" ? 75 : 120), bk, mir, a);
      return;
    }
    const gx = s.hx - s.x, gy = s.hy - s.y, d = Math.hypot(gx, gy);
    if (now - f.born > s.delay && d > 1.5) {
      const v = Math.min(d, s.speed * dt * (d > 30 ? 1.25 : 1));
      s.x += gx / d * v; s.y += gy / d * v;
      if (d > 7) { bk = gy < 0 ? 1 : 0; mir = bk ? (gx > 0 ? 0 : 1) : (gx > 0 ? 1 : 0); cell(s.x, s.y, "walk", steps(85), bk, mir, 1); if (Math.random() < 0.04) spray(f, s.x, s.y, 2, ["#A8926E", "#8E7A5A"], { v: 0.03 }); return; }
    }
    if (s.knock) { const t = clamp((now - s.knock) / 420), q = 1 - ease(t); dx += s.kx * q; dy += s.ky * q - Math.sin(t * 3.14) * 5; if (t >= 1) s.knock = 0; }
    if (f.state === "win" && now - f.over > f.down + 200) { act = "salute"; bk = 0; mir = s.hx > 0 ? 0 : 1; frame = [0, 1, 2, 2][Math.min(3, Math.floor((now - f.over - f.down - 200 - s.delay) / 150))] || 0; if (s.hx % 2) dy -= Math.abs(Math.sin((now - f.over) / 150)) * 4 * clamp(1 - (now - f.over - f.down - 500) / 1600); }
    else if (s.atk) {
      const t = now - s.atk;
      if (s.bow) { act = "bow"; frame = t < 90 ? 0 : t < 230 ? 1 : 3; if (t > 480) s.atk = 0; }
      else {
        act = "drill"; frame = t < 90 ? 3 : t < 300 ? 1 : 0;
        const go = t < 90 ? -0.25 * t / 90 : t < 170 ? -0.25 + 1.25 * (t - 90) / 80 : 1 - clamp((t - 210) / 240), l = Math.hypot(s.x, s.y) || 1;
        dx -= s.x / l * 13 * go; dy -= s.y / l * 9 * go;
        if (t > 100 && t < 270) { cell(s.x + dx + s.x / l * 8, s.y + dy + s.y / l * 5, act, frame, bk, mir, 0.18); cell(s.x + dx + s.x / l * 4, s.y + dy + s.y / l * 3, act, frame, bk, mir, 0.34); }
        if (t > 450) s.atk = 0;
      }
    } else if (s.bow) act = "bow";
    else { act = "drill"; frame = steps(520) === 1 ? 0 : 3; }
    cell(s.x + dx, s.y + dy, act, frame, bk, mir, 1);
    if (s.burn > now && Math.random() < 0.4) spray(f, s.x + dx, s.y + dy - 10, 1, FIRE, { up: 0.05, v: 0.02, g: -0.0001, fat: 0.7 });

    function cell(px, py, name, fr, back, flip, alpha) {
      x.save();
      x.translate(Math.round(OX + px), Math.round(OY + py));
      if (flip) x.scale(-1, 1);
      x.globalAlpha = alpha;
      if (s.stone > now) x.filter = "grayscale(1) brightness(1.25)";
      x.drawImage(soldier, CELL_W * fr, CELL_H * (ACT[name] + back), CELL_W, CELL_H, -22, -37, CELL_W, CELL_H);
      x.restore();
    }
  }
  function drawBits(f, now, dt) {
    const x = f.x;
    f.bits = f.bits.filter((b) => {
      b.t += dt;
      if (b.t >= b.life) return false;
      if (b.drag) { b.vx *= b.drag; b.vy *= b.drag; }
      b.vy += b.g * dt; b.x += b.vx * dt; b.y += b.vy * dt;
      x.globalAlpha = b.t > b.life * 0.6 ? 0.55 : 1;
      x.fillStyle = b.c;
      x.fillRect(Math.round(OX + b.x), Math.round(OY + b.y), b.s, b.s);
      return true;
    });
    x.globalAlpha = 1;
    f.shots = f.shots.filter((s) => {
      const t = (now - s.t0) / s.ms;
      if (t >= 1) { s.hit(); return false; }
      const at = (q) => [s.x0 + (s.x1 - s.x0) * q, s.y0 + (s.y1 - s.y0) * q - Math.sin(q * 3.14) * s.arc];
      if (s.kind === "arrow") { for (let i = 0; i < 9; i++) { const [px, py] = at(Math.max(0, t - i * 0.016)); x.globalAlpha = i < 6 ? 1 : 0.4; x.fillStyle = i < 1 ? "#E9EDF0" : i > 4 ? "#D8C9A0" : "#6E4A2C"; x.fillRect(Math.round(OX + px), Math.round(OY + py), 1, 1); } x.globalAlpha = 1; }
      else { const cols = s.kind === "venom" ? VENOM : NIGHT; for (let i = 4; i >= 0; i--) { const [px, py] = at(Math.max(0, t - i * 0.05)), r = 5 - i; x.globalAlpha = i ? 0.5 : 1; x.fillStyle = cols[Math.min(2, i)]; x.fillRect(Math.round(OX + px - r / 2), Math.round(OY + py - r / 2), r, r); } x.globalAlpha = 1; }
      return true;
    });
    f.beams = f.beams.filter((b) => {
      const t = (now - b.t0) / b.ms;
      if (t >= 1) return false;
      if (b.path) { [[3, SKYBOLT[2], 0.6], [1, SKYBOLT[0], 1]].forEach(([w, c, a]) => { x.globalAlpha = a * (t > 0.6 ? 0.5 : 1); x.strokeStyle = c; x.lineWidth = w; x.beginPath(); b.path.forEach(([px, py], i) => x[i ? "lineTo" : "moveTo"](OX + px, OY + py)); x.stroke(); }); }
      else { const ex = b.s.x, ey = b.s.y - 14, q = Math.min(1, t * 3); x.globalAlpha = 0.34 * (1 - t * 0.6); x.fillStyle = "#D9E8A0"; x.beginPath(); x.moveTo(OX + b.x, OY + b.y); x.lineTo(OX + b.x + (ex - 9 - b.x) * q, OY + b.y + (ey - b.y) * q); x.lineTo(OX + b.x + (ex + 9 - b.x) * q, OY + b.y + (ey + 6 - b.y) * q); x.fill(); }
      x.globalAlpha = 1;
      return true;
    });
  }
  function drawMarks(f, now, ground) {
    const x = f.x;
    f.marks = f.marks.filter((m) => {
      const t = now - m.t0;
      if (!!m.pool !== ground) return true;
      if (m.pool) { if (t > 1700) return false; x.globalAlpha = 0.5 * (1 - t / 1700); x.fillStyle = VENOM[2]; x.beginPath(); x.ellipse(Math.round(OX + m.x), Math.round(OY + m.y), 11, 5, 0, 0, 7); x.fill(); x.globalAlpha = 1; return true; }
      const n = Math.floor(t / 42); // 칼자국 띠의 앞 다섯 칸이 한 번 휘두르기
      if (n > 5 || !slash.complete) return false;
      const z = m.foe ? 40 : 84;
      x.save(); x.translate(Math.round(OX + m.x), Math.round(OY + m.y)); if (m.mir) x.scale(-1, 1); x.drawImage(slash, n * 64, 0, 64, 64, -z / 2, -z / 2, z, z); x.restore();
      return true;
    });
  }
  function loop(now) {
    if (!fights.size) { last = 0; return; }
    requestAnimationFrame(loop);
    const dt = Math.min(120, now - last);
    if (dt < 30) return;
    last = now;
    const seen = !document.hidden && layer.offsetParent;
    [...fights.values()].forEach((f) => {
      if (f.close && now > f.close) return close(f);
      if (!seen) return;
      const due = f.todo.filter((j) => j.at <= now);
      if (due.length) { f.todo = f.todo.filter((j) => j.at > now); due.forEach((j) => j.fn()); }
      const r = f.cv.getBoundingClientRect(); // 화면 밖 싸움터는 그리지 않는다(판정과 동작 순서는 그대로 흐른다)
      if (r.right < 0 || r.bottom < 0 || r.left > innerWidth || r.top > innerHeight) return;
      const x = f.x;
      x.setTransform(1, 0, 0, 1, 0, 0);
      x.clearRect(0, 0, W, H);
      x.imageSmoothingEnabled = false;
      if (now < f.shake && !calm.matches) x.translate(pick([-2, -1, 1, 2]), pick([-1, 0, 1]));
      drawMarks(f, now, true);
      const men = [...f.troops].sort((a, b) => a.y - b.y);
      men.filter((s) => s.y < 0 || s.dead).forEach((s) => drawMan(f, s, now, dt));
      drawFoe(f, now);
      men.filter((s) => s.y >= 0 && !s.dead).forEach((s) => drawMan(f, s, now, dt));
      drawMarks(f, now, false);
      drawBits(f, now, dt);
    });
  }
  function init(el) { layer = el; soldier = load("assets/folk/soldier.png"); soldierFall = load("assets/folk/soldier_fall.webp"); slash = load("assets/ui/slash.webp"); }
  return { init, sync, beat, end, on: (id) => [...fights.values()].some((f) => f.o.id === id), get size() { return fights.size; } };
})();
