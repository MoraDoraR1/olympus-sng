// 도시의 사람들 — 도로망(data/city.js)을 따라 걷고, 건물마다 어울리는 일을 하고, 부르면 모인다.
// 장식일 뿐이라 게임 상태(자원·저장)는 건드리지 않는다. game.js가 sync()로 지금 도시를 알려 준다.
window.CityLife = (() => {
  "use strict";
  const MAP = window.CITY_MAP;
  // assets/folk/<인물>.png: 가로 4칸 = 동작 순서, 세로 = 아래 동작마다 앞모습·뒷모습 두 줄(tools/art/folk_sheet.py)
  const ROWS = {
    worker: ["walk", "carry", "hammer", "chop", "pick", "drink", "cheer"], mason: ["walk", "carry", "hammer", "drink", "cheer"], farmer: ["walk", "carry", "hoe", "cheer"],
    lady: ["walk", "talk", "cheer"], maid: ["walk", "talk", "cheer"], scholar: ["walk", "talk"], soldier: ["walk", "drill", "bow", "guard", "salute"],
  };
  const CELL_W = 44, CELL_H = 46;
  const PACE = { walk: 130, carry: 150, hammer: 170, chop: 210, pick: 210, hoe: 230, drill: 230, bow: 330, guard: 900, salute: 420, talk: 460, drink: 480, cheer: 170 };
  const HIT = { hammer: "spark", chop: "chip", pick: "stone", hoe: "soil", drill: "dust" }; // 세 번째 칸(내려치는 순간)에 튀는 것
  // 건물별 일자리. spots: [건물 중심에서 dx, dy, 보는 방향, 높이(px)]. 방향은 화면 기준 sw·ne(앞·뒤), se·nw(뒤집은 앞·뒤)
  const JOBS = {
    "농장": { cast: ["farmer"], act: "hoe", spots: [[-0.35, -2.0, "nw"], [1.35, -2.15, "ne"], [-1.75, -2.55, "ne"], [2.3, -1.3, "nw"], [0.3, -2.5, "nw"]] },
    "벌목장": { cast: ["worker"], act: "chop", spots: [[1.45, -1.65, "ne"], [0.55, -1.0, "se"], [-1.1, -2.25, "nw"], [2.3, -0.9, "nw"], [-2.3, -1.5, "se"]] },
    "채석장": { cast: ["worker"], act: "pick", spots: [[0.05, -0.55, "ne"], [-1.75, -0.45, "ne"], [0.75, -1.35, "ne"], [2.2, -1.0, "nw"], [-0.2, -2.3, "nw"]] },
    "병영": { cast: ["soldier"], act: "drill", spots: [[-1.7, -2.15, "ne"], [-0.6, -2.2, "ne"], [0.5, -2.15, "ne"], [-1.2, -3.15, "ne"], [-0.1, -3.2, "ne"]] },
    "여관": { cast: ["worker", "mason", "maid"], act: "drink", spots: [[-0.2, -1.75, "nw"], [-1.35, -1.8, "se"], [0.45, -2.2, "nw"], [-0.75, -2.45, "ne"], [-2.3, -1.2, "se"]] },
    "아카데미": { cast: ["scholar", "lady"], act: "talk", spots: [[-0.55, -2.35, "se"], [0.5, -2.35, "nw"], [-1.5, -2.35, "se"], [1.55, -2.2, "nw"], [0, -3.0, "ne"]] },
    "자원보호소": { cast: ["worker", "mason"], act: "hammer", spots: [[-1.35, -1.9, "ne"], [0.55, -2.3, "ne"], [1.6, -2.1, "nw"], [-0.4, -1.9, "ne"], [2.3, -1.2, "nw"]] },
    "방어탑": { cast: ["soldier"], act: "bow", spots: [[0.55, -0.25, "sw", "top"], [-1.0, -2.1, "sw"], [1.1, -2.2, "se"], [0.1, -2.4, "sw"], [-1.9, -1.5, "sw"]], top: [0, 29, 38, 44] },
    "감시탑": { cast: ["soldier"], act: "guard", spots: [[0.75, -1.35, "sw"], [-0.85, -1.4, "sw"], [1.6, -1.9, "se"], [-1.6, -1.9, "sw"], [0, -2.5, "sw"]] },
    "성": { cast: ["soldier"], act: "guard", spots: [[-1.6, -4.2, "sw"], [1.6, -4.2, "sw"], [-2.9, -4.0, "sw"], [2.9, -4.1, "se"], [0, -4.9, "ne"]], call: "salute" },
  };
  // 증축 현장: 비계 발판(높이 있음)과 앞마당
  const SITE = [[-0.9, -1.95, "ne", 13], [0.8, -2.35, "ne"], [0.35, -1.95, "ne", 25], [-1.6, -2.5, "ne"], [2.45, -0.6, "nw"], [2.4, 0.8, "nw", 13]];
  const SITE_CASTLE = [[-1.7, -2.85, "ne", 16], [1.4, -4.1, "ne"], [0.9, -2.85, "ne", 31], [-2.6, -4.0, "ne"], [3.7, -1.4, "nw"], [3.7, 0.6, "nw", 16]];
  const SITE_WALL = [[-3.2, 1.4, "sw"], [3.2, 1.4, "sw"], [-5.2, 1.3, "sw"], [5.2, 1.3, "sw"]];
  const PLAZA = [[-2.4, -13.6, "se"], [-1.2, -13.9, "nw"], [3.6, -12.6, "nw"], [3.3, -8.4, "sw"], [-3.6, -9.0, "se"], [-4.0, -12.0, "se"], [4.2, -11.2, "nw"], [1.6, -7.2, "sw"], [-4.4, -14.6, "ne"], [4.0, -15.0, "ne"], [4.7, -8.6, "ne"]];
  const DIR = { sw: [0, 0], se: [0, 1], ne: [1, 0], nw: [1, 1] }; // [뒷모습, 뒤집기]

  const near = MAP.nodes.map(() => []);
  MAP.edges.forEach(([a, b]) => {
    const d = Math.hypot(MAP.nodes[a][0] - MAP.nodes[b][0], MAP.nodes[a][1] - MAP.nodes[b][1]);
    near[a].push([b, d]);
    near[b].push([a, d]);
  });
  const streets = MAP.nodes.map((n, i) => i).filter((i) => near[i].length > 1 && MAP.nodes[i][1] > -MAP.wall);
  // A* — 점이 몇백 개뿐이라 열린 목록은 배열로 충분하다
  function route(from, to) {
    const goal = MAP.nodes[to], h = (i) => Math.hypot(MAP.nodes[i][0] - goal[0], MAP.nodes[i][1] - goal[1]);
    const cost = new Map([[from, 0]]), prev = new Map(), open = [[h(from), from]], done = new Set();
    while (open.length) {
      let k = 0;
      for (let i = 1; i < open.length; i++) if (open[i][0] < open[k][0]) k = i;
      const at = open.splice(k, 1)[0][1];
      if (at === to) break;
      if (done.has(at)) continue;
      done.add(at);
      near[at].forEach(([n, d]) => {
        const c = cost.get(at) + d;
        if (c < (cost.has(n) ? cost.get(n) : Infinity)) { cost.set(n, c); prev.set(n, at); open.push([c + h(n), n]); }
      });
    }
    if (from !== to && !prev.has(to)) return null;
    const path = [to];
    while (path[0] !== from) path.unshift(prev.get(path[0]));
    return path;
  }
  function nearestNode(x, y) {
    let best = 0, d = Infinity;
    streets.concat(Object.values(MAP.doors)).forEach((i) => {
      const q = Math.hypot(MAP.nodes[i][0] - x, MAP.nodes[i][1] - y);
      if (q < d) { d = q; best = i; }
    });
    return best;
  }

  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  const people = [];
  let layer = null, tiles = {}, strollers = 0, still = false, running = false, last = 0;
  const doorOf = (id) => (id === "wall" ? MAP.gate : MAP.doors[id]);
  const centerOf = (id) => (id === "wall" ? [0, -MAP.wall] : MAP.plots[id]);

  function spawn(kind, node, role) {
    const el = document.createElement("i");
    el.className = `folk k-${kind}`;
    layer.appendChild(el);
    const [x, y] = MAP.nodes[node];
    const p = { el, kind, role, node, x, y, lift: 0, path: null, seg: 0, side: rand(0.1, 0.55), px: 0, py: 0, act: "walk", face: "sw", frame: Math.floor(rand(0, 4)), clock: rand(0, 200), wait: 0, plan: [], speed: rand(1.25, 1.65), run: false };
    people.push(p);
    return p;
  }
  function remove(p) {
    p.el.remove();
    people.splice(people.indexOf(p), 1);
  }
  // 계획(plan)은 할 일 목록이다: {go: 점}, {at: [x, y, 방향, 높이], act, for: ms}, {hide: ms}, {then: 함수}
  function goTo(p, node, opt = {}) { p.plan.push({ go: node, carry: opt.carry, run: opt.run }); return p; }
  function next(p) {
    const job = p.plan.shift();
    p.path = null;
    p.hop = null;
    p.el.classList.toggle("gone", !!(job && job.hide));
    if (!job) return decide(p);
    if (job.go !== undefined) {
      const path = route(p.node, job.go);
      if (!path) return next(p);
      p.path = path.map((i) => MAP.nodes[i]);
      p.path[0] = [p.x, p.y];
      p.px = p.py = 0;
      p.dest = job.go;
      p.seg = 0;
      p.t = 0;
      p.lift = 0;
      p.run = !!job.run;
      setAct(p, job.carry && ROWS[p.kind].includes("carry") ? "carry" : "walk");
    } else if (job.at) {
      p.hop = job;
      p.t = 0;
      p.from = [p.x, p.y];
      setAct(p, "walk");
    } else if (job.hide) p.wait = job.hide;
    else if (job.then) { job.then(p); if (!p.path && !p.hop && !p.wait) next(p); }
  }
  function setAct(p, act) {
    const a = ROWS[p.kind].includes(act) ? act : ROWS[p.kind].includes("cheer") ? "cheer" : ROWS[p.kind].includes("salute") ? "salute" : "talk";
    if (p.act !== a) { p.act = a; p.frame = 0; p.clock = 0; }
  }
  const spotsOf = (id) => (JOBS[(tiles[id] || {}).type] || {}).spots || [];
  function spotAt(id, s) {
    const [cx, cy] = centerOf(id), t = tiles[id], j = t && JOBS[t.type];
    return [cx + s[0], cy + s[1], s[2], s[3] === "top" ? j.top[t.tier] : s[3] || 0, s[3] ? id : null];
  }
  // 겹쳐 서지 않도록 이미 누가 맡은 자리는 건너뛴다
  function freeSpot(id, list) {
    const used = people.filter((q) => q.spotKey && q.spotKey[0] === id).map((q) => q.spotKey[1]);
    const i = list.findIndex((s, k) => !used.includes(k));
    return i < 0 ? Math.floor(rand(0, list.length)) : i;
  }
  function workAt(p, id, list, act, ms, opt = {}) {
    const k = freeSpot(id, list);
    p.spotKey = [id, k];
    if (p.node !== doorOf(id)) goTo(p, doorOf(id), opt);
    p.plan.push({ at: spotAt(id, list[k]), act, for: ms }, { then: (q) => { q.spotKey = null; } });
  }

  // 할 일이 없을 때 스스로 정한다
  function decide(p) {
    const t = p.home && tiles[p.home];
    if (p.role === "crew") {
      if (!t || !t.busy) return dismiss(p);
      const list = p.home === "wall" ? SITE_WALL : p.home === "castle" ? SITE_CASTLE : SITE;
      if (p.hauler) { // 자재 나르기: 가까운 벌목장·채석장·보호소에서 현장까지
        const src = sourceFor(p.home);
        goTo(p, src);
        p.plan.push({ hide: 900 });
        goTo(p, doorOf(p.home), { carry: true });
        p.plan.push({ hide: 500 });
      } else workAt(p, p.home, list, "hammer", rand(5000, 9000));
      return next(p);
    }
    if (p.role === "resident") {
      if (!t || !t.type) return dismiss(p);
      const job = JOBS[t.type];
      const store = MAP.doors.storage;
      if (t.goods && Math.random() < 0.3 && ROWS[p.kind].includes("carry")) { // 거둔 것을 자원보호소로 나른다
        goTo(p, doorOf(p.home));
        goTo(p, store, { carry: true });
        p.plan.push({ hide: rand(900, 1800) });
      } else if (t.type === "자원보호소" && Math.random() < 0.45) {
        goTo(p, doorOf(pick(Object.keys(tiles).filter((k) => tiles[k].type && k !== "wall"))), { carry: true });
        p.plan.push({ hide: rand(600, 1400) });
      } else workAt(p, p.home, job.spots, job.act, rand(8000, 16000));
      return next(p);
    }
    // 산책하는 시민
    if (people.filter((q) => q.role === "stroller").length > strollers && Math.random() < 0.5) return dismiss(p);
    const r = Math.random();
    if (r < 0.38) { // 광장에서 이야기하거나 장을 본다
      const s = pick(PLAZA);
      goTo(p, nearestNode(s[0], s[1]));
      p.plan.push({ at: [s[0] + rand(-0.2, 0.2), s[1] + rand(-0.2, 0.2), s[2], 0], act: ROWS[p.kind].includes("talk") ? "talk" : p.kind === "soldier" ? "guard" : "stand", for: rand(4000, 9000) });
    } else if (r < 0.62) { // 건물에 들렀다 나온다
      const open = Object.keys(tiles).filter((k) => k !== "wall" && tiles[k].type);
      goTo(p, doorOf(pick(open)));
      p.plan.push({ hide: rand(2500, 6000) });
    } else if (r < 0.7) { goTo(p, MAP.out); p.plan.push({ hide: rand(3000, 8000) }); goTo(p, MAP.gate, { carry: true }); } // 성 밖에 다녀온다
    else goTo(p, pick(streets));
    next(p);
  }
  // 일이 끝난 임시 인원은 가까운 건물로 들어가 사라진다
  function dismiss(p) {
    p.role = "leaving";
    p.spotKey = null;
    const doors = Object.keys(tiles).filter((k) => k !== "wall" && tiles[k].type).map(doorOf);
    goTo(p, doors.length ? doors.sort((a, b) => dist2(a, p) - dist2(b, p))[Math.min(doors.length - 1, 1)] : MAP.gate);
    p.plan.push({ hide: 300 }, { then: remove });
    next(p);
  }
  const dist2 = (n, p) => (MAP.nodes[n][0] - p.x) ** 2 + (MAP.nodes[n][1] - p.y) ** 2;
  function sourceFor(id) {
    const [x, y] = centerOf(id);
    const c = Object.keys(tiles).filter((k) => k !== id && ["벌목장", "채석장", "자원보호소"].includes(tiles[k].type)).sort((a, b) => Math.hypot(MAP.plots[a][0] - x, MAP.plots[a][1] - y) - Math.hypot(MAP.plots[b][0] - x, MAP.plots[b][1] - y));
    return c.length ? doorOf(c[0]) : MAP.gate;
  }
  // 근처의 한가한 시민을 부른다. 모자라면 이웃 건물에서 새로 나온다.
  function summon(id, kinds, n) {
    const [x, y] = centerOf(id);
    const free = people.filter((p) => p.role === "stroller" && kinds.includes(p.kind)).sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y)).slice(0, n);
    const doors = Object.keys(tiles).filter((k) => k !== id && k !== "wall" && tiles[k].type).sort((a, b) => Math.hypot(MAP.plots[a][0] - x, MAP.plots[a][1] - y) - Math.hypot(MAP.plots[b][0] - x, MAP.plots[b][1] - y)).slice(0, 3).map(doorOf);
    while (free.length < n) free.push(spawn(pick(kinds), doors.length ? pick(doors) : MAP.gate, "helper"));
    free.forEach((p) => {
      p.node = nearestNode(p.x, p.y);
      p.plan = [];
      p.path = p.hop = null;
      p.wait = 0;
      p.lift = 0;
      p.spotKey = null;
      p.el.classList.remove("gone");
    });
    return free;
  }
  function emote(p) {
    p.el.classList.remove("call");
    void p.el.offsetWidth;
    p.el.classList.add("call");
    setTimeout(() => p.el.classList.remove("call"), 900);
  }

  // ---------- 바깥에서 부르는 것 ----------
  // list: [{id, type, tier, goods, busy, training}] — 1초마다 지금 도시의 모습을 받는다
  function sync(list, castleLevel) {
    if (!layer) return;
    const before = tiles;
    tiles = {};
    list.forEach((t) => { tiles[t.id] = t; });
    const small = Math.min(innerWidth, innerHeight) < 560;
    strollers = Math.round((8 + castleLevel * 0.7) * (small ? 0.6 : 1));
    if (still) return placeStill();
    list.forEach((t) => {
      if (t.busy) {
        const want = small ? 4 : t.id === "castle" ? 7 : 5;
        const crew = people.filter((p) => p.role === "crew" && p.home === t.id);
        if (crew.length < want) summon(t.id, ["worker", "mason"], want - crew.length).forEach((p, i) => {
          p.role = "crew";
          p.home = t.id;
          p.hauler = crew.length + i >= want - 2;
          if (!before[t.id]) teleport(p, doorOf(t.id));
          else { emote(p); p.runNext = true; }
          next(p);
        });
      }
      const job = JOBS[t.type];
      if (!job) return;
      const staff = people.filter((p) => p.role === "resident" && p.home === t.id);
      const want = t.busy ? (t.type === "성" ? 2 : 0) : t.training ? 5 : Math.min(small ? 2 : 3, 1 + (t.tier > 1 ? 1 : 0) + (["성", "병영", "여관", "아카데미"].includes(t.type) ? 1 : 0));
      staff.slice(want).forEach((p) => { p.plan = []; p.spotKey = null; p.node = nearestNode(p.x, p.y); dismiss(p); });
      for (let i = staff.length; i < want; i++) {
        const p = spawn(job.cast[i % job.cast.length], doorOf(t.id), "resident");
        p.home = t.id;
        decide(p);
      }
    });
    for (let n = people.filter((p) => p.role === "stroller").length; n < strollers; n++) {
      const p = spawn(["lady", "worker", "maid", "mason", "scholar", "farmer", "lady", "soldier"][n % 8], pick(streets), "stroller");
      decide(p);
    }
  }
  function teleport(p, node) { p.node = node; [p.x, p.y] = MAP.nodes[node]; }
  // 건물을 눌렀을 때: 어울리는 사람들이 뛰어와 그 건물의 일을 한다
  function visit(id, ms = 11000, n = 3) {
    const t = tiles[id], job = t && JOBS[t.type];
    if (!job || still || people.filter((p) => p.calledBy === id).length >= n) return;
    summon(id, job.cast, n).forEach((p, i) => {
      p.calledBy = id;
      emote(p);
      workAt(p, id, job.spots, job.call || job.act, ms + i * 700, { run: true });
      p.plan.push({ then: release });
      next(p);
    });
  }
  function release(p) {
    p.calledBy = null;
    if (p.role === "helper") { p.role = people.filter((q) => q.role === "stroller").length < strollers ? "stroller" : "helper"; if (p.role === "helper") dismiss(p); }
  }
  // 완공: 일꾼과 근처 시민이 환호한다
  function celebrate(id) {
    if (!layer || !centerOf(id)) return;
    burst(id);
    if (still) return;
    const crew = people.filter((p) => p.role === "crew" && p.home === id);
    const extra = summon(id, ["lady", "maid", "farmer", "worker", "mason"], crew.length ? 3 : 5);
    const list = id === "wall" ? SITE_WALL : id === "castle" ? SITE_CASTLE.map((s) => [s[0], Math.min(s[1], -4.0), "sw"]) : [[-1.4, -2.6, "ne"], [0.1, -2.8, "ne"], [1.4, -2.6, "ne"], [-0.6, -3.2, "ne"], [0.8, -3.3, "ne"], [2.6, -1.4, "nw"], [2.6, 0.2, "nw"], [-2.2, -2.2, "ne"]];
    crew.concat(extra).forEach((p, i) => {
      p.plan = [];
      p.path = p.hop = null;
      p.wait = 0;
      p.role = p.role === "stroller" ? p.role : "helper";
      p.spotKey = null;
      p.el.classList.remove("gone");
      if (Math.hypot(p.x - centerOf(id)[0], p.y - centerOf(id)[1]) > 6) { p.node = nearestNode(p.x, p.y); goTo(p, doorOf(id), { run: true }); }
      p.plan.push({ at: spotAt(id, list[i % list.length]), act: "cheer", for: 4200 + i * 250 }, { then: (q) => { q.node = doorOf(id); release(q); } });
      next(p);
    });
  }
  // 출격: 병영에서 병사들이 성문 밖으로 뛰어나간다
  function muster(n = 5) {
    if (!layer || still) return;
    const from = Object.keys(tiles).find((k) => tiles[k].type === "병영") || "castle";
    for (let i = 0; i < n; i++) {
      const p = spawn("soldier", doorOf(from), "helper");
      p.plan.push({ hide: 60 + i * 420 });
      goTo(p, MAP.gate, { run: true });
      p.plan.push({ then: remove });
      next(p);
    }
  }

  // ---------- 튀는 조각·완공 효과 ----------
  let sparks = 0;
  function particle(x, y, cls, z, ms = 520) {
    if (sparks > 26) return;
    sparks++;
    const el = document.createElement("i");
    el.className = `fx ${cls}`;
    el.style.translate = `${x}px ${y}px`;
    el.style.zIndex = z;
    layer.appendChild(el);
    setTimeout(() => { el.remove(); sparks--; }, ms);
  }
  const toPx = (x, y) => [MAP.cx + 12 * (x + y), MAP.cy + 6 * (x - y)];
  const depth = (x, y) => 500 + Math.round((x - y) * 10) + (y < -MAP.wall - 0.4 ? 260 : 0);
  function burst(id) {
    const [x, y] = centerOf(id), [sx, sy] = toPx(x, y);
    particle(sx, sy, `burst${id === "castle" ? " big" : ""}`, 1190, 1400);
    for (let i = 0; i < 9; i++) setTimeout(() => particle(Math.round(sx + rand(-46, 46)), Math.round(sy + rand(-50, 14)), `petal p${i % 4}`, 1191, 1300), i * 90);
  }

  // ---------- 매 순간 ----------
  function facing(dx, dy) { return dy > 0 || (dy === 0 && dx < 0) ? (dx > 0 ? "se" : "sw") : dx < 0 ? "nw" : "ne"; }
  function step(p, dt) {
    if (p.wait > 0) {
      p.wait -= dt;
      if (p.wait > 0) { if (p.standing) p.frame = 0; else animate(p, dt); return; }
      p.wait = 0;
      p.standing = false;
      if (p.upTo) { p.lift = 0; p.upTo = null; }
      return next(p);
    }
    const v = p.speed * (p.run ? 2.1 : p.act === "carry" ? 0.85 : 1) * dt / 1000;
    if (p.path) {
      const a = p.path[p.seg], b = p.path[p.seg + 1];
      if (!b) { p.node = p.dest; return next(p); }
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.001;
      p.t += v / len;
      // 오른쪽으로 비켜 걷는다. 굽은 길에서도 튀지 않게 비킴 방향을 천천히 바꾼다
      const ends = Math.min(1, (p.path.length - 1 - p.seg - p.t) / 2, (p.seg + p.t) / 2), k = Math.min(1, dt / 260);
      p.px += ((b[1] - a[1]) / len * p.side * ends - p.px) * k;
      p.py += (-(b[0] - a[0]) / len * p.side * ends - p.py) * k;
      const t = Math.min(1, p.t);
      p.x = a[0] + (b[0] - a[0]) * t + p.px;
      p.y = a[1] + (b[1] - a[1]) * t + p.py;
      const dx = b[0] - a[0], dy = b[1] - a[1];
      p.face = facing(dx + dy, (dx - dy) || 0);
      while (p.t >= 1 && p.seg < p.path.length - 1) { p.t -= 1; p.seg++; }
      return animate(p, dt);
    }
    if (p.hop) {
      const [tx, ty, face, lift, on] = p.hop.at, d = Math.hypot(tx - p.from[0], ty - p.from[1]) || 0.001;
      p.t += v / d;
      const t = Math.min(1, p.t);
      p.x = p.from[0] + (tx - p.from[0]) * t;
      p.y = p.from[1] + (ty - p.from[1]) * t;
      if (t < 1) { const dx = tx - p.from[0], dy = ty - p.from[1]; p.face = facing(dx + dy, dx - dy); return animate(p, dt); }
      p.lift = lift || 0;
      p.upTo = on || null;
      p.face = face;
      p.wait = p.hop.for;
      p.standing = p.hop.act === "stand";
      setAct(p, p.standing ? "walk" : p.hop.act);
      p.hop = null;
      return;
    }
    next(p);
  }
  function animate(p, dt) {
    p.clock += dt * (p.run ? 1.7 : 1);
    const pace = PACE[p.act];
    if (p.clock < pace) return;
    p.clock %= pace;
    p.frame = (p.frame + 1) % 4;
    if (p.frame === 2 && p.wait > 0 && HIT[p.act]) {
      const [sx, sy] = toPx(p.x, p.y), [bk, mir] = DIR[p.face];
      particle(Math.round(sx + (bk === mir ? -9 : 9)), Math.round(sy - p.lift - (bk ? 9 : 2)), HIT[p.act], depth(p.x, p.y) + 1);
    }
  }
  function draw(p) {
    const [sx, sy] = toPx(p.x, p.y), [bk, mir] = DIR[p.face];
    const pos = `${Math.round(sx * 2) / 2}px ${Math.round((sy - p.lift) * 2) / 2}px`;
    if (p.pos !== pos) p.el.style.translate = p.pos = pos;
    const z = p.lift ? depth(...centerOf(p.upTo)) + 2 : depth(p.x, p.y);
    if (p.z !== z) p.el.style.zIndex = p.z = z;
    const cell = `${-CELL_W * p.frame}px ${-CELL_H * (ROWS[p.kind].indexOf(p.act) * 2 + bk)}px`;
    if (p.cell !== cell) p.el.style.backgroundPosition = p.cell = cell;
    if (p.mir !== mir) { p.mir = mir; p.el.classList.toggle("mir", !!mir); }
  }
  function loop(now) {
    if (!running) return;
    requestAnimationFrame(loop);
    const dt = now - last;
    if (dt < 48) return; // 초당 20번이면 픽셀 그림에는 충분하다
    last = now;
    if (document.hidden || !layer.offsetParent) return;
    [...people].forEach((p) => { step(p, Math.min(dt, 200)); if (p.el.isConnected) draw(p); });
  }
  // 동작 줄이기 설정: 움직이지 않고 일자리에 서 있기만 한다
  function placeStill() {
    [...people].forEach(remove);
    Object.values(tiles).forEach((t) => {
      const job = JOBS[t.type];
      if (!job) return;
      const p = spawn(job.cast[0], doorOf(t.id), "resident"), s = spotAt(t.id, job.spots[0]);
      [p.x, p.y, p.face, p.lift, p.upTo] = s;
      p.act = job.act;
      p.frame = 0;
      draw(p);
    });
  }
  function init(el) {
    layer = el;
    const calm = matchMedia("(prefers-reduced-motion: reduce)");
    const mode = () => {
      still = calm.matches;
      running = !still;
      if (still) placeStill();
      else { [...people].forEach(remove); last = performance.now(); requestAnimationFrame(loop); }
    };
    calm.addEventListener("change", mode);
    mode();
  }
  return { init, sync, visit, celebrate, muster, people };
})();
