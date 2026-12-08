'use strict';
// Tailscale phone panel (T-030). Same actions as the Discord remote; screenshots are read-only.
const $ = (sel) => document.querySelector(sel);
const BUTTONS = [
  ['canInspect', 'inspect', '查看', ''],
  ['canStart', 'start', '開始', ''],
  ['canStop', 'stop', '停止', 'blue'],
  ['canRequeue', 'requeue', '離箱', 'red'],
  ['canReload', 'reload', '重整', ''],
];
const confirms = {};     // id -> nonce while a 離箱 confirmation is pending
const screens = {};      // id -> object URL of the last screenshot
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
    const pending = action === 'requeue' && confirms[a.id];
    return el('button', { type: 'button', class: pending ? 'red' : tone, onclick: () => act(a.id, action) },
      pending ? '確定離箱' : label);
  });
  if (confirms[a.id]) buttons.push(el('button', { type: 'button', class: 'ghost', onclick: () => { delete confirms[a.id]; render(); } }, '取消'));
  buttons.push(el('button', { type: 'button', class: 'blue', onclick: () => odds(a.id) }, '配率'));
  buttons.push(el('button', { type: 'button', class: 'ghost', onclick: () => screen(a.id) }, '看畫面'));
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
  if (screens[a.id]) node.append(el('img', { class: 'screen', src: screens[a.id], alt: `${a.id} Chrome 畫面` }));
  return node;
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
  } catch (e) {
    $('#status').textContent = '連不到：' + e.message;
  }
}

async function act(id, action) {
  if (busy) return;
  busy = true;
  try {
    const data = { id, action };
    if (action === 'requeue' && confirms[id]) data.confirm = confirms[id];
    const reply = await api('action', data);
    if (reply.confirm) {
      confirms[id] = reply.confirm;
      setTimeout(() => { if (confirms[id] === reply.confirm) { delete confirms[id]; render(); } }, 60000);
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

async function odds(id) {
  prizesOpen[id] = true;
  await act(id, 'api_inventory');
}

async function screen(id) {
  toast(`${id} 讀取畫面中…`);
  try {
    const response = await fetch('/api/screen/' + id);
    if (!response.ok) throw new Error((await response.json().catch(() => ({}))).error || `HTTP ${response.status}`);
    if (screens[id]) URL.revokeObjectURL(screens[id]);
    screens[id] = URL.createObjectURL(await response.blob());
    toast('');
    render();
  } catch (e) {
    toast(e.message, true);
  }
}

$('#refresh').addEventListener('click', refresh);
document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
refresh();
setInterval(() => { if (!document.hidden && !busy) refresh(); }, 5000);
