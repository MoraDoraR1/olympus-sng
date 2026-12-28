// 실시간 판정 규칙(game.js battleRates~battleSecond)을 그대로 떼어 와 돌려 본다:
// 예상 판정과 승패가 항상 같은지, 이긴 전투의 손실이 60%를 넘지 않는지, 강할수록 빨리 끝나고 덜 잃는지.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const src = fs.readFileSync(new URL("../../game.js", import.meta.url), "utf8");
const cut = src.slice(src.indexOf("  const MIN_BATTLE_SECONDS"), src.indexOf("  function squadIsFree("));
const make = new Function("h", `const { state, findEnemy, computeVerdict, totalDeployedTroops, HERO_BY_ID, BattleStage, resolveBattle } = h; let simulating = true;\n${cut}\nreturn { battleSecond, battleForecast };`);

function fight(me, enemy, duration, heroIds = [1]) {
  const out = { seconds: 0 };
  const state = { armies: [{ heroIds, mission: { kind: "monster", targetId: "a", comp: { hoplite: 100 }, phase: "battle", timeLeft: duration, battleDuration: duration, foe: 1, army: 1, sway: [0, 0] } }] };
  const verdict = () => { const ratio = (Math.max(1, me.atk - enemy.def * 0.5) * duration) / enemy.hp; return { win: ratio >= 1, ratio, army: me }; };
  const m = state.armies[0].mission;
  const game = make({ state, findEnemy: () => enemy, computeVerdict: verdict, totalDeployedTroops: () => 100, HERO_BY_ID: { 1: { name: "영웅" } }, BattleStage: {}, resolveBattle: () => { out.done = true; } });
  while (!out.done) { game.battleSecond(0); out.seconds++; assert.ok(out.seconds <= duration, "제한 시간을 넘김"); }
  return { win: m.foe <= 0, loss: 1 - m.army, seconds: out.seconds, expect: verdict(), forecast: game.battleForecast(verdict(), enemy, duration) };
}

test("실시간 판정의 승패는 예상 판정과 항상 같다", () => {
  for (let i = 0; i < 20000; i++) {
    const enemy = { atk: Math.random() * 2000, def: Math.random() * 800, hp: 100 + Math.random() * 60000 };
    const me = { atk: Math.random() * 6000, def: Math.random() * 4000, hp: 50 + Math.random() * 30000 };
    const r = fight(me, enemy, 8 + Math.floor(Math.random() * 15));
    assert.equal(r.win, r.expect.win, JSON.stringify({ me, enemy, ratio: r.expect.ratio }));
    if (r.win) assert.ok(r.loss <= 0.6 + 1e-9);
    assert.ok(r.loss >= 0 && r.loss <= 1);
  }
});

test("딱 비길 만큼의 전력도 이긴다", () => {
  for (let i = 0; i < 500; i++) assert.equal(fight({ atk: 100, def: 0, hp: 5000 }, { atk: 50, def: 0, hp: 1000 }, 10).win, true);
});

test("강할수록 빨리 끝나고 덜 잃으며, 아무리 강해도 5초 이상은 싸운다", () => {
  const enemy = { atk: 300, def: 100, hp: 12000 };
  const avg = (atk) => { let s = 0, l = 0; for (let i = 0; i < 400; i++) { const r = fight({ atk, def: 200, hp: 6000 }, enemy, 12); s += r.seconds; l += r.loss; } return { s: s / 400, l: l / 400 }; };
  const even = avg(1100), strong = avg(1900), giant = avg(90000);
  assert.ok(even.s > strong.s && even.l > strong.l && strong.l > giant.l, JSON.stringify({ even, strong, giant }));
  assert.ok(giant.s >= 5 && giant.s <= 7, `압도 ${giant.s}초`);
});

test("출격 창의 예상 시간과 손실은 실제와 가깝다", () => {
  const enemy = { atk: 300, def: 100, hp: 12000 }, me = { atk: 1500, def: 200, hp: 6000 };
  let s = 0, l = 0, f;
  for (let i = 0; i < 800; i++) { const r = fight(me, enemy, 12); s += r.seconds / 800; l += r.loss / 800; f = r.forecast; }
  assert.ok(Math.abs(s - f.seconds) <= 1, `${s} vs ${f.seconds}`);
  assert.ok(Math.abs(l - f.loss) <= 0.06, `${l} vs ${f.loss}`);
});
