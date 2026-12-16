"""L-E1: Schedule E rental income and expense spreadsheet (real .xlsx, email gate)."""
from lib import *

SLUG = 'rental-property-spreadsheet'
PFX = 'le1_'
XLSX = 'schedule-e-rental-expense-tracker-2026.xlsx'
I1040SE = 'https://www.irs.gov/instructions/i1040se'
F1040SE = 'https://www.irs.gov/pub/irs-pdf/f1040se.pdf'
P527 = 'https://www.irs.gov/publications/p527'
F4562I = 'https://www.irs.gov/instructions/i4562'
ANSWER = ("This is a plain .xlsx workbook that tracks rental income and expenses by property and by Schedule E line "
          "(3 and 5 through 19) for tax year 2026. Add one row per payment, pick the property and the line from dropdowns, and the summary "
          "adds up each line. It is education only, not tax or financial advice.")

LINES = [
 ('3', 'Rents received', 'Rent you received for each property, including income from renting a room or other space. If a tenant gives you services or property instead of money, the instructions say to report its fair market value.'),
 ('5', 'Advertising', 'What you paid to advertise the rental.'),
 ('6', 'Auto and travel', 'The instructions give 72.5 cents a mile for Jan 1 to Jun 30, 2026 and 76 cents a mile for Jul 1 to Dec 31, 2026 if you use the standard mileage rate. Parking fees and tolls go here. Auto lease payments go on line 19 and depreciation on line 18 if you deduct actual expenses.'),
 ('7', 'Cleaning and maintenance', 'As named on the form.'),
 ('8', 'Commissions', 'As named on the form.'),
 ('9', 'Insurance', 'As named on the form.'),
 ('10', 'Legal and other professional fees', 'Fees for tax advice and tax form preparation for the rental. The instructions say legal fees to defend or protect title, recover property, or develop or improve property are capitalized instead.'),
 ('11', 'Management fees', 'As named on the form.'),
 ('12', 'Mortgage interest paid to banks, etc.', 'Interest you paid for the year to banks or other financial institutions on a mortgage for the rental. A Form 1098 is sent when you paid $600 or more.'),
 ('13a', 'Interest: vehicle loan', 'New on the 2026 form: interest on a loan for a vehicle used in the rental (business-use part only).'),
 ('13b', 'Interest: other', 'Other rental-related interest, such as mortgage interest not paid to banks. Credit card interest can count if the purchase was for maintaining or repairing the property, not an improvement.'),
 ('14', 'Repairs', 'Repairs and maintenance that keep property in ordinarily efficient operating condition, like fixing a broken lock or painting a room. Improvements, like replacing an entire HVAC system, generally must be capitalized and depreciated.'),
 ('15', 'Supplies', 'As named on the form.'),
 ('16', 'Taxes', 'As named on the form.'),
 ('17', 'Utilities', 'As named on the form. The instructions cover ordinary and necessary phone calls for the rental.'),
 ('18', 'Depreciation expense or depletion', 'Depreciation recovers the cost of the building and other depreciable property over its life. Land is not depreciable. The Form 4562 instructions explain how to figure it.'),
 ('19', 'Other (list)', 'Ordinary and necessary expenses not listed on lines 5 through 18. The form asks you to list them, so describe each one in the Note column.'),
]

FAQ = [
 ('What is Part I of Schedule E?',
  f'Part I of Schedule E (Form 1040) is where you report rental real estate and royalty income and expenses, one column per property. Rents go on line 3 and expenses on lines 5 through 19, with total expenses on line 20. See the <a href="{I1040SE}">IRS instructions for Schedule E</a>.'),
 ('Which Schedule E lines does this spreadsheet cover?',
  f'It covers rents received (line 3) and the expense lines 5 through 19, including the new 13a and 13b interest split on the 2026 form. Line names come from the <a href="{F1040SE}">2026 Schedule E form</a>. It does not cover royalties, partnerships, or other parts of the form.'),
 ('Are repairs and improvements handled the same way?',
  f'No. The instructions treat repairs and maintenance as expenses on line 14, while improvements generally must be capitalized and depreciated. The workbook has a separate choice for capital improvements so they stay out of lines 5 through 19. <a href="{P527}">IRS Publication 527</a> has the examples.'),
 ('Where does depreciation go?',
  f'Depreciation goes on line 18. It is not a payment, so work it out separately, using the <a href="{F4562I}">Form 4562 instructions</a> and <a href="{P527}">Publication 527</a>, then enter the yearly amount for each property.'),
 ('Is this Schedule E software? Does it file my taxes?',
  'No. It is a spreadsheet for keeping records in the same order as the form. It does not prepare or file a return, check your numbers against the rules, or give tax advice. Your tax professional or your tax software makes the filing decisions.'),
]

def build(base='', robots='index, follow', depr_path=None, books_path='/landlord-books/', guide_path=None):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    if depr_path is None:
        depr_path = f'{base}/rental-property-depreciation-calculator/'
    if guide_path is None:
        guide_path = f'{base}/schedule-e-expense-categories/'
    xlsx_href = f'{path}{XLSX}'
    title = 'Rental Property Spreadsheet for Schedule E (2026)'
    desc = ('A plain .xlsx rental property income and expense spreadsheet in Schedule E line order for tax year 2026, '
            'with per-property totals and a one-page summary. Education only, not tax or financial advice.')
    rows = ''.join(
        f'<tr><td>Line {n}: {esc(name)}</td><td data-label="What to record">{esc(note)}</td></tr>'
        for n, name, note in LINES)
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{a}</p>' for q, a in FAQ)
    depr = (f'<li>Depreciation: the yearly amount goes in on line 18. To see the 27.5-year schedule for a rental building, try the '
            f'<a href="{depr_path}" id="deprlink">depreciation schedule calculator</a>.</li>') if depr_path else ''
    if guide_path:
        depr += f'<li>Not sure which line an expense belongs on, or whether it is a repair or an improvement? See the <a href="{guide_path}">Schedule E expense categories guide</a>.</li>'
    remove_href = f'{path}remove/'
    fold = ("    .wrap.wide { padding-top:.25rem; }\n    .eyebrow { margin-bottom:.35rem; }\n    h1 { margin-bottom:.4rem; }\n    .answer { margin: .25rem 0 .2rem; padding:.55rem .8rem; }\n    .verified { margin: .1rem 0 .2rem; }\n    #get { margin-top: .15rem; padding: .4rem .8rem .5rem; }\n    #get h2 { margin: 0 0 .15rem; font-size:1.15rem; }\n    #get > p { margin: 0 0 .3rem; }\n    #get label { margin-bottom: .15rem; }\n    #get input[type=\"email\"] { margin-bottom: .2rem; min-height:2.75rem; }\n    #get .btn { min-height:2.75rem; padding:.5rem 1rem; }\n")
    h = head(title, desc, canon, robots, extra_head="<style>\n" + fold + "</style>\n")
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For landlords with 1 to 10 rental properties</p>
  <h1>Rental property income and expense spreadsheet for Schedule E</h1>
  <p class="verified">Last verified: {VERIFIED}, against the IRS 2026 Schedule E form and instructions. The spreadsheet covers tax year 2026.</p>

  <section class="box" id="get">
    <h2>Get the spreadsheet</h2>
    <p>It's free. Enter your email, and the download button appears right here. We don't email you the file.</p>
    <form id="capture" novalidate>
      <label for="email">Your email address</label>
      <input type="email" id="email" name="email" autocomplete="email" inputmode="email" required aria-describedby="priv">
      <div class="hp" aria-hidden="true"><label for="website">Leave this empty</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
      <p class="err" id="err" role="alert" hidden></p>
      <button type="submit" class="btn" id="submit">Get the spreadsheet</button>
      <p class="small" id="priv">We use your email only to tell you about updates to this spreadsheet and when the planned landlord bookkeeping tool is ready. We don't sell or share it, and we won't add you to other lists. You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(ORIGIN + remove_href)}</a>.</p>
    </form>
    <div id="done" hidden role="status" tabindex="-1">
      <p><strong>Here's your spreadsheet.</strong></p>
      <a class="linkbtn" id="dl" href="{esc(xlsx_href)}" download>Download the spreadsheet (.xlsx, about 31 KB)</a>
      <p class="hint">Everything stays on your computer.</p>
      <p>You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(ORIGIN + remove_href)}</a>.</p>
      <div class="result" id="upsell">
        <p><strong>Want this done for you?</strong></p>
        <p>Books for landlords is not built yet. It's planned as $49 for the 2026 tax year: import bank statements, tag each line to a property and a Schedule E line, and check the report ties out. Nothing is charged, and we won't ask for payment details.</p>
        <a class="linkbtn alt" id="upsell-link" data-tier="thanks" href="{esc(books_path)}">See the plan and join the list</a>
      </div>
    </div>
  </section>

  <div class="answer"><p>{esc(ANSWER)}</p></div>

  <h2>What's in the workbook</h2>
  <ul class="tight">
    <li><strong>Properties</strong>: names for up to 10 properties.</li>
    <li><strong>Transactions</strong>: one row per payment or rent received, with dropdowns for the property and the Schedule E line. The totals cover up to 1,999 transaction rows.</li>
    <li><strong>Property totals</strong>: every line added up for each property, plus a check for rows missing a property or a line.</li>
    <li><strong>Schedule E summary</strong>: one property, or all of them, in Schedule E line order on one printable page.</li>
    {depr}
  </ul>
  <p>The workbook records what came in and went out. To see what a property leaves you each month after vacancy, the mortgage principal and interest, and operating costs, use the <a href="/rental-property-cash-flow-calculator/?utm_source=qu&amp;utm_medium=internal&amp;utm_campaign=lm_cashflow_body">rental property cash flow calculator</a>.</p>
  <p>One .xlsx file, no macros. Tested in LibreOffice and Microsoft's Excel Online viewer. It has no connection to your bank. It does not send your data anywhere.</p>

  <h2>How the lines match the form</h2>
  <p class="asof">Line names are from the <a href="{F1040SE}">2026 Schedule E (Form 1040)</a>. The notes paraphrase the <a href="{I1040SE}">IRS instructions</a>, last verified {VERIFIED}. Check the current IRS pages before you file.</p>
  <div class="tablewrap"><table class="stack"><thead><tr><th>Line and name on the form</th><th>What to record</th></tr></thead><tbody>{rows}</tbody></table></div>

  <h2>Repairs, improvements, and what this can't tell you</h2>
  <p>The spreadsheet records what you tell it. It can't tell you whether something is a repair or an improvement, how much you can deduct, or whether a loss is limited. Those depend on your facts. The IRS explains the repair and improvement difference in the <a href="{I1040SE}">Schedule E instructions</a> and <a href="{P527}">Publication 527</a>. A tax professional can answer them for your situation.</p>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <h2>Sources</h2>
  <ul class="tight src">
    <li><a href="{F1040SE}">Schedule E (Form 1040) 2026, IRS</a></li>
    <li><a href="{I1040SE}">Instructions for Schedule E (Form 1040), IRS</a></li>
    <li><a href="{P527}">Publication 527, Residential Rental Property, IRS</a></li>
    <li><a href="{F4562I}">Instructions for Form 4562, IRS</a></li>
  </ul>
  <p class="verified">Last verified: {VERIFIED}.</p>

  <section class="box">
    <h2>Not interested in a spreadsheet?</h2>
    <p>Books for landlords is not built yet. It's planned as $49 for the 2026 tax year. Nothing is charged, and we won't ask for payment details.</p>
    <a class="linkbtn alt" id="page-link" data-tier="page" href="{esc(books_path)}">See the plan and join the list</a>
  </section>
'''
    h += footer(LEGAL_LANDLORD + ' Microsoft and Excel are trademarks of Microsoft, and LibreOffice is a trademark of The Document Foundation; neither is affiliated with this page.',
                remove_href, ORIGIN + remove_href)
    h += '<script>' + js_base(SLUG, PFX) + f'''
QU.track('page_view', null, QU.first);
var done = document.getElementById('done'), form = document.getElementById('capture');
window.QU_onSaved = function () {{
  form.hidden = true; done.hidden = false; done.focus();
}};
document.getElementById('dl').addEventListener('click', function () {{ QU.track('tool_use'); }});
['upsell-link', 'page-link'].forEach(function (id) {{
  var a = document.getElementById(id);
  a.setAttribute('href', QU.hop(a.getAttribute('href'), 'le1'));
  a.addEventListener('click', function () {{ QU.track('intent_click', a.getAttribute('data-tier')); }});
}});
''' + JS_CAPTURE + '</script>\n</body>\n</html>\n'
    lint(h, 'le1', banned=False)
    rm = remove_page(SLUG, 'Rental property spreadsheet', path, 'noindex, nofollow' if 'noindex' in robots else 'noindex, follow',
                     lead='If you gave your email on the rental property spreadsheet page, you can remove it here.')
    lint(rm, 'le1 remove', banned=True)
    return {path: h, f'{path}remove/': rm}, path

if __name__ == '__main__':
    pages, _ = build('/preview-test', 'noindex, nofollow')
    import re
    print(len(ANSWER.split()), 'answer words')
