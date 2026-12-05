// lb-events: tiny $0 event + email-capture sink for the quietutilities.com Schedule E books test.
// Stores: event name, page path, utm_* (5), via, referrer HOST only, source class, first_visit flag, tier, random per-pageload id.
// No IP, no user agent, no cookies, no persistent visitor id.
const ORIGIN = 'https://quietutilities.com';
const EVENTS = new Set(['lb_page_view', 'lb_intent_click', 'lb_email_submit', 'lb_unsubscribe', 'seo_page_view', 'seo_cta_click']);
const FINAL = new Set(['/landlord-books/', '/landlord-books/remove/', '/rental-property-bookkeeping-software/', '/rental-property-tax-software/']);
const okPath = (p) => typeof p === 'string' && (FINAL.has(p) || /^\/preview-5f2a\/(landlord-books(?:\/remove)?|rental-property-bookkeeping-software|rental-property-tax-software)\/$/.test(p));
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

function common(b) {
  const ref = clip(b.ref, 100);
  const via = clip(b.via, 20);
  const c = {
    path: okPath(b.path) ? b.path : null,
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
  return c;
}

const EV_SQL = 'INSERT INTO events (event, path, utm_source, utm_medium, utm_campaign, utm_content, utm_term, via, referrer_host, source_class, first_visit, tier, pv_id, is_test, is_dup) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)';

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
      if (!EVENTS.has(b.event) || b.event === 'lb_email_submit' || b.event === 'lb_unsubscribe') return out({ ok: false }, 400);
      const tier = b.tier === '49' ? '49' : null;
      const first = b.event.endsWith('_page_view') ? c.first : null;
      await env.DB.prepare(EV_SQL).bind(b.event, c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, first, tier, c.pv, c.isTest, 0).run();
      return out({ ok: true });
    }

    if (url.pathname === '/s') {
      if (b.website) return out({ ok: true }); // honeypot: pretend success, store nothing
      const email = clip(b.email, 254);
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return out({ ok: false, error: 'email' }, 422);
      const lower = email.toLowerCase();
      const isTest = c.isTest || lower.endsWith('@example.com') ? 1 : 0;
      if (!isTest) { // crude spam brake without storing IPs: at most 300 real submits per hour overall
        const r = await env.DB.prepare("SELECT count(*) AS n FROM events WHERE event='lb_email_submit' AND is_test=0 AND is_dup=0 AND ts > datetime('now','-1 hour')").first();
        if (r && r.n > 300) return out({ ok: false, error: 'busy' }, 429);
      }
      // Dedupe: leads.email is UNIQUE. A repeat email inserts no new lead and its submit event is flagged is_dup=1 (excluded from every readout query).
      const ins = await env.DB.prepare('INSERT OR IGNORE INTO leads (email, tier, utm_source, utm_medium, utm_campaign, utm_content, utm_term, via, referrer_host, source_class, is_test) VALUES (?,?,?,?,?,?,?,?,?,?,?)')
        .bind(lower, '49', c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, isTest).run();
      const dup = ins.meta && ins.meta.changes === 0 ? 1 : 0;
      await env.DB.prepare(EV_SQL).bind('lb_email_submit', c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, null, '49', c.pv, isTest, dup).run();
      return out({ ok: true });
    }
    if (url.pathname === '/u') {
      if (b.website) return out({ ok: true }); // honeypot: pretend success, store nothing
      const email = clip(b.email, 254);
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return out({ ok: false, error: 'email' }, 422);
      const lower = email.toLowerCase();
      const isTest = c.isTest || lower.endsWith('@example.com') ? 1 : 0;
      if (!isTest) {
        const r = await env.DB.prepare("SELECT count(*) AS n FROM events WHERE event='lb_unsubscribe' AND is_test=0 AND ts > datetime('now','-1 hour')").first();
        if (r && r.n > 300) return out({ ok: false, error: 'busy' }, 429);
      }
      // Delete 0 or 1 lead rows. The event never stores the email. Same {ok:true} either way.
      await env.DB.batch([
        env.DB.prepare('DELETE FROM leads WHERE email = ?').bind(lower),
        env.DB.prepare(EV_SQL).bind('lb_unsubscribe', c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.utm_content, c.utm_term, c.via, c.ref, c.source_class, null, null, c.pv, isTest, 0),
      ]);
      return out({ ok: true });
    }
    return out({ ok: false }, 404);
  },
};

