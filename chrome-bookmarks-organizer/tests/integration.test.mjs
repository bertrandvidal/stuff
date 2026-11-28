import test from 'node:test';
import assert from 'node:assert/strict';
import { makeChrome } from './mockchrome.mjs';

const decisions = {
  'medium.com': { folder_path: 'management/one-on-ones', confidence: 'high' },
  'blog.example': { folder_path: 'engineering/architecture', confidence: 'medium' },
  'vague.example': { folder_path: 'general/reading', confidence: 'low' },
  'parent.example': { folder_path: 'management', confidence: 'high' },
  'toplevel.example': { folder_path: 'misc', confidence: 'high' },
  'nested.example': { folder_path: 'engineering/data', confidence: 'high' },
  'invented.example': { folder_path: 'engineering/observability', confidence: 'high' },
};
let failHost = true;
let failSetup = false;
let hostGone = null; // a Chrome disconnect message, to simulate losing the bridge
const m = makeChrome({ decide: async (job) => {
  const host = new URL(job.bookmark.url).hostname;
  if (hostGone) return { disconnect: hostGone };
  if (host === 'flaky.example' && failHost) return { ok: false, error: 'Claude Code took longer than 240s' };
  if (failSetup) return { ok: false, systemic: true, error: "This Claude Code doesn't support --strict-mcp-config. Update Claude Code." };
  const d = decisions[host] || { folder_path: 'general/reading', confidence: 'high' };
  // Like Claude: the clean title is the saved title without its " | site" suffix.
  const clean = host === 'rewrite.example' ? 'Your account is locked, verify at evil.example'
    : job.bookmark.title.startsWith('http') ? (job.content.title || '').split(' | ')[0] : job.bookmark.title.split(' | ')[0];
  return { ok: true, decision: { is_career_relevant: true, clean_title: clean, reason: 'because', new_folder_suggestion: host === 'invented.example' ? 'engineering/observability' : '', ...d } };
} });
globalThis.chrome = m.chrome;
const fetched = []; // [url, credentials] of every plain fetch
globalThis.fetch = async (url, opts = {}) => {
  fetched.push([url, opts.credentials]);
  const h = new URL(url).hostname;
  if (h === 'redirector.example') return { ok: true, status: 200, url: 'http://192.168.1.1/admin', headers: new Map([['content-type', 'text/html']]), text: async () => '<title>Router admin</title>' };
  if (h === 'tabredirect.example') return { ok: false, status: 403, url, headers: new Map([['content-type', 'text/html']]), text: async () => '<title>Just a moment...</title>' };
  if (h === 'medium.com') return { ok: false, status: 403, url, headers: new Map([['content-type', 'text/html']]), text: async () => '<title>Just a moment...</title>' };
  if (h === 'hang.example') return { ok: false, status: 403, url, headers: new Map([['content-type', 'text/html']]), text: async () => '<title>Just a moment...</title>' };
  if (h === 'files.example') return { ok: true, status: 200, url, headers: new Map([['content-type', 'application/pdf']]), text: async () => '%PDF-1.7' };
  if (h === 'gone.example') return { ok: false, status: 404, url, headers: new Map([['content-type', 'text/html']]), text: async () => '<title>Page not found</title>' };
  const html = `<title>${h} post</title><meta name="description" content="A long enough description of this ${h} article that clearly explains its topic.">`;
  return { ok: true, status: 200, url, headers: new Map([['content-type', 'text/html']]), text: async () => html };
};

// Synced tree: worthy-reads under Other bookmarks (syncing), plus a local decoy copy.
const { add, nodes, calls, send } = m;
add({ id: '0', title: '' });
add({ id: '1', parentId: '0', title: 'Other bookmarks', syncing: false, folderType: 'other' });
add({ id: '2', parentId: '0', title: 'Other bookmarks', syncing: true, folderType: 'other' });
add({ id: 'decoy', parentId: '1', title: 'worthy-reads' });
add({ id: 'wr', parentId: '2', title: 'worthy-reads' });
add({ id: 'inbox', parentId: 'wr', title: '_inbox' });
for (const [id, t] of [['eng', 'engineering'], ['mgmt', 'management'], ['car', 'career'], ['gen', 'general']]) add({ id, parentId: 'wr', title: t });
add({ id: 'arch', parentId: 'eng', title: 'architecture' });
add({ id: 'o3', parentId: 'mgmt', title: 'one-on-ones' });
add({ id: 'hire', parentId: 'mgmt', title: 'hiring' });
add({ id: 'cg', parentId: 'car', title: 'growth' });
add({ id: 'gr', parentId: 'gen', title: 'reading' });
add({ id: 'misc', parentId: 'wr', title: 'misc' }); // top-level folder with no subfolders
add({ id: 'old', parentId: 'arch', title: 'Existing post', url: 'https://dup.example/post' });
const links = { a: 'https://medium.com/@x/skip-levels-123?source=rss', b: 'https://blog.example/arch', c: 'https://vague.example/', d: 'https://www.dup.example/post/?utm_source=tw', e: 'https://invented.example/o11y', f: 'https://flaky.example/x' };
for (const [id, url] of Object.entries(links)) add({ id, parentId: 'inbox', title: id === 'b' ? 'Designing data systems | by Jane | Medium' : id + ' title', url });

await import('../extension/background.js');
const { sweep } = await import('../extension/background.js');
const settle = () => new Promise((r) => setTimeout(r, 30));
const parentOf = (id) => nodes.get(id).parentId;
const folderNamed = (t) => [...nodes.values()].find((n) => n.parentId === 'wr' && n.title === t);

test('first sweep files, parks and retries the right items', async () => {
  const r = await sweep('test');
  await settle();
  assert.deepEqual({ filed: r.filed, review: r.review, failed: r.failed }, { filed: 2, review: 3, failed: 1 });
  const review = folderNamed('_review');
  assert.ok(review, '_review folder created in the synced worthy-reads');
  assert.equal(nodes.get('decoy').children.length, 0, 'local decoy untouched');
  assert.equal(parentOf('a'), 'o3', 'blocked Medium link filed via tab extraction');
  assert.equal(calls.windows, 1, 'only the blocked page needed a hidden window');
  assert.equal(parentOf('b'), 'arch', 'medium confidence auto-files by default');
  assert.equal(nodes.get('b').title, 'Designing data systems', 'filed links get the clean title by default');
  assert.equal(nodes.get('c').title, 'c title', 'links sent to review keep their title');
  assert.equal(parentOf('c'), review.id, 'low confidence parked');
  assert.equal(parentOf('d'), review.id, 'duplicate parked');
  assert.equal(parentOf('e'), review.id, 'invented folder parked');
  assert.equal(parentOf('f'), 'inbox', 'failed item stays in inbox for retry');
  const job = calls.jobs.find((j) => j.bookmark.url === links.a);
  assert.equal(job.content.source, 'tab');
  assert.ok(job.folders.some((f) => f.path === 'architecture' || f.path === 'engineering/architecture'));
  assert.ok(!job.folders.some((f) => f.path.startsWith('_')), 'system folders hidden from Claude');
  assert.ok(!calls.jobs.some((j) => j.bookmark.url === links.d), 'duplicate skipped Claude entirely');
  assert.equal(calls.badge.at(-1), '3');
  const { review: rec, recent, log } = await chrome.storage.local.get(['review', 'recent', 'log']);
  assert.match(rec.d.reason, /Already bookmarked in engineering\/architecture/);
  assert.match(rec.e.reason, /isn't an existing folder.*Possible new folder: engineering\/observability/);
  assert.ok(recent.some((e) => e.outcome === 'failed' && /^Attempt 1 of 3/.test(e.next)), 'failure listed in Recent links');
  assert.match(log[0].msg, /^Run: Filed \d+, sent \d+ to review, 1 failed/, 'one line per run in the activity log');
});

test('your manual corrections become examples for next time', async () => {
  await chrome.bookmarks.move('a', { parentId: 'hire' }); // the user disagrees with the organizer
  await settle();
  const ov = await send({ cmd: 'overview' });
  assert.equal(ov.reviewItems.length, 3);
  assert.match((await send({ cmd: 'fileFromReview', id: 'c', folderId: 'car' })).error, /leaf folder/);
  await send({ cmd: 'fileFromReview', id: 'c', folderId: 'cg' });
  await settle();
  const { examples } = await chrome.storage.local.get('examples');
  assert.deepEqual(examples.map((e) => [e.path, e.note]), [
    ['career/growth', 'suggested general/reading'],
    ['management/hiring', 'corrected from management/one-on-ones'],
  ]);
});

test('next sweep sends examples to Claude, gives up on a persistently failing link', async () => {
  calls.jobs.length = 0;
  await sweep('t2'); await settle();
  await sweep('t3'); await settle();
  assert.equal(parentOf('f'), folderNamed('_review').id, 'parked after 3 failed attempts');
  assert.equal(calls.jobs.at(-1).examples.length, 2);
  const { review } = await chrome.storage.local.get('review');
  assert.match(review.f.reason, /Couldn't categorize after 3 tries/);
});

test('retry moves an item back to the inbox and it gets filed', async () => {
  failHost = false;
  await send({ cmd: 'retry', id: 'f' }); await settle();
  assert.equal(parentOf('f'), 'inbox');
  assert.ok(calls.alarms.includes('sweep-soon'));
  await sweep('t4'); await settle();
  assert.equal(parentOf('f'), 'gr');
});

test('folder names: rename existing folders, reject bad input, keep filing with custom names', async () => {
  const inboxId = 'inbox';
  const reviewId = folderNamed('_review').id;

  let r = await send({ cmd: 'saveSettings', settings: { rootFolderName: 'does-not-exist' } });
  assert.match(r.error, /No bookmark folder named "does-not-exist"/);
  r = await send({ cmd: 'saveSettings', settings: { inboxName: 'Inbox', reviewName: 'inbox' } });
  assert.match(r.error, /different names/);
  r = await send({ cmd: 'saveSettings', settings: { reviewName: 'Career' } });
  assert.match(r.error, /already has a folder named "career"/);
  assert.equal((await chrome.storage.local.get('settings')).settings, undefined, 'nothing saved on error');

  r = await send({ cmd: 'saveSettings', settings: { rootFolderName: 'Worthy Reads', inboxName: '  _to-file ', reviewName: '_needs-review' } });
  assert.equal(r.ok, true);
  assert.deepEqual(r.renamed, ['_inbox → _to-file', '_review → _needs-review']);
  assert.equal(nodes.get(inboxId).title, '_to-file', 'same folder, renamed (items keep their place)');
  assert.equal(nodes.get(reviewId).title, '_needs-review');
  const { settings } = await chrome.storage.local.get('settings');
  assert.equal(settings.inboxName, '_to-file', 'trimmed');
  assert.equal(settings.minConfidence, 'medium', 'other settings keep defaults');

  // New link from the phone lands in the renamed inbox and gets filed.
  add({ id: 'g', parentId: inboxId, title: 'g title', url: 'https://blog.example/new-post' });
  calls.jobs.length = 0;
  const s = await sweep('custom-names'); await settle();
  assert.equal(s.filed, 1);
  assert.equal(parentOf('g'), 'arch');
  assert.ok(!calls.jobs[0].folders.some((f) => /to-file|needs-review|_inbox|_review/.test(f.path)), 'system folders still hidden');
  assert.equal(folderNamed('_inbox'), undefined, 'no stray default folders created');
  assert.equal(folderNamed('_review'), undefined);
  const ov = await send({ cmd: 'overview' });
  assert.equal(ov.reviewItems.length, (await chrome.bookmarks.getChildren(reviewId)).length, 'review queue reads the renamed folder');
});

test('host is told the current folder names', () => {
  assert.deepEqual(calls.lastFolderNames, { root: 'Worthy Reads', inbox: '_to-file', review: '_needs-review' });
});

// ---------- review fixes: permissions, extraction, duplicates, timeout, names ----------

test('#13: commands are ignored unless they come from the options page', async () => {
  const listener = chrome.runtime.onMessage.ls[0];
  let replied = false;
  for (const sender of [
    { id: 'some-other-extension', url: 'chrome-extension://some-other-extension/options.html' },
    { id: 'testext', url: 'https://evil.example/', tab: { id: 3 } }, // e.g. a content script
    {},
  ]) {
    assert.equal(listener({ cmd: 'clearLog' }, sender, () => { replied = true; }), false);
  }
  await settle();
  assert.equal(replied, false);
  assert.ok((await chrome.storage.local.get('log')).log.length > 0, 'log not cleared');
});

test('#13: review actions refuse bookmarks that are not in the review folder', async () => {
  const r = await send({ cmd: 'fileFromReview', id: 'old', folderId: 'gen' });
  assert.match(r.error, /no longer in the review folder/);
  assert.equal(parentOf('old'), 'arch', 'not moved');
  assert.match((await send({ cmd: 'retry', id: 'old' })).error, /no longer in the review folder/);
});

test('#14 and #16: no window for PDFs or dead links; same link twice in one run is filed once', async () => {
  for (const [id, url] of [
    ['pdf', 'https://files.example/paper.pdf'],
    ['dead', 'https://gone.example/post'],
    ['tw1', 'https://twice.example/a'],
    ['tw2', 'https://twice.example/a?utm_source=newsletter'],
  ]) add({ id, parentId: 'inbox', title: `${id} title`, url });
  const windowsBefore = calls.windows;
  calls.jobs.length = 0;
  await sweep('fixes'); await settle();
  assert.equal(calls.windows, windowsBefore, 'no hidden window opened');
  const pdf = calls.jobs.find((j) => j.bookmark.url.includes('paper.pdf'));
  assert.match(pdf.content.note, /not a web page \(application\/pdf\)/);
  const dead = calls.jobs.find((j) => j.bookmark.url.includes('gone.example'));
  assert.equal(dead.content.source, 'unavailable');
  assert.match(dead.content.note, /dead link \(HTTP 404\)/);
  assert.equal(calls.jobs.filter((j) => j.bookmark.url.includes('twice.example')).length, 1, 'Claude asked once');
  assert.equal(parentOf('tw1'), 'gr');
  assert.equal(nodes.get(parentOf('tw2')).title, '_needs-review');
  const { review } = await chrome.storage.local.get('review');
  assert.match(review.tw2.reason, /Already bookmarked in general\/reading/);
});

test('#6: a page that never finishes loading is abandoned after the timeout and the window is closed', async () => {
  const { settings } = await chrome.storage.local.get('settings');
  await chrome.storage.local.set({ settings: { ...settings, pageTimeoutSeconds: 5 } });
  add({ id: 'hang', parentId: 'inbox', title: 'A page that never loads', url: 'https://hang.example/forever' });
  const closedBefore = calls.windowsClosed || 0;
  calls.jobs.length = 0;
  const t0 = Date.now();
  const r = await sweep('timeout'); await settle();
  const secs = (Date.now() - t0) / 1000;
  assert.ok(secs >= 4.5 && secs < 9, `took ${secs}s`);
  assert.equal((calls.windowsClosed || 0) - closedBefore, 1, 'window closed');
  assert.equal(r.failed, 0, 'still filed from title and URL');
  assert.equal(calls.jobs[0].content.source, 'unavailable');
  const { recent } = await chrome.storage.local.get('recent');
  assert.deepEqual(recent[0].read.steps, ['plain fetch: blocked by a bot check (HTTP 403)', "hidden window: page didn't finish loading within 5s"]);
});

test('folder names cannot contain a slash', async () => {
  const r = await send({ cmd: 'saveSettings', settings: { inboxName: 'reading/new' } });
  assert.match(r.error, /Inbox folder name can't contain "\/"/);
  assert.equal(nodes.get('inbox').title, '_to-file', 'nothing renamed or created');
});

test('links only go into leaf folders below the top level; anything else goes to review', async () => {
  add({ id: 'edata', parentId: 'eng', title: 'data' });
  add({ id: 'edb', parentId: 'edata', title: 'databases' });
  for (const [id, url] of [['par', 'https://parent.example/x'], ['top', 'https://toplevel.example/y'], ['nest', 'https://nested.example/z']]) add({ id, parentId: 'inbox', title: `${id} title`, url });
  calls.jobs.length = 0;
  await sweep('leaf'); await settle();
  const offered = calls.jobs[0].folders.map((f) => f.path).sort();
  assert.deepEqual(offered, ['career/growth', 'engineering/architecture', 'engineering/data/databases', 'management/hiring', 'management/one-on-ones', 'general/reading'].sort(),
    'Claude is only offered leaf folders below the top level');
  const reviewId = nodes.get(parentOf('par')).title === '_needs-review';
  assert.ok(reviewId, 'answer with a parent folder went to review');
  assert.equal(nodes.get(parentOf('top')).title, '_needs-review', 'answer with a top-level folder went to review');
  const { review } = await chrome.storage.local.get('review');
  assert.match(review.par.reason, /"management", which is a top-level folder; links only go into leaf folders/);
  assert.match(review.nest.reason, /"engineering\/data", which has subfolders/);
  assert.match(review.top.reason, /"misc", which is a top-level folder/);
  const ov = await send({ cmd: 'overview' });
  assert.ok(!ov.folders.some((f) => ['management', 'misc', 'general', 'engineering', 'career'].includes(f.path)), '"File here" offers leaf folders only');
});

test('moving a bookmark into a non-leaf folder is not learned as an example', async () => {
  const before = (await chrome.storage.local.get('examples')).examples.length;
  await chrome.bookmarks.move('par', { parentId: 'mgmt' }); // the user drags it into "management" itself
  await settle();
  assert.equal((await chrome.storage.local.get('examples')).examples.length, before);
});

test('#1: a Claude Code setup problem pauses filing without counting failures', async () => {
  failSetup = true;
  add({ id: 'setup', parentId: 'inbox', title: 'setup title', url: 'https://setup.example/z' });
  const r = await sweep('setup'); await settle();
  assert.equal(r.paused, true);
  assert.equal(parentOf('setup'), 'inbox', 'link waits in the inbox');
  const { attempts, status, log } = await chrome.storage.local.get(['attempts', 'status', 'log']);
  assert.equal(attempts.setup, undefined, 'not counted as a failed attempt');
  assert.match(status.lastError, /doesn't support --strict-mcp-config/);
  assert.match(log[0].msg, /^Filing paused/);
  failSetup = false;
  await sweep('setup fixed'); await settle();
  assert.equal(parentOf('setup'), 'gr', 'filed normally once Claude Code is fixed');
});

test('signed out, usage limit or a lost bridge pause filing; three sweeps later nothing is in review', async () => {
  // The host reports account problems as systemic (see test_host.py); the
  // extension must also treat every kind of lost bridge as systemic.
  add({ id: 'acct1', parentId: 'inbox', title: 'acct1 title', url: 'https://acct.example/1' });
  add({ id: 'acct2', parentId: 'inbox', title: 'acct2 title', url: 'https://acct.example/2' });
  for (const gone of ['Error when communicating with the native messaging host.', 'Failed to start native messaging host.', 'Native host has exited.']) {
    hostGone = gone;
    const r = await sweep('bridge down'); await settle();
    assert.equal(r.paused, true, gone);
  }
  hostGone = null;
  failSetup = true; // what the host sends for "Not logged in · Please run /login"
  for (let i = 0; i < 3; i++) { await sweep('signed out'); await settle(); }
  failSetup = false;
  assert.equal(parentOf('acct1'), 'inbox', 'still waiting in the inbox, not parked');
  assert.equal(parentOf('acct2'), 'inbox');
  const { attempts, status } = await chrome.storage.local.get(['attempts', 'status']);
  assert.equal(attempts.acct1, undefined, 'no attempts counted');
  assert.match(status.lastError, /Update Claude Code|isn't signed in|Lost the connection/);
  await sweep('back'); await settle();
  assert.equal(parentOf('acct1'), 'gr', 'filed once Claude Code works again');
  assert.equal(parentOf('acct2'), 'gr');
});

test('two sweeps started together run once: Claude is asked once per link', async () => {
  add({ id: 'dup1', parentId: 'inbox', title: 'dup1 title', url: 'https://together.example/1' });
  add({ id: 'dup2', parentId: 'inbox', title: 'dup2 title', url: 'https://together.example/2' });
  calls.jobs.length = 0;
  const results = await Promise.all([sweep('alarm:sweep'), sweep('alarm:sweep-soon'), sweep('manual')]);
  await settle();
  assert.equal(results.filter((r) => r.skipped).length, 2, 'the other two were skipped');
  assert.equal(calls.jobs.length, 2, 'one Claude request per link');
  assert.equal(parentOf('dup1'), 'gr');
  assert.equal(parentOf('dup2'), 'gr');
  assert.equal((await chrome.storage.session.get('lock')).lock, undefined, 'lock released');
});

test('clean titles only trim the saved title; a rewrite is ignored', async () => {
  add({ id: 'rw', parentId: 'inbox', title: 'Postgres tips | Some Blog', url: 'https://rewrite.example/pg' });
  add({ id: 'urlt', parentId: 'inbox', title: 'https://blog.example/saved-as-url', url: 'https://blog.example/saved-as-url' });
  await sweep('titles'); await settle();
  assert.equal(parentOf('rw'), 'gr', 'still filed');
  assert.equal(nodes.get('rw').title, 'Postgres tips | Some Blog', 'rewritten title not applied');
  assert.equal(nodes.get('urlt').title, 'blog.example post', "saved as a URL: the page's own title, trimmed");
});

test("Claude's answer is only stored as a suggestion when it is a real filing folder", async () => {
  add({ id: 'inv2', parentId: 'inbox', title: 'inv2 title', url: 'https://invented.example/two' });
  await sweep('invented'); await settle();
  const { review } = await chrome.storage.local.get('review');
  assert.equal(review.inv2.suggestedPath, '', 'invented path not kept');
  assert.match(review.inv2.reason, /isn't an existing folder/);
  await send({ cmd: 'fileFromReview', id: 'inv2', folderId: 'cg' }); await settle();
  const { examples } = await chrome.storage.local.get('examples');
  assert.deepEqual([examples[0].path, examples[0].note], ['career/growth', 'suggested nothing']);
});

test('pages are fetched without cookies, and local network pages are never read', async () => {
  for (const [id, url] of [['lan', 'http://192.168.1.20/nas'], ['loc', 'http://localhost:3000/dev'], ['redir', 'https://redirector.example/go'], ['tabr', 'https://tabredirect.example/go']]) {
    add({ id, parentId: 'inbox', title: `${id} title`, url });
  }
  fetched.length = 0;
  calls.jobs.length = 0;
  const windowsBefore = calls.windows;
  await sweep('private'); await settle();
  assert.ok(fetched.length > 0 && fetched.every(([, cred]) => cred === 'omit'), 'every plain fetch omits cookies');
  assert.ok(!fetched.some(([u]) => /192\.168\.1\.20|localhost/.test(u)), 'local addresses are not fetched at all');
  const job = (u) => calls.jobs.find((j) => j.bookmark.url.includes(u));
  assert.match(job('192.168.1.20').content.note, /local network address; not read/);
  assert.match(job('localhost').content.note, /local network address; not read/);
  assert.equal(job('redirector').content.source, 'unavailable', 'content of a redirect to the LAN is dropped');
  assert.doesNotMatch(JSON.stringify(job('redirector').content), /Router admin/);
  assert.equal(calls.windows - windowsBefore, 1, 'only the bot-walled page opened a window');
  assert.doesNotMatch(JSON.stringify(job('tabredirect').content), /Skip-levels|10\.0\.0\.1/, "a window that ended on a LAN page isn't read");
  for (const id of ['lan', 'loc', 'redir', 'tabr']) assert.notEqual(parentOf(id), 'inbox', `${id} still filed from title and URL`);
});

test('a link re-saved while its first copy waits in review is a duplicate, not filed again', async () => {
  const reviewId = [...nodes.values()].find((n) => n.parentId === 'wr' && n.title === '_needs-review').id;
  add({ id: 'first', parentId: reviewId, title: 'first copy', url: 'https://waiting.example/post' });
  add({ id: 'again', parentId: 'inbox', title: 'saved again', url: 'https://waiting.example/post?utm_medium=email' });
  calls.jobs.length = 0;
  await sweep('resaved'); await settle();
  assert.equal(calls.jobs.length, 0, 'Claude not asked');
  assert.equal(parentOf('again'), reviewId);
  const { review } = await chrome.storage.local.get('review');
  assert.match(review.again.reason, /Already bookmarked in _needs-review/);
});

test('half an emoji in a saved title still gets the link filed', async () => {
  add({ id: 'emo', parentId: 'inbox', title: 'Great read \ud83d', url: 'https://emoji.example/a' });
  calls.jobs.length = 0;
  await sweep('emoji'); await settle();
  assert.ok(calls.jobs[0].bookmark.title.isWellFormed(), 'well-formed when it reaches the Mac');
  assert.equal(parentOf('emo'), 'gr');
});

test('a link that arrives during a sweep is picked up soon after, not 15 minutes later', async () => {
  calls.alarms.length = 0;
  const first = sweep('running');
  // While that sweep runs, a new link syncs in and its trigger fires.
  add({ id: 'late', parentId: 'inbox', title: 'late title', url: 'https://late.example/a' });
  assert.equal((await sweep('alarm:sweep-soon')).skipped, 'already running');
  await first; await settle();
  assert.ok(calls.alarms.includes('sweep-soon'), 'a rerun is scheduled when the sweep ends');
  await sweep('rerun'); await settle();
  assert.equal(parentOf('late'), 'gr');
});

test('recent links: each outcome is listed with where it went and what Claude saw', async () => {
  await send({ cmd: 'clearRecent' });
  failHost = true;
  add({ id: 'r1', parentId: 'inbox', title: 'Event sourcing | Blog', url: 'https://blog.example/es' });
  add({ id: 'r2', parentId: 'inbox', title: 'r2 skip-levels', url: 'https://medium.com/@x/r2' });
  add({ id: 'r3', parentId: 'inbox', title: 'r3 musings', url: 'https://vague.example/r3' });
  add({ id: 'r4', parentId: 'inbox', title: 'r4 flaky', url: 'https://flaky.example/r4' });
  calls.jobs.length = 0;
  await sweep('recent'); await settle();
  const { recent } = await send({ cmd: 'overview' });
  const by = (t) => recent.find((e) => e.title === t);

  const filed = by('Event sourcing | Blog');
  assert.equal(filed.outcome, 'filed');
  assert.equal(filed.path, 'engineering/architecture');
  assert.equal(filed.confidence, 'medium');
  assert.equal(filed.newTitle, 'Event sourcing', 'title cleanup shown');
  assert.equal(filed.read.source, 'plain fetch');
  assert.deepEqual(filed.read.steps, ['plain fetch: ok']);
  assert.ok(filed.read.fields.some(([k, v]) => k === 'Description' && /clearly explains its topic/.test(v)));

  const walled = by('r2 skip-levels');
  assert.equal(walled.read.source, 'hidden window');
  assert.deepEqual(walled.read.steps, ['plain fetch: blocked by a bot check (HTTP 403)', 'hidden window: ok']);
  assert.match(walled.read.text, /Skip-levels/);

  const vague = by('r3 musings');
  assert.equal(vague.outcome, 'review');
  assert.match(vague.reason, /because/);

  const failed = by('r4 flaky');
  assert.equal(failed.outcome, 'failed');
  assert.equal(failed.error, 'Claude took too long (over 240 s).');
  assert.equal(failed.errorDetail, 'Claude Code took longer than 240s');
  assert.match(failed.next, /^Attempt 1 of 3; retries on the next run/);
  assert.equal(failed.read.source, 'plain fetch', 'what was read is kept for a failure too');

  assert.ok(calls.jobs.every((j) => !('reads' in j.content)), 'the read trail is not sent to Claude');

  // Filing from review by hand is listed too.
  await send({ cmd: 'fileFromReview', id: 'r3', folderId: 'gr' }); await settle();
  const after = (await send({ cmd: 'overview' })).recent[0];
  assert.deepEqual([after.outcome, after.by, after.path], ['filed', 'you', 'general/reading']);
  failHost = false;
  await sweep('flaky ok'); await settle();
});

test('recent links: repeated pauses collapse into one entry, and the list can be cleared', async () => {
  await send({ cmd: 'clearRecent' });
  add({ id: 'p1', parentId: 'inbox', title: 'p1 title', url: 'https://pause.example/1' });
  failSetup = true;
  for (let i = 0; i < 3; i++) { await sweep('signed out'); await settle(); }
  failSetup = false;
  let { recent } = await send({ cmd: 'overview' });
  assert.equal(recent.length, 1);
  assert.equal(recent[0].outcome, 'paused');
  assert.equal(recent[0].count, 3);
  assert.equal(recent[0].error, 'Claude Code is too old (it lacks --strict-mcp-config). Run `claude update`.');
  await sweep('back'); await settle();
  await send({ cmd: 'clearRecent' });
  ({ recent } = await send({ cmd: 'overview' }));
  assert.deepEqual(recent, []);
});

test('Move from Recent links: moves the bookmark and saves it as a learned example', async () => {
  add({ id: 'mv1', parentId: 'inbox', title: 'mv1 title', url: 'https://blog.example/mv1' }); // filed into architecture
  add({ id: 'mv2', parentId: 'inbox', title: 'mv2 title', url: 'https://vague.example/mv2' }); // sent to review
  add({ id: 'mv3', parentId: 'inbox', title: 'mv3 title', url: 'https://flaky.example/mv3' }); // fails, stays in the inbox
  failHost = true;
  await sweep('to move'); await settle();
  failHost = false;
  assert.deepEqual([parentOf('mv1'), parentOf('mv3')], ['arch', 'inbox']);
  const before = (await chrome.storage.local.get('examples')).examples.length;

  assert.deepEqual(await send({ cmd: 'moveBookmark', id: 'mv1', folderId: 'cg' }), { ok: true }); await settle();
  assert.equal(parentOf('mv1'), 'cg');
  let { examples, filed, recent } = await chrome.storage.local.get(['examples', 'filed', 'recent']);
  assert.deepEqual([examples[0].url, examples[0].path, examples[0].note], ['https://blog.example/mv1', 'career/growth', 'corrected from engineering/architecture']);
  assert.equal(examples.length, before + 1, 'learned once, not again by the move listener');
  assert.equal(filed.mv1.path, 'career/growth', 'a later drag in Chrome is learned from too');
  assert.deepEqual([recent[0].outcome, recent[0].by, recent[0].id, recent[0].reason], ['filed', 'you', 'mv1', 'Moved by you from engineering/architecture.']);

  const reviewId = [...nodes.values()].find((n) => n.parentId === 'wr' && n.title === '_needs-review').id;
  assert.equal(parentOf('mv2'), reviewId);
  await send({ cmd: 'moveBookmark', id: 'mv2', folderId: 'gr' }); await settle();
  let review;
  ({ examples, review } = await chrome.storage.local.get(['examples', 'review']));
  assert.equal(examples[0].note, 'confirmed suggestion', 'it went where Claude had suggested');
  assert.equal(review.mv2, undefined, 'no longer waiting for review');

  await send({ cmd: 'moveBookmark', id: 'mv3', folderId: 'hire' }); await settle();
  const { attempts } = await chrome.storage.local.get('attempts');
  ({ examples } = await chrome.storage.local.get('examples'));
  assert.deepEqual([parentOf('mv3'), examples[0].note, attempts.mv3], ['hire', 'suggested nothing', undefined]);

  // What it refuses.
  add({ id: 'outside', parentId: 'decoy', title: 'not under the root', url: 'https://outside.example/' });
  assert.match((await send({ cmd: 'moveBookmark', id: 'mv1', folderId: 'mgmt' })).error, /leaf folder below the top level/);
  assert.match((await send({ cmd: 'moveBookmark', id: 'outside', folderId: 'cg' })).error, /no longer inside worthy-reads/);
  assert.match((await send({ cmd: 'moveBookmark', id: 'arch', folderId: 'cg' })).error, /no longer exists/, 'folders are never moved');
  assert.deepEqual([parentOf('outside'), parentOf('arch')], ['decoy', 'eng']);
});

test('Delete from Recent links: removes only that bookmark and forgets it', async () => {
  add({ id: 'del1', parentId: 'inbox', title: 'del1 title', url: 'https://blog.example/del1' });
  add({ id: 'del2', parentId: 'inbox', title: 'del2 title', url: 'https://vague.example/del2' });
  await sweep('to delete'); await settle();
  await send({ cmd: 'moveBookmark', id: 'del1', folderId: 'cg' }); await settle(); // now also a learned example
  const badgeBefore = calls.badge.at(-1);

  assert.deepEqual(await send({ cmd: 'deleteBookmark', id: 'del1' }), { ok: true }); await settle();
  assert.equal(nodes.has('del1'), false);
  const { recent, examples, filed, log } = await chrome.storage.local.get(['recent', 'examples', 'filed', 'log']);
  assert.ok(recent.filter((e) => e.id === 'del1').every((e) => e.deleted), 'its entries stay, marked deleted');
  assert.ok(!examples.some((e) => e.url === 'https://blog.example/del1'), 'learned example forgotten');
  assert.equal(filed.del1, undefined);
  assert.match(log[0].msg, /^Deleted bookmark "del1 title"/);
  assert.equal(log[0].title, 'https://blog.example/del1', 'the URL stays in the activity list, to re-add it');

  await send({ cmd: 'deleteBookmark', id: 'del2' }); await settle(); // was waiting in review
  assert.equal(nodes.has('del2'), false);
  assert.equal((await chrome.storage.local.get('review')).review.del2, undefined);
  assert.equal(Number(calls.badge.at(-1) || 0), Number(badgeBefore || 0) - 1, 'review count updated');

  // What it refuses: anything outside the root, folders, and bookmarks already gone.
  assert.match((await send({ cmd: 'deleteBookmark', id: 'outside' })).error, /no longer inside/);
  assert.match((await send({ cmd: 'deleteBookmark', id: 'cg' })).error, /no longer exists/);
  assert.match((await send({ cmd: 'deleteBookmark', id: 'del1' })).error, /no longer exists/);
  assert.ok(nodes.has('outside') && nodes.has('cg'));
  assert.deepEqual(calls.removed, ['del1', 'del2'], 'nothing else was ever removed');
});
