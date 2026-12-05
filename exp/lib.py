"""Shared pieces for the quietutilities.com channel-experiment pages (L-E1, L-E8, L-E3, L-E4, L-E2)."""
import html, json, os, re, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = 'https://quietutilities.com'
API = 'https://lb-events.nick-apps.workers.dev'
CSS = open(os.path.join(HERE, 'base.css'), encoding='utf-8').read()
VERIFIED = 'December 5, 2026'
VERIFIED_ISO = '2026-12-05'

def esc(s): return html.escape(s, quote=True)

BANNED_RE = re.compile(r'\b(free|download|install|pre-order|preorder|reserve)\b', re.I)
EMAIL_RE = re.compile(r'[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}', re.I)
MUST_NOT = re.compile(r'\b(safe|safest|optimal|optimize|optimise|penalty-free|guarantee[sd]?|best strategy)\b', re.I)

def lint(page_html, label, banned=True):
    text = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page_html, flags=re.S))
    errs = []
    m = EMAIL_RE.search(text)
    if m: errs.append('email address: ' + m.group(0))
    if banned:
        m = BANNED_RE.search(text)
        if m: errs.append('banned word: ' + m.group(0))
    m = MUST_NOT.search(text)
    if m: errs.append('claim word: ' + m.group(0))
    if errs: raise SystemExit(f'lint failed for {label}: ' + '; '.join(errs))

def head(title, desc, canon, robots, og_type='article', extra_head=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canon)}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta name="robots" content="{esc(robots)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{esc(canon)}">
  <meta property="og:type" content="{og_type}">
{extra_head}  <style>
{CSS}  </style>
</head>
<body>
'''

def footer(legal, remove_href=None, remove_url=None, tracking=True):
    p = ''
    if tracking:
        p = ("<p>Quiet Utilities. No cookies are set by this page. When you load it or press a button, we record the page, the button, "
             "and where you came from (the referring site's name and any utm tags), without your IP address or browser details. "
             "Your browser keeps one small flag saying it has visited this page, and nothing else, so we can count unique visits. "
             "Anything you type into the calculator or the spreadsheet stays in your browser or on your computer.")
        if remove_href:
            p += " If you submit your email, we store it. You can ask to be removed anytime at " + f'<a href="{esc(remove_href)}">{esc(remove_url)}</a>.'
        p += '</p>'
    return f'''  <footer>
    <p>{legal}</p>
    {p}
  </footer>
</main>
'''

# Shared JS: window.QU = {track, base, send, first}. Tokens: __SLUG__ __PREFIX__
JS_BASE = r'''
var QU = (function () {
  var API = '__API__', PATH = location.pathname, SLUG = '__SLUG__', PFX = '__PREFIX__';
  var q = new URLSearchParams(location.search), ref = '';
  try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
  var pv = Math.random().toString(36).slice(2, 12) + Date.now().toString(36), first = null;
  try { var k = 'qu_seen_' + SLUG; first = localStorage.getItem(k) ? 0 : 1; if (first) localStorage.setItem(k, '1'); } catch (e) { first = null; }
  var UTM_LEN = { utm_source: 80, utm_medium: 80, utm_campaign: 80, utm_content: 120, utm_term: 120 };
  function clip(v, n) { v = (v || '').trim(); return v ? v.slice(0, n) : ''; }
  function base() {
    var o = { path: PATH, test_id: SLUG, via: clip(q.get('via'), 20), ref: ref, pv: pv };
    Object.keys(UTM_LEN).forEach(function (k) { o[k] = clip(q.get(k), UTM_LEN[k]); });
    return o;
  }
  function send(url, obj) { return fetch(API + url, { method: 'POST', body: JSON.stringify(obj), headers: { 'Content-Type': 'text/plain' }, keepalive: true, credentials: 'omit' }); }
  var once = {};
  function track(name, tier, firstVisit, onlyOnce) {
    if (onlyOnce) { if (once[name]) return; once[name] = 1; }
    var o = base(); o.event = PFX + name; if (tier) o.tier = tier;
    if (firstVisit !== undefined && firstVisit !== null) o.first_visit = firstVisit;
    try { send('/e', o).catch(function () {}); } catch (e) {}
  }
  // Link to another quietutilities page: keep incoming utm_* and add via=<code>.
  function hop(href, via) {
    var u = new URL(href, location.href);
    Object.keys(UTM_LEN).forEach(function (n) { if (q.get(n)) u.searchParams.set(n, clip(q.get(n), UTM_LEN[n])); });
    ['gclid', 'gbraid', 'wbraid'].forEach(function (n) { if (q.get(n)) u.searchParams.set(n, clip(q.get(n), 200)); });
    u.searchParams.set('via', via);
    return u.pathname + u.search;
  }
  return { track: track, base: base, send: send, first: first, hop: hop, clip: clip };
})();
'''

def js_base(slug, prefix):
    return JS_BASE.replace('__API__', API).replace('__SLUG__', slug).replace('__PREFIX__', prefix)

# Email capture form JS: expects #capture form with #email #website #err #submit #done and a callback.
JS_CAPTURE = r'''
(function () {
  var form = document.getElementById('capture'), email = document.getElementById('email'),
      err = document.getElementById('err'), btn = document.getElementById('submit');
  if (!form) return;
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    err.hidden = true; email.removeAttribute('aria-invalid'); email.setAttribute('aria-describedby', 'priv');
    var v = email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) {
      err.textContent = 'Please enter a valid email address.'; err.hidden = false;
      email.setAttribute('aria-invalid', 'true'); email.setAttribute('aria-describedby', 'err'); email.focus(); return;
    }
    btn.disabled = true;
    var o = QU.base(); o.email = v; o.website = document.getElementById('website').value; if (window.QU_TIER) o.tier = window.QU_TIER;
    QU.send('/s', o).then(function (r) {
      if (!r.ok) throw new Error('bad');
      window.QU_onSaved();
    }).catch(function () {
      btn.disabled = false;
      err.textContent = 'Something went wrong and your email was not saved. Please try again in a minute.'; err.hidden = false;
      email.setAttribute('aria-invalid', 'true'); email.setAttribute('aria-describedby', 'err');
    });
  });
})();
'''

def remove_page(slug, name, back_path, robots, lead=None):
    rem = open(os.path.join(HERE, '..', 'fake-door', 'tpl', 'remove.html'), encoding='utf-8').read()
    toks = {'NAME': esc(name), 'CANONICAL': esc(ORIGIN + back_path + 'remove/'), 'ROBOTS': esc(robots),
            'BACK_HREF': esc(back_path), 'SLUG_JS': json.dumps(slug)}
    for k, v in toks.items(): rem = rem.replace('{{' + k + '}}', v)
    if lead:
        rem = rem.replace('If you asked to join the ' + esc(name) + ' interest list, you can remove your email here.', esc(lead))
    assert '{{' not in rem, 'unreplaced tokens'
    return rem

LEGAL_LANDLORD = ("Not tax advice. Education only, not tax or financial advice. This page is general information and education only, not tax, legal, or accounting advice. "
    "We don't prepare or file tax returns, and we aren't affiliated with the IRS. Schedule E and Form 4562 are IRS forms. Check with a tax professional about your situation.")
