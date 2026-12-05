"""L-E4: one Schedule E expense-categories guide (lines 5-19), IRS-sourced."""
from lib import *
import le1
SLUG = 'schedule-e-expense-categories'
PFX = 'le4_'
I1040SE, F1040SE, P527, F4562I = le1.I1040SE, le1.F1040SE, le1.P527, le1.F4562I
ANSWER = ("Schedule E (Form 1040) Part I lists rental expenses on lines 5 through 19: advertising, auto and travel, cleaning and maintenance, "
          "commissions, insurance, legal and professional fees, management fees, interest, repairs, supplies, taxes, utilities, depreciation, and other. "
          "Repairs are deducted when paid, while improvements are generally depreciated. Education only, not tax or financial advice.")
FAQ = [
 ('Which Schedule E lines are for expenses?',
  f'Lines 5 through 19 list the expense categories, and line 20 is the total. Rents go on line 3. The 2026 form splits interest into line 12 (mortgage interest paid to banks, etc.) and line 13 (13a vehicle loan, 13b other). See the <a href="{F1040SE}">2026 Schedule E</a>.'),
 ('What is the difference between a repair and an improvement?',
  f'The IRS instructions say repairs and maintenance keep property in ordinarily efficient operating condition, such as fixing a broken lock or painting a room. Improvements better or restore the property or adapt it to a new use, such as adding substantial insulation or replacing an entire HVAC system, and generally must be capitalized and depreciated. See line 14 in the <a href="{I1040SE}">instructions</a> and <a href="{P527}">Publication 527</a>.'),
 ('Where do I list expenses that do not fit lines 5 through 18?',
  f'On line 19, Other (list). The instructions say to enter any ordinary and necessary expenses not listed on lines 5 through 18 there. Keep a short description of each item so you can list it. See <a href="{I1040SE}">the instructions for line 19</a>.'),
 ('Can I deduct my own labor?',
  f'No. The general instructions for lines 5 through 21 say you cannot deduct the value of your own labor or amounts paid for capital investments or capital improvements. See the <a href="{I1040SE}">Schedule E instructions</a>.'),
 ('Is land depreciated?',
  f'No. The instructions for line 18 say land is not depreciable, and they cover separating the cost of land and buildings. The yearly amount goes on line 18, figured with the <a href="{F4562I}">Form 4562 instructions</a> and <a href="{P527}">Publication 527</a>.'),
]

def build(base='', robots='index, follow', template_path='/rental-property-spreadsheet/', depr_path=None, books_path='/landlord-books/'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    title = 'Schedule E Expense Categories: Lines 5 Through 19 Explained (2026)'
    desc = ('Each rental expense line on Schedule E (Form 1040), lines 5 through 19, in plain words with IRS sources, plus repairs vs improvements. '
            'Education only, not tax or financial advice.')
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{a}</p>' for q, a in FAQ)
    detail = ''
    thin = {'5', '7', '8', '9', '11', '15', '16'}
    for n, name, note in le1.LINES[1:]:
        if n in thin: continue
        detail += f'<h3 id="line-{n}">Line {n}: {esc(name)}</h3><p>{esc(note)}</p>'
    simple = ', '.join(f'line {n} ({name.lower()})' for n, name, _ in le1.LINES if n in thin)
    h = head(title, desc, canon, robots)
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For landlords</p>
  <h1>Schedule E expense categories, line by line (2026)</h1>
  <div class="answer"><p>{esc(ANSWER)}</p></div>
  <p class="verified">Last verified: {VERIFIED}, against the IRS 2026 Schedule E form and instructions.</p>
  <p class="cta-early"><a class="linkbtn alt" id="cta-top" href="{esc(books_path)}">See the plan and join the list</a></p>

  <h2>The general rule</h2>
  <p>The instructions say you can deduct all ordinary and necessary expenses of the rental, such as taxes, interest, repairs, insurance, management fees, agents' commissions, and depreciation. They also say you cannot deduct the value of your own labor or amounts paid for capital investments or capital improvements (<a href="{I1040SE}">IRS instructions</a>). Enter each property's expenses in its own column.</p>
  <p>Several lines are what they say: {simple}.</p>

  <h2>Lines that need a closer look</h2>
  {detail}

  <h2>Repairs vs improvements</h2>
  <p>This is the line people trip on. In the IRS's words, repairs and maintenance keep property in an ordinarily efficient operating condition (fixing a broken lock, painting a room). Improvements better or restore your property or adapt it to a new use (adding substantial insulation, replacing an entire HVAC system), and must generally be capitalized and depreciated rather than deducted in full that year. The IRS publishes more examples in <a href="{P527}">Publication 527</a>. When it is unclear, a tax professional can tell you which way yours falls.</p>

  <section class="box">
    <h2>Keep these lines in a spreadsheet</h2>
    <p>The rental property spreadsheet puts each of these lines in a dropdown, adds them up by property, and prints a one-page summary in Schedule E order.</p>
    <a class="linkbtn" id="template-link" href="{esc(template_path)}">Get the rental spreadsheet</a>
  </section>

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
    <h2>Want the books done for you?</h2>
    <p>Books for landlords is not built yet. It's planned as $49 for the 2026 tax year: import bank statements, tag each line to a property and a Schedule E line, and check the report ties out. Nothing is charged, and we won't ask for payment details.</p>
    <a class="linkbtn alt" id="cta" href="{esc(books_path)}">See the plan and join the list</a>
  </section>
'''
    h += footer(LEGAL_LANDLORD, None, None)
    h += '<script>' + js_base(SLUG, PFX) + f'''
QU.track('page_view', null, QU.first);
var tl = document.getElementById('template-link'); tl.setAttribute('href', QU.hop(tl.getAttribute('href'), 'le4'));
tl.addEventListener('click', function () {{ QU.track('template_click'); }});
document.querySelectorAll('#cta, #cta-top').forEach(function (c) {{
  c.setAttribute('href', QU.hop(c.getAttribute('href'), 'le4'));
  c.addEventListener('click', function () {{ QU.track('intent_click'); }});
}});
</script>
</body>
</html>
'''
    lint(h, 'le4', banned=False)
    return {path: h}, path
if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow'); print(len(ANSWER.split()), 'answer words')
