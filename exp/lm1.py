"""LM-RENTAL: rental property cash flow calculator (lead magnet for /landlord-books/).

INDEXABLE BY STUDIO LEAD'S CALL (2026-12-06 2:54 PM PT). This is an explicit exception to the default noindex rule for
studio test pages. Live builds use 'index, follow' and the page is added to sitemap.xml. Preview builds stay noindex, nofollow.

Client-side only: no sign-up, no email capture, no third-party scripts. Events use the shared lb-events sink
(page_view, tool_use, cta_click). tool_use and cta_click need a Worker allowlist or prefix before they are stored;
page_view is accepted today. test_id = slug. Offer href carries utm_source, utm_campaign=lm-rental, and via=cashflow.
Preview hrefs use utm_source=qa so review clicks are flagged is_test on the offer page.
"""
from lib import *

SLUG = 'rental-property-cash-flow-calculator'
PFX = ''
OFFER = '/landlord-books/'
VIA = 'cashflow'
CAMPAIGN = 'lm-rental'

EXTRA_CSS = r'''
    .wrap.wide.lm-a { padding-top: 1rem; }
    .lm-a .eyebrow { margin: 0 0 .45rem; }
    .lm-a h1 { font-size: clamp(1.55rem, 5.6vw, 2.55rem); margin: 0 0 .5rem; }
    .lm-a .answer { margin: .45rem 0 .35rem; padding: .7rem .85rem; font-size: 1.02rem; }
    .lm-a .verified { margin: .15rem 0 .45rem; }
    .lm-a .cta-early { margin: 0 0 .35rem; }
    .lm-a .cta-early .disc { margin: .4rem 0 0; font-size: 1rem; }
    .lm-a footer .disc, .lm-a .offer-box .disc { font-size: 1rem; }
    .textbtns { display: flex; flex-wrap: wrap; gap: .4rem 1rem; margin: .4rem 0 1rem; }
    .textbtns button { font: inherit; font-weight: 700; color: var(--accent); background: none; border: 0; padding: .55rem 0; min-height: 2.75rem; cursor: pointer; text-decoration: underline; }
    .field-err { margin: .25rem 0 0; font-size: .95rem; color: #a3261b; }
    .calc-layout { display: block; }
    #purchase-details { margin: .4rem 0 1rem; border: 1px solid var(--line); border-radius: .7rem; background: var(--card); padding: 0 .9rem .4rem; }
    #purchase-details summary { cursor: pointer; font-weight: 700; min-height: 2.75rem; display: flex; align-items: center; }
    .sticky-bar { display: none; }
    @media (max-width: 799px) {
      .sticky-bar { display: flex; position: fixed; left: 0; right: 0; bottom: 0; z-index: 20; min-height: 2.75rem; align-items: center; justify-content: space-between; gap: .75rem; background: var(--card); border-top: 1px solid var(--line); padding: .55rem 1rem calc(.55rem + env(safe-area-inset-bottom, 0px)); box-shadow: 0 -6px 18px rgba(28,25,22,.1); }
      .sticky-bar[hidden] { display: none !important; }
      .sticky-bar .fig { font-weight: 700; }
      .sticky-bar a { min-height: 2.75rem; display: inline-flex; align-items: center; font-weight: 700; }
      html { scroll-padding-bottom: 5.5rem; }
      body.has-sticky { padding-bottom: 5.5rem; }
    }
    @media (min-width: 800px) {
      .wrap.wide.lm-a { width: min(70rem, calc(100% - 2rem)); }
      .calc-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 1.4rem; align-items: start; }
      #results-col { position: sticky; top: 1rem; }
      .sticky-bar { display: none !important; }
    }
    .offer-box { background: var(--card); border: 1px solid var(--line); border-radius: 1rem; padding: 1.25rem 1.2rem; box-shadow: var(--shadow); margin: 1.6rem 0; }
    .offer-box h2 { margin-top: 0; }
    footer a { display:inline-block; min-height:2.75rem; padding:.55rem 0; line-height:1.4; vertical-align:middle; }
    .cover-links a { display:inline-block; min-height:2.75rem; padding:.55rem 0; line-height:1.4; vertical-align:middle; }
'''

FAQ = [
    ('What is the difference between NOI and cash flow?',
     'Net operating income is rent after vacancy, minus operating costs. The mortgage payment is not in NOI. Cash flow is NOI minus the mortgage principal and interest.'),
    ('Why are property tax and insurance entered per month?',
     'Every operating cost in this calculator is a monthly amount, so the cash flow figure is also monthly. If you only have a yearly bill, divide it by 12. The hint under each field says this.'),
    ('When do cap rate and cash-on-cash appear?',
     'Cap rate appears when you enter a purchase price. Cash-on-cash appears when the down payment and closing costs add up to more than zero. Both are planning estimates from the numbers you enter.'),
]

def build(base='', robots='index, follow'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    src = 'qa' if base else 'qu'
    offer_href = f'{OFFER}?utm_source={src}&utm_campaign={CAMPAIGN}&via={VIA}'
    remove_href = '/landlord-books/remove/'
    remove_url = ORIGIN + remove_href
    title = 'Rental Property Cash Flow Calculator (NOI, Cap Rate)'
    desc = ('Rental property cash flow calculator: enter rent, vacancy, mortgage, and operating costs to see monthly and annual cash flow, '
            'net operating income, cap rate, and cash-on-cash. Planning estimates, not tax figures. Education only.')
    answer = ('Enter the rent, vacancy, mortgage, and operating costs. This calculator shows monthly and annual cash flow, net operating income, and, if you add a purchase price, cap rate and cash-on-cash. These are planning estimates, not tax figures. Education only, not tax or financial advice.')
    disc_top = 'Not tax advice. Education only, not tax or financial advice. Check with your tax pro.'
    disc_late = 'Not tax advice. Check with your tax pro.'
    late = ("Books for landlords is not built yet. It's planned as $49 for the 2026 tax year (up to 10 units), or $99 for unlimited units: "
            "import bank statements, tag each line to a property and a Schedule E line, and check the report ties out. "
            "It isn't available yet, and nothing is charged.")
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in FAQ)
    h = head(title, desc, canon, robots, extra_head=f'  <style>\n{EXTRA_CSS}  </style>\n')
    def field(fid, label, placeholder, hint, after_hint=''):
        return (
            f'        <div class="field"><label for="{fid}">{esc(label)}</label>\n'
            f'          <input type="text" id="{fid}" class="num" inputmode="decimal" autocomplete="off" placeholder="{esc(placeholder)}" aria-describedby="{fid}-h">\n'
            f'          <p class="hint" id="{fid}-h">{esc(hint)}</p>\n'
            f'          <p class="field-err" id="{fid}-err" hidden></p>{after_hint}</div>\n'
        )
    h += f'''<main class="wrap wide lm-a">
  <p class="eyebrow">For landlords</p>
  <h1>Rental property cash flow calculator</h1>
  <div class="answer"><p>{esc(answer)}</p></div>
  <p class="verified">Planning estimate. Figures are not from an IRS table and are not what you report on a tax return.</p>
  <p class="cta-early"><a class="linkbtn alt offer-cta" id="cta-top" data-placement="top" href="{esc(offer_href)}">See the plan and join the list</a>
  <span class="disc">{esc(disc_top)}</span></p>

  <div class="calc-layout">
  <section class="box" id="calc-box">
    <h2>Example figures — replace with your own.</h2>
    <form id="calc" novalidate>
      <div class="grid2">
{field('rent', 'Monthly rent ($ / month)', '2,500', 'Gross scheduled rent for the property, before vacancy.')}
{field('vacancy', 'Vacancy (% of monthly rent)', '5', 'Allowed empty weeks and unpaid rent, as a percent of monthly rent.')}
      </div>
{field('mortgage', 'Mortgage principal and interest ($ / month)', '1,200', 'Principal and interest only. Do not include escrow (taxes or insurance) here; enter those on their own lines. Use 0 if you have no loan.')}
      <div class="grid2">
{field('tax', 'Property tax ($ / month)', '400', 'If you only have the yearly bill, divide by 12.')}
{field('insurance', 'Insurance ($ / month)', '150', 'If you only have the yearly premium, divide by 12.')}
      </div>
{field('hoa', 'HOA or condo fees ($ / month)', '50', 'Use 0 if there is no HOA.')}
      <div class="grid2">
{field('maintenance', 'Maintenance (% of effective gross income)', '5', 'Applied to rent after vacancy, not to the mortgage.')}
{field('management', 'Management (% of effective gross income)', '8', 'Applied to rent after vacancy. Use 0 if you manage it yourself.')}
      </div>
{field('capex', 'Capex, capital expenditures (% of effective gross income)', '5', 'A planning allowance for replacements, applied to rent after vacancy. This is not a tax depreciation figure. Use 0 to leave it out.')}
      <details id="purchase-details">
        <summary>Optional: purchase price and cash invested</summary>
        <div class="grid2" style="margin-top:.6rem">
{field('price', 'Purchase price ($ one-time, optional)', '400,000', 'Needed for cap rate. Leave blank to hide cap rate.')}
{field('down', 'Down payment ($ one-time, optional)', '80,000', 'Needed, with closing costs, for cash-on-cash.')}
        </div>
{field('closing', 'Closing costs ($ one-time, optional)', '8,000', 'Cash you pay at purchase, other than the down payment. Use 0 if none.')}
      </details>
      <div class="textbtns">
        <button type="button" id="reset">Reset to example</button>
        <button type="button" id="clear">Clear all</button>
      </div>
      <p class="err" id="calc-err" role="alert" hidden></p>
    </form>
    <noscript><p class="status">This calculator needs JavaScript, which is turned off in your browser. The formulas below show how the figures are worked out.</p></noscript>
  </section>

  <div id="results-col">
    <div id="results" class="result" role="status" aria-live="polite" tabindex="-1">
      <div id="sum"></div>
      <h3>Line by line</h3>
      <div class="tablewrap" id="breakdown-wrap">
        <table class="stack data" id="lines">
          <thead><tr><th scope="col">Line</th><th class="r" scope="col">Per month</th><th class="r" scope="col">Per year</th></tr></thead>
          <tbody></tbody>
        </table>
      </div>
      <p class="hint">Totals may be a dollar off because of rounding.</p>
    </div>
  </div>
  </div>

  <h2>The formula</h2>
  <ol class="tight">
    <li>Gross scheduled rent (monthly) = Monthly rent</li>
    <li>Vacancy allowance (monthly) = Monthly rent × Vacancy %</li>
    <li>Effective gross income, EGI (monthly) = Monthly rent − Vacancy allowance</li>
    <li>Operating expenses (monthly) = Property tax + Insurance + HOA + (EGI × Maintenance %) + (EGI × Management %) + (EGI × Capex %)</li>
    <li>NOI (monthly) = EGI − Operating expenses. The mortgage is not in NOI.</li>
    <li>Cash flow (monthly) = NOI − Mortgage principal and interest</li>
    <li>Annual figures = the monthly figure × 12</li>
    <li>Cap rate (only if purchase price is present and greater than 0) = Annual NOI ÷ Purchase price</li>
    <li>Cash invested (only if down payment or closing costs are present) = Down payment (or 0 if blank) + Closing costs (or 0 if blank)</li>
    <li>Cash-on-cash (only if cash invested is greater than 0) = Annual cash flow ÷ Cash invested</li>
  </ol>
  <p>These are planning identities, not tax rules. Money is rounded to the nearest dollar, half away from zero. Cap rate and cash-on-cash are shown to one decimal place. With the example figures, unrounded monthly NOI is $1,347.50 and monthly cash flow is $147.50. Displayed, that is monthly cash flow $148, annual cash flow $1,770, monthly NOI $1,348, annual NOI $16,170, cap rate 4.0%, and cash-on-cash 2.0%. Annual figures are the unrounded monthly amount × 12, then rounded, so the displayed monthly amount × 12 may be a few dollars off.</p>

  <h2>What this doesn't cover</h2>
  <ul class="tight cover-links">
    <li>Taxable income, depreciation, or any Schedule E line. For depreciation, see the <a href="/rental-property-depreciation-calculator/">rental property depreciation calculator</a>. For a ledger in Schedule E order, see the <a href="/rental-property-spreadsheet/">rental property spreadsheet</a>.</li>
    <li>Loan terms such as the interest rate or the number of years. Enter the principal and interest as a monthly amount.</li>
    <li>Income growth, expense growth, appreciation, selling, or refinancing.</li>
    <li>Vacancy as a number of weeks. This page uses a percent.</li>
    <li>Commercial underwriting figures not listed above, such as DSCR, IRR, or GRM.</li>
  </ul>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <section class="offer-box" id="cta-results-box">
    <h2>Want the books kept for you?</h2>
    <p>{esc(late)}</p>
    <a class="linkbtn offer-cta" id="cta-results" data-placement="results" href="{esc(offer_href)}">See the plan and join the list</a>
    <p class="disc">{esc(disc_late)}</p>
  </section>
</main>
  <footer>
    <p class="disc">Not tax advice; verify with your broker/CPA. {esc(disc_top)} This calculator is general information and education only, not tax, legal, accounting, or financial advice. It shows arithmetic on the numbers you enter and does not predict results. We are not affiliated with the IRS.</p>
    <p>Quiet Utilities. No cookies are set by this page. When you load it or press a button, we record the page, the button, and where you came from (the referring site's name and any utm tags), without your IP address or browser details. Your browser keeps one small flag saying it has visited this page, and nothing else, so we can count unique visits. Anything you type into the calculator stays in your browser. You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(remove_url)}</a>.</p>
  </footer>
  <div class="sticky-bar" id="sticky" hidden>
    <span class="fig" id="sticky-fig"></span>
    <a href="#results" id="sticky-link">See breakdown</a>
  </div>
'''
    js = r'''
QU.track('page_view', null, QU.first);
var VIA = 'cashflow';
var EXAMPLE = { rent: 2500, vacancy: 5, mortgage: 1200, tax: 400, insurance: 150, hoa: 50,
  maintenance: 5, management: 8, capex: 5, price: 400000, down: 80000, closing: 8000 };
var REQUIRED = ['rent', 'vacancy', 'mortgage', 'tax', 'insurance', 'hoa', 'maintenance', 'management', 'capex'];
var OPTIONAL = ['price', 'down', 'closing'];
var PCT = { vacancy: 1, maintenance: 1, management: 1, capex: 1 };
var LABEL = { rent: 'Monthly rent', vacancy: 'Vacancy', mortgage: 'Mortgage principal and interest', tax: 'Property tax',
  insurance: 'Insurance', hoa: 'HOA or condo fees', maintenance: 'Maintenance', management: 'Management', capex: 'Capex',
  price: 'Purchase price', down: 'Down payment', closing: 'Closing costs' };
var IDS = REQUIRED.concat(OPTIONAL);
var touched = {};
var HUGE = 99999999;

function parseVal(raw) {
  if (raw == null) return { empty: true };
  var s = String(raw).trim();
  if (s === '') return { empty: true };
  s = s.replace(/[\s,$%]/g, '');
  if (s === '' || s === '-' || s === '.' || s === '-.') return { empty: false, nan: true };
  var n = Number(s);
  if (!isFinite(n)) return { empty: false, nan: true };
  return { empty: false, nan: false, value: n };
}
function roundHalfAway(n) {
  if (!isFinite(n)) return n;
  return (n < 0 ? -1 : 1) * Math.round(Math.abs(n));
}
function money(n) {
  var r = roundHalfAway(n);
  if (r === 0) r = 0;
  return (r < 0 ? '\u2212' : '') + '$' + Math.abs(r).toLocaleString('en-US');
}
function pct(n) { var v = Math.round(n * 10) / 10; if (v === 0) v = 0; return (v < 0 ? '\u2212' : '') + Math.abs(v).toFixed(1) + '%'; }
function formatField(id, n) {
  if (PCT[id]) return String(n);
  return Math.abs(n) >= 1000 || n === 0 || Math.abs(n) >= 1
    ? (n < 0 ? '-' : '') + Math.abs(n).toLocaleString('en-US', { maximumFractionDigits: 2 })
    : String(n);
}
function cashflow(i) {
  var vacAllow = i.rent * i.vacancy / 100;
  var egi = i.rent - vacAllow;
  var maint = egi * i.maintenance / 100, mgmt = egi * i.management / 100, capex = egi * i.capex / 100;
  var opex = i.tax + i.insurance + i.hoa + maint + mgmt + capex;
  var noi = egi - opex, cf = noi - i.mortgage;
  var o = { vacAllow: vacAllow, egi: egi, maint: maint, mgmt: mgmt, capex: capex, opex: opex, noi: noi, cf: cf,
            noiYear: noi * 12, cfYear: cf * 12, cap: null, coc: null, cashInv: null };
  if (i.price != null && i.price > 0) o.cap = (noi * 12 / i.price) * 100;
  if (i.down != null || i.closing != null) {
    o.cashInv = (i.down == null ? 0 : i.down) + (i.closing == null ? 0 : i.closing);
    if (o.cashInv > 0) o.coc = (cf * 12 / o.cashInv) * 100;
  }
  return o;
}
window.__cashflow = cashflow;
window.__roundHalfAway = roundHalfAway;
window.__money = money;

function readInputs() {
  var out = { ok: true, emptyRequired: false, errors: {}, values: {}, huge: false };
  IDS.forEach(function (id) {
    var p = parseVal(document.getElementById(id).value);
    if (p.empty) {
      if (REQUIRED.indexOf(id) >= 0) out.emptyRequired = true;
      out.values[id] = null;
      return;
    }
    if (p.nan) { out.ok = false; out.errors[id] = 'Enter 0 or a positive amount.'; return; }
    var n = p.value;
    if (PCT[id]) {
      if (n < 0 || n > 100) { out.ok = false; out.errors[id] = 'Enter a percentage from 0 to 100.'; return; }
    } else {
      if (id === 'price') {
        if (n <= 0) { out.ok = false; out.errors[id] = 'Enter 0 or a positive amount.'; return; }
      } else if (n < 0) { out.ok = false; out.errors[id] = 'Enter 0 or a positive amount.'; return; }
      if (n > HUGE) { out.huge = true; }
    }
    out.values[id] = n;
  });
  var v = out.values;
  if (v.price != null && v.down != null && v.down > v.price) {
    out.ok = false; out.errors.down = 'Down payment can\u2019t be more than the purchase price.';
  }
  return out;
}

function setFieldError(id, msg) {
  var el = document.getElementById(id), err = document.getElementById(id + '-err');
  var hint = document.getElementById(id + '-h');
  if (msg && touched[id]) {
    el.setAttribute('aria-invalid', 'true');
    el.setAttribute('aria-describedby', id + '-h ' + id + '-err');
    err.textContent = msg; err.hidden = false;
  } else {
    el.removeAttribute('aria-invalid');
    el.setAttribute('aria-describedby', id + '-h');
    err.textContent = ''; err.hidden = true;
  }
}

function showEmpty() {
  document.getElementById('sum').innerHTML = '<p>Enter the figures above to see cash flow.</p>';
  document.querySelector('#lines tbody').innerHTML = '';
  document.getElementById('breakdown-wrap').hidden = true;
  document.getElementById('results').classList.remove('bad');
  var bar = document.getElementById('sticky');
  bar.hidden = true;
  document.body.classList.remove('has-sticky');
}

function fillTable(rows) {
  var tb = document.querySelector('#lines tbody'); tb.innerHTML = '';
  document.getElementById('breakdown-wrap').hidden = false;
  rows.forEach(function (x) {
    var tr = document.createElement('tr');
    if (x[0] === 'Cash flow') tr.className = 'cur';
    var labs = ['Line', 'Per month', 'Per year'];
    [x[0], money(x[1]), money(x[1] * 12)].forEach(function (t, c) {
      var td = document.createElement('td');
      td.textContent = t;
      td.setAttribute('data-label', labs[c]);
      if (c) td.className = 'r';
      if (c === 0 && x.strong) td.style.fontWeight = '700';
      tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
}

function render() {
  var cerr = document.getElementById('calc-err');
  cerr.hidden = true;
  var s = readInputs();
  IDS.forEach(function (id) {
    var msg = s.errors[id];
    if (!msg && s.values[id] == null && REQUIRED.indexOf(id) >= 0 && touched[id]) msg = 'Enter this figure.';
    setFieldError(id, msg || '');
  });
  if (!s.ok) {
    showEmpty();
    return;
  }
  if (s.emptyRequired) { showEmpty(); return; }
  if (s.huge) {
    showEmpty();
    cerr.textContent = 'That amount is larger than this calculator can display clearly. Check whether the figure is monthly.';
    cerr.hidden = false;
    return;
  }
  var i = {
    rent: s.values.rent, vacancy: s.values.vacancy, mortgage: s.values.mortgage, tax: s.values.tax,
    insurance: s.values.insurance, hoa: s.values.hoa, maintenance: s.values.maintenance,
    management: s.values.management, capex: s.values.capex,
    price: s.values.price, down: s.values.down, closing: s.values.closing
  };
  var r = cashflow(i);
  var tooBig = [r.cf, r.cfYear, r.noi, r.noiYear].some(function (n) { return Math.abs(n) > HUGE; });
  if (tooBig) {
    showEmpty();
    cerr.textContent = 'That amount is larger than this calculator can display clearly. Check whether the figure is monthly.';
    cerr.hidden = false;
    return;
  }
  var sum = document.getElementById('sum'); sum.innerHTML = '';
  var results = document.getElementById('results');
  var negative = r.cf < 0;
  results.classList.toggle('bad', negative);
  function line(t, big) { var p = document.createElement('p'); if (big) p.className = 'big'; p.textContent = t; sum.appendChild(p); }
  if (negative) {
    line('Negative cash flow: ' + money(r.cf) + ' per month', true);
    line('Annual cash flow: ' + money(r.cfYear) + '.');
    line('In this estimate, operating costs and the mortgage are higher than the rent collected after vacancy. This is a planning figure, not a tax result.');
  } else {
    line('Monthly cash flow: ' + money(r.cf), true);
    line('Annual cash flow: ' + money(r.cfYear) + '.');
  }
  line('Monthly NOI: ' + money(r.noi) + '. Annual NOI: ' + money(r.noiYear) + '.');
  if (r.cap != null) line('Cap rate: ' + pct(r.cap) + '.');
  else line('Add a purchase price to see cap rate.');
  if (r.coc != null) line('Cash-on-cash: ' + pct(r.coc) + '.');
  else line('Add a down payment and closing costs to see cash-on-cash.');
  line('Education only, not tax or financial advice. This is a planning estimate, not a tax result.');
  var rows = [
    ['Gross scheduled rent', i.rent],
    ['Vacancy allowance', -r.vacAllow],
    ['Effective gross income', r.egi],
    ['Property tax', -i.tax],
    ['Insurance', -i.insurance],
    ['HOA or condo fees', -i.hoa],
    ['Maintenance', -r.maint],
    ['Management', -r.mgmt],
    ['Capex', -r.capex],
    ['Operating expenses (total)', -r.opex],
    ['NOI', r.noi],
    ['Mortgage principal and interest', -i.mortgage],
    ['Cash flow', r.cf]
  ];
  var strong = {'Effective gross income':1,'Operating expenses (total)':1,'NOI':1,'Cash flow':1};
  rows.forEach(function (x) { if (strong[x[0]]) x.strong = true; });
  fillTable(rows);
  var bar = document.getElementById('sticky');
  var fig = document.getElementById('sticky-fig');
  fig.textContent = (negative ? 'Negative cash flow ' : 'Monthly cash flow ') + money(r.cf);
  bar.hidden = false;
  document.body.classList.add('has-sticky');
  QU.track('tool_use', null, null, true);
}

var t = null;
function schedule() {
  if (t) clearTimeout(t);
  t = setTimeout(function () { t = null; render(); }, 50);
}

function setValues(map, asExample) {
  IDS.forEach(function (id) {
    var el = document.getElementById(id);
    if (map && map[id] != null) el.value = asExample ? formatField(id, map[id]) : formatField(id, map[id]);
    else el.value = '';
    touched[id] = false;
    setFieldError(id, '');
  });
  render();
}

IDS.forEach(function (id) {
  var el = document.getElementById(id);
  el.addEventListener('input', schedule);
  el.addEventListener('change', schedule);
  el.addEventListener('blur', function () {
    touched[id] = true;
    var p = parseVal(el.value);
    if (!p.empty && !p.nan) el.value = formatField(id, p.value);
    render();
  });
});
document.getElementById('reset').addEventListener('click', function () { setValues(EXAMPLE, true); });
document.getElementById('clear').addEventListener('click', function () { setValues(null); });

(function initPurchase() {
  var d = document.getElementById('purchase-details');
  var mq = window.matchMedia('(min-width: 800px)');
  function sync() { d.open = mq.matches; }
  sync();
  if (mq.addEventListener) mq.addEventListener('change', sync); else mq.addListener(sync);
})();

document.querySelectorAll('.offer-cta, a[href^="/rental-property-"]').forEach(function (c) {
  var href = c.getAttribute('href');
  c.setAttribute('href', QU.hop(href, VIA));
});
document.querySelectorAll('.offer-cta').forEach(function (c) {
  c.addEventListener('click', function () { QU.track('cta_click', c.getAttribute('data-placement')); });
});

setValues(EXAMPLE, true);
'''
    # Fix typo in LABEL closing quote if any - I'll validate by running python
    h += '<script>' + js_base(SLUG, PFX) + js + '</script>\n</body>\n</html>\n'
    lint(h, 'lm1', banned=True)
    return {path: h}, path

if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow')
