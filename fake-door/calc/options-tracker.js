// Options-in-net-worth calculator. Pure math in QU.optionsCalc; the UI part runs only in a browser.
QU.optionsCalc = function (st) {
  var P = QU.parse, M = QU.MINUS;
  var NUM = 'Enter a number.', BLANK = 'Enter this figure.';
  var errors = { n: null, m: null, legs: [] };
  var invalid = false, blank = false, huge = false;
  function note(slot, key, e) {
    slot[key] = e;
    if (e.blank) blank = true; else invalid = true;
  }
  function checkHuge(v) { if (Math.abs(v) > QU.HUGE) huge = true; }
  var n = 0, m = 0;
  var pn = P(st.n);
  if (pn.blank) note(errors, 'n', { blank: true, msg: BLANK });
  else if (pn.err) note(errors, 'n', { msg: NUM });
  else { n = pn.v; checkHuge(n); }
  var pm = P(st.m);
  if (pm.err) note(errors, 'm', { msg: NUM });
  else if (!pm.blank) {
    if (pm.v < 0) note(errors, 'm', { msg: 'Enter 0 or a positive amount.' });
    else { m = pm.v; checkHuge(m); }
  }
  var legs = [];
  st.legs.forEach(function (lg, i) {
    var le = {};
    errors.legs.push(le);
    var sign = lg.side === 'short' ? -1 : 1;
    var out = { side: lg.side === 'short' ? 'Short' : 'Long', type: lg.type === 'put' ? 'Put' : 'Call', sign: sign, group: String(lg.g || '').trim() };
    var pc = P(lg.c);
    if (pc.blank) note(le, 'c', { blank: true, msg: BLANK });
    else if (pc.err) note(le, 'c', { msg: NUM });
    else if (!QU.isWhole(pc.v) || pc.v < 1) note(le, 'c', { msg: 'Enter a whole number of contracts, 1 or more.' });
    else { out.c = pc.v; checkHuge(pc.v); }
    var pk = P(lg.k);
    if (pk.blank) note(le, 'k', { blank: true, msg: BLANK });
    else if (pk.err) note(le, 'k', { msg: NUM });
    else if (!QU.isWhole(pk.v) || pk.v < 1) note(le, 'k', { msg: 'Enter a whole number, 1 or more.' });
    else { out.k = pk.v; checkHuge(pk.v); }
    var pp = P(lg.p);
    if (pp.blank) note(le, 'p', { blank: true, msg: BLANK });
    else if (pp.err) note(le, 'p', { msg: NUM });
    else if (pp.v < 0) note(le, 'p', { msg: 'Enter 0 or a positive mark.' });
    else { out.p = pp.v; checkHuge(pp.v); }
    if (sign === 1) {
      var po = P(lg.o), pr = P(lg.r);
      if (po.err) note(le, 'o', { msg: NUM });
      else if (!po.blank && po.v < 0) note(le, 'o', { msg: 'Enter 0 or a positive amount.' });
      else if (!po.blank) { out.o = po.v; checkHuge(po.v); }
      if (pr.err) note(le, 'r', { msg: NUM });
      else if (!pr.blank) { out.r = pr.v; checkHuge(pr.v); }
      if (out.o !== undefined && out.r === undefined) out.r = 0;
      if (out.o === undefined) delete out.r;
    }
    legs.push(out);
  });
  if (invalid) return { status: 'invalid', errors: errors };
  if (blank) return { status: 'empty', errors: errors };
  if (huge) return { status: 'huge', errors: errors };

  var V = 0, groups = [], byKey = {};
  legs.forEach(function (lg, i) {
    lg.index = i + 1;
    lg.value = lg.sign * lg.c * lg.k * lg.p;
    V += lg.value;
    if (lg.group) {
      var key = lg.group.toLowerCase();
      if (!byKey[key]) { byKey[key] = { name: lg.group, subtotal: 0, last: i }; groups.push(byKey[key]); }
      byKey[key].subtotal += lg.value;
      byKey[key].last = i;
    }
    if (lg.o !== undefined) {
      lg.basisPer = lg.o + lg.r;
      lg.basisTotal = lg.basisPer * lg.c * lg.k;
      lg.unreal = (lg.p - lg.basisPer) * lg.c * lg.k;
    }
  });
  var net = n + V - m;
  var res = { status: 'ok', errors: errors, n: n, m: m, V: V, net: net, legs: legs, groups: groups };
  var big = [V, net].concat(legs.map(function (l) { return l.value; }), groups.map(function (g) { return g.subtotal; }));
  legs.forEach(function (l) { if (l.o !== undefined) big.push(l.basisTotal, l.unreal); });
  if (big.some(function (x) { return Math.abs(x) > QU.HUGE; })) return { status: 'huge', errors: errors };
  return res;
};

QU.optionsRender = function (res) {
  var f = QU.fmt, e = QU.esc;
  if (res.status === 'huge') return '<p class="res-msg">That amount is larger than this calculator can display clearly. Check the figures.</p>';
  if (res.status !== 'ok') return '<p class="res-msg">Enter your figures to see options in your net worth.</p>';
  var h = '<p class="res-label">Net worth including options</p><p class="res-big">' + f(res.net) + '</p>';
  h += '<dl class="res-rows">' +
    '<div><dt>Options value</dt><dd>' + f(res.V) + '</dd></div>' +
    '<div><dt>Other net worth</dt><dd>' + f(res.n) + '</dd></div>' +
    '<div><dt>Margin loan balance (subtracted once)</dt><dd>' + f(res.m) + '</dd></div></dl>';
  h += '<p class="res-note">For education only, not investment advice. This calculator does not recommend trades.</p>';
  h += '<p class="tbl-h">Legs</p><div class="tablewrap"><table class="stack"><thead><tr><th>Leg</th><th>Side</th><th>Type</th><th class="num">Contracts</th><th class="num">Multiplier</th><th class="num">Mark</th><th class="num">Leg value</th></tr></thead><tbody>';
  var lastOf = {};
  res.groups.forEach(function (g) { lastOf[g.last] = g; });
  res.legs.forEach(function (l, i) {
    h += '<tr><td>Leg ' + l.index + '</td><td data-label="Side">' + l.side + '</td><td data-label="Type">' + l.type +
      '</td><td class="num" data-label="Contracts">' + l.c + '</td><td class="num" data-label="Multiplier">' + l.k +
      '</td><td class="num" data-label="Mark">' + f(l.p) + '</td><td class="num" data-label="Leg value">' + f(l.value, true) + '</td></tr>';
    if (lastOf[i]) {
      var g = lastOf[i];
      h += '<tr class="grp"><td>Group ' + e(g.name) + ' subtotal</td><td class="empty"></td><td class="empty"></td><td class="empty"></td><td class="empty"></td><td class="empty"></td><td class="num" data-label="Group subtotal">' + f(g.subtotal, true) + '</td></tr>';
    }
  });
  h += '</tbody></table></div>';
  if (res.legs.some(function (l) { return l.p === 0; })) {
    h += '<p class="res-note">A leg with a mark of 0 adds nothing to options value. If it has expired, you can remove it.</p>';
  }
  var basis = res.legs.filter(function (l) { return l.o !== undefined; });
  if (basis.length) {
    h += '<p class="tbl-h">Adjusted basis</p><div class="tablewrap"><table class="stack"><thead><tr><th>Leg</th><th class="num">Adjusted basis per share</th><th class="num">Adjusted basis total</th><th class="num">Unrealized gain or loss</th></tr></thead><tbody>';
    basis.forEach(function (l) {
      h += '<tr><td>Leg ' + l.index + '</td><td class="num" data-label="Adjusted basis per share">' + f(l.basisPer) + '</td><td class="num" data-label="Adjusted basis total">' + f(l.basisTotal) +
        '</td><td class="num" data-label="Unrealized gain or loss">' + f(l.unreal, true) + '</td></tr>';
    });
    h += '</tbody></table></div><p class="res-note">Adjusted basis here is a tracking figure, not a tax figure.</p>';
  }
  h += '<p class="res-note">Figures are rounded to the cent.</p>';
  return h;
};

if (typeof document !== 'undefined') (function () {
  var MAX_LEGS = 20;
  var form = document.getElementById('calc'), legsEl = document.getElementById('legs'),
      tpl = document.getElementById('leg-tpl'), results = document.getElementById('results'),
      addBtn = document.getElementById('add-leg'), maxMsg = document.getElementById('legmax'),
      nEl = document.getElementById('n'), mEl = document.getElementById('m'),
      bar = document.getElementById('sticky'), barFig = document.getElementById('sticky-fig');
  var touched = new WeakSet();
  var timer = null;

  function legEls() { return Array.prototype.slice.call(legsEl.querySelectorAll('[data-leg]')); }
  function fld(leg, f) { return leg.querySelector('[data-f="' + f + '"]'); }

  function renumber() {
    var legs = legEls();
    legs.forEach(function (leg, i) {
      var n = i + 1;
      leg.querySelector('legend').textContent = 'Leg ' + n;
      leg.querySelectorAll('[data-f]').forEach(function (el) { el.id = 'leg' + n + '-' + el.getAttribute('data-f'); });
      leg.querySelectorAll('[data-lf]').forEach(function (el) { el.htmlFor = 'leg' + n + '-' + el.getAttribute('data-lf'); });
      leg.querySelectorAll('[data-hf]').forEach(function (el) { el.id = 'leg' + n + '-' + el.getAttribute('data-hf') + '-hint'; });
      leg.querySelectorAll('[data-ef]').forEach(function (el) { el.id = 'leg' + n + '-' + el.getAttribute('data-ef') + '-err'; });
      leg.querySelector('[data-remove]').hidden = legs.length === 1;
    });
    addBtn.disabled = legs.length >= MAX_LEGS;
    maxMsg.hidden = legs.length < MAX_LEGS;
  }

  function sideSync(leg) {
    var short = fld(leg, 'side').value === 'short';
    leg.querySelector('[data-basis]').hidden = short;
  }

  function readState() {
    return {
      n: nEl.value, m: mEl.value,
      legs: legEls().map(function (leg) {
        var o = {};
        ['side', 'type', 'c', 'k', 'p', 'g', 'o', 'r'].forEach(function (f) { o[f] = fld(leg, f).value; });
        return o;
      })
    };
  }

  function showErr(input, errEl, hintId, e) {
    var show = e && (!e.blank || touched.has(input));
    errEl.hidden = !show;
    errEl.textContent = show ? e.msg : '';
    if (show) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid');
    var ids = [];
    if (hintId) ids.push(hintId);
    if (show) ids.push(errEl.id);
    if (ids.length) input.setAttribute('aria-describedby', ids.join(' ')); else input.removeAttribute('aria-describedby');
  }

  function render() {
    var res = QU.optionsCalc(readState());
    showErr(nEl, document.getElementById('n-err'), 'n-hint', res.errors.n);
    showErr(mEl, document.getElementById('m-err'), 'm-hint', res.errors.m);
    legEls().forEach(function (leg, i) {
      var le = (res.errors.legs && res.errors.legs[i]) || {};
      ['c', 'k', 'p', 'o', 'r'].forEach(function (f) {
        var input = fld(leg, f), errEl = leg.querySelector('[data-ef="' + f + '"]'), hint = leg.querySelector('[data-hf="' + f + '"]');
        showErr(input, errEl, hint ? hint.id : '', le[f]);
      });
    });
    results.innerHTML = QU.optionsRender(res);
    if (res.status === 'ok') {
      barFig.textContent = 'Net worth including options ' + QU.fmt(res.net);
      bar.hidden = false; document.body.classList.add('has-sticky');
    } else {
      bar.hidden = true; document.body.classList.remove('has-sticky');
    }
  }

  function later() { clearTimeout(timer); timer = setTimeout(render, 50); }

  function newLeg() {
    var node = tpl.content.firstElementChild.cloneNode(true);
    legsEl.appendChild(node);
    renumber(); sideSync(node);
    return node;
  }

  var initial = legsEl.innerHTML;
  renumber();
  legEls().forEach(sideSync);

  form.addEventListener('input', function (ev) { touched.add(ev.target); QU.toolUse(); later(); });
  form.addEventListener('change', function (ev) {
    touched.add(ev.target);
    if (ev.target.getAttribute('data-f') === 'side') sideSync(ev.target.closest('[data-leg]'));
    QU.toolUse(); render();
  });
  form.addEventListener('focusout', function (ev) {
    if (ev.target.tagName === 'INPUT') { touched.add(ev.target); render(); }
  });
  form.addEventListener('click', function (ev) {
    var rm = ev.target.closest('[data-remove]');
    if (!rm) return;
    var legs = legEls();
    if (legs.length < 2) return;
    var leg = rm.closest('[data-leg]'), idx = legs.indexOf(leg);
    leg.remove(); renumber(); render();
    var rest = legEls(), next = rest[Math.min(idx, rest.length - 1)];
    fld(next, 'c').focus();
  });
  addBtn.addEventListener('click', function () {
    if (legEls().length >= MAX_LEGS) return;
    var leg = newLeg(); render(); fld(leg, 'c').focus();
  });
  document.getElementById('reset').addEventListener('click', function () {
    legsEl.innerHTML = initial; touched = new WeakSet();
    nEl.value = '100,000'; mEl.value = '0';
    renumber(); legEls().forEach(sideSync); render(); nEl.focus();
  });
  document.getElementById('clear').addEventListener('click', function () {
    legsEl.innerHTML = ''; touched = new WeakSet();
    nEl.value = ''; mEl.value = '';
    newLeg(); render(); nEl.focus();
  });
  render();
})();
