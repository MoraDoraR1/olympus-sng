// 도시의 하늘과 빛 — 시각에 따라 색·그림자·불빛을 바꾸고, 구름 그늘·빛줄기·안개·먼지·반딧불을 그린다.
// 장식일 뿐이라 게임 상태는 건드리지 않는다. 그림은 tools/art/light.py → light_sheet.py가 만든다.
window.CitySky = (() => {
  "use strict";
  const MAP = window.CITY_MAP, LIGHT = window.CITY_LIGHT;
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const PHASES = ["dawn", "day", "dusk", "night"];
  const NAMES = { auto: "지금 시각", dawn: "새벽", day: "낮", dusk: "해 질 녘", night: "밤" };
  const PIN_HOUR = { dawn: 6.2, day: 12, dusk: 18.4, night: 22.5 };
  // 하루의 마디: [시각, 새벽, 낮, 저녁, 밤]. 사이는 부드럽게 섞는다
  const DAY = [[0, 0, 0, 0, 1], [4.6, 0, 0, 0, 1], [5.8, 1, 0, 0, 0], [6.8, 1, 0, 0, 0], [8.4, 0, 1, 0, 0], [16.4, 0, 1, 0, 0], [17.8, 0, 0, 1, 0], [18.9, 0, 0, 1, 0], [20.2, 0, 0, 0, 1], [24, 0, 0, 0, 1]];
  // 색 보정: 도시 전체에 곱하는 색
  const TINT = { dawn: [226, 206, 214], day: [255, 252, 244], dusk: [255, 212, 176], night: [100, 118, 178] };
  const SKY = { dawn: ["#7E8FB4", "#E9B9A0"], day: ["#5C93BE", "#BFDCE2"], dusk: ["#5A5488", "#EE9A58"], night: ["#141B38", "#36436E"] };
  const w = { dawn: 0, day: 1, dusk: 0, night: 0 };
  const EDGE = 48; // 끌어 옮길 때 가장자리가 비지 않도록 화면보다 넓게 그리는 폭(px)
  let stage, dial, duskBox, pin = localStorage.getItem("olympusSky") || "auto", hour = 12, shown = "", buildings = [], wallTier = -1;
  const layers = {}, rect = { x: 0, y: 0, w: 800, h: 450 };
  const px = (x, y) => [MAP.cx + 12 * (x + y), MAP.cy + 6 * (x - y)];
  const mix = (table) => [0, 1, 2].map((i) => PHASES.reduce((s, p) => s + table[p][i] * w[p], 0));
  const el = (tag, cls, z, parent) => { const e = document.createElement(tag); e.className = cls; if (z) e.style.zIndex = z; parent.appendChild(e); return e; };

  function readClock() {
    const d = new Date();
    hour = pin === "auto" ? d.getHours() + d.getMinutes() / 60 : PIN_HOUR[pin];
    let i = 0;
    while (hour > DAY[i + 1][0]) i++;
    const a = DAY[i], b = DAY[i + 1], k = (hour - a[0]) / (b[0] - a[0]), s = k * k * (3 - 2 * k);
    PHASES.forEach((p, n) => { w[p] = a[n + 1] + (b[n + 1] - a[n + 1]) * s; });
  }

  // ---------- 그림자·저녁빛·불빛 그림 ----------
  // 지금 필요한 시간대의 그림만 불러온다. key가 같으면 다시 만들지 않는다
  const pics = new Map();
  function pic(key, parent, src, box, cls) {
    let e = pics.get(key);
    if (!src) { if (e) { e.remove(); pics.delete(key); } return; }
    if (!e) { e = el("img", cls, 0, parent); e.alt = ""; e.draggable = false; pics.set(key, e); }
    if (e.dataset.src === src) return;
    e.dataset.src = src; e.src = src;
    if (box) e.style.cssText = `left:${box[0]}px;top:${box[1]}px;width:${box[2]}px;height:${box[3]}px`;
  }
  const FULL = [0, 0, MAP.w, MAP.h];
  const need = { s0: () => w.dawn, s1: () => w.day + w.night, s2: () => w.dusk };
  function place() {
    if (!stage || wallTier < 0) return;
    const dir = "assets/light/";
    ["s0", "s1", "s2"].forEach((s, i) => {
      const on = need[s]() > 0.01;
      pic(`g-${s}`, layers[s], on && `${dir}ground_${s}.webp`, FULL, "");
      pic(`w-${s}`, layers[s], on && `${dir}wall_${wallTier}_${s}.webp`, FULL, "");
      buildings.forEach((b) => { const m = b.pic && LIGHT[b.pic]; pic(`${b.id}-${s}`, layers[s], on && m && `${dir}${b.pic}_${s}.webp`, m ? at(b, m.s[i]) : 0, ""); });
    });
    const dusk = w.dusk > 0.01, lit = w.night + w.dusk + w.dawn > 0.01;
    pic("trees-e", layers.ground, dusk && `${dir}trees_e.webp`, FULL, "sky-dusk");
    pic("back-e", layers.back, dusk && `${dir}wall_${wallTier}_back_e.webp`, FULL, "sky-dusk");
    pic("front-e", layers.front, dusk && `${dir}wall_${wallTier}_front_e.webp`, FULL, "sky-dusk");
    pic("g-glow", layers.glow, lit && `${dir}ground_g.webp`, FULL, "flick");
    pic("w-glow", layers.glow, lit && LIGHT.gate[wallTier] && `${dir}wall_${wallTier}_g.webp`, FULL, "");
    buildings.forEach((b, i) => { const m = b.pic && LIGHT[b.pic]; pic(`${b.id}-g`, layers.glow, lit && b.built && m && m.g && `${dir}${b.pic}_g.webp`, m && m.g ? at(b, m.g) : 0, i % 3 ? "" : "flick"); });
    buildings.forEach((b) => pic(`${b.id}-e`, duskBox(b.id), dusk && b.pic && LIGHT[b.pic] && `${dir}${b.pic}_e.webp`, null, `spr ${b.pic.startsWith("castle") ? "spr-c" : "spr-b"} sky-dusk`));
  }
  const at = (b, box) => { const [x, y] = px(...MAP.plots[b.id]); return [Math.round(x) + box[0], Math.round(y) + box[1], box[2], box[3]]; };

  function apply() {
    readClock();
    const c = mix(TINT).map(Math.round), st = stage.style;
    st.setProperty("--s0", (w.dawn * 0.62).toFixed(3));
    st.setProperty("--s1", (w.day * 0.7 + w.night * 0.36).toFixed(3));
    st.setProperty("--s2", (w.dusk * 0.68).toFixed(3));
    st.setProperty("--dusk", w.dusk.toFixed(3));
    layers.tint.style.backgroundColor = `rgb(${c})`;
    layers.tint.hidden = w.day > 0.995;
    layers.glow.style.opacity = Math.min(1, w.night + w.dusk * 0.5 + w.dawn * 0.3).toFixed(3);
    place();
    drawDial();
    if (calm.matches) drawAir(0);
  }

  // ---------- 하늘판: 상단 이름 옆의 작은 하늘 ----------
  function drawDial() {
    const key = `${pin}|${hour.toFixed(2)}`;
    if (!dial || shown === key) return;
    shown = key;
    const c = dial.querySelector("canvas"), g = c.getContext("2d"), W = c.width, H = c.height;
    const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
    const col = (n) => `rgb(${mix(Object.fromEntries(PHASES.map((p) => [p, hex(SKY[p][n])]))).map(Math.round)})`;
    const grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, col(0)); grd.addColorStop(0.8, col(1));
    g.fillStyle = grd; g.fillRect(0, 0, W, H);
    g.fillStyle = `rgba(240,238,220,${w.night})`;
    [[5, 5], [12, 10], [20, 4], [27, 9], [33, 5], [9, 16], [30, 16]].forEach(([x, y]) => g.fillRect(x, y, 1, 1));
    const sun = hour > 5 && hour < 19.6, k = sun ? (hour - 5) / 14.6 : ((hour + 24 - 19.6) % 24) / 9.4, x = 4 + k * (W - 8), y = 26 - Math.sin(k * Math.PI) * 17;
    g.fillStyle = sun ? "#FFE3A0" : "#E9E6D2"; g.beginPath(); g.arc(x, y, sun ? 4.5 : 4, 0, 7); g.fill();
    if (!sun) { g.fillStyle = col(0); g.beginPath(); g.arc(x + 2.2, y - 1.2, 3.4, 0, 7); g.fill(); }
    const land = mix(TINT).map((v, i) => Math.round(v * [0.27, 0.29, 0.2][i]));
    g.fillStyle = `rgb(${land})`; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 29); g.lineTo(8, 25); g.lineTo(15, 29); g.lineTo(25, 22); g.lineTo(34, 28); g.lineTo(W, 26); g.lineTo(W, H); g.fill();
    const now = PHASES.reduce((a, p) => (w[p] > w[a] ? p : a), "day"), label = pin === "auto" ? `${NAMES[now]} (지금 시각을 따름)` : `${NAMES[pin]}로 고정`;
    dial.title = `하늘: ${label}. 누르면 시간대를 바꿔 봅니다`;
    dial.setAttribute("aria-label", dial.title);
  }
  function cyclePin() {
    const order = ["auto", ...PHASES];
    pin = order[(order.indexOf(pin) + 1) % order.length];
    localStorage.setItem("olympusSky", pin);
    stage.classList.add("sky-shift");
    clearTimeout(cyclePin.t);
    cyclePin.t = setTimeout(() => stage.classList.remove("sky-shift"), 1600);
    apply();
    seed();
    return NAMES[pin];
  }

  // ---------- 볼류메트릭 라이트·구름 그늘·안개 (WebGL) ----------
  // 구름층에 난 틈으로 해가 비친다고 보고, 화면의 한 점마다 높이를 따라 올라가며 빛이 닿는 곳을 더한다.
  // 그래서 땅의 구름 그늘과 공중의 빛줄기가 같은 구름에서 나온다. 결과는 '더하는 빛 + 덮는 어둠' 한 장이다.
  const FRAG = `precision highp float; uniform vec4 R; uniform vec2 res; uniform float t; uniform vec4 W; uniform vec2 S; uniform vec3 C;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float f3(vec2 p){ return n(p)*.57+n(p*2.1+7.)*.29+n(p*4.3+3.)*.14; }
float gap(vec2 g){ return smoothstep(.40,.60,f3(g/vec2(300.,170.)+vec2(t*.011,-t*.004))); }
float slit(vec2 g){ vec2 d=normalize(vec2(0.,1.)-S); float u=dot(g,vec2(-d.y,d.x)),v=dot(g,d); return smoothstep(.40,.72,n(vec2(u/30.+t*.03,v/420.))*.62+n(vec2(u/11.-t*.05,v/300.+5.))*.38); }
void main(){
  vec2 p=R.xy+vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/res*R.zw; vec3 add=vec3(0.); float cover=0.;
  float shade=1.-gap(p+S*230.); cover=shade*dot(W,vec4(.12,.17,.16,.10));
  float ray=0.; float j=h(gl_FragCoord.xy+fract(t));
  for(int i=0;i<12;i++){ float k=(float(i)+j)/12.; float z=k*230.; vec2 g=p+vec2(0.,z)+S*(230.-z); ray+=gap(g)*slit(g)*(1.-k*.55); }
  ray=ray/12.; ray=smoothstep(.05,.42,ray); float dust=.72+.28*f3(p/vec2(60.,46.)+vec2(-t*.05,t*.03));
  add+=C*ray*dust*dot(W,vec4(.38,.15,.35,.065));
  vec2 q=p/vec2(330.,120.); float m=f3(q+vec2(t*.016,0.)+.6*f3(q*1.7-t*.01)); m=smoothstep(.40,.78,m)*dot(W,vec4(.36,0.,.08,.12));
  vec3 fog=W.x*vec3(.93,.83,.80)+W.y*vec3(.9)+W.z*vec3(.98,.72,.50)+W.w*vec3(.34,.42,.62);
  float far=smoothstep(430.,-40.,p.y)*dot(W,vec4(.34,.16,.36,.24)); m=1.-(1.-m)*(1.-far);
  add=add*(1.-m*.5)+fog*m; cover=1.-(1.-cover)*(1.-m);
  gl_FragColor=vec4(add,cover); }`;
  let gl = null, U = null, load = 0;
  function initAir() {
    const c = layers.air;
    gl = c.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, powerPreference: "low-power" });
    if (!gl) return;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 a; void main(){ gl_Position=vec4(a,0.,1.); }"));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { gl = null; return; }
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "a"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "a"), 2, gl.FLOAT, false, 0, 0);
    U = Object.fromEntries(["R", "res", "t", "W", "S", "C"].map((k) => [k, gl.getUniformLocation(pr, k)]));
    c.addEventListener("webglcontextlost", (e) => { e.preventDefault(); gl = null; });
    c.addEventListener("webglcontextrestored", initAir);
  }
  // 해가 있는 쪽(화면 기준): 새벽은 왼쪽, 저녁은 오른쪽 — 그림자 그림의 방향과 맞춘다
  const SUN = { dawn: [-1.5, -0.25, 0], day: [-0.7, -0.35, 0], dusk: [1.5, -0.25, 0], night: [-0.6, -0.5, 0] };
  const RAY = { dawn: [1, 0.80, 0.62], day: [1, 0.95, 0.80], dusk: [1, 0.68, 0.38], night: [0.55, 0.68, 1] };
  function drawAir(t) {
    if (!gl) return;
    const [W, H] = moveTo(layers.air, load ? 4.5 : 2.5);
    gl.viewport(0, 0, W, H);
    gl.uniform4f(U.R, rect.x, rect.y, rect.w, rect.h); gl.uniform2f(U.res, W, H); gl.uniform1f(U.t, t);
    gl.uniform4f(U.W, w.dawn, w.day, w.dusk, w.night);
    const s = mix(SUN), r = mix(RAY);
    gl.uniform2f(U.S, s[0], s[1]); gl.uniform3f(U.C, ...r);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  // ---------- 파티클: 지도 픽셀과 같은 굵기의 점으로 그린다 ----------
  const bits = [];
  const rnd = (a, b) => a + Math.random() * (b - a);
  const SMOKE = { tavern_2: [29, -50], tavern_3: [29, -52], barracks_1: [-3, 10] }; // 굴뚝·화덕의 자리(건물 원점 기준 px)
  function seed() {
    bits.length = 0;
    if (calm.matches) return;
    const area = Math.min(1.6, (rect.w * rect.h) / 360000), air = (n, make) => { for (let i = 0; i < Math.round(n * area); i++) bits.push(make()); };
    const any = () => ({ x: rnd(0, 1), y: rnd(0, 1) });
    air(46 * (w.day * 0.55 + w.dawn + w.dusk), () => ({ k: "mote", ...any(), v: rnd(2, 7), a: rnd(0, 6), s: rnd(0.6, 1.6) }));
    air(9 * (w.day + w.dusk * 0.7), () => ({ k: "leaf", ...any(), v: rnd(9, 16), a: rnd(0, 6), c: ["#B9A25C", "#8F9A56", "#C08A56", "#D8C79C"][Math.floor(rnd(0, 4))] }));
    air(44 * w.night + 10 * w.dusk, () => ({ k: "fly", ...any(), v: rnd(3, 8), a: rnd(0, 6), s: rnd(0.5, 1.3) }));
  }
  const puffs = [];
  let puffAt = 0;
  function emit(t) {
    if (t < puffAt || puffs.length > 90) return;
    puffAt = t + 0.16;
    const near = (x, y) => x > rect.x - 40 && x < rect.x + rect.w + 40 && y > rect.y - 20 && y < rect.y + rect.h + 60;
    const ember = (x, y) => { if (near(x, y) && Math.random() < (w.night + w.dusk > 0.4 ? 0.12 : 0.04)) puffs.push({ k: "ember", x: x + rnd(-2, 2), y, t, life: rnd(0.8, 1.8), a: rnd(0, 6) }); };
    MAP.fires.forEach(([x, y]) => ember(x, y));
    buildings.forEach((b) => {
      if (!b.built) return;
      const [x, y] = px(...MAP.plots[b.id]), s = SMOKE[b.pic];
      ((LIGHT[b.pic] || {}).f || []).forEach(([dx, dy]) => ember(x + dx, y + dy));
      if (s && near(x + s[0], y + s[1]) && Math.random() < 0.55) puffs.push({ k: "smoke", x: x + s[0], y: y + s[1], t, life: rnd(3, 4.6), a: rnd(0, 6) });
    });
    const f = MAP.props.find((p) => p[0] === "fountain");
    if (f) { const [x, y] = px(f[1], f[2]); if (near(x, y)) for (let i = 0; i < 2; i++) puffs.push({ k: "drop", x, y: y - 27, t, life: 0.75, a: rnd(-1, 1) }); }
  }
  function drawBits(t) {
    const [W, H] = moveTo(layers.bits, 1), g = layers.bits.getContext("2d");
    g.clearRect(0, 0, W, H);
    const dot = (x, y, s, col, a) => { if (a <= 0) return; g.globalAlpha = Math.min(1, a); g.fillStyle = col; g.fillRect(Math.round(x), Math.round(y), s, s); };
    emit(t);
    const warm = w.dusk > 0.4 ? "#FFD79A" : w.dawn > 0.4 ? "#FFEBD2" : "#FFF6DA";
    bits.forEach((b) => {
      // 지도에 붙어 다니도록 화면 밖으로 나가면 반대편에서 다시 들어온다
      const wrap = (v, m) => ((v % m) + m) % m, sx = (b.x * 900 - rect.x) , sy = (b.y * 620 - rect.y);
      if (b.k === "mote") dot(wrap(sx + t * b.v + Math.sin(t * 0.5 + b.a) * 9, W), wrap(sy - t * b.v * 0.35 + Math.cos(t * 0.4 + b.a) * 6, H), 1, warm, 0.18 + 0.5 * Math.max(0, Math.sin(t * b.s + b.a)));
      else if (b.k === "leaf") { const x = wrap(sx + t * b.v * 0.9 + Math.sin(t * 1.4 + b.a) * 8, W), y = wrap(sy + t * b.v * 0.6, H); dot(x, y, 1, b.c, 0.9); if (Math.sin(t * 5 + b.a) > 0) dot(x + 1, y, 1, b.c, 0.8); }
      else {
        const x = wrap(sx + Math.sin(t * 0.35 * b.s + b.a) * 26 + t * 1.2, W), y = wrap(sy + Math.cos(t * 0.5 * b.s + b.a * 2) * 15, H), a = Math.max(0, Math.sin(t * 1.5 * b.s + b.a * 3)) ** 2;
        [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([i, j]) => dot(x + i, y + j, 1, "#C6DC62", a * 0.34)); dot(x, y, 1, "#F6F8A8", a);
      }
    });
    for (let i = puffs.length - 1; i >= 0; i--) {
      const q = puffs[i], k = (t - q.t) / q.life;
      if (k >= 1 || k < 0) { puffs.splice(i, 1); continue; }
      const x = q.x - rect.x, y = q.y - rect.y;
      if (q.k === "smoke") { const r = 1.5 + k * 5, a = (1 - k) * Math.min(1, k * 6) * 0.3; g.globalAlpha = a; g.fillStyle = w.night > 0.5 ? "#7E88A8" : "#D9D2C2"; g.beginPath(); g.ellipse(Math.round(x + k * 13 + Math.sin(q.a + k * 5) * 2), Math.round(y - k * 34), r, r * 0.8, 0, 0, 7); g.fill(); }
      else if (q.k === "ember") dot(x + Math.sin(q.a + k * 7) * 4 + k * 4, y - k * 26, 1, k < 0.5 ? "#FFC765" : "#E0672E", 1 - k * k);
      else dot(x + q.a * 11 * k, y - 12 * Math.sin(k * Math.PI * 0.78) + k * 15, 1, k < 0.5 ? "#E6F2F0" : "#A9CDD0", 0.85 * (1 - k * 0.5));
    }
    g.globalAlpha = 1;
  }

  // 화면이 버거워하면(프레임 간격이 길어지면) 빛줄기의 해상도와 횟수부터 줄인다
  let last = 0, lastAir = 0, ready = false, prev = 0, gap = 16, calmUntil = 0;
  function loop(now) {
    requestAnimationFrame(loop);
    const step = now - prev;
    prev = now;
    if (document.hidden || !stage.offsetParent || step > 500) { calmUntil = now + 3000; return; }
    gap += (step - gap) * 0.03;
    if (now > calmUntil && load < 2 && gap > 36) { load++; calmUntil = now + 4000; gap = 16; }
    if (now - last < 45) return; // 초당 약 20장이면 느리게 흐르는 빛과 먼지에는 충분하다
    const t = now / 1000;
    last = now;
    drawBits(t);
    if (now - lastAir > [60, 180, 1500][load]) { lastAir = now; drawAir(t); }
  }
  // 캔버스는 그리는 순간에 자리를 옮긴다: 지도를 끄는 동안에도 빛과 먼지가 땅에 붙어 있다
  function moveTo(c, k) {
    const W = Math.round(rect.w / k), H = Math.round(rect.h / k);
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
    c.style.cssText = `z-index:${c.style.zIndex};left:${rect.x}px;top:${rect.y}px;width:${rect.w}px;height:${rect.h}px`;
    return [W, H];
  }
  function view(x, y, W, H) {
    const nw = Math.ceil(W) + 2 * EDGE, nh = Math.ceil(H) + 2 * EDGE, grown = Math.abs(nw - rect.w) + Math.abs(nh - rect.h) > 60;
    Object.assign(rect, { x: Math.round(x) - EDGE, y: Math.round(y) - EDGE, w: nw, h: nh });
    if (!ready) return;
    if (grown) seed();
    if (calm.matches) drawAir(0);
  }
  function init(stageEl, duskOf) {
    stage = stageEl;
    duskBox = duskOf;
    layers.ground = el("div", "sky-layer", 1, stage);
    layers.shade = el("div", "sky-layer", 55, stage);
    ["s0", "s1", "s2"].forEach((s) => { layers[s] = el("div", `sky-shade ${s}`, 0, layers.shade); });
    layers.back = el("div", "sky-layer", 61, stage);
    layers.front = el("div", "sky-layer", 1001, stage);
    layers.tint = el("div", "sky-tint", 1250, stage);
    layers.glow = el("div", "sky-glow", 1251, stage);
    layers.air = el("canvas", "sky-air", 1255, stage);
    layers.bits = el("canvas", "sky-bits", 1256, stage);
    dial = document.getElementById("sky-dial");
    initAir();
    ready = true;
    apply();
    seed();
    setInterval(apply, 20000);
    if (!calm.matches) requestAnimationFrame(loop); else drawAir(0);
  }
  // list: [{ id, pic: "farm_2", built, busy }], tier: 성벽 단계
  function sync(list, tier) {
    const key = JSON.stringify([list, tier]);
    if (key === sync.key || !stage) return;
    sync.key = key;
    buildings.forEach((b) => { if (!list.some((n) => n.id === b.id && n.pic === b.pic)) ["s0", "s1", "s2", "g", "e"].forEach((s) => pic(`${b.id}-${s}`, null, null)); });
    buildings = list;
    wallTier = tier;
    place();
  }
  // 정복 지도도 같은 하늘빛을 쓴다: 곱하는 색과 시간대 비중
  const light = () => { if (!stage) readClock(); return { tint: mix(TINT), ...w }; };
  return { init, sync, view, cyclePin, light, phase: () => ({ ...w, load }), get pin() { return pin; } };
})();
