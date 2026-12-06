"""LM-RENTAL: rental property cash flow calculator (lead magnet for /landlord-books/).

INDEXABLE BY STUDIO LEAD'S CALL (2026-12-06 2:54 PM PT). This is an explicit exception to the default noindex rule for
studio test pages. Live builds use 'index, follow' and the page is added to sitemap.xml. Preview builds stay noindex.

Client-side only: no sign-up, no email capture, no third-party scripts. Events use the shared lb-events sink with the
generic event names (page_view, intent_click with tier=offer), keyed by test_id = slug, so no Worker change is needed.
The offer link carries utm_source=qu&utm_campaign=lm-rental (preview uses utm_source=qa so test clicks are flagged is_test).
"""
from lib import *

SLUG = 'rental-property-cash-flow-calculator'
PFX = ''  # generic event names
OFFER = '/landlord-books/'
NOT_TAX = 'Not tax advice; verify with your broker/CPA.'

FAQ = [
 ('What is rental property cash flow?',
  'Cash flow is the money left each month after the rent you actually collect pays the operating costs and the mortgage payment. '
  'Rent collected is scheduled rent minus vacancy. Operating costs here are management, repairs and capex, property taxes, insurance, HOA dues, and anything else you add. '
  'The mortgage payment is principal and interest.'),
 ('What is the difference between NOI and cash flow?',
  'Net operating income (NOI) is rent collected minus operating costs, before any mortgage payment. Cash flow is NOI minus the mortgage principal and interest. '
  'This calculator shows both so you can see each step.'),
 ('How is the cap rate figured?',
  'Cap rate is annual NOI divided by the purchase price. It leaves the mortgage out, so it compares properties without regard to how each was financed. '
  'It only shows if you enter a purchase price.'),
 ('How is cash-on-cash return figured?',
  'Cash-on-cash return is annual cash flow divided by the cash you put in, such as the down payment, closing costs, and any up-front repairs. '
  'It only shows if you enter that amount. A negative cash flow gives a negative percentage.'),
 ('What goes in the mortgage field?',
  'Principal and interest only. If your monthly mortgage payment also includes taxes or insurance held in escrow, leave those out of this field and enter them in the tax and insurance fields, so they are not counted twice.'),
 ('What does this leave out?',
  'Income taxes and depreciation, loan closing costs, rent growth, appreciation, utilities you pay, and your own labor. It is a one-year snapshot from the numbers you enter, not a forecast.'),
]

def build(base='', robots='index, follow'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    src = 'qa' if base else 'qu'   # preview clicks are flagged as tests; live is utm_source=qu
    offer_href = f'{OFFER}?utm_source={src}&utm_campaign=lm-rental'
    title = 'Rental Property Cash Flow Calculator: Monthly and Annual Cash Flow'
    desc = ('Rental property cash flow calculator: enter rent, vacancy, mortgage, taxes, insurance, HOA, repairs and management '
            'to see monthly and annual cash flow and cash-on-cash return. Runs in your browser, no sign-up.')
    answer = ('This rental property cash flow calculator takes rent, vacancy, your mortgage payment, taxes, insurance, HOA, repairs and capex, '
              'and management, and shows monthly and annual cash flow. Add a purchase price for cap rate and the cash you put in for cash-on-cash return. '
              'It runs in your browser and asks for no sign-up.')
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in FAQ)
    h = head(title, desc, canon, robots)
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For landlords</p>
  <h1>Rental property cash flow calculator</h1>
  <div class="answer"><p>{esc(answer)}</p></div>
  <p class="verified">Your numbers stay in your browser. Last updated: December 6, 2026.</p>

  <section class="box" id="calc-box">
    <h2>Your rental's cash flow</h2>
    <form id="calc" novalidate>
      <div class="grid2">
        <div class="field"><label for="rent">Monthly rent ($)</label>
          <input type="number" id="rent" inputmode="decimal" min="0" step="any" placeholder="2000"></div>
        <div class="field"><label for="vac">Vacancy (% of rent)</label>
          <input type="number" id="vac" inputmode="decimal" min="0" max="100" step="any" placeholder="enter your own, e.g. 5"></div>
      </div>
      <div class="field"><label for="pi">Mortgage principal and interest ($ per month)</label>
        <input type="number" id="pi" inputmode="decimal" min="0" step="any" placeholder="1100" aria-describedby="pi-h">
        <p class="hint" id="pi-h">Principal and interest only. Leave out escrow for taxes and insurance, since those have their own fields. Leave blank if there is no mortgage.</p></div>
      <div class="grid2">
        <div class="field"><label for="tax">Property taxes ($ per year)</label>
          <input type="number" id="tax" inputmode="decimal" min="0" step="any" placeholder="2400"></div>
        <div class="field"><label for="ins">Insurance ($ per year)</label>
          <input type="number" id="ins" inputmode="decimal" min="0" step="any" placeholder="1200"></div>
      </div>
      <div class="grid2">
        <div class="field"><label for="hoa">HOA dues ($ per month)</label>
          <input type="number" id="hoa" inputmode="decimal" min="0" step="any" placeholder="0"></div>
        <div class="field"><label for="other">Other costs ($ per month)</label>
          <input type="number" id="other" inputmode="decimal" min="0" step="any" placeholder="0"></div>
      </div>
      <div class="grid2">
        <div class="field"><label for="rep">Repairs and capex (% of rent)</label>
          <input type="number" id="rep" inputmode="decimal" min="0" max="100" step="any" placeholder="enter your own, e.g. 8" aria-describedby="rep-h"></div>
        <div class="field"><label for="mgmt">Management (% of rent collected)</label>
          <input type="number" id="mgmt" inputmode="decimal" min="0" max="100" step="any" placeholder="0 if you self-manage"></div>
      </div>
      <p class="hint" id="rep-h">The example percentages only show the format. Use your own figures; allowances people use for vacancy, repairs and management vary a lot by property.</p>
      <div class="grid2">
        <div class="field"><label for="price">Purchase price ($, optional)</label>
          <input type="number" id="price" inputmode="decimal" min="0" step="any" placeholder="300000" aria-describedby="price-h">
          <p class="hint" id="price-h">Adds the cap rate.</p></div>
        <div class="field"><label for="cash">Cash invested ($, optional)</label>
          <input type="number" id="cash" inputmode="decimal" min="0" step="any" placeholder="75000" aria-describedby="cash-h">
          <p class="hint" id="cash-h">Down payment, closing costs, and up-front repairs. Adds cash-on-cash return.</p></div>
      </div>
      <p class="err" id="calc-err" role="alert" hidden></p>
      <button type="submit" class="btn" id="calc-btn">Show cash flow</button>
    </form>
    <div id="out" hidden role="status" aria-live="polite" tabindex="-1">
      <div class="result" id="sum"></div>
      <h3>Line by line</h3>
      <div class="tablewrap"><table class="data" id="lines"><thead><tr><th scope="col">Line</th><th class="r" scope="col">Per month</th><th class="r" scope="col">Per year</th></tr></thead><tbody></tbody></table></div>
      <p class="hint">Dollar amounts are rounded to the nearest dollar and percentages to one decimal place. Estimates from the numbers you entered.</p>
      <a class="linkbtn alt offer-cta" id="cta-result" href="{esc(offer_href)}">Planned: Schedule E books for small landlords (not built yet)</a>
    </div>
  </section>

  <h2>How this rental cash flow calculator works</h2>
  <ul class="tight">
    <li>Rent collected = monthly rent × (1 − vacancy %).</li>
    <li>Management = management % × rent collected. Repairs and capex = repairs % × monthly rent.</li>
    <li>Property taxes and insurance are entered per year and divided by 12 for the monthly column.</li>
    <li>Operating costs = management + repairs and capex + taxes + insurance + HOA + other.</li>
    <li>Net operating income (NOI) = rent collected − operating costs.</li>
    <li>Cash flow = NOI − mortgage principal and interest. The yearly column is the monthly figure × 12.</li>
    <li>Cap rate = yearly NOI ÷ purchase price. Cash-on-cash return = yearly cash flow ÷ cash invested.</li>
  </ul>
  <p>Worked example: $2,000 rent, 5% vacancy, 8% repairs and capex, 10% management, $2,400 taxes and $1,200 insurance per year, $100 HOA, and a $1,100 mortgage payment. Rent collected is $1,900. Management is $190, repairs are $160, taxes $200, insurance $100, and HOA $100, so operating costs are $750 and NOI is $1,150. Cash flow is $1,150 − $1,100 = $50 per month, or $600 per year. These numbers only show the arithmetic.</p>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <section class="box">
    <h2>Tracking the rental's real numbers?</h2>
    <p>This calculator works from the figures you type in. Schedule E books for small landlords is planned as bookkeeping that works from your bank statements. It is not built yet, the page is an interest list, nothing is charged, and we won't ask for payment details.</p>
    <a class="linkbtn offer-cta" id="cta-bottom" href="{esc(offer_href)}">See the plan and join the list</a>
  </section>
'''
    h += footer(NOT_TAX + ' This calculator is general information and education only, not tax, legal, accounting, or financial advice. '
                'It shows arithmetic on the numbers you enter and does not predict results.', None, None, tracking=False)
    h = h.replace('  </footer>\n', '''    <p>Quiet Utilities. No cookies are set by this page. When you load it or press a button, we record the page, the button, and where you came from (the referring site's name and any utm tags), without your IP address or browser details. Your browser keeps one small flag saying it has visited this page, and nothing else, so we can count unique visits. Anything you type into the calculator stays in your browser.</p>
  </footer>\n''')
    js = r'''
QU.track('page_view', null, QU.first);
function money(n) { var r = Math.round(n); if (r === 0) r = 0; return (r < 0 ? '-' : '') + '$' + Math.abs(r).toLocaleString('en-US'); }
function pct(n) { return (Math.round(n * 10) / 10).toFixed(1) + '%'; }
function cashflow(i) {
  var coll = i.rent * (1 - i.vac / 100), mg = coll * i.mgmt / 100, rp = i.rent * i.rep / 100,
      tx = i.tax / 12, ins = i.ins / 12;
  var opex = mg + rp + tx + ins + i.hoa + i.other, noi = coll - opex, cf = noi - i.pi;
  var o = { collected: coll, vacLoss: i.rent - coll, mgmt: mg, repairs: rp, tax: tx, ins: ins, hoa: i.hoa, other: i.other,
            opex: opex, noi: noi, pi: i.pi, cf: cf, cfYear: cf * 12, noiYear: noi * 12, cap: null, coc: null };
  if (i.price > 0) o.cap = noi * 12 / i.price * 100;
  if (i.cash > 0) o.coc = cf * 12 / i.cash * 100;
  return o;
}
window.__cashflow = cashflow;
var calc = document.getElementById('calc'), cerr = document.getElementById('calc-err'), out = document.getElementById('out');
function num(id) { var v = document.getElementById(id).value.trim(); return v === '' ? 0 : Number(v); }
var IDS = ['rent', 'vac', 'pi', 'tax', 'ins', 'hoa', 'other', 'rep', 'mgmt', 'price', 'cash'];
var LABEL = { rent: 'Monthly rent', vac: 'Vacancy', pi: 'Mortgage principal and interest', tax: 'Property taxes', ins: 'Insurance', hoa: 'HOA dues',
              other: 'Other costs', rep: 'Repairs and capex', mgmt: 'Management', price: 'Purchase price', cash: 'Cash invested' };
var PCT = { vac: 1, rep: 1, mgmt: 1 };
calc.addEventListener('submit', function (ev) {
  ev.preventDefault();
  cerr.hidden = true;
  IDS.forEach(function (id) { document.getElementById(id).removeAttribute('aria-invalid'); });
  var msg = null, bad = null, i = {};
  IDS.forEach(function (id) { i[id] = num(id); });
  for (var k = 0; k < IDS.length && !msg; k++) {
    var id = IDS[k], v = i[id];
    if (isNaN(v) || !isFinite(v)) { msg = LABEL[id] + ' must be a number.'; bad = id; }
    else if (v < 0) { msg = LABEL[id] + ' can\u2019t be negative.'; bad = id; }
    else if (PCT[id] && v > 100) { msg = LABEL[id] + ' can\u2019t be more than 100%.'; bad = id; }
  }
  if (!msg && !(i.rent > 0)) { msg = 'Enter the monthly rent as a number above zero.'; bad = 'rent'; }
  if (msg) {
    out.hidden = true; cerr.textContent = msg; cerr.hidden = false;
    var el = document.getElementById(bad); el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', 'calc-err'); el.focus(); return;
  }
  var r = cashflow(i), sum = document.getElementById('sum'); sum.innerHTML = '';
  function line(t, big) { var p = document.createElement('p'); if (big) p.className = 'big'; p.textContent = t; sum.appendChild(p); }
  line('Cash flow: ' + money(r.cf) + ' per month, ' + money(r.cfYear) + ' per year', true);
  line('Net operating income: ' + money(r.noi) + ' per month, ' + money(r.noiYear) + ' per year.');
  if (r.coc !== null) line('Cash-on-cash return: ' + pct(r.coc) + ' (yearly cash flow ' + money(r.cfYear) + ' on ' + money(i.cash) + ' invested).');
  else line('Add the cash you invested to see cash-on-cash return.');
  if (r.cap !== null) line('Cap rate: ' + pct(r.cap) + ' (yearly NOI on a ' + money(i.price) + ' purchase price).');
  else line('Add a purchase price to see the cap rate.');
  if (r.cf < 0) line('This is negative: rent collected does not cover the operating costs and mortgage you entered.');
  var rows = [
    ['Scheduled rent', i.rent], ['Vacancy', -r.vacLoss], ['Rent collected', r.collected], ['Management', -r.mgmt], ['Repairs and capex', -r.repairs],
    ['Property taxes', -r.tax], ['Insurance', -r.ins], ['HOA dues', -r.hoa], ['Other costs', -r.other], ['Operating costs (total)', -r.opex],
    ['Net operating income (NOI)', r.noi], ['Mortgage principal and interest', -r.pi], ['Cash flow', r.cf]
  ];
  var strong = { 'Rent collected': 1, 'Operating costs (total)': 1, 'Net operating income (NOI)': 1, 'Cash flow': 1 };
  var tb = document.querySelector('#lines tbody'); tb.innerHTML = '';
  rows.forEach(function (x) {
    var tr = document.createElement('tr'); if (x[0] === 'Cash flow') tr.className = 'cur';
    [x[0], money(x[1]), money(x[1] * 12)].forEach(function (t, c) {
      var td = document.createElement('td'); td.textContent = t; if (c) td.className = 'r';
      if (strong[x[0]] && c === 0) td.style.fontWeight = '700';
      tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
  out.hidden = false; out.focus();
});
document.querySelectorAll('.offer-cta').forEach(function (c) {
  c.addEventListener('click', function () { QU.track('intent_click', 'offer'); });
});
'''
    h += '<script>' + js_base(SLUG, PFX) + js + '</script>\n</body>\n</html>\n'
    lint(h, 'lm1', banned=True)
    return {path: h}, path

if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow')
