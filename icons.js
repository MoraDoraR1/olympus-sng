// 이모지를 픽셀 아이콘으로 바꿔 보여준다.
// 게임 문구 곳곳(버튼·토스트·로그·팝업)에 있는 이모지를 그대로 두고, 화면에 붙는 순간
// <i class="ic ic-이름">이모지</i>로 감싼다. 글자는 크기 0으로 남아 있어 복사·검색·읽기에는 영향이 없다.
// 아이콘 그림과 순번은 tools/art/ui.py가 만드는 assets/ui/icons16.png · icons24.png · icons.css.
(function () {
  "use strict";
  const MAP = {
    "🌾": "food", "🪵": "wood", "🪨": "stone", "⛏": "hammer", "🪙": "gold", "💰": "gold", "🛡": "shield", "🪖": "helm", "⚔": "swords",
    "🏰": "castle", "🏯": "castle", "🏛": "temple", "👑": "crown", "📜": "scroll", "✨": "spark", "🌟": "spark", "★": "star", "🏗": "hammer",
    "🍺": "mug", "🧩": "shard", "✅": "check", "✓": "check", "❤": "heart", "🤖": "gear", "📖": "book", "📚": "book", "⚠": "warn", "🏆": "trophy",
    "🚚": "cart", "🔒": "lock", "💀": "skull", "📍": "pin", "🎫": "ticket", "🗺": "map", "🧱": "wall", "🍀": "clover", "🐍": "snake",
    "⏳": "hourglass", "🕒": "hourglass", "🕐": "hourglass", "⬆": "up", "⬇": "down", "🎯": "target", "🌀": "portal", "🎒": "bag", "🦸": "hero",
    "🐴": "horse", "🐎": "boot", "🐾": "paw", "🧨": "bomb", "🐱": "cat", "📊": "chart", "🔄": "refresh", "↺": "refresh", "🏠": "home", "🏘": "home",
    "✉": "mail", "📦": "crate", "🔭": "scope", "🌅": "sun", "❌": "x", "➕": "plus", "🌫": "fog", "💾": "save", "🛒": "bag", "❔": "help",
    "🔙": "back", "🤝": "hands", "🌱": "sprout", "👤": "person", "🚪": "door", "🎲": "dice",
  };
  // ★는 등급 표기(★7)로 글자와 함께 쓰이므로 글자 그대로 둔다
  delete MAP["★"];
  const SPLIT = new RegExp(`(${Object.keys(MAP).join("|")})\uFE0F?`, "gu");
  const SKIP = new Set(["SCRIPT", "STYLE", "OPTION", "TEXTAREA", "INPUT", "TITLE"]);
  function convert(node) {
    const text = node.nodeValue, parent = node.parentElement;
    if (!parent || SKIP.has(parent.tagName) || parent.classList.contains("ic")) return;
    SPLIT.lastIndex = 0;
    if (!SPLIT.test(text)) return;
    SPLIT.lastIndex = 0;
    const out = document.createDocumentFragment();
    let from = 0, m;
    while ((m = SPLIT.exec(text))) {
      if (m.index > from) out.append(text.slice(from, m.index));
      const i = document.createElement("i");
      i.className = `ic ic-${MAP[m[1]]}`;
      i.textContent = m[0];
      out.append(i);
      from = m.index + m[0].length;
    }
    if (from < text.length) out.append(text.slice(from));
    node.replaceWith(out);
  }
  function walk(root) {
    if (root.nodeType === Node.TEXT_NODE) return convert(root);
    if (root.nodeType !== Node.ELEMENT_NODE || SKIP.has(root.tagName) || root.classList.contains("ic")) return;
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), found = [];
    while (it.nextNode()) found.push(it.currentNode);
    found.forEach(convert);
  }
  walk(document.body);
  new MutationObserver((list) => {
    for (const rec of list) {
      if (rec.type === "characterData") convert(rec.target);
      else rec.addedNodes.forEach((n) => { if (n.isConnected) walk(n); });
    }
  }).observe(document.body, { childList: true, subtree: true, characterData: true });
})();
