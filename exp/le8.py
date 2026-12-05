"""L-E8: 27.5-year straight-line (mid-month) rental depreciation schedule calculator."""
from lib import *
import json

SLUG = 'rental-property-depreciation-calculator'
PFX = 'le8_'
P946 = 'https://www.irs.gov/publications/p946'
P527 = 'https://www.irs.gov/publications/p527'
I1040SE = 'https://www.irs.gov/instructions/i1040se'
F4562I = 'https://www.irs.gov/instructions/i4562'
ANSWER = ("Residential rental buildings are generally depreciated straight line over 27.5 years, using the IRS mid-month table. "
          "Enter the building's cost basis, the land value, and the month and year it was placed in service, and this calculator "
          "shows each year's percentage and deduction. Education only, not tax or financial advice.")

def table_a6():
    """IRS Publication 946 (2025) Table A-6, residential rental property, mid-month, 27.5-year straight line.
    Returns {month: [29 yearly percentages]}."""
    y1 = [3.485, 3.182, 2.879, 2.576, 2.273, 1.970, 1.667, 1.364, 1.061, 0.758, 0.455, 0.152]
    t = {}
    for m in range(1, 13):
        col = [y1[m - 1]] + [3.636] * 8  # years 1, 2-9
        for yr in range(10, 28):         # years 10-27 alternate by month group, per the table
            first_half = m <= 6
            even = (yr % 2 == 0)         # year 10 even
            if first_half: col.append(3.637 if even else 3.636)
            else:          col.append(3.636 if even else 3.637)
        # year 28 and 29
        y28 = {1: 1.97, 2: 2.273, 3: 2.576, 4: 2.879, 5: 3.182, 6: 3.485}.get(m, 3.636)
        y29 = {7: 0.152, 8: 0.455, 9: 0.758, 10: 1.061, 11: 1.364, 12: 1.667}.get(m, 0)
        col += [y28, y29]
        t[m] = col
    return t

T = table_a6()
for m, col in T.items():
    assert len(col) == 29 and abs(sum(col) - 100) < 0.011, (m, sum(col))

FAQ = [
 ('What is the 27.5-year rule?',
  f'For residential rental property, the IRS general depreciation system recovers the cost over 27.5 years using the straight line method and a mid-month convention. The percentages come from the tables in <a href="{P946}">Publication 946</a> and <a href="{P527}">Publication 527</a>.'),
 ('Why is the first year smaller?',
  'Under the mid-month convention, property is treated as placed in service in the middle of the month. The first year gets a part-year percentage that depends on the month. The last year gets the remainder.'),
 ('Is land depreciated?',
  f'No. The <a href="{I1040SE}">Schedule E instructions</a> say land is not depreciable, so only the building part of the cost is the starting point. If you are not sure how to split the cost between land and building, the same instructions have a section on separating the two.'),
 ('Does this work for my property?',
  'Only if it is residential rental property you placed in service as one asset. Commercial property, separate improvements, bonus depreciation, cost segregation, and property used partly for yourself need different math. A tax professional can tell you what applies.'),
]

def build(base='', robots='index, follow', template_path='/rental-property-spreadsheet/', books_note=True):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    title = 'Rental Property Depreciation Calculator: 27.5-Year Schedule (2026)'
    desc = ("Straight-line, 27.5-year mid-month depreciation schedule for a residential rental building, with land value left out. "
            "Uses the IRS Publication 946 table. Education only, not tax or financial advice.")
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{a}</p>' for q, a in FAQ)
    remove_href = f'{path}remove/'
    months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    mopts = ''.join(f'<option value="{i+1}">{m}</option>' for i, m in enumerate(months))
    h = head(title, desc, canon, robots)
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For landlords</p>
  <h1>Rental property depreciation calculator (27.5-year straight line)</h1>
  <div class="answer"><p>{esc(ANSWER)}</p></div>
  <p class="verified">Last verified: {VERIFIED}, against IRS Publication 946 (2025) Table A-6 and Publication 527 (2025) Table 2-2d.</p>
  <p class="cta-early"><button type="button" class="btn intent" id="intent-top" data-tier="49">Join the list — $49 for the 2026 tax year</button></p>

  <section class="box" id="calc-box">
    <h2>Your depreciation schedule</h2>
    <form id="calc" novalidate>
      <div class="field"><label for="basis">Cost basis of the property ($)</label>
        <input type="number" id="basis" inputmode="decimal" min="0" step="any" value="" placeholder="185000" aria-describedby="basis-h">
        <p class="hint" id="basis-h">Generally what you paid plus certain costs of buying it. Check Publication 527 for what counts.</p></div>
      <div class="field"><label for="land">Value of the land ($)</label>
        <input type="number" id="land" inputmode="decimal" min="0" step="any" value="" placeholder="25000" aria-describedby="land-h">
        <p class="hint" id="land-h">Land is not depreciable, so it's left out.</p></div>
      <div class="grid2">
        <div class="field"><label for="month">Month placed in service</label><select id="month" aria-describedby="pis-h">{mopts}</select></div>
        <div class="field"><label for="year">Year placed in service</label><input type="number" id="year" inputmode="numeric" min="1987" max="2100" step="1" value="2026"></div>
      </div>
      <p class="hint" id="pis-h">"Placed in service" means ready and available to rent, not the closing date.</p>
      <div class="field"><label for="share">Share of the property that is rental (%)</label>
        <input type="number" id="share" inputmode="decimal" min="0" max="100" step="any" value="100">
        <p class="hint">Use 100 if the whole building is rented. If you rent only part, see Publication 527.</p></div>
      <p class="err" id="calc-err" role="alert" hidden></p>
      <button type="submit" class="btn" id="calc-btn">Show the schedule</button>
    </form>
    <div id="out" hidden role="status" aria-live="polite" tabindex="-1">
      <div class="result" id="sum"></div>
      <h3>Year by year</h3>
      <div class="tablewrap scroll"><table class="data" id="sched"><thead><tr><th scope="col">Year</th><th scope="col">Tax year</th><th class="r" scope="col">Rate</th><th class="r" scope="col">Deduction</th><th class="r" scope="col">Total so far</th></tr></thead><tbody></tbody></table></div>
      <p class="hint">The bold row is tax year 2026. Each year's deduction is rounded to the nearest dollar. The IRS percentages are rounded to three decimals, so the total can differ from the basis by a few dollars.</p>
    </div>
  </section>

  <h2>The formula</h2>
  <p>Depreciable basis = (cost basis − land value) × rental share. Deduction for a year = depreciable basis × the percentage for that year in the IRS table, using the row for the month the property was placed in service (<a href="{P946}">Publication 946, Table A-6</a>; the first six years also appear as Table 2-2d in <a href="{P527}">Publication 527</a>).</p>
  <p>Check: Publication 527's example uses a $160,000 building placed in service in February. Year 1 is 3.182%, so $160,000 × 3.182% = $5,091. Enter $185,000 basis and $25,000 land, pick February, and this calculator shows $5,091.</p>

  <h2>What this doesn't cover</h2>
  <ul class="tight">
    <li>Commercial property, which uses a 39-year life and its own table.</li>
    <li>Improvements and other assets placed in service on different dates. Each one is figured separately.</li>
    <li>Bonus depreciation, cost segregation, the alternative depreciation system, and property used partly for yourself.</li>
    <li>What to enter on Schedule E line 18 or Form 4562. See the <a href="{F4562I}">Form 4562 instructions</a> and the <a href="{I1040SE}">Schedule E instructions</a>.</li>
    <li>Selling the property. Publication 527 says to reduce basis by the depreciation you could have deducted, even if you didn't claim it. A tax professional can explain what that means for you.</li>
  </ul>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <h2>Keep the rest of your records</h2>
  <p>Depreciation is one line of Schedule E. The rest are in the income and expense spreadsheet.</p>
  <a class="linkbtn alt" id="template-link" href="{esc(template_path)}">Get the rental spreadsheet</a>

  <section class="price" id="interest">
    <h2>Want the rest done for you?</h2>
    <p>Books for landlords is planned as $49 for the 2026 tax year, for up to 10 units. It isn't available yet, and nothing is charged.</p>
    <button type="button" class="btn intent" id="intent" data-tier="49">Join the list — $49 for the 2026 tax year</button>
    <p class="disc">Not tax advice. Check with your tax pro.</p>
    <form id="capture" hidden novalidate>
      <p class="notyet"><strong>Not built yet.</strong> Leave your email and we'll write to you when it's ready. Nothing is charged, and we won't ask for payment details.</p>
      <label for="email">Your email address</label>
      <input type="email" id="email" name="email" autocomplete="email" inputmode="email" required aria-describedby="priv">
      <div class="hp" aria-hidden="true"><label for="website">Leave this empty</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
      <p class="err" id="err" role="alert" hidden></p>
      <button type="submit" class="btn" id="submit">Email me when it's ready</button>
      <p class="small" id="priv">We use your email only to tell you when this is ready. We don't sell or share it, and we won't add you to other lists. You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(ORIGIN + remove_href)}</a>.</p>
    </form>
    <div id="done" hidden role="status" tabindex="-1">
      <p><strong>You're on the list.</strong></p>
      <p>This isn't built yet. We'll email you when it's ready. Nothing was charged, and we didn't ask for payment details.</p>
      <p>You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(ORIGIN + remove_href)}</a>.</p>
    </div>
  </section>

  <h2>Sources</h2>
  <ul class="tight src">
    <li><a href="{P946}">Publication 946, How To Depreciate Property (2025), Table A-6, IRS</a></li>
    <li><a href="{P527}">Publication 527, Residential Rental Property (2025), IRS</a></li>
    <li><a href="{I1040SE}">Instructions for Schedule E (Form 1040), IRS</a></li>
    <li><a href="{F4562I}">Instructions for Form 4562, IRS</a></li>
  </ul>
  <p class="verified">Last verified: {VERIFIED}.</p>
'''
    h += footer(LEGAL_LANDLORD + ' Education only. This is an estimate of a published table, not advice about what you should claim.',
                remove_href, ORIGIN + remove_href)
    tbl = json.dumps({str(m): col for m, col in T.items()})
    h += '<script>' + js_base(SLUG, PFX) + f'''
QU.track('page_view', null, QU.first);
window.QU_TIER = '49';
var A6 = {tbl};
function money(n) {{ return '$' + Math.round(n).toLocaleString('en-US'); }}
function num(id) {{ var v = document.getElementById(id).value; return v === '' ? NaN : Number(v); }}
function schedule(basis, land, share, month, year) {{
  var dep = Math.max(0, (basis - land)) * (share / 100), col = A6[String(month)], rows = [], cum = 0;
  for (var i = 0; i < col.length; i++) {{
    if (col[i] <= 0) continue;
    var d = Math.round(dep * col[i] / 100); cum += d;
    rows.push({{ n: i + 1, taxYear: year + i, rate: col[i], dep: d, cum: cum }});
  }}
  return {{ depBasis: dep, rows: rows }};
}}
window.__schedule = schedule;
var calc = document.getElementById('calc'), cerr = document.getElementById('calc-err'), out = document.getElementById('out');
calc.addEventListener('submit', function (ev) {{
  ev.preventDefault();
  var basis = num('basis'), land = num('land'), share = num('share'), month = num('month'), year = num('year');
  if (isNaN(land)) land = 0;
  cerr.hidden = true;
  ['basis', 'land', 'year', 'share'].forEach(function (id) {{ document.getElementById(id).removeAttribute('aria-invalid'); }});
  var msg = null, bad = null;
  if (isNaN(basis) || basis <= 0) {{ msg = 'Enter the cost basis as a number above zero.'; bad = 'basis'; }}
  else if (land < 0) {{ msg = 'Land value can\\u2019t be negative.'; bad = 'land'; }}
  else if (land > basis) {{ msg = 'Land value can\\u2019t be more than the cost basis.'; bad = 'land'; }}
  else if (isNaN(year) || year < 1987 || year > 2100 || Math.floor(year) !== year) {{ msg = 'Enter a four-digit year from 1987 to 2100.'; bad = 'year'; }}
  else if (isNaN(share) || share <= 0 || share > 100) {{ msg = 'Rental share must be above 0 and no more than 100.'; bad = 'share'; }}
  if (msg) {{
    out.hidden = true; cerr.textContent = msg; cerr.hidden = false;
    var el = document.getElementById(bad); el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', 'calc-err'); el.focus(); return;
  }}
  var s = schedule(basis, land, share, month, year), r = s.rows, first = r[0], full = r[1];
  var tbody = document.querySelector('#sched tbody'); tbody.innerHTML = '';
  r.forEach(function (x) {{
    var tr = document.createElement('tr');
    if (x.taxYear === 2026) tr.className = 'cur';
    [x.n, x.taxYear, x.rate.toFixed(3) + '%', money(x.dep), money(x.cum)].forEach(function (v, i) {{
      var td = document.createElement('td'); td.textContent = v; if (i > 1) td.className = 'r'; tr.appendChild(td);
    }});
    tbody.appendChild(tr);
  }});
  var monthName = document.getElementById('month').options[document.getElementById('month').selectedIndex].text;
  document.getElementById('sum').innerHTML = '';
  function line(t, big) {{ var p = document.createElement('p'); if (big) p.className = 'big'; p.textContent = t; document.getElementById('sum').appendChild(p); }}
  line('Depreciable basis: ' + money(s.depBasis));
  line('Year 1 (' + year + '): ' + money(first.dep), true);
  line('Rate: ' + first.rate.toFixed(3) + '% for property placed in service in ' + monthName + '. Each full year after that is ' + full.rate.toFixed(3) + '%, or ' + money(full.dep) + '.');
  line('Education only, not tax or financial advice. This is a published-table estimate; it is not what you should claim.');
  out.hidden = false; out.focus();
  QU.track('tool_use', null, null, true);
}});
var tl = document.getElementById('template-link');
tl.setAttribute('href', QU.hop(tl.getAttribute('href'), 'le8'));
tl.addEventListener('click', function () {{ QU.track('template_click'); }});
var form = document.getElementById('capture'), done = document.getElementById('done'),
    intents = document.querySelectorAll('.intent');
function hideIntents() {{ intents.forEach(function (el) {{ el.hidden = true; }}); }}
intents.forEach(function (el) {{
  el.addEventListener('click', function () {{
    QU.track('intent_click', el.getAttribute('data-tier') || '49');
    hideIntents();
    form.hidden = false;
    form.scrollIntoView({{ block: 'nearest' }});
    document.getElementById('email').focus();
  }});
}});
window.QU_onSaved = function () {{ form.hidden = true; hideIntents(); done.hidden = false; done.focus(); }};
''' + JS_CAPTURE + '</script>\n</body>\n</html>\n'
    lint(h, 'le8', banned=True)
    rm = remove_page(SLUG, 'Rental property depreciation calculator', path, 'noindex, nofollow' if 'noindex' in robots else 'noindex, follow',
                     lead='If you gave your email on the rental property depreciation calculator page, you can remove it here.')
    lint(rm, 'le8 remove', banned=True)
    return {path: h, f'{path}remove/': rm}, path

if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow')
    print(len(ANSWER.split()), 'answer words')
