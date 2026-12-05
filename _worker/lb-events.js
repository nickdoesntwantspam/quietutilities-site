// lb-events: tiny $0 event + email-capture sink for the quietutilities.com landlord-books test.
// Stores: event name, page path, utm_*, referrer HOST only, tier, random per-pageload id. No IP, no user agent.
const ORIGIN = 'https://quietutilities.com';
const EVENTS = new Set(['lb_page_view', 'lb_intent_click', 'lb_email_submit', 'seo_page_view', 'seo_cta_click']);
const FINAL = new Set(['/landlord-books/', '/rental-property-bookkeeping-software/']);
const okPath = (p) => typeof p === 'string' && (FINAL.has(p) || /^\/preview-5f2a\/(landlord-books|rental-property-bookkeeping-software)\/$/.test(p));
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
  return {
    path: okPath(b.path) ? b.path : null,
    utm_source: clip(b.utm_source, 80),
    utm_medium: clip(b.utm_medium, 80),
    utm_campaign: clip(b.utm_campaign, 120),
    ref: ref && /^[a-z0-9.-]+$/i.test(ref) ? ref.toLowerCase() : null,
    pv: clip(b.pv, 40),
  };
}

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
      if (text.length > 2000) return out({ ok: false }, 413);
      b = JSON.parse(text);
    } catch (e) { return out({ ok: false }, 400); }
    const c = common(b);
    if (!c.path) return out({ ok: false }, 400);

    if (url.pathname === '/e') {
      if (!EVENTS.has(b.event) || b.event === 'lb_email_submit') return out({ ok: false }, 400);
      const tier = ['49', '99'].includes(b.tier) ? b.tier : null;
      const isTest = c.utm_source === 'qa' || c.path.startsWith('/preview-') ? 1 : 0;
      await env.DB.prepare(
        'INSERT INTO events (event, path, utm_source, utm_medium, utm_campaign, referrer_host, tier, pv_id, is_test) VALUES (?,?,?,?,?,?,?,?,?)'
      ).bind(b.event, c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.ref, tier, c.pv, isTest).run();
      return out({ ok: true });
    }

    if (url.pathname === '/s') {
      if (b.website) return out({ ok: true }); // honeypot: pretend success, store nothing
      const email = clip(b.email, 254);
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return out({ ok: false, error: 'email' }, 422);
      const tier = ['49', '99'].includes(b.tier) ? b.tier : '49';
      const lower = email.toLowerCase();
      const isTest = c.utm_source === 'qa' || c.path.startsWith('/preview-') || lower.endsWith('@example.com') ? 1 : 0;
      if (!isTest) { // crude spam brake without storing IPs: at most 300 real submits per hour overall
        const r = await env.DB.prepare("SELECT count(*) AS n FROM events WHERE event='lb_email_submit' AND is_test=0 AND ts > datetime('now','-1 hour')").first();
        if (r && r.n > 300) return out({ ok: false, error: 'busy' }, 429);
      }
      await env.DB.batch([
        env.DB.prepare('INSERT OR IGNORE INTO leads (email, tier, utm_source, utm_medium, utm_campaign, referrer_host, is_test) VALUES (?,?,?,?,?,?,?)')
          .bind(lower, tier, c.utm_source, c.utm_medium, c.utm_campaign, c.ref, isTest),
        env.DB.prepare('INSERT INTO events (event, path, utm_source, utm_medium, utm_campaign, referrer_host, tier, pv_id, is_test) VALUES (?,?,?,?,?,?,?,?,?)')
          .bind('lb_email_submit', c.path, c.utm_source, c.utm_medium, c.utm_campaign, c.ref, tier, c.pv, isTest),
      ]);
      return out({ ok: true });
    }
    return out({ ok: false }, 404);
  },
};
