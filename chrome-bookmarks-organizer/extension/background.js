// Chrome Bookmarks Organizer: background service worker.
//
// Flow: a bookmark lands in the inbox folder (default worthy-reads/_inbox),
// usually via Chrome Sync from the phone -> we extract what the page is about
// -> Claude Code on this Mac picks a folder through the native messaging host
// -> we move the bookmark, or park it in the review folder (default
// worthy-reads/_review) when Claude isn't confident. Folder names are settings.

import { HOST_NAME, CONFIDENCE_RANK, DEFAULTS, getSettings } from './lib/config.js';
import {
  findRootFolder, findChildFolder, collectFolders, indexUrls, normalizeUrl,
  resolveFolder, treeToMarkdown, truncate, folderNameProblems, planFolderRenames, isFilingTarget, isTrimmedTitle,
} from './lib/tree.js';
import { summarizeContent, describeError, addRecent } from './lib/report.js';
import { parseHtmlMeta, looksBlocked, isGoodEnough, mergeContent, pageExtractor, isPrivateUrl, wellFormedDeep, MAX_HTML } from './lib/extract.js';

const MAX_LOG = 150;
const MAX_EXAMPLES = 30;
const LOCK_STALE_MS = 15 * 60 * 1000;

// Bookmark ids we are moving ourselves, so onMoved doesn't record them as corrections.
const selfMoves = new Set();
let sweeping = false;
// A trigger (new bookmark, alarm, "File inbox now") arrived while a sweep was
// running. The sweep may have read the inbox before that link arrived, and
// the skipped trigger was its only "sweep soon": without a rerun the link
// waited for the 15-minute safety-net alarm.
let sweepAgain = false;

// ---------- lifecycle ----------

chrome.runtime.onInstalled.addListener(() => setup());
chrome.runtime.onStartup.addListener(() => setup());
chrome.action.onClicked.addListener(() => chrome.runtime.openOptionsPage());

async function setup() {
  const s = await getSettings();
  await chrome.alarms.create('sweep', { periodInMinutes: Math.max(1, s.sweepMinutes), delayInMinutes: 1 });
  await updateBadge();
}

chrome.alarms.onAlarm.addListener((a) => {
  if (a.name === 'sweep' || a.name === 'sweep-soon') sweep(`alarm:${a.name}`);
});

function scheduleSoon() {
  // Debounced: sync often delivers several bookmarks in a burst.
  chrome.alarms.create('sweep-soon', { delayInMinutes: 0.5 });
}

chrome.bookmarks.onCreated.addListener(async (id, node) => {
  if (!node.url) return;
  const ctx = await getContext({ create: false });
  if (ctx.inbox && node.parentId === ctx.inbox.id) scheduleSoon();
});

chrome.bookmarks.onMoved.addListener(async (id, info) => {
  if (selfMoves.has(id)) { selfMoves.delete(id); return; }
  const ctx = await getContext({ create: false });
  if (ctx.inbox && info.parentId === ctx.inbox.id) scheduleSoon();
  await trackUserMove(id, info, ctx);
  if (ctx.review && (info.parentId === ctx.review.id || info.oldParentId === ctx.review.id)) updateBadge();
});

chrome.bookmarks.onRemoved.addListener(() => updateBadge());

// ---------- storage helpers ----------

async function getStore(keys) { return chrome.storage.local.get(keys); }
async function setStore(obj) { return chrome.storage.local.set(obj); }

async function log(entry) {
  const { log: entries = [] } = await getStore('log');
  entries.unshift({ at: Date.now(), level: 'info', ...entry });
  await setStore({ log: entries.slice(0, MAX_LOG) });
}

async function setStatus(patch) {
  const { status = {} } = await getStore('status');
  await setStore({ status: { ...status, ...patch } });
}

// ---------- folder context ----------

async function getContext({ create }) {
  const s = await getSettings();
  const tree = await chrome.bookmarks.getTree();
  const { node: root, warning } = findRootFolder(tree, s.rootFolderName);
  if (!root) return { s, error: `Couldn't find a bookmark folder named "${s.rootFolderName}". Check the name in settings.` };
  let inbox = findChildFolder(root, s.inboxName);
  let review = findChildFolder(root, s.reviewName);
  if (create && !inbox) inbox = await chrome.bookmarks.create({ parentId: root.id, title: s.inboxName, index: 0 });
  if (create && !review) review = await chrome.bookmarks.create({ parentId: root.id, title: s.reviewName, index: 1 });
  const folders = collectFolders(root, { exclude: [s.inboxName, s.reviewName], samples: s.samplesPerFolder });
  // Every folder counts for duplicate checks; only leaf folders below the top level receive links.
  const targets = folders.filter(isFilingTarget);
  const noTargets = folders.length && !targets.length
    ? `"${root.title}" has no subfolders to file into, so every link will go to review.` : null;
  return { s, root, inbox, review, folders, targets, warning: warning || noTargets };
}

// Sent with every host message so the Mac side's CLI tools (--tree, --selftest)
// use the same names as the extension.
const folderNames = (s) => ({ root: s.rootFolderName, inbox: s.inboxName, review: s.reviewName });

async function saveSettings(input) {
  const prev = await getSettings();
  const next = { ...DEFAULTS, ...prev, ...input };
  for (const k of ['rootFolderName', 'inboxName', 'reviewName']) next[k] = String(next[k] ?? '').trim();

  const problems = folderNameProblems(next);
  if (problems.length) return { error: problems.join(' ') };

  const tree = await chrome.bookmarks.getTree();
  const { node: root } = findRootFolder(tree, next.rootFolderName);
  if (!root) {
    return { error: `No bookmark folder named "${next.rootFolderName}" was found. Create it in Chrome first, or check the spelling.` };
  }
  const { renames, errors } = planFolderRenames(root, prev, next);
  if (errors.length) return { error: errors.join(' ') };

  for (const r of renames) {
    await chrome.bookmarks.update(r.id, { title: r.title });
    await log({ msg: `Renamed folder "${r.from}" to "${r.title}"` });
  }
  await chrome.storage.local.set({ settings: next });
  await setup();
  return { ok: true, renamed: renames.map((r) => `${r.from} → ${r.title}`) };
}

async function moveTo(id, parentId) {
  selfMoves.add(id);
  try {
    await chrome.bookmarks.move(id, { parentId });
  } catch (e) {
    selfMoves.delete(id);
    throw e;
  }
}

// ---------- native host (Claude Code) ----------

// A failure of the bridge or of Claude Code itself, not of the link being
// filed. The sweep pauses on these and leaves links in the inbox, uncounted.
function systemicError(message) {
  const e = new Error(message);
  e.systemic = true;
  return e;
}

class HostClient {
  constructor(name) {
    this.name = name;
    this.pending = new Map();
    this.seq = 0;
    this.dead = null;
  }
  connect() {
    // An open native port keeps the service worker alive while Claude works.
    this.port = chrome.runtime.connectNative(this.name);
    this.port.onMessage.addListener((m) => {
      const p = this.pending.get(m.id);
      if (!p) return;
      this.pending.delete(m.id);
      clearTimeout(p.timer);
      p.resolve(m);
    });
    this.port.onDisconnect.addListener(() => {
      const raw = chrome.runtime.lastError?.message || 'Native host disconnected';
      if (/not found/i.test(raw)) {
        this.dead = `Native host not installed (${raw}) Run mac-host/install.sh.`;
      } else if (/forbidden/i.test(raw)) {
        this.dead = `Native host refused this extension (${raw}) Re-run install.sh with the ID shown on chrome://extensions.`;
      } else if (/exited/i.test(raw)) {
        this.dead = `Native host crashed (${raw}) Check ~/.chrome-bookmarks-organizer/host.log.`;
      } else {
        // Any other way of losing the bridge ("Failed to start native messaging
        // host.", "Error when communicating with the native messaging host.").
        this.dead = `Lost the connection to the Mac bridge (${raw}) Check ~/.chrome-bookmarks-organizer/host.log.`;
      }
      // Whatever the cause, it isn't the link's fault: reject as systemic so the
      // sweep pauses instead of counting a failed attempt for every link.
      for (const p of this.pending.values()) { clearTimeout(p.timer); p.reject(systemicError(this.dead)); }
      this.pending.clear();
    });
  }
  request(type, payload = {}, timeoutMs = 300000) {
    if (this.dead) return Promise.reject(systemicError(this.dead));
    const id = ++this.seq;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error('Timed out waiting for Claude Code'));
      }, timeoutMs);
      this.pending.set(id, { resolve, reject, timer });
      try {
        this.port.postMessage({ id, type, ...payload });
      } catch (e) {
        clearTimeout(timer);
        this.pending.delete(id);
        reject(systemicError(`Lost the connection to the Mac bridge (${e.message})`)); // port already closed
      }
    });
  }
  disconnect() { try { this.port?.disconnect(); } catch { /* already closed */ } }
}

// ---------- content extraction ----------

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function withTimeout(promise, ms, message) {
  let timer;
  const timeout = new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(message)), ms); });
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

// Read at most `max` characters of the body, then stop the download.
async function readCapped(res, max) {
  if (!res.body?.getReader) return (await res.text()).slice(0, max);
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let out = '';
  try {
    while (out.length < max) {
      const { done, value } = await reader.read();
      if (done) break;
      out += decoder.decode(value, { stream: true });
    }
  } finally {
    reader.cancel().catch(() => {});
  }
  return out.slice(0, max);
}

async function fetchPage(url, timeoutMs) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      // No cookies. With them, the request carried your logins to whatever
      // site a redirect pointed at, even SameSite=Strict ones, which a normal
      // page visit never sends. Logged-in and bot-walled pages are still read
      // by the hidden window below, like a normal visit.
      credentials: 'omit',
      redirect: 'follow',
      signal: ctrl.signal,
      headers: { Accept: 'text/html,application/xhtml+xml;q=0.9,*/*;q=0.8' },
    });
    if (isPrivateUrl(res.url)) {
      // Redirected to this Mac or the local network: never read it.
      res.body?.cancel?.().catch?.(() => {});
      return { ok: false, privateRedirect: true, error: 'redirected to a local network address; not read' };
    }
    const ct = res.headers.get('content-type') || '';
    const download = /attachment/i.test(res.headers.get('content-disposition') || '');
    if (!/html|xml/i.test(ct) || download) {
      res.body?.cancel?.().catch?.(() => {});
      return { ok: res.ok, status: res.status, isHtml: false, content: { contentType: ct || 'unknown', finalUrl: res.url } };
    }
    const html = await readCapped(res, MAX_HTML);
    const content = { ...parseHtmlMeta(html), finalUrl: res.url };
    return { ok: res.ok, status: res.status, isHtml: true, blocked: looksBlocked(res.status, content.pageTitle, html), content };
  } catch (e) {
    return { ok: false, error: e.name === 'AbortError' ? `no response within ${timeoutMs / 1000}s` : e.message };
  } finally {
    clearTimeout(timer);
  }
}

function waitForComplete(tabId, timeoutMs) {
  return new Promise((resolve) => {
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      chrome.tabs.onUpdated.removeListener(onUpd);
      clearTimeout(timer);
      resolve();
    };
    const onUpd = (id, info) => { if (id === tabId && info.status === 'complete') finish(); };
    const timer = setTimeout(finish, timeoutMs);
    chrome.tabs.onUpdated.addListener(onUpd);
    chrome.tabs.get(tabId).then((t) => { if (t.status === 'complete') finish(); }).catch(finish);
  });
}

async function runExtractor(tabId) {
  // injectImmediately: don't wait for the page to go idle, which a page that
  // keeps loading forever never does.
  const [{ result } = {}] = await chrome.scripting.executeScript({ target: { tabId }, func: pageExtractor, injectImmediately: true });
  return result;
}

// Real Chrome, with your cookies and a real rendering engine: gets past most
// bot walls (Medium, Substack, Cloudflare) that block a plain fetch. Bounded by
// timeoutMs from start to finish; the window is always closed afterwards.
async function extractViaTab(url, timeoutMs) {
  let win = null;
  let tabId = null;
  try {
    win = await chrome.windows.create({ url, state: 'minimized', focused: false });
    tabId = win.tabs?.[0]?.id;
  } catch {
    const tab = await chrome.tabs.create({ url, active: false });
    tabId = tab.id;
  }
  const work = (async () => {
    await waitForComplete(tabId, Math.max(3000, timeoutMs - 8000));
    await sleep(1500); // let client-rendered pages settle
    let result = await runExtractor(tabId);
    if (result?.blocked) {
      // Cloudflare's JS challenge usually clears itself in a few seconds in a real browser.
      await sleep(5000);
      result = await runExtractor(tabId);
    }
    // The page may have redirected to this Mac or the local network.
    if (result && isPrivateUrl(result.finalUrl)) return { error: 'redirected to a local network address; not read' };
    return result || { error: 'no result' };
  })();
  work.catch(() => {}); // after a timeout, its later failure (window closed) is expected
  try {
    return await withTimeout(work, timeoutMs, `page didn't finish loading within ${timeoutMs / 1000}s`);
  } finally {
    if (win) await chrome.windows.remove(win.id).catch(() => {});
    else if (tabId) await chrome.tabs.remove(tabId).catch(() => {});
  }
}

// Why a plain fetch result wasn't used, in a few words, for the read trail.
function fetchProblem(f) {
  if (f.error) return f.error;
  if (f.blocked) return `blocked by a bot check (HTTP ${f.status})`;
  if (!f.ok) return `HTTP ${f.status}`;
  return 'too little text';
}

// Reads the page for Claude. The result also carries `reads`: one line per
// step tried and how it went, shown under "What Claude saw" on the extension
// page (it isn't sent to Claude).
async function extractContent(url, s) {
  const reads = [];
  const done = (content) => ({ ...content, reads });
  if (!/^https?:/i.test(url)) return done({ source: 'none', note: 'not a web page' });
  if (isPrivateUrl(url)) return done({ source: 'none', note: 'local network address; not read' });
  const timeoutMs = Math.min(120, Math.max(5, Number(s.pageTimeoutSeconds) || DEFAULTS.pageTimeoutSeconds)) * 1000;
  const f = await fetchPage(url, timeoutMs);

  // A PDF, image or download: a window would only download it again, so go by the URL and type.
  if (f.ok && f.isHtml === false) {
    reads.push(`plain fetch: not a web page (${f.content.contentType})`);
    return done({ ...f.content, source: 'fetch', note: `not a web page (${f.content.contentType})` });
  }
  // A dead link: there's nothing for a window to read.
  if (f.status === 404 || f.status === 410) {
    reads.push(`plain fetch: dead link (HTTP ${f.status})`);
    return done({ source: 'unavailable', note: `dead link (HTTP ${f.status})` });
  }

  const fetched = f.ok && !f.blocked ? f.content : null;
  if (fetched && isGoodEnough(fetched)) {
    reads.push('plain fetch: ok');
    return done({ ...fetched, source: 'fetch' });
  }
  reads.push(`plain fetch: ${fetchProblem(f)}`);
  // A public page that redirects the plain read to a local address would do
  // the same in the window: go by title and URL.
  if (f.privateRedirect) return done({ source: 'unavailable', note: f.error });

  if (s.useTabFallback) {
    try {
      const t = await extractViaTab(url, timeoutMs);
      if (t && !t.error && !t.blocked) {
        reads.push('hidden window: ok');
        return done({ ...mergeContent(fetched || {}, t), source: fetched ? 'fetch+tab' : 'tab' });
      }
      reads.push(`hidden window: ${t?.error || 'blocked by a bot check'}`);
    } catch (e) {
      reads.push(`hidden window: ${e.message}`);
    }
  } else {
    reads.push('hidden window: off in settings');
  }
  if (fetched) return done({ ...fetched, source: 'fetch (thin)' });
  return done({ source: 'unavailable', note: f.error || (f.blocked ? `blocked (HTTP ${f.status})` : `HTTP ${f.status}`) });
}

// ---------- recent links (the list on the extension page) ----------

async function recordLink(entry) {
  const { recent = [] } = await getStore('recent');
  await setStore({ recent: addRecent(recent, entry) });
}

// ---------- the sweep ----------

export async function sweep(reason = 'manual') {
  if (sweeping) {
    sweepAgain = true;
    return { skipped: 'already running' };
  }
  // Claim the sweep before the first await. Checking the flag, awaiting the
  // storage lock and only then setting the flag let two triggers that fire
  // together (the overdue alarms when the Mac wakes, or an alarm plus "File
  // inbox now") both run, asking Claude twice per link and moving it twice.
  sweeping = true;
  try {
    // The storage lock covers a worker restart mid-sweep, which resets `sweeping`.
    const { lock } = await chrome.storage.session.get('lock');
    if (lock && Date.now() - lock < LOCK_STALE_MS) return { skipped: 'locked' };
    await chrome.storage.session.set({ lock: Date.now() });
    try {
      return await doSweep(reason);
    } catch (e) {
      await setStatus({ lastRun: Date.now(), lastError: e.message });
      await log({ level: 'error', msg: `Sweep failed: ${e.message}` });
      return { error: e.message };
    } finally {
      await chrome.storage.session.remove('lock');
      await updateBadge();
    }
  } finally {
    sweeping = false;
    if (sweepAgain) {
      sweepAgain = false;
      scheduleSoon();
    }
  }
}

async function doSweep(reason) {
  const ctx = await getContext({ create: true });
  const { s } = ctx;
  if (ctx.error) {
    await setStatus({ lastRun: Date.now(), lastError: ctx.error });
    return { error: ctx.error };
  }
  const items = (await chrome.bookmarks.getChildren(ctx.inbox.id)).filter((n) => n.url);
  if (!items.length) {
    await setStatus({ lastRun: Date.now(), lastResult: 'Inbox empty', lastError: ctx.warning || null });
    return { processed: 0 };
  }

  const urlIndex = indexUrls(ctx.root, ctx.folders, [ctx.review]);
  const store = await getStore(['attempts', 'examples']);
  const attempts = store.attempts || {};
  const examples = (store.examples || []).slice(0, MAX_EXAMPLES);

  const host = new HostClient(HOST_NAME);
  host.connect();
  const counts = { filed: 0, review: 0, failed: 0 };
  try {
    for (const item of items.slice(0, s.maxPerSweep)) {
      let content = null; // what was read, also shown for a link that then failed
      try {
        const dupPath = urlIndex.get(normalizeUrl(item.url));
        if (dupPath !== undefined) {
          await park(item, ctx, { suggestedPath: dupPath, confidence: 'high', reason: `Already bookmarked in ${dupPath}` });
          counts.review++;
          continue;
        }
        content = await extractContent(item.url, s);
        const { reads, ...sent } = content; // the read trail is for the extension page only
        const job = {
          bookmark: { title: item.title, url: item.url },
          content: sent,
          rootName: ctx.root.title,
          folders: ctx.targets.map((f) => ({ path: f.path, count: f.count, samples: f.samples })),
          examples,
          model: s.model,
        };
        // wellFormedDeep: no half emoji (from any cut-off text) reaches the Mac.
        const resp = await host.request('categorize', { job: wellFormedDeep(job), folderNames: folderNames(s) });
        if (!resp.ok) {
          const err = new Error(resp.error || 'Claude Code returned an error');
          err.systemic = !!resp.systemic; // a Claude Code problem, not this link's
          throw err;
        }
        const { outcome, path } = await applyDecision(item, resp.decision, content, ctx);
        counts[outcome]++;
        urlIndex.set(normalizeUrl(item.url), path); // a second copy later in this run is a duplicate
        delete attempts[item.id];
      } catch (e) {
        // Problems with Claude Code (signed out, usage limit, offline, too old)
        // or the bridge pause filing; links wait in the inbox, attempts uncounted.
        if (e.systemic) {
          await recordLink({
            outcome: 'paused', id: item.id, title: item.title, url: item.url, read: summarizeContent(content),
            error: describeError(e.message), errorDetail: e.message, next: 'Links wait in the inbox; filing resumes on the next run.',
          });
          await log({ level: 'error', msg: `Filing paused: ${e.message}` });
          await setStatus({ lastRun: Date.now(), lastError: e.message });
          return { error: e.message, paused: true };
        }
        attempts[item.id] = (attempts[item.id] || 0) + 1;
        counts.failed++;
        const last = attempts[item.id] >= s.maxAttempts;
        await recordLink({
          outcome: 'failed', id: item.id, title: item.title, url: item.url, read: summarizeContent(content),
          error: describeError(e.message), errorDetail: e.message,
          next: last ? `Moved to review after ${s.maxAttempts} tries.` : `Attempt ${attempts[item.id]} of ${s.maxAttempts}; retries on the next run.`,
        });
        if (last) {
          await park(item, ctx, { suggestedPath: '', confidence: 'low', reason: `Couldn't categorize after ${s.maxAttempts} tries: ${e.message}` }, { record: false });
          urlIndex.set(normalizeUrl(item.url), ctx.review.title);
          delete attempts[item.id];
        }
      }
    }
  } finally {
    host.disconnect();
    await setStore({ attempts });
  }

  if (items.length > s.maxPerSweep) scheduleSoon();
  const summary = `Filed ${counts.filed}, sent ${counts.review} to review, ${counts.failed} failed (${reason})`;
  // One line per run in the activity log; each link is in Recent links.
  await log({ level: counts.failed ? 'warn' : 'info', msg: `Run: ${summary}` });
  await setStatus({ lastRun: Date.now(), lastResult: summary, lastError: counts.failed ? 'Some links failed; see Recent links' : ctx.warning || null });
  return { processed: counts.filed + counts.review, ...counts };
}

async function applyDecision(item, d, content, ctx) {
  const { s } = ctx;
  const target = resolveFolder(ctx.targets, d.folder_path);
  const confident = CONFIDENCE_RANK[d.confidence] >= CONFIDENCE_RANK[s.minConfidence];

  if (target && confident && d.is_career_relevant !== false) {
    await moveTo(item.id, target.id);
    const cleaned = (d.clean_title || '').trim();
    // Only a trimmed form of the title (site name or author removed) is used.
    // A rewrite could be text a web page talked Claude into, and the new title
    // would sync to every device. When the phone saved the URL as the title,
    // the page's own title is the one that may be trimmed.
    const titles = [item.title];
    if (/^https?:\/\//i.test(item.title || '') || item.title === item.url) titles.push(content.title, content.pageTitle);
    const renamed = s.cleanTitles && cleaned !== item.title && titles.some((t) => isTrimmedTitle(cleaned, t));
    if (renamed) await chrome.bookmarks.update(item.id, { title: cleaned });
    await recordLink({
      outcome: 'filed', id: item.id, title: item.title, newTitle: renamed ? cleaned : '', url: item.url, path: target.path,
      confidence: d.confidence, reason: d.reason, read: summarizeContent(content),
    });
    const { filed = {} } = await getStore('filed');
    filed[item.id] = { path: target.path, at: Date.now() };
    await setStore({ filed: trimMap(filed, 500) });
    return { outcome: 'filed', path: target.path };
  }

  let why = d.reason || '';
  if (!target) {
    const known = resolveFolder(ctx.folders, d.folder_path);
    why = known
      ? `Suggested "${known.path}", which ${known.depth === 1 ? 'is a top-level folder' : 'has subfolders'}; links only go into leaf folders. ${why}`
      : `Suggested "${d.folder_path}", which isn't an existing folder. ${why}`;
  }
  else if (d.is_career_relevant === false) why = `May not be career-related. ${why}`;
  if (d.new_folder_suggestion) why += ` Possible new folder: ${d.new_folder_suggestion}.`;
  // Only a real filing folder is kept as the suggestion. It preselects "File
  // here" and becomes the "suggested ..." note of a learned example, which
  // goes back into later prompts, so Claude's raw answer (possibly steered by
  // the page) must never be stored here.
  await park(item, ctx, { suggestedPath: target ? target.path : '', confidence: d.confidence, reason: why.trim(), source: content.source }, { content });
  return { outcome: 'review', path: ctx.review.title };
}

// record: false when the caller already listed this link (a failure that used up its tries).
async function park(item, ctx, info, { content = null, record = true } = {}) {
  await moveTo(item.id, ctx.review.id);
  const { review = {} } = await getStore('review');
  review[item.id] = { ...info, at: Date.now() };
  await setStore({ review: trimMap(review, 500) });
  if (record) {
    await recordLink({
      outcome: 'review', id: item.id, title: item.title, url: item.url, path: info.suggestedPath || '',
      confidence: info.confidence, reason: info.reason, read: summarizeContent(content),
    });
  }
}

function trimMap(obj, max) {
  const entries = Object.entries(obj);
  if (entries.length <= max) return obj;
  entries.sort((a, b) => (b[1].at || 0) - (a[1].at || 0));
  return Object.fromEntries(entries.slice(0, max));
}

// ---------- learning from the user's own moves ----------

// When the user moves something we filed, or files something out of _review, that
// choice becomes an authoritative example in future prompts.
async function trackUserMove(id, info, ctx) {
  if (!ctx.root) return;
  const { filed = {}, review = {} } = await getStore(['filed', 'review']);
  const fromFiled = filed[id];
  const fromReview = review[id];
  if (!fromFiled && !fromReview) return;
  const dest = ctx.folders.find((f) => f.id === info.parentId);
  delete filed[id];
  delete review[id];
  await setStore({ filed, review });
  if (!dest || !isFilingTarget(dest)) return; // back to inbox, out of the root, or not a leaf folder

  const [node] = await chrome.bookmarks.get(id);
  const prior = fromFiled ? fromFiled.path : fromReview.suggestedPath;
  if (fromFiled && prior === dest.path) return;
  await addExample({
    title: truncate(node.title, 120),
    url: node.url,
    path: dest.path,
    note: fromFiled ? `corrected from ${prior}` : prior === dest.path ? 'confirmed suggestion' : `suggested ${prior || 'nothing'}`,
  });
}

async function addExample(ex) {
  const { examples = [] } = await getStore('examples');
  const next = [{ ...ex, at: Date.now() }, ...examples.filter((e) => e.url !== ex.url)].slice(0, MAX_EXAMPLES);
  await setStore({ examples: next });
}

// ---------- badge ----------

async function updateBadge() {
  try {
    const ctx = await getContext({ create: false });
    const n = ctx.review ? (await chrome.bookmarks.getChildren(ctx.review.id)).filter((x) => x.url).length : 0;
    await chrome.action.setBadgeBackgroundColor({ color: '#b45309' });
    await chrome.action.setBadgeText({ text: n ? String(n) : '' });
  } catch { /* badge is cosmetic */ }
}

// ---------- messages from the options page ----------

const OPTIONS_URL = chrome.runtime.getURL('options.html');

// Only this extension's own options page may send commands.
function fromOptionsPage(sender) {
  return sender?.id === chrome.runtime.id && String(sender.url || '').startsWith(OPTIONS_URL);
}

chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  if (!fromOptionsPage(sender)) return false;
  handle(msg).then(reply, (e) => reply({ error: e.message }));
  return true;
});

// The bookmark behind a Recent links entry, for its Move and Delete buttons:
// it must still exist, be a link (never a folder) and sit somewhere under
// the root, so those buttons can't touch any other bookmark.
async function rootBookmark(ctx, id) {
  if (!ctx.root) throw new Error(ctx.error || 'The bookmark root folder was not found.');
  const [node] = await chrome.bookmarks.get(String(id)).catch(() => []);
  if (!node || !node.url) throw new Error('That bookmark no longer exists.');
  for (let p = node.parentId; p;) {
    if (p === ctx.root.id) return node;
    const [parent] = await chrome.bookmarks.get(p).catch(() => []);
    p = parent?.parentId;
  }
  throw new Error(`That bookmark is no longer inside ${ctx.root.title}.`);
}

// Move from Recent links. Like filing from review or dragging the bookmark in
// Chrome, the choice is saved as a learned example, so Claude follows it next
// time. Only leaf folders below the top level can be chosen.
async function moveBookmark(id, folderId) {
  const ctx = await getContext({ create: false });
  const node = await rootBookmark(ctx, id);
  const dest = (ctx.targets || []).find((f) => f.id === folderId);
  if (!dest) throw new Error('Links can only be moved into a leaf folder below the top level.');
  if (node.parentId === dest.id) return { ok: true, unchanged: true };
  const { filed = {}, review = {}, attempts = {} } = await getStore(['filed', 'review', 'attempts']);
  const inReview = node.parentId === ctx.review?.id;
  const here = ctx.folders.find((f) => f.id === node.parentId);
  const suggested = review[node.id]?.suggestedPath || '';
  // Same notes as the other ways of correcting the organizer (see trackUserMove).
  const note = inReview ? (suggested === dest.path ? 'confirmed suggestion' : `suggested ${suggested || 'nothing'}`)
    : here && isFilingTarget(here) ? `corrected from ${here.path}` : 'suggested nothing';
  const from = inReview ? ctx.review.title : node.parentId === ctx.inbox?.id ? ctx.inbox.title : here?.path || ctx.root.title;
  await moveTo(node.id, dest.id); // counted as our own move, so trackUserMove doesn't learn it twice
  delete review[node.id];
  delete attempts[node.id]; // out of the inbox: no more retries
  filed[node.id] = { path: dest.path, at: Date.now() }; // a later drag in Chrome is learned from too
  await setStore({ filed: trimMap(filed, 500), review, attempts });
  await addExample({ title: truncate(node.title, 120), url: node.url, path: dest.path, note });
  await recordLink({ outcome: 'filed', by: 'you', id: node.id, title: node.title, url: node.url, path: dest.path, reason: `Moved by you from ${from}.` });
  await updateBadge();
  return { ok: true };
}

// Delete from Recent links, after the page asked to confirm. The only place
// the extension ever removes a bookmark. It is removed from every synced
// device, and forgotten here too: stored state, the learned example for its
// URL. Its Recent links entries stay, marked deleted, with the URL to re-add.
async function deleteBookmark(id) {
  const ctx = await getContext({ create: false });
  const node = await rootBookmark(ctx, id);
  await chrome.bookmarks.remove(node.id); // a link, never a folder (rootBookmark checked)
  const { filed = {}, review = {}, attempts = {}, examples = [], recent = [] } =
    await getStore(['filed', 'review', 'attempts', 'examples', 'recent']);
  delete filed[node.id];
  delete review[node.id];
  delete attempts[node.id];
  await setStore({
    filed, review, attempts,
    examples: examples.filter((e) => e.url !== node.url),
    recent: recent.map((e) => (e.id === node.id ? { ...e, deleted: true } : e)),
  });
  await log({ msg: `Deleted bookmark "${truncate(node.title, 80)}"`, title: node.url });
  await updateBadge();
  return { ok: true };
}

// Review actions only apply to bookmarks that are actually in the review folder.
async function reviewBookmark(ctx, id) {
  const [node] = await chrome.bookmarks.get(String(id)).catch(() => []);
  if (!node || !ctx.review || node.parentId !== ctx.review.id) {
    throw new Error('That bookmark is no longer in the review folder.');
  }
  return node;
}

async function handle(msg) {
  switch (msg.cmd) {
    case 'sweep':
      return sweep('manual');
    case 'saveSettings':
      return saveSettings(msg.settings || {});
    case 'ping': {
      const host = new HostClient(HOST_NAME);
      host.connect();
      const s = await getSettings();
      try { return await host.request('ping', { folderNames: folderNames(s) }, 60000); } finally { host.disconnect(); }
    }
    case 'overview': {
      const ctx = await getContext({ create: false });
      const store = await getStore(['review', 'status', 'log', 'examples', 'recent']);
      const reviewItems = ctx.review
        ? (await chrome.bookmarks.getChildren(ctx.review.id)).filter((n) => n.url).map((n) => ({
            id: n.id, title: n.title, url: n.url, ...(store.review?.[n.id] || {}),
          }))
        : [];
      const inboxCount = ctx.inbox ? (await chrome.bookmarks.getChildren(ctx.inbox.id)).filter((n) => n.url).length : 0;
      return {
        error: ctx.error,
        warning: ctx.warning,
        rootName: ctx.root?.title,
        folders: (ctx.targets || []).map((f) => ({ id: f.id, path: f.path, count: f.count })), // choices for "File here"
        treeMarkdown: ctx.root ? treeToMarkdown(ctx.root.title, ctx.folders) : '',
        reviewItems,
        inboxCount,
        status: store.status || {},
        log: store.log || [],
        recent: store.recent || [],
        examples: store.examples || [],
      };
    }
    case 'fileFromReview': {
      const ctx = await getContext({ create: false });
      await reviewBookmark(ctx, msg.id);
      const dest = ctx.targets.find((f) => f.id === msg.folderId);
      if (!dest) throw new Error('Links can only be filed into a leaf folder below the top level.');
      const { review = {} } = await getStore('review');
      const rec = review[msg.id] || {};
      await moveTo(msg.id, dest.id);
      delete review[msg.id];
      await setStore({ review });
      const [node] = await chrome.bookmarks.get(msg.id);
      await addExample({
        title: truncate(node.title, 120), url: node.url, path: dest.path,
        note: rec.suggestedPath === dest.path ? 'confirmed suggestion' : `suggested ${rec.suggestedPath || 'nothing'}`,
      });
      await recordLink({ outcome: 'filed', by: 'you', id: node.id, title: node.title, url: node.url, path: dest.path, reason: 'Filed by you from review.' });
      await updateBadge();
      return { ok: true };
    }
    case 'retry': {
      const ctx = await getContext({ create: true });
      await reviewBookmark(ctx, msg.id);
      const { review = {} } = await getStore('review');
      delete review[msg.id];
      await setStore({ review });
      await moveTo(msg.id, ctx.inbox.id);
      scheduleSoon();
      await updateBadge();
      return { ok: true };
    }
    case 'clearExamples':
      await setStore({ examples: [] });
      return { ok: true };
    case 'clearLog':
      await setStore({ log: [] });
      return { ok: true };
    case 'clearRecent':
      await setStore({ recent: [] });
      return { ok: true };
    case 'moveBookmark':
      return moveBookmark(msg.id, msg.folderId);
    case 'deleteBookmark':
      return deleteBookmark(msg.id);
    default:
      throw new Error(`Unknown command ${msg.cmd}`);
  }
}
