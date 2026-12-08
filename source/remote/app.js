'use strict';
// Tailscale phone panel (T-030). Same actions as the Discord remote. The live view (T-034) is read-only, except that
// on a Cloudflare check page the person's own tap on the image is relayed as one click (the server re-checks the page).
const $ = (sel) => document.querySelector(sel);
const BUTTONS = [
  ['canInspect', 'inspect', '查看', ''],
  ['canStart', 'start', '開始', ''],
  ['canStop', 'stop', '停止', 'blue'],
  ['canRequeue', 'requeue', '離箱', 'red'],
  ['canReload', 'reload', '重整', ''],
];
const confirms = {};     // id -> { action, nonce } while a 離箱／清除任務 confirmation is pending
const moreOpen = {};     // id -> show the console extras (open, rename, clear, event log)
const CONFIRM_LABEL = { requeue: '確定離箱', reset: '確定清除' };
const views = {};        // id -> { ws, img, url, challenge } while the live view is open
const prizesOpen = {};   // id -> show the odds table
let busy = false;

function toast(text, error) {
  const el = $('#toast');
  el.textContent = text;
  el.className = error ? 'error' : '';
  el.hidden = !text;
}

async function api(path, data) {
  const response = await fetch('/api/' + path, data ? {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Kuji-Remote': '1' }, body: JSON.stringify(data),
  } : {});
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || `HTTP ${response.status}`);
  return body;
}

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'onclick') node.addEventListener('click', v); else node.setAttribute(k, v);
  }
  for (const child of children) if (child != null) node.append(child);
  return node;
}

function card(a) {
  const buttons = BUTTONS.filter(([flag]) => a[flag]).map(([, action, label, tone]) => {
    const pending = confirms[a.id] && confirms[a.id].action === action;
    return el('button', { type: 'button', class: pending ? 'red' : tone, onclick: () => act(a.id, action) },
      pending ? CONFIRM_LABEL[action] : label);
  });
  if (confirms[a.id]) buttons.push(el('button', { type: 'button', class: 'ghost', onclick: () => { delete confirms[a.id]; render(); } }, '取消'));
  // T-038: F5 the Chrome page on any page while the account has no task (重整 above covers the queued box page).
  if (a.canPageReload && !a.canReload) buttons.push(el('button', { type: 'button', onclick: () => pageReload(a.id) }, '重新整理'));
  buttons.push(el('button', { type: 'button', class: 'blue', onclick: () => odds(a.id) }, '配率'));
  buttons.push(el('button', { type: 'button', class: 'ghost', onclick: () => toggleScreen(a.id) }, views[a.id] ? '關畫面' : '看畫面'));
  buttons.push(el('button', { type: 'button', class: 'ghost', onclick: () => { moreOpen[a.id] = !moreOpen[a.id]; render(); } },
    moreOpen[a.id] ? '收起' : '更多'));
  const facts = el('div', { class: 'facts' },
    el('span', {}, `箱號 ${a.box || '—'}`),
    el('span', {}, `前方 ${a.queueAhead == null ? '—' : a.queueAhead + ' 人'}`),
    el('span', {}, `剩 ${a.remaining == null ? '—' : a.remaining + ' 枚'}`));
  const node = el('section', { class: 'card', 'data-id': a.id },
    el('h2', {}, `${a.id} · ${a.label || a.id}`),
    el('div', { class: 'phase' }, a.phaseLabel || a.phase || '—'),
    facts,
    a.note ? el('p', { class: 'note' }, a.note) : null,
    el('div', { class: 'buttons' }, ...buttons));
  if (prizesOpen[a.id] && a.prizes.length) {
    const pool = a.remaining || a.prizes.reduce((s, p) => s + (Number.isInteger(p.remaining) ? p.remaining : 0), 0);
    node.append(el('table', { class: 'prizes' }, ...a.prizes.map((p) => el('tr', {},
      el('td', {}, p.label || '—'),
      el('td', {}, `${p.remaining ?? '—'}／${p.total ?? '—'}`),
      el('td', {}, Number.isInteger(p.remaining) && pool ? (p.remaining / pool * 100).toFixed(1) + '%' : '—')))));
  }
  if (moreOpen[a.id]) node.append(more(a));
  const view = views[a.id];
  if (view && !view.full) {
    node.append(el('div', { class: 'hint-row' },
      el('p', { class: 'hint' }, view.challenge
        ? 'Cloudflare 驗證畫面：點圖片上的驗證框，會在電腦的 Chrome 點同一個位置。'
        : (view.url ? '● 即時畫面（點圖片可放大）' : '連線中…')),
      el('button', { type: 'button', class: 'ghost small', onclick: () => openViewer(a.id) }, '放大')));
    view.img.className = view.challenge ? 'screen tappable' : 'screen';
    view.img.style.transform = '';
    node.append(view.img);   // the same element every render, so incoming frames keep updating it
  } else if (view) {
    node.append(el('p', { class: 'hint' }, '● 全螢幕檢視中'));
  }
  return node;
}

// T-037 phone console: the main window's per-account extras. Restarting an account stays on the PC.
function more(a) {
  const extra = [];
  if (!a.opened) extra.push(el('button', { type: 'button', onclick: () => act(a.id, 'open') }, '開啟視窗'));
  extra.push(el('button', { type: 'button', class: 'ghost', onclick: () => rename(a) }, '改名'));
  if (a.canReset) {
    const pending = confirms[a.id] && confirms[a.id].action === 'reset';
    extra.push(el('button', { type: 'button', class: 'red', onclick: () => act(a.id, 'reset') }, pending ? '確定清除' : '清除任務'));
  }
  const events = (a.events || []).slice().reverse().map((e) => el('li', {},
    el('time', {}, e.at ? new Date(e.at).toLocaleTimeString('zh-TW', { hour12: false }) : '—'), ' ', e.message));
  return el('div', { class: 'more' },
    el('div', { class: 'buttons' }, ...extra),
    events.length ? el('ol', { class: 'events' }, ...events) : el('p', { class: 'note' }, '尚無事件紀錄。'));
}

async function rename(a) {
  const label = prompt(`${a.id} 的顯示名稱`, a.label || a.id);
  if (label == null || !label.trim()) return;
  await act(a.id, 'label', { label: label.trim().slice(0, 24) });
}

let last = null;
function render() {
  if (!last) return;
  $('#accounts').replaceChildren(...last.accounts.map(card));
  const time = new Date(last.readAt).toLocaleTimeString('zh-TW', { hour12: false });
  $('#status').textContent = `服務 ${last.version || '—'}・${time} 更新`;
}

async function refresh() {
  try {
    last = await api('state');
    render();
    $('#status').classList.remove('offline');
  } catch (e) {
    const offline = !navigator.onLine || e instanceof TypeError;   // fetch() itself failed: no network / Tailscale off
    $('#status').textContent = offline ? '離線：請確認 Tailscale 已連線，電腦已開機。' : '連不到：' + e.message;
    $('#status').classList.toggle('offline', offline);
  }
}

async function act(id, action, extra) {
  if (busy) return;
  busy = true;
  if (action === 'open') toast(`${id} 正在電腦上開啟 Chrome，最久約 3 分鐘…`);
  try {
    const data = { id, action, ...(extra || {}) };
    if (confirms[id] && confirms[id].action === action) data.confirm = confirms[id].nonce;
    const reply = await api('action', data);
    if (reply.confirm) {
      const pending = { action, nonce: reply.confirm };
      confirms[id] = pending;
      setTimeout(() => { if (confirms[id] === pending) { delete confirms[id]; render(); } }, 60000);
      toast(reply.message);
    } else {
      delete confirms[id];
      toast(reply.message || '已送出。');
    }
  } catch (e) {
    delete confirms[id];
    toast(e.message, true);
  } finally {
    busy = false;
    await refresh();
  }
}

async function pageReload(id) {
  if (busy) return;
  busy = true;
  try {
    toast((await api('page-reload', { id })).message);
  } catch (e) {
    toast(e.message, true);
  } finally {
    busy = false;
    setTimeout(refresh, 1500);
  }
}

async function odds(id) {
  prizesOpen[id] = true;
  await act(id, 'api_inventory');
}

// T-034: live view over a WebSocket. Chrome only sends a frame when the page changes.
function openView(id) {
  const img = el('img', { class: 'screen', alt: `${id} Chrome 即時畫面` });
  const view = { img, url: null, challenge: false, ws: new WebSocket(`wss://${location.host}/api/live/${id}`) };
  view.ws.binaryType = 'blob';
  img.addEventListener('click', (event) => {
    if (view.full) return;                     // the full-screen viewer handles its own taps
    if (view.challenge) tap(id, event, img); else openViewer(id);
  });
  view.ws.onmessage = (event) => {
    if (views[id] !== view) return;
    if (typeof event.data !== 'string') {
      const first = !view.url;
      if (view.url) URL.revokeObjectURL(view.url);
      view.url = URL.createObjectURL(event.data);
      img.src = view.url;
      if (first) render();
      return;
    }
    const msg = JSON.parse(event.data);
    if ('challenge' in msg && msg.challenge !== view.challenge) {
      view.challenge = msg.challenge;
      toast(msg.challenge ? `${id} 正在 Cloudflare 驗證，可點圖片操作。` : '');
      render();
      if (view.full) viewer.update();
    }
    if (msg.end) toast(msg.end);
    if (msg.error) toast(msg.error, true);
  };
  view.ws.onclose = () => {
    if (views[id] !== view) return;
    if (!view.url) toast(`${id} 沒有收到畫面（Chrome 縮小時不會繪製）。`, true);
    closeView(id);
  };
  views[id] = view;
  toast(`${id} 連線即時畫面…`);
  render();
}

function closeView(id) {
  const view = views[id];
  if (!view) return;
  if (view.full) viewer.close();
  delete views[id];
  if (view.ws.readyState <= 1) view.ws.close();
  if (view.url) URL.revokeObjectURL(view.url);
  render();
}

function toggleScreen(id) {
  if (views[id]) closeView(id); else openView(id);
}

async function tap(id, event, img) {
  const box = img.getBoundingClientRect();
  const x = (event.clientX - box.left) / box.width;
  const y = (event.clientY - box.top) / box.height;
  try {
    const reply = await api('tap', { id, x, y });
    toast(reply.message);
  } catch (e) {
    toast(e.message, true);
  }
}

// Full-screen viewer: pinch to zoom (1–6x), one finger to pan, double tap to zoom in/out.
// On a Cloudflare check a single tap is sent as the click; the zoomed image's on-screen box is used,
// so the position stays exact at any zoom.
// T-036 operate mode (off by default, confirmed each time): a tap clicks anywhere, a one-finger drag
// scrolls the page (pans instead while zoomed in), and the tool row scrolls and types.
const viewer = (() => {
  const stage = $('#viewer-stage');
  const title = $('#viewer-title');
  const hint = $('#viewer-hint');
  let id = null, img = null, scale = 1, tx = 0, ty = 0, operate = false;
  let scrollTimer = null, scrollPending = 0, scrollAt = null;
  const pointers = new Map();
  let gesture = null, lastTap = 0, lastTapAt = null;

  function apply() {
    const w = img.offsetWidth, h = img.offsetHeight;
    const W = stage.clientWidth, H = stage.clientHeight;
    // The image is laid out centred in the stage (offset o) and transformed from its top-left corner,
    // so its left edge on screen is o + t and its width size * scale. Centre it while it fits; otherwise
    // keep it covering the stage (left edge between room - size * scale and 0).
    const fit = (t, size, room) => {
      const o = (room - size) / 2;
      if (size * scale <= room) return (room - size * scale) / 2 - o;
      return Math.min(-o, Math.max(t, room - size * scale - o));
    };
    tx = fit(tx, w, W);
    ty = fit(ty, h, H);
    img.style.transform = `translate(${tx}px, ${ty}px) scale(${scale})`;
  }
  function zoomAt(newScale, cx, cy) {
    const box = img.getBoundingClientRect();
    const fx = (cx - box.left) / box.width, fy = (cy - box.top) / box.height;
    const w = img.offsetWidth, h = img.offsetHeight;
    const s0 = scale;
    scale = Math.min(6, Math.max(1, newScale));
    tx += fx * w * (s0 - scale);
    ty += fy * h * (s0 - scale);
    apply();
  }
  function update() {
    const view = views[id];
    if (!view) return;
    title.textContent = `${id} 即時畫面`;
    $('#viewer-operate').className = operate ? 'red small' : 'ghost small';
    $('#viewer-operate').textContent = operate ? '操作中' : '操作';
    $('#viewer-tools').hidden = !operate;
    hint.textContent = operate ? '操作模式：點一下＝在電腦上點擊；單指拖曳＝捲動（放大時為移動畫面）；兩指縮放。'
      : view.challenge ? 'Cloudflare 驗證：點驗證框就會在電腦上點同一個位置。' : '只看模式：兩指縮放、單指拖曳、點兩下放大／還原。要點擊或輸入請按「操作」。';
    hint.className = operate ? 'operate' : view.challenge ? 'challenge' : '';
  }
  function open(which) {
    const view = views[which];
    if (!view) return;
    if (id) close();
    id = which; img = view.img; view.full = true;
    scale = 1; tx = 0; ty = 0;
    img.className = 'viewer-img';
    stage.replaceChildren(img);
    $('#viewer').hidden = false;
    document.body.classList.add('viewing');
    update();
    requestAnimationFrame(apply);
    render();
  }
  function close() {
    if (!id) return;
    operate = false;
    flushScroll();
    const view = views[id];
    if (view) view.full = false;
    img.style.transform = '';
    id = null; img = null;
    pointers.clear(); gesture = null;
    $('#viewer').hidden = true;
    document.body.classList.remove('viewing');
    render();
  }
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  stage.addEventListener('pointerdown', (e) => {
    if (!img) return;
    stage.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const [a, b] = [...pointers.values()];
    gesture = pointers.size === 2
      ? { pinch: true, d: dist(a, b), s: scale }
      : { pinch: false, x: e.clientX, y: e.clientY, tx, ty, at: Date.now(), moved: false };
  });
  stage.addEventListener('pointermove', (e) => {
    if (!img || !pointers.has(e.pointerId) || !gesture) return;
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (gesture.pinch && pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      zoomAt(gesture.s * dist(a, b) / gesture.d, (a.x + b.x) / 2, (a.y + b.y) / 2);
    } else if (!gesture.pinch) {
      const dx = e.clientX - gesture.x, dy = e.clientY - gesture.y;
      if (Math.hypot(dx, dy) > 8) gesture.moved = true;
      if (!gesture.moved) return;
      if (operate && scale <= 1.01) {           // operate mode at 1x: the drag scrolls the page on the PC
        const box = img.getBoundingClientRect();
        queueScroll(-(e.clientY - (gesture.lastY ?? gesture.y)) / box.height,
          (gesture.x - box.left) / box.width, (gesture.y - box.top) / box.height);
        gesture.lastY = e.clientY;
      } else { tx = gesture.tx + dx; ty = gesture.ty + dy; apply(); }
    }
  });
  const end = (e) => {
    if (!pointers.has(e.pointerId)) return;
    pointers.delete(e.pointerId);
    const g = gesture;
    if (pointers.size > 0) {           // one finger left after a pinch: continue as a pan from here
      const [p] = [...pointers.values()];
      gesture = { pinch: false, x: p.x, y: p.y, tx, ty, at: 0, moved: true };
      return;
    }
    gesture = null;
    if (!g || g.pinch || g.moved || Date.now() - g.at > 400 || e.type === 'pointercancel') return;
    const now = Date.now();
    const near = lastTapAt && Math.hypot(e.clientX - lastTapAt.x, e.clientY - lastTapAt.y) < 30;
    if (operate) { send({ kind: 'click', ...where(e) }); return; }
    if (now - lastTap < 300 && near && !views[id]?.challenge) {
      zoomAt(scale > 1.5 ? 1 : 2.5, e.clientX, e.clientY);
      lastTap = 0;
      return;
    }
    lastTap = now; lastTapAt = { x: e.clientX, y: e.clientY };
    if (views[id]?.challenge) tap(id, e, img);
  };
  stage.addEventListener('pointerup', end);
  stage.addEventListener('pointercancel', end);
  // Stop Safari's own page zoom while the viewer is open; the viewer zooms the image instead.
  for (const type of ['gesturestart', 'gesturechange']) document.addEventListener(type, (e) => { if (id) e.preventDefault(); });
  function where(e) {
    const box = img.getBoundingClientRect();
    const clamp = (v) => Math.min(1, Math.max(0, v));
    return { x: clamp((e.clientX - box.left) / box.width), y: clamp((e.clientY - box.top) / box.height) };
  }
  async function send(input) {
    if (!id) return;
    try {
      await api('input', { id, ...input });
    } catch (err) {
      toast(err.message, true);
    }
  }
  // Drags become a few wheel events (at most one per 200 ms) instead of one per finger move.
  function queueScroll(dy, x, y) {
    scrollPending += dy;
    scrollAt = { x: Math.min(1, Math.max(0, x)), y: Math.min(1, Math.max(0, y)) };
    if (!scrollTimer) scrollTimer = setTimeout(flushScroll, 200);
  }
  function flushScroll() {
    clearTimeout(scrollTimer); scrollTimer = null;
    const dy = Math.max(-5, Math.min(5, scrollPending));
    scrollPending = 0;
    if (Math.abs(dy) > 0.005 && scrollAt) send({ kind: 'scroll', ...scrollAt, dy });
  }
  $('#viewer-operate').addEventListener('click', () => {
    if (!operate && !confirm('開啟操作模式後，點畫面會直接點電腦上的 Chrome（包含購買、付款等按鈕），也可以輸入文字。確定開啟？')) return;
    operate = !operate;
    update();
  });
  $('#viewer-up').addEventListener('click', () => send({ kind: 'scroll', x: 0.5, y: 0.5, dy: -0.6 }));
  $('#viewer-down').addEventListener('click', () => send({ kind: 'scroll', x: 0.5, y: 0.5, dy: 0.6 }));
  $('#viewer-send').addEventListener('click', async () => {
    const field = $('#viewer-text');
    if (!field.value) return;
    await send({ kind: 'text', text: field.value });
    field.value = '';
  });
  $('#viewer-text').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('#viewer-send').click(); } });
  $('#viewer-enter').addEventListener('click', () => send({ kind: 'key', key: 'Enter' }));
  $('#viewer-back').addEventListener('click', () => send({ kind: 'key', key: 'Backspace' }));
  $('#viewer-close').addEventListener('click', close);
  $('#viewer-reset').addEventListener('click', () => { scale = 1; tx = 0; ty = 0; if (img) apply(); });
  window.addEventListener('resize', () => { if (img) apply(); });
  return { open, close, update };
})();
function openViewer(id) { viewer.open(id); }

// T-037 phone console: all-account buttons and the main window's monitor settings (same ui-settings.json).
const BATCH = { start: ['canStart', '開始'], stop: ['canStop', '停止'], api_inventory: ['canRefresh', '配率'] };
async function batch(action) {
  if (busy || !last) return;
  const [flag, label] = BATCH[action];
  const ids = last.accounts.filter((a) => a[flag] && !(action === 'api_inventory' && a.phase === 'watching')).map((a) => a.id);
  if (!ids.length) return toast(`目前沒有可以${label}的帳號。`);
  const done = [], failed = [];
  busy = true;
  try {
    for (const id of ids) {
      try { await api('action', { id, action }); done.push(id); } catch (e) { failed.push(`${id}（${e.message}）`); }
    }
  } finally {
    busy = false;
  }
  toast((done.length ? `${label}：${done.join('、')} 已送出。` : '') + (failed.length ? ` 失敗：${failed.join('、')}` : ''), failed.length > 0);
  await refresh();
}

function fillSettings(s) {
  const form = $('#settings');
  for (const name of ['count', 'minSeconds', 'maxSeconds', 'inventorySeconds']) form.elements[name].value = s[name] ?? '';
  form.elements.requeuePrizes.value = (s.requeuePrizes || []).join(',');
  form.elements.requeueAhead.value = s.requeueAhead == null ? '' : s.requeueAhead;
  form.elements.entryRefresh.checked = !!s.entryRefresh;
  form.elements.autoRefreshInventory.checked = !!s.autoRefreshInventory;
}

async function loadSettings() {
  try { fillSettings((await api('settings')).settings); } catch (e) { toast(e.message, true); }
}

$('#settings').addEventListener('submit', async (event) => {
  event.preventDefault();
  const f = event.target.elements;
  const data = { count: f.count.value, minSeconds: f.minSeconds.value, maxSeconds: f.maxSeconds.value,
    inventorySeconds: f.inventorySeconds.value, requeuePrizes: f.requeuePrizes.value, requeueAhead: f.requeueAhead.value,
    entryRefresh: f.entryRefresh.checked, autoRefreshInventory: f.autoRefreshInventory.checked };
  try {
    const reply = await api('settings', data);
    fillSettings(reply.settings);
    toast(reply.message);
  } catch (e) {
    toast(e.message, true);
  }
  refresh();
});
$('#settings-reload').addEventListener('click', loadSettings);
for (const button of document.querySelectorAll('[data-batch]')) button.addEventListener('click', () => batch(button.dataset.batch));
$('#console-toggle').addEventListener('click', () => {
  const box = $('#console');
  box.hidden = !box.hidden;
  $('#console-toggle').textContent = box.hidden ? '主控台' : '收起';
  if (!box.hidden) loadSettings();
});

$('#refresh').addEventListener('click', refresh);
// A phone in the pocket must not keep Chrome encoding frames: close live views when hidden, reopen on return.
let resume = [];
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    resume = Object.keys(views);
    resume.forEach(closeView);
  } else {
    resume.forEach(openView);
    resume = [];
    refresh();
  }
});
window.addEventListener('online', refresh);
// PWA: cache only the page shell (see sw.js); account data and actions always go to the PC.
if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
refresh();
setInterval(() => { if (!document.hidden && !busy) refresh(); }, 5000);
