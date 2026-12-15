// lb-events: $0 event + email-capture sink for quietutilities.com tests.
// Shared by landlord-books (legacy event names) and later fake-door tests
// (generic event names, keyed by test_id / slug). Default test_id is
// 'landlord-books' so existing rows and landlord pages stay valid.
// Stores: test_id, event, page path, utm_* (5), via, referrer HOST only,
// source class, first_visit flag, tier, random per-pageload id.
// No IP, no user agent, no cookies, no persistent visitor id.
const ORIGIN = 'https://quietutilities.com';
const EVENTS_E = new Set([
  'lb_page_view', 'lb_intent_click', 'seo_page_view', 'seo_cta_click',
  'page_view', 'intent_click',
]);
const LANDLORD_PATHS = new Set([
  '/landlord-books/', '/landlord-books/remove/',
  '/rental-property-bookkeeping-software/', '/rental-property-tax-software/',
]);
const LANDLORD_PREVIEW = /^\/preview-[a-z0-9]{2,16}\/(landlord-books(?:\/remove)?|rental-property-bookkeeping-software|rental-property-tax-software)\/$/;
// Channel-experiment pages (L-E1, L-E8, L-E3, L-E4) use their own event names: <prefix>page_view, tool_use, intent_click,
// template_click, cta_click, email_submit, unsubscribe. test_id is the page slug. Only prefixed names are accepted for those slugs.
// Lead-magnet slugs in PREFIXES with an empty string accept the same PREFIX_EVENTS names unprefixed.
const PREFIXES = {
  'rental-property-spreadsheet': 'le1_',
  'rental-property-depreciation-calculator': 'le8_',
  'landlord-software-comparison': 'le3_',
  'schedule-e-expense-categories': 'le4_',
  // Empty prefix: accept PREFIX_EVENTS unprefixed for this slug only.
  // LM-RENTAL / LM-COSTBASIS pages fire page_view, tool_use, cta_click with PFX=''.
  'rental-property-cash-flow-calculator': '',
  'drip-espp-cost-basis': '',
  // Indexable calculator fake doors (2026-12-14). Placement goes in tier: tool_use = calc, email_submit = launch.
  'options-tracker': '',
  'estate-sale-settlement-calculator': '',
};
const PREFIX_EVENTS = new Set(['page_view', 'tool_use', 'intent_click', 'template_click', 'cta_click']);
// Events only one slug may send. print_save: the estate page's "Print / save as PDF" button (tier 'button'). It is
// accepted on that slug alone, so no other page can write it. A Map, so a slug like 'constructor' finds nothing.
const SLUG_EVENTS = new Map([['estate-sale-settlement-calculator', new Set(['print_save'])]]);
const RESERVED = new Set([
  'converter', 'ntfs', 'iphone-backup', 'fake-door',
  'rental-property-bookkeeping-software', 'rental-property-tax-software',
]);
const GENERIC_PATH = /^\/(?:preview-[a-z0-9]{2,16}\/)?([a-z0-9][a-z0-9-]{0,38})\/(remove\/)?$/;
const SEARCH = /^(www\.)?google\.[a-z.]{2,6}$|^(www\.)?bing\.com$|^(www\.)?duckduckgo\.com$|^(www\.|search\.)?yahoo\.com$|^(www\.)?ecosia\.org$|^(www\.)?startpage\.com$|^(www\.)?baidu\.com$|^(www\.)?yandex\.[a-z]{2,3}$|^(www\.)?qwant\.com$|^(www\.)?kagi\.com$|^search\.brave\.com$/;
const clip = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : '') || null;
const cors = {
  'Access-Control-Allow-Origin': ORIGIN,
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400',
  'Vary': 'Origin',
};
const out = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

function parsePath(p) {
  if (typeof p !== 'string') return null;
  if (LANDLORD_PATHS.has(p) || LANDLORD_PREVIEW.test(p)) return { path: p, testId: 'landlord-books' };
  const m = p.match(GENERIC_PATH);
  if (!m) return null;
  if (RESERVED.has(m[1])) return null;
  return { path: p, testId: m[1] === 'landlord-books' ? 'landlord-books' : m[1] };
}

function common(b) {
  const parsed = parsePath(b.path);
  const ref = clip(b.ref, 100);
  const via = clip(b.via, 20);
  const c = {
    path: parsed ? parsed.path : null,
    testId: parsed ? parsed.testId : null,
    utm_source: clip(b.utm_source, 80),
    utm_medium: clip(b.utm_medium, 80),
    utm_campaign: clip(b.utm_campaign, 120),
    utm_content: clip(b.utm_content, 120),
    utm_term: clip(b.utm_term, 120),
    via: via && /^[a-z0-9_-]+$/i.test(via) ? via.toLowerCase() : null,
    ref: ref && /^[a-z0-9.-]+$/i.test(ref) ? ref.toLowerCase() : null,
    pv: clip(b.pv, 40),
    first: b.first_visit === 1 || b.first_visit === '1' ? 1 : b.first_visit === 0 || b.first_visit === '0' ? 0 : null,
  };
  // source class: campaign (any utm) > internal (SEO hop) > organic (known search engine) > referral > direct
  c.source_class = (c.utm_source || c.utm_medium || c.utm_campaign || c.utm_content || c.utm_term) ? 'campaign'
    : (c.via || c.ref === 'quietutilities.com') ? 'internal'
    : c.ref && SEARCH.test(c.ref) ? 'organic'
    : c.ref ? 'referral' : 'direct';
  c.isTest = c.utm_source === 'qa' || (c.path && c.path.startsWith('/preview-')) ? 1 : 0;
  const tier = clip(b.tier, 20);
  c.tier = tier && /^[a-z0-9][a-z0-9_-]{0,19}$/i.test(tier) ? tier : null;
  return c;
}

const isLandlord = (testId) => testId === 'landlord-books';
const prefixOf = (testId) => Object.prototype.hasOwnProperty.call(PREFIXES, testId) ? PREFIXES[testId] : null;

const EV_SQL = 'INSERT INTO events (event, path, utm_source, utm_medium, utm_campaign, utm_content, utm_term, via, referrer_host, source_class, first_visit, tier, pv_id, is_test, is_dup, test_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (request.method === 'GET') return new Response('ok', { headers: { 'Content-Type': 'text/plain' } });
    if (request.method !== 'POST') return out({ ok: false }, 405);
    if (request.headers.get('Origin') !== ORIGIN) return out({ ok: false }, 403);
    let b;
    try {
      const text = await request.text();
      if (text.length > 2500) return out({ ok: false }, 413);
      b = JSON.parse(text);
    } catch (e) { return out({ ok: false }, 400); }
    const c = common(b);
    if (!c.path) return out({ ok: false }, 400);

    if (url.pathname === '/e') {
      const pfx = prefixOf(c.testId);
      const own = SLUG_EVENTS.get(c.testId);
      const ok = pfx !== null
        ? (typeof b.event === 'string' && b.event.startsWith(pfx) && (PREFIX_EVENTS.has(b.event.slice(pfx.length)) || (!!own && own.has(b.event.slice(pfx.length)))))
        : EVENTS_E.has(b.event);
      if (!ok) return out({ ok: false }, 400);
      const first = String(b.event).endsWith('_page_view') || b.event === 'page_view' ? c.first : null;
      await env.DB.prepare(EV_SQL).bind(b.event, c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, first, c.tier, c.pv, c.isTest, 0, c.testId).run();
      return out({ ok: true });
    }

    if (url.pathname === '/s') {
      if (b.website) return out({ ok: true }); // honeypot: pretend success, store nothing
      const email = clip(b.email, 254);
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return out({ ok: false, error: 'email' }, 422);
      const lower = email.toLowerCase();
      const isTest = c.isTest || lower.endsWith('@example.com') ? 1 : 0;
      if (!isTest) { // crude spam brake without storing IPs: at most 300 real submits per hour overall
        const r = await env.DB.prepare("SELECT count(*) AS n FROM events WHERE (event IN ('lb_email_submit','email_submit') OR event LIKE '%\\_email\\_submit' ESCAPE '\\') AND is_test=0 AND is_dup=0 AND ts > datetime('now','-1 hour')").first();
        if (r && r.n > 300) return out({ ok: false, error: 'busy' }, 429);
      }
      const pfxS = prefixOf(c.testId);
      const evName = pfxS !== null ? pfxS + 'email_submit' : isLandlord(c.testId) ? 'lb_email_submit' : 'email_submit';
      const tier = c.tier || (isLandlord(c.testId) ? '49' : null);
      // Dedupe: leads is UNIQUE(email, test_id). A repeat email for the same test inserts no new lead and its submit event is flagged is_dup=1.
      const ins = await env.DB.prepare('INSERT OR IGNORE INTO leads (email, tier, utm_source, utm_medium, utm_campaign, utm_content, utm_term, via, referrer_host, source_class, is_test, test_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)')
        .bind(lower, tier, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, isTest, c.testId).run();
      const dup = ins.meta && ins.meta.changes === 0 ? 1 : 0;
      await env.DB.prepare(EV_SQL).bind(evName, c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, null, tier, c.pv, isTest, dup, c.testId).run();
      return out({ ok: true });
    }
    if (url.pathname === '/u') {
      if (b.website) return out({ ok: true }); // honeypot: pretend success, store nothing
      const email = clip(b.email, 254);
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return out({ ok: false, error: 'email' }, 422);
      const lower = email.toLowerCase();
      const isTest = c.isTest || lower.endsWith('@example.com') ? 1 : 0;
      if (!isTest) {
        const r = await env.DB.prepare("SELECT count(*) AS n FROM events WHERE (event IN ('lb_unsubscribe','unsubscribe') OR event LIKE '%\\_unsubscribe' ESCAPE '\\') AND is_test=0 AND ts > datetime('now','-1 hour')").first();
        if (r && r.n > 300) return out({ ok: false, error: 'busy' }, 429);
      }
      const pfxU = prefixOf(c.testId);
      const evName = pfxU !== null ? pfxU + 'unsubscribe' : isLandlord(c.testId) ? 'lb_unsubscribe' : 'unsubscribe';
      // Delete 0 or 1 lead rows for this test only. The event never stores the email. Same {ok:true} either way.
      await env.DB.batch([
        env.DB.prepare('DELETE FROM leads WHERE email = ? AND test_id = ?').bind(lower, c.testId),
        env.DB.prepare(EV_SQL).bind(evName, c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, null, null, c.pv, isTest, 0, c.testId),
      ]);
      return out({ ok: true });
    }
    return out({ ok: false }, 404);
  },
};
