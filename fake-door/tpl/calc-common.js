var QU = (function () {
  var HUGE = 999999999;
  var MINUS = '\u2212';

  // parse(raw, { pct }) -> { blank: true } | { err: true } | { v: number }
  function parse(raw, opts) {
    var s = String(raw == null ? '' : raw).replace(/\u2212/g, '-').replace(/[\s$,]/g, '');
    if (opts && opts.pct) s = s.replace(/%/g, '');
    if (s === '') return { blank: true };
    if (!/^[+-]?(\d+\.?\d*|\.\d+)$/.test(s)) return { err: true };
    return { v: Number(s) };
  }

  // Round to cents, half away from zero. toPrecision(15) drops float noise such as 2.4999999999999996.
  function round2(x) {
    var a = Math.abs(x);
    var r = Math.round(Number((a * 100).toPrecision(15))) / 100;
    return x < 0 ? -r : r;
  }

  // Money as USD with a thousands separator and a real minus sign. plus: show + on positives.
  function fmt(x, plus) {
    var r = round2(x);
    var s = Math.abs(r).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    if (r < 0) return MINUS + '$' + s;
    return (plus && r > 0 ? '+' : '') + '$' + s;
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function isWhole(v) { return Math.floor(v) === v; }

  var toolUseSent = false;
  var tracker = null;

  // Starts page tracking and the email form. Safe to skip when there is no document (unit tests).
  function start(SLUG) {
    if (typeof document === 'undefined') return;
    var API = 'https://lb-events.nick-apps.workers.dev';
    var PATH = location.pathname;
    var q = new URLSearchParams(location.search);
    var ref = '';
    try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
    var pv = Math.random().toString(36).slice(2, 12) + Date.now().toString(36);
    var first = null;
    try {
      var k = 'qu_seen_' + SLUG;
      first = localStorage.getItem(k) ? 0 : 1;
      if (first) localStorage.setItem(k, '1');
    } catch (e) { first = null; }
    var UTM_LEN = { utm_source: 80, utm_medium: 80, utm_campaign: 80, utm_content: 120, utm_term: 120 };
    var CLICK_LEN = { gclid: 200, gbraid: 200, wbraid: 200 };
    function clip(v, n) { v = (v || '').trim(); return v ? v.slice(0, n) : ''; }
    function base() {
      var o = { path: PATH, test_id: SLUG, via: clip(q.get('via'), 20), ref: ref, pv: pv };
      Object.keys(UTM_LEN).forEach(function (key) { o[key] = clip(q.get(key), UTM_LEN[key]); });
      Object.keys(CLICK_LEN).forEach(function (key) { o[key] = clip(q.get(key), CLICK_LEN[key]); });
      return o;
    }
    function send(url, obj) {
      return fetch(API + url, { method: 'POST', body: JSON.stringify(obj), headers: { 'Content-Type': 'text/plain' }, keepalive: true, credentials: 'omit' });
    }
    function track(event, tier, firstVisit) {
      var o = base(); o.event = event; if (tier) o.tier = tier;
      if (firstVisit !== undefined && firstVisit !== null) o.first_visit = firstVisit;
      try { send('/e', o).catch(function () {}); } catch (e) {}
    }
    tracker = track;
    track('page_view', null, first);

    var form = document.getElementById('capture'), email = document.getElementById('email'),
        err = document.getElementById('err'), done = document.getElementById('done'),
        btn = document.getElementById('submit');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      err.hidden = true;
      email.removeAttribute('aria-invalid');
      email.setAttribute('aria-describedby', 'priv');
      var v = email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) {
        err.textContent = 'Enter a valid email address, like name@example.com.';
        err.hidden = false;
        email.setAttribute('aria-invalid', 'true');
        email.setAttribute('aria-describedby', 'priv err');
        email.focus();
        return;
      }
      btn.disabled = true;
      var o = base(); o.email = v; o.tier = 'launch'; o.website = document.getElementById('website').value;
      send('/s', o).then(function (r) {
        if (!r.ok) throw new Error('bad');
        form.hidden = true; done.hidden = false; done.focus();
      }).catch(function () {
        btn.disabled = false;
        err.textContent = 'Something went wrong and your email was not saved. Please try again in a minute.';
        err.hidden = false;
        email.setAttribute('aria-invalid', 'true');
        email.setAttribute('aria-describedby', 'priv err');
      });
    });
  }

  // First visitor edit of any calculator field, once per page load.
  function toolUse() {
    if (toolUseSent || !tracker) return;
    toolUseSent = true;
    tracker('tool_use', 'calc');
  }

  // Any other page event (for example print_save). No-op before QU.start or without a document.
  function trackEvent(event, tier) {
    if (tracker) tracker(event, tier);
  }

  return { track: trackEvent, HUGE: HUGE, MINUS: MINUS, parse: parse, round2: round2, fmt: fmt, esc: esc, isWhole: isWhole, start: start, toolUse: toolUse };
})();
