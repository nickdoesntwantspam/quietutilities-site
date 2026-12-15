// Estate-sale settlement calculator. Pure math in QU.estateCalc; the UI part runs only in a browser.
QU.estateCalc = function (st) {
  var NUM = 'Enter a number.', BLANK = 'Enter this figure.', POS = 'Enter 0 or a positive amount.', PCT = 'Enter a percentage from 0 to 100.';
  var errors = {}, invalid = false, blank = false, huge = false;
  var v = {};
  function note(key, e) { errors[key] = e; if (e.blank) blank = true; else invalid = true; }
  function amount(key, raw, required) {
    var p = QU.parse(raw, { pct: true });
    if (p.blank) { if (required) note(key, { blank: true, msg: BLANK }); else v[key] = 0; return; }
    if (p.err) return note(key, { msg: NUM });
    if (p.v < 0) return note(key, { msg: POS });
    if (p.v > QU.HUGE) huge = true;
    v[key] = p.v;
  }
  function rate(key, raw, required) {
    var p = QU.parse(raw, { pct: true });
    if (p.blank) { if (required) note(key, { blank: true, msg: BLANK }); return; }
    if (p.err) return note(key, { msg: NUM });
    if (p.v < 0 || p.v > 100) return note(key, { msg: PCT });
    v[key] = p.v;
  }
  amount('g', st.g, true);
  rate('c', st.c, true);
  if (st.tierOpen) { amount('t', st.t, true); rate('c2', st.c2, true); }
  amount('e', st.e, false);
  amount('f', st.f, false);
  amount('k', st.k, false);
  if (invalid) return { status: 'invalid', errors: errors };
  if (blank) return { status: 'empty', errors: errors };
  if (huge) return { status: 'huge', errors: errors };
  var commission = st.tierOpen
    ? Math.min(v.g, v.t) * v.c / 100 + Math.max(v.g - v.t, 0) * v.c2 / 100
    : v.g * v.c / 100;
  var res = {
    status: 'ok', errors: errors, g: v.g, e: v.e, f: v.f, k: v.k,
    commission: commission,
    payout: v.g - commission - v.e - v.f,
    revenue: commission + v.e + v.f,
    net: commission - v.k
  };
  if ([res.commission, res.payout, res.revenue, res.net].some(function (x) { return Math.abs(x) > QU.HUGE; })) {
    return { status: 'huge', errors: errors };
  }
  return res;
};

QU.ESTATE_LEGAL = 'Results are arithmetic from the numbers you enter. Commission rates and deductions are whatever you and your client agree; this page provides no contract terms or legal advice.';

// The client-facing settlement summary used by the print stylesheet. Company costs and company net stay off it.
// No logo, brand name or link: the printout holds only the arithmetic and the legal line.
QU.estatePrint = function (res, st) {
  var f = QU.fmt;
  var c = QU.parse(st.c, { pct: true }).v;
  var label = 'Company commission (' + c + '% of gross sales)';
  if (st.tierOpen) {
    label = 'Company commission (' + c + '% of gross sales up to ' + f(QU.parse(st.t, { pct: true }).v) + ', ' +
      QU.parse(st.c2, { pct: true }).v + '% above)';
  }
  var rows = [['Gross sales', res.g], [label, res.commission], ['Reimbursed expenses', res.e],
              ['Card fees passed to the client', res.f]];
  var h = '<p class="ps-title">Estate sale settlement summary</p><table><tbody>';
  rows.forEach(function (r) { h += '<tr><td>' + QU.esc(r[0]) + '</td><td class="num">' + f(r[1]) + '</td></tr>'; });
  h += '<tr class="ps-total"><td>Client payout</td><td class="num">' + f(res.payout) + '</td></tr></tbody></table>';
  h += '<p>Client payout = gross sales \u2212 company commission \u2212 reimbursed expenses \u2212 card fees passed to the client.</p>';
  h += '<p>Figures are rounded to the cent, half away from zero.</p>';
  h += '<p>' + QU.esc(QU.ESTATE_LEGAL) + '</p>';
  return h;
};

QU.estateRender = function (res) {
  var f = QU.fmt;
  if (res.status === 'huge') return '<p class="res-msg">That amount is larger than this calculator can display clearly. Check the figures.</p>';
  if (res.status !== 'ok') return '<p class="res-msg">Enter the sale figures to see the settlement.</p>';
  var h = '<div class="res-pin"><p class="res-label">Client payout</p><p class="res-big">' + f(res.payout) + '</p></div>' +
    '<p class="hint">What the client receives after commission, reimbursed expenses and card fees.</p>';
  if (QU.round2(res.payout) < 0) {
    h += '<p class="res-note">Deductions are larger than gross sales in these figures, so the client payout is negative.</p>';
  }
  h += '<dl class="res-rows">' +
    '<div><dt>Company commission</dt><dd>' + f(res.commission) + '</dd></div>' +
    '<div><dt>Company revenue from the sale</dt><dd>' + f(res.revenue) + '</dd></div>' +
    '<div><dt>Company net</dt><dd>' + f(res.net) + '</dd></div></dl>';
  h += '<div class="tablewrap"><table class="stack"><thead><tr><th>Item</th><th class="num">Amount</th></tr></thead><tbody>';
  [['Gross sales', res.g], ['Company commission', res.commission], ['Reimbursed expenses', res.e],
   ['Card fees passed to client', res.f], ['Client payout', res.payout], ['Company costs', res.k], ['Company net', res.net]]
    .forEach(function (r) { h += '<tr><td>' + r[0] + '</td><td class="num" data-label="Amount">' + f(r[1]) + '</td></tr>'; });
  h += '</tbody></table></div>';
  h += '<p class="res-note">Figures are rounded to the cent, half away from zero.</p>';
  h += '<p class="res-note">' + QU.ESTATE_LEGAL + '</p>';
  h += '<div class="textbtns"><button type="button" class="textbtn" id="print-btn" aria-describedby="print-hint">Print / save as PDF</button></div>' +
    '<p class="hint" id="print-hint">Opens your browser\'s print window. Choose Save as PDF there to keep a copy. The printout shows the settlement figures and leaves out your company costs and company net.</p>';
  return h;
};

if (typeof document !== 'undefined') (function () {
  var form = document.getElementById('calc'), results = document.getElementById('results'),
      printEl = document.getElementById('print-summary'),
      tier = document.getElementById('tier'), bar = document.getElementById('sticky'), barFig = document.getElementById('sticky-fig');
  var ids = ['g', 'c', 't', 'c2', 'e', 'f', 'k'];
  var el = {}; ids.forEach(function (i) { el[i] = document.getElementById(i); });
  var initial = {}; ids.forEach(function (i) { initial[i] = el[i].value; });
  var touched = new WeakSet(), timer = null;

  function readState() {
    var st = { tierOpen: tier.open };
    ids.forEach(function (i) { st[i] = el[i].value; });
    return st;
  }
  function showErr(id, e) {
    var input = el[id], errEl = document.getElementById(id + '-err'), hint = document.getElementById(id + '-hint');
    var show = e && (!e.blank || touched.has(input));
    errEl.hidden = !show; errEl.textContent = show ? e.msg : '';
    if (show) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid');
    var d = [];
    if (hint) d.push(hint.id);
    if (show) d.push(errEl.id);
    if (d.length) input.setAttribute('aria-describedby', d.join(' ')); else input.removeAttribute('aria-describedby');
  }
  function render() {
    var res = QU.estateCalc(readState());
    ids.forEach(function (i) { showErr(i, res.errors[i]); });
    results.innerHTML = QU.estateRender(res);
    printEl.innerHTML = res.status === 'ok' ? QU.estatePrint(res, readState()) : '';
    if (res.status === 'ok') {
      barFig.textContent = 'Client payout ' + QU.fmt(res.payout);
      bar.hidden = false; document.body.classList.add('has-sticky');
    } else {
      bar.hidden = true; document.body.classList.remove('has-sticky');
    }
  }
  function later() { clearTimeout(timer); timer = setTimeout(render, 50); }
  form.addEventListener('input', function (ev) { touched.add(ev.target); QU.toolUse(); later(); });
  form.addEventListener('focusout', function (ev) { if (ev.target.tagName === 'INPUT') { touched.add(ev.target); render(); } });
  tier.addEventListener('toggle', render);
  document.getElementById('reset').addEventListener('click', function () {
    touched = new WeakSet(); ids.forEach(function (i) { el[i].value = initial[i]; });
    tier.open = false; render(); el.g.focus();
  });
  document.getElementById('clear').addEventListener('click', function () {
    touched = new WeakSet(); ids.forEach(function (i) { el[i].value = ''; });
    // UX ruling 2026-12-14: Clear all is a reset, so the optional tiered-commission section goes back to its default closed state.
    tier.open = false;
    render(); el.g.focus();
  });
  results.addEventListener('click', function (ev) {
    if (ev.target.id !== 'print-btn') return;
    QU.track('print_save', 'button');
    window.print();
  });
  render();
})();
