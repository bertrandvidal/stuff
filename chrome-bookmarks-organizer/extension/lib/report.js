// Helpers for the "Recent links" list on the extension page: what Claude was
// shown for a link, and a one-line description of what went wrong.

import { truncate } from './tree.js';

export const MAX_RECENT = 20;

// The page fields host.py puts in the prompt, with the same limits
// (format_content in mac-host/host.py), so the list shows exactly what was sent.
const FIELDS = [
  ['title', 'Page title'], ['pageTitle', 'HTML title'], ['siteName', 'Site'], ['author', 'Author'],
  ['published', 'Published'], ['description', 'Description'], ['keywords', 'Keywords'],
  ['finalUrl', 'Final URL'], ['contentType', 'Content type'],
];
const FIELD_MAX = 600;
const MAX_HEADINGS = 12;
const HEADING_MAX = 120;
export const TEXT_MAX = 3500;

// How each kind of read is named on the page.
const SOURCES = {
  fetch: 'plain fetch',
  'fetch (thin)': 'plain fetch (little text)',
  tab: 'hidden window',
  'fetch+tab': 'plain fetch and hidden window',
  unavailable: 'title and URL only',
  none: 'title and URL only',
};

// What Claude saw for one link, from what extractContent returned.
export function summarizeContent(c) {
  if (!c) return null;
  const fields = [];
  for (const [key, label] of FIELDS) {
    const v = c[key];
    if (!v || (key === 'pageTitle' && v === c.title)) continue;
    fields.push([label, truncate(v, FIELD_MAX)]);
  }
  return {
    source: SOURCES[c.source] || c.source || 'unknown',
    note: c.note || '',
    steps: Array.isArray(c.reads) ? c.reads.slice(0, 4) : [],
    fields,
    headings: (c.headings || []).slice(0, MAX_HEADINGS).map((h) => truncate(h, HEADING_MAX)),
    text: truncate(c.textSample || '', TEXT_MAX),
  };
}

// Raw errors from the Mac bridge, Claude Code or Chrome, as one plain line.
// The raw text is kept next to it (shown under "Error details").
const ERRORS = [
  [/isn't signed in/i, () => "Claude Code isn't signed in. Run `claude auth login` in Terminal."],
  [/usage limit/i, () => 'Claude usage limit reached. Links wait in the inbox until it resets.'],
  [/couldn't reach Claude/i, () => "Claude Code couldn't reach Claude. Is the Mac offline?"],
  [/doesn't support (--[\w-]+)/i, (m) => `Claude Code is too old (it lacks ${m[1]}). Run \`claude update\`.`],
  [/CLI not found/i, () => "Claude Code wasn't found on the Mac. Re-run install.sh."],
  [/Missing .*rules\.md/i, () => 'The Mac bridge is missing files. Re-run install.sh.'],
  [/Native host not installed/i, () => "The Mac bridge isn't installed. Run install.sh."],
  [/refused this extension/i, () => 'The Mac bridge refused this extension. Re-run install.sh with its ID.'],
  [/Lost the connection|Native host crashed/i, () => 'Lost the connection to the Mac bridge.'],
  [/took longer than (\d+)s/i, (m) => `Claude took too long (over ${m[1]} s).`],
  [/Timed out waiting for Claude Code/i, () => 'No answer from Claude Code in time.'],
  [/error_max_turns/i, () => 'Claude ran out of turns before answering.'],
  [/returned no decision|error_max_structured_output_retries/i, () => "Claude's answer couldn't be used."],
  [/API Error: 4\d\d|invalid_request/i, () => 'Claude rejected the request for this link.'],
  [/Claude Code exited/i, () => 'Claude Code stopped with an error.'],
  [/Claude Code error/i, () => 'Claude Code reported an error.'],
];

export function describeError(raw) {
  const text = String(raw || '').trim();
  for (const [re, say] of ERRORS) {
    const m = text.match(re);
    if (m) return say(m);
  }
  // Unknown: its first sentence.
  return truncate(text.split(/(?<=[.!?])\s/)[0] || 'Unknown error.', 140);
}

// Add one entry to the front of the list. Repeated pauses for the same reason
// (one per run while signed out, say) update the newest entry instead of
// filling the list.
export function addRecent(list, entry, now = Date.now()) {
  const top = list[0];
  if (entry.outcome === 'paused' && top?.outcome === 'paused' && top.error === entry.error) {
    return [{ ...top, at: now, count: (top.count || 1) + 1 }, ...list.slice(1)];
  }
  return [{ at: now, ...entry }, ...list].slice(0, MAX_RECENT);
}
