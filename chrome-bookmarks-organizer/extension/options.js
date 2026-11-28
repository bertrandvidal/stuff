import { DEFAULTS, getSettings } from './lib/config.js';
import { truncate } from './lib/tree.js';

const $ = (id) => document.getElementById(id);
const send = (msg) => chrome.runtime.sendMessage(msg);

const fmtTime = (t) => (t ? new Date(t).toLocaleString() : 'never');

function el(tag, attrs = {}, ...children) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v);
  }
  for (const c of children) if (c != null) e.append(c);
  return e;
}

// ---------- recent links ----------

const OUTCOME = { filed: 'Filed', review: 'Sent to review', failed: 'Failed', paused: 'Filing paused' };
const PREVIEW = 300; // characters of page text shown before "Show all"

// Delete asks for a second click; this remembers the first one across the
// 15-second refresh, for a few seconds.
let armedDelete = null; // { id, at }
const ARM_MS = 8000;
// A message under one entry after Move or Delete fails, kept across refreshes briefly.
let notice = null; // { id, text, at }

// The page refreshes every 15 seconds; reopen whatever was unfolded.
function folded(key, open, summary, ...body) {
  const d = el('details', { 'data-key': key }, el('summary', {}, summary), ...body);
  if (open.has(key)) d.open = true;
  return d;
}

// What Claude was shown for one link. Every value here came from the web, so
// it only ever goes in as text, never as HTML.
function whatClaudeSaw(r, key, open) {
  if (!r) return null;
  const parts = [];
  if (r.steps?.length) parts.push(el('div', { class: 'muted' }, r.steps.join('; ')));
  const dl = el('dl', { class: 'kv' });
  for (const [k, v] of r.fields || []) dl.append(el('dt', {}, k), el('dd', {}, v));
  if (r.headings?.length) dl.append(el('dt', {}, 'Headings'), el('dd', {}, r.headings.join(' · ')));
  if (dl.childElementCount) parts.push(dl);
  if (r.text) {
    parts.push(el('div', {},
      el('span', { class: 'muted' }, `Text (${r.text.length.toLocaleString()} characters sent): `),
      truncate(r.text, PREVIEW)));
    if (r.text.length > PREVIEW) parts.push(folded(`${key}:text`, open, 'Show all', el('pre', { class: 'excerpt' }, r.text)));
  }
  if (!dl.childElementCount && !r.text) parts.push(el('div', { class: 'muted' }, 'Only the saved title and URL.'));
  const how = r.note ? `${r.source}: ${r.note}` : r.source;
  return folded(`${key}:saw`, open, `What Claude saw (${how})`, ...parts);
}

// Move and Delete, on the newest entry for each bookmark still around.
function linkActions(e, folders, rerender) {
  const sel = el('select', { 'data-key': `move:${e.id}` }, el('option', { value: '' }, 'Move to…'));
  for (const f of folders) sel.append(el('option', { value: f.id }, f.path));
  const act = async (msg) => {
    const r = await send(msg);
    notice = r?.error ? { id: e.id, text: r.error, at: Date.now() } : null;
    rerender();
  };
  const moveBtn = el('button', { onclick: () => { if (sel.value) { moveBtn.disabled = true; act({ cmd: 'moveBookmark', id: e.id, folderId: sel.value }); } } }, 'Move');
  const armed = armedDelete?.id === e.id && Date.now() - armedDelete.at < ARM_MS;
  const delBtn = el('button', {
    class: armed ? 'danger armed' : 'danger',
    onclick: () => {
      if (armedDelete?.id === e.id && Date.now() - armedDelete.at < ARM_MS) {
        armedDelete = null;
        delBtn.disabled = true;
        act({ cmd: 'deleteBookmark', id: e.id });
      } else {
        armedDelete = { id: e.id, at: Date.now() };
        rerender();
        setTimeout(rerender, ARM_MS + 100); // the label goes back to "Delete" when the second click expires
      }
    },
  }, armed ? 'Delete from all devices?' : 'Delete');
  const cancel = armed ? el('button', { onclick: () => { armedDelete = null; rerender(); } }, 'Cancel') : null;
  const msg = notice?.id === e.id && Date.now() - notice.at < 15000 ? el('span', { class: 'err' }, notice.text) : null;
  return el('div', { class: 'row actions' }, sel, moveBtn, delBtn, cancel, msg);
}

function recentEntry(e, open, actions) {
  const key = `${e.at}:${e.url}`;
  const head = el('div', { class: 'row' },
    el('span', { class: `badge ${e.outcome}` }, OUTCOME[e.outcome] || e.outcome),
    el('span', { class: 'muted' }, fmtTime(e.at)),
    e.by === 'you' ? el('span', { class: 'muted' }, 'by you') : null,
    e.count > 1 ? el('span', { class: 'muted' }, `(${e.count} runs in a row)`) : null);
  return el('li', {},
    head,
    el('div', {}, el('a', { href: e.url, target: '_blank', rel: 'noopener' }, e.newTitle || e.title || e.url)),
    e.outcome === 'filed' ? el('div', {}, `→ ${e.path}`, e.confidence ? el('span', { class: 'muted' }, ` · ${e.confidence} confidence`) : null) : null,
    e.outcome === 'review' && e.path ? el('div', {}, `Suggested: ${e.path}`) : null,
    e.error ? el('div', { class: 'err' }, e.error) : null,
    e.next ? el('div', { class: 'muted' }, e.next) : null,
    e.reason ? el('div', { class: 'muted' }, `Why: ${e.reason}`) : null,
    e.newTitle ? el('div', { class: 'muted' }, `Title: "${e.title}" → "${e.newTitle}"`) : null,
    e.deleted ? el('div', { class: 'err' }, 'Deleted by you.') : null,
    whatClaudeSaw(e.read, key, open),
    e.errorDetail && e.errorDetail !== e.error
      ? folded(`${key}:err`, open, 'Error details', el('pre', { class: 'excerpt' }, e.errorDetail)) : null,
    actions);
}

async function render() {
  const o = await send({ cmd: 'overview' });
  const s = await getSettings();
  $('inboxPath').textContent = `${o.rootName || s.rootFolderName}/${s.inboxName}`;
  $('reviewPath').textContent = `${o.rootName || s.rootFolderName}/${s.reviewName}`;
  $('rootName').textContent = o.rootName || 'not found';
  $('inboxCount').textContent = String(o.inboxCount ?? 0);
  $('lastRun').textContent = fmtTime(o.status.lastRun);
  $('lastResult').textContent = o.status.lastResult || '';
  const problem = o.error || o.status.lastError || o.warning || '';
  $('lastError').textContent = problem || 'none';
  $('lastError').className = problem ? 'err' : 'ok';

  // Review queue
  const review = $('review');
  review.replaceChildren();
  $('reviewCount').textContent = String(o.reviewItems.length);
  if (!o.reviewItems.length) review.append(el('li', { class: 'empty' }, 'Nothing waiting.'));
  for (const it of o.reviewItems) {
    const sel = el('select');
    const suggested = o.folders.find((f) => f.path === it.suggestedPath);
    if (!suggested) sel.append(el('option', { value: '' }, it.suggestedPath ? `Choose a folder (Claude suggested "${it.suggestedPath}")` : 'Choose a folder…'));
    for (const f of o.folders) {
      const opt = el('option', { value: f.id }, f.path);
      if (suggested && f.id === suggested.id) opt.selected = true;
      sel.append(opt);
    }
    const fileBtn = el('button', { class: 'primary', onclick: async () => {
      if (!sel.value) return;
      fileBtn.disabled = true;
      await send({ cmd: 'fileFromReview', id: it.id, folderId: sel.value });
      render();
    } }, 'File here');
    const retryBtn = el('button', { onclick: async () => { await send({ cmd: 'retry', id: it.id }); render(); } }, 'Retry');
    review.append(el('li', {},
      el('a', { href: it.url, target: '_blank', rel: 'noopener' }, it.title || it.url),
      el('div', { class: 'reason' },
        it.confidence ? `${it.confidence} confidence. ` : '',
        it.reason || 'Moved here by hand.'),
      el('div', { class: 'row' }, sel, fileBtn, retryBtn)));
  }

  // Recent links
  const recent = $('recent');
  const open = new Set([...recent.querySelectorAll('details[open]')].map((d) => d.dataset.key));
  // A folder picked in a Move list survives the refresh too.
  const picked = new Map([...recent.querySelectorAll('select[data-key]')].map((s) => [s.dataset.key, s.value]));
  recent.replaceChildren();
  if (!o.recent?.length) recent.append(el('li', { class: 'empty' }, 'No links handled yet.'));
  const withActions = new Set(); // a bookmark listed several times gets its buttons once, on the newest entry
  for (const e of o.recent || []) {
    let actions = null;
    if (e.id && !e.deleted && !withActions.has(e.id)) {
      withActions.add(e.id);
      actions = linkActions(e, o.folders || [], render);
    }
    recent.append(recentEntry(e, open, actions));
  }
  for (const s of recent.querySelectorAll('select[data-key]')) if (picked.get(s.dataset.key)) s.value = picked.get(s.dataset.key);

  // Activity log
  const log = $('log');
  log.replaceChildren();
  if (!o.log.length) log.append(el('tr', {}, el('td', { class: 'empty' }, 'No activity yet.')));
  for (const e of o.log.slice(0, 60)) {
    const cls = e.level === 'error' ? 'err' : e.level === 'review' || e.level === 'warn' ? 'warn' : '';
    log.append(el('tr', {},
      el('td', { class: 'when' }, fmtTime(e.at)),
      el('td', {},
        el('div', { class: cls }, e.msg),
        e.title ? el('div', { class: 'muted' }, e.title) : null,
        e.reason ? el('div', { class: 'muted' }, `Why: ${e.reason}`) : null)));
  }

  // Learned examples
  const ex = $('examples');
  ex.replaceChildren();
  $('exampleCount').textContent = String(o.examples.length);
  if (!o.examples.length) ex.append(el('li', { class: 'empty' }, 'None yet.'));
  for (const e of o.examples) {
    ex.append(el('li', {}, el('a', { href: e.url, target: '_blank', rel: 'noopener' }, e.title), el('div', { class: 'reason' }, `→ ${e.path} (${e.note})`)));
  }

  $('tree').value = o.treeMarkdown || '';
}

async function loadSettings() {
  const s = await getSettings();
  for (const k of Object.keys(DEFAULTS)) {
    const input = $(k);
    if (!input) continue;
    if (input.type === 'checkbox') input.checked = !!s[k];
    else input.value = s[k];
  }
}

// Show each folder name's default next to its field.
for (const hint of document.querySelectorAll('[data-default-for]')) {
  hint.append(` Default: ${DEFAULTS[hint.dataset.defaultFor]}`);
}

function readForm() {
  const next = {};
  for (const [k, def] of Object.entries(DEFAULTS)) {
    const input = $(k);
    if (!input) continue;
    if (input.type === 'checkbox') next[k] = input.checked;
    else if (typeof def === 'number') {
      const n = Number(input.value);
      next[k] = Number.isFinite(n) && input.value !== '' ? Math.max(Number(input.min) || 0, n) : def;
    } else next[k] = input.value.trim();
  }
  return next;
}

async function save(next) {
  const out = $('saved');
  const r = await send({ cmd: 'saveSettings', settings: next });
  if (r?.error) {
    out.className = 'err';
    out.textContent = r.error;
    return;
  }
  out.className = 'ok';
  out.textContent = r.renamed?.length ? `Saved. Renamed ${r.renamed.join(', ')}.` : 'Saved';
  setTimeout(() => (out.textContent = ''), 4000);
  await loadSettings();
  render();
}

$('settings').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await save(readForm());
});

$('resetNames').addEventListener('click', async () => {
  const next = { ...readForm(), rootFolderName: DEFAULTS.rootFolderName, inboxName: DEFAULTS.inboxName, reviewName: DEFAULTS.reviewName };
  await save(next);
});

$('runNow').addEventListener('click', async () => {
  const b = $('runNow');
  b.disabled = true;
  b.textContent = 'Filing… (Claude takes ~20s per link)';
  try {
    const r = await send({ cmd: 'sweep' });
    if (r?.skipped) $('testResult').textContent = `Skipped: ${r.skipped}`;
  } finally {
    b.disabled = false;
    b.textContent = 'File inbox now';
    render();
  }
});

$('test').addEventListener('click', async () => {
  const out = $('testResult');
  out.className = 'muted';
  out.textContent = 'Testing…';
  const r = await send({ cmd: 'ping' });
  if (r?.ok) {
    out.className = r.auth_ok && r.isolation_ok !== false ? 'ok' : 'warn';
    out.textContent = (r.auth_ok
      ? `Connected. Claude Code ${r.claude_version || ''} is signed in.`
      : `Host works, but Claude Code isn't signed in: ${r.auth_detail || 'run "claude auth login" in Terminal'}`)
      + (r.isolation ? ` ${r.isolation}` : '');
  } else {
    out.className = 'err';
    out.textContent = r?.error || 'No response from native host';
  }
});

$('clearLog').addEventListener('click', async () => { await send({ cmd: 'clearLog' }); render(); });
$('clearRecent').addEventListener('click', async () => { await send({ cmd: 'clearRecent' }); render(); });
$('clearExamples').addEventListener('click', async () => {
  if (confirm('Forget every learned example?')) { await send({ cmd: 'clearExamples' }); render(); }
});
$('copyTree').addEventListener('click', async () => {
  await navigator.clipboard.writeText($('tree').value);
  $('copied').textContent = 'Copied';
  setTimeout(() => ($('copied').textContent = ''), 2000);
});

loadSettings();
render();
setInterval(render, 15000);
