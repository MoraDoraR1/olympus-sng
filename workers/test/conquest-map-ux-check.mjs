// 정복 맵 조작 확인: 지형 그림, 끌어서 이동, 확대·축소, 성 누르기, 미니맵 표시.
import { chromium } from "playwright";

const SITE = "http://127.0.0.1:8791";

async function main() {
  const rand = Math.floor(Math.random() * 1e6);
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium-1194/chrome-linux/chrome", args: ["--no-sandbox"] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const fails = [];
  const check = (name, ok, extra = "") => { console.log(ok ? "OK  " : "FAIL", name, extra); if (!ok) fails.push(name); };
  page.on("pageerror", (err) => { console.error("pageerror:", err.message); fails.push("pageerror"); });

  await page.goto(`${SITE}/index.html`, { waitUntil: "networkidle" });
  await page.fill("#login-nickname", `mapux${rand}`);
  await page.fill("#login-password", "pass1234");
  await page.click("#btn-register-submit");
  await page.waitForSelector("#screen-title:not([hidden])", { timeout: 10000 });
  await page.click("#btn-start-game");
  await page.waitForSelector("#city-viewport:not([hidden])", { timeout: 10000 });
  await page.evaluate(async () => {
    const headers = { "Content-Type": "application/json", Authorization: `Bearer ${localStorage.getItem("olympusSngAuthToken")}` };
    const { state } = await fetch("/api/state", { headers }).then((r) => r.json());
    state.tiles.castle.level = 5;
    await fetch("/api/state", { method: "PUT", headers, body: JSON.stringify({ state }) });
    await fetch("/api/conquest/spawn", { method: "POST", headers });
  });

  await page.click("#btn-worldmap");
  await page.waitForSelector("#conquest-minimap:not([hidden])", { timeout: 10000 });
  const tutorial = page.locator("#modal-conquest-tutorial:not([hidden]) .modal-close");
  if (await tutorial.count()) await tutorial.click();
  await page.waitForSelector(".wm-castle.me, .wm-castle", { timeout: 10000 });
  await page.waitForTimeout(800);

  const colors = await page.evaluate(() => {
    const src = document.querySelector("#worldmap-viewport canvas");
    const c = document.createElement("canvas"); c.width = 64; c.height = 64;
    const x = c.getContext("2d"); x.drawImage(src, 0, 0, 64, 64);
    const d = x.getImageData(0, 0, 64, 64).data; const set = new Set();
    for (let i = 0; i < d.length; i += 4) if (d[i + 3]) set.add((d[i] >> 3) + "," + (d[i + 1] >> 3) + "," + (d[i + 2] >> 3));
    return set.size;
  });
  check("지형이 그려짐", colors > 30, `색 ${colors}가지`);

  const seen = async () => (await page.locator("#conquest-status").innerText()).match(/지금 보는 곳 \((\d+), (\d+)\)/).slice(1).map(Number);
  const camera = () => page.evaluate(() => ({ ...WorldMap.camera }));
  const [mx, my] = await page.evaluate(() => document.querySelector("#conquest-status").innerText.match(/내 성 \((\d+), (\d+)\)/).slice(1).map(Number));
  const s0 = await seen();
  check("내 성에서 시작", Math.abs(s0[0] - mx) <= 1 && Math.abs(s0[1] - my) <= 1, `${s0}`);

  // 지도 끝에서 막히지 않도록 가운데 쪽으로 끈다
  const box = await page.locator("#worldmap-viewport").boundingBox();
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2, dx = mx > 100 ? 1 : -1, dy = my > 100 ? 1 : -1;
  const a = await camera();
  await page.mouse.move(cx, cy + 150);
  await page.mouse.down();
  await page.mouse.move(cx + dx * 300, cy + 150 + dy * 200, { steps: 10 });
  await page.mouse.up();
  await page.waitForTimeout(900);
  const b = await camera();
  check("끌면 이동", Math.abs(b.x - a.x) > 1 && Math.abs(b.y - a.y) > 1, `(${a.x.toFixed(1)}, ${a.y.toFixed(1)}) -> (${b.x.toFixed(1)}, ${b.y.toFixed(1)})`);
  check("끌기는 칸 정보를 열지 않음", await page.locator("#conquest-tile-info").isHidden());

  await page.click("#btn-map-in");
  await page.waitForTimeout(400);
  check("확대", (await camera()).k > b.k);
  await page.click("#btn-map-out");
  await page.click("#btn-map-home");
  await page.waitForTimeout(1500);
  const s1 = await seen();
  check("내 성으로 돌아오기", Math.abs(s1[0] - mx) <= 1 && Math.abs(s1[1] - my) <= 1, `${s1}`);

  const free = await page.evaluate(() => { const r = document.querySelector("#worldmap-viewport").getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height - 120]; });
  await page.mouse.click(free[0], free[1]);
  await page.waitForTimeout(500);
  check("칸을 누르면 정보", await page.locator("#conquest-tile-info").isVisible());

  await browser.close();
  if (fails.length) { console.error("실패:", fails.join(", ")); process.exit(1); }
  console.log("PASS");
}

main().catch((e) => { console.error(e); process.exit(1); });
