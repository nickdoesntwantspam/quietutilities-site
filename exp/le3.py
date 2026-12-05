"""L-E3: neutral comparison page. Facts come only from each vendor's own pages (linked, as of Dec 2026)."""
from lib import *
import le1
SLUG = 'landlord-software-comparison'
PFX = 'le3_'
I1040SE, P527 = le1.I1040SE, le1.P527
BL = 'https://www.baselane.com/pricing/'
ST = 'https://www.stessa.com/pricing/'
STH = 'https://support.stessa.com/en/articles/10406877-what-reports-are-included-in-my-stessa-subscription'
LS = 'https://www.landlordstudio.com/pricing'
ANSWER = ("Baselane, Stessa and Landlord Studio each list a $0 plan, and each lists a Schedule E report on a plan, though not always the $0 one. "
          "A spreadsheet costs nothing but means entering every transaction yourself. Facts below come from each vendor's own pricing page, as of Dec 2026.")
FAQ = [
 ('Do I need paid software to get a Schedule E report?',
  f'It depends on the tool. As of Dec 2026, Baselane\'s <a href="{BL}" rel="noopener">pricing page</a> lists the Schedule E report on its $0 Core plan, Stessa\'s <a href="{STH}" rel="noopener">help article</a> lists it on Manage and Pro (not Essentials), and Landlord Studio\'s <a href="{LS}" rel="noopener">pricing page</a> lists it on Pro and Pro Plus.'),
 ('Is a spreadsheet enough for a few rentals?',
  f'It can be, if every row has a date, amount, property, Schedule E line, and a note of where it came from. The <a href="{{template_path}}">rental property spreadsheet</a> sums each line by property. <a href="{P527}" rel="noopener">IRS Publication 527</a> covers what rental income and expenses include.'),
 ('Does the IRS say which software to use?',
  f'The <a href="{I1040SE}" rel="noopener">Schedule E instructions</a> describe what to report on each line, not which tool to keep your records in. Whatever you use, the totals should match your statements.'),
 ('Are these prices current?',
  'Plans and prices change. Each fact on this page comes from the vendor\'s own page linked above, as of Dec 2026. Check the linked page before you decide.'),
 ('Is this page affiliated with any of these companies?',
  'No. We have no relationship with them and this page has no affiliate links. We are planning our own tool, described at the bottom of the page.'),
]

def build(base='', robots='index, follow', template_path='/rental-property-spreadsheet/', guide_path=None, books_path='/landlord-books/'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    title = 'Rental Property Software Compared: Schedule E Reports and Plans (Dec 2026)'
    desc = ('A neutral look at what three landlord tools and a spreadsheet list for Schedule E reports, plans and bank connections, '
            'from each vendor\'s own pages, as of Dec 2026. Not tax advice.')
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{a.replace("{template_path}", esc(template_path))}</p>' for q, a in FAQ)
    guide = f' See also the <a href="{esc(guide_path)}">Schedule E expense categories guide</a>.' if guide_path else ''
    # After base.css so these win over the shared eyebrow/h1/answer/verified/cta-early rules.
    fold = (
        "    .wrap.wide { padding-top:1.5rem; }\n"
        "    .eyebrow { margin:0 0 .55rem; }\n"
        "    h1 { margin:0 0 .6rem; }\n"
        "    .answer { margin:.75rem 0; }\n"
        "    .verified { margin:.3rem 0 .6rem; }\n"
        "    .note { margin:0 0 .25rem; }\n"
        "    .cta-early { margin:.45rem 0 .75rem; }\n"
    )
    h = head(title, desc, canon, robots)
    h = h.replace("</head>", "<style>\n" + fold + "</style>\n</head>", 1)
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For landlords</p>
  <h1>Rental property software compared: Schedule E reports and plans</h1>
  <div class="answer"><p>{esc(ANSWER)}</p></div>
  <p class="verified">Last verified: {VERIFIED}. Vendor facts are as of Dec 2026, from each vendor's own pages.</p>
  <p class="note"><strong>Not tax advice.</strong> Education only, not tax or financial advice. This page lists what vendors say on their own pages. We have not tested these products and do not rank them.</p>
  <p class="cta-early"><a class="linkbtn alt" id="cta-top" href="{esc(books_path)}">See the plan and join the list</a></p>

  <h2>What each vendor's pages list (as of Dec 2026)</h2>
  <div class="tablewrap">
  <table class="stack">
    <thead><tr><th>Option</th><th>$0 plan listed</th><th>Paid plan prices listed</th><th>Schedule E report listed on</th><th>Other items listed</th></tr></thead>
    <tbody>
      <tr>
        <td data-label="Option">Baselane</td>
        <td data-label="$0 plan">Core, $0/mo</td>
        <td data-label="Paid plan">Smart, $20/mo on an annual plan; the page lists a 30-day trial of Smart</td>
        <td data-label="Schedule E report">Core: "Accountant tax package and Schedule E reports"</td>
        <td data-label="Other items">Core lists property-level income and expense tracking and automated rent, reminders and late fees. Smart adds auto-tagging to properties and 120+ categories and auto-receipt matching. Source: <a href="{BL}" rel="noopener">Baselane pricing</a>.</td>
      </tr>
      <tr>
        <td data-label="Option">Stessa</td>
        <td data-label="$0 plan">Essentials, $0</td>
        <td data-label="Paid plan">Manage, $12/month billed annually ($15 billed monthly). Pro, $28/month billed annually ($35 billed monthly)</td>
        <td data-label="Schedule E report">Manage and Pro, not Essentials (help center)</td>
        <td data-label="Other items">All three plans list unlimited properties, automated bank data feeds, online rent collection and a full data export. Capital Expenses is listed on Pro only. Sources: <a href="{ST}" rel="noopener">Stessa pricing</a>, <a href="{STH}" rel="noopener">help article</a>.</td>
      </tr>
      <tr>
        <td data-label="Option">Landlord Studio</td>
        <td data-label="$0 plan">Go, for 3 units</td>
        <td data-label="Paid plan">Pro, $12.00/mo ($144 annually), 3 units included plus $1.00 per extra unit with yearly billing. Pro Plus is priced by units; see the page</td>
        <td data-label="Schedule E report">Pro and Pro Plus ("20+ incl. Schedule E"); Go lists basic reports</td>
        <td data-label="Other items">Bank feed accounts: 5 on Pro, 20 on Pro Plus. Data export: PDF on Go, CSV and PDF on Pro. The page lists a 14-day trial of Pro, no card needed. Source: <a href="{LS}" rel="noopener">Landlord Studio pricing</a>.</td>
      </tr>
      <tr>
        <td data-label="Option">Spreadsheet</td>
        <td data-label="$0 plan">The <a href="{esc(template_path)}" id="template-link">rental property spreadsheet</a> costs $0</td>
        <td data-label="Paid plan">None</td>
        <td data-label="Schedule E report">A one-page summary by property, in Schedule E order</td>
        <td data-label="Other items">You enter each transaction yourself. No bank connection, no rent collection.</td>
      </tr>
    </tbody>
  </table>
  </div>
  <p class="asof">Baselane, Stessa and Landlord Studio are trademarks of their owners; not affiliated. Stessa is a trademark of its owner; not affiliated.</p>

  <h2>How to read this</h2>
  <ul class="tight">
    <li><strong>Check which plan has the Schedule E report.</strong> It is on the $0 plan for one vendor above and on a paid plan for the others.</li>
    <li><strong>Check what is limited on the $0 plan.</strong> Landlord Studio's Go plan lists 3 units; Stessa's Essentials omits the Schedule E report.</li>
    <li><strong>Check bank connections.</strong> If you have a handful of transactions a month, typing them into a spreadsheet may be enough. If you have many, a bank feed saves typing but is another account to manage.</li>
    <li><strong>Check export.</strong> Landlord Studio lists PDF export on Go and CSV and PDF on Pro; Stessa lists a full data export on all plans.</li>
  </ul>
  <p>The Schedule E form and its lines are described in the <a href="{I1040SE}" rel="noopener">IRS instructions</a>.{guide}</p>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <h2>Sources</h2>
  <ul class="tight src">
    <li><a href="{BL}" rel="noopener">Baselane pricing</a> (as of Dec 2026)</li>
    <li><a href="{ST}" rel="noopener">Stessa pricing</a> and <a href="{STH}" rel="noopener">what reports are included</a> (as of Dec 2026)</li>
    <li><a href="{LS}" rel="noopener">Landlord Studio pricing</a> (as of Dec 2026)</li>
    <li><a href="{I1040SE}" rel="noopener">Instructions for Schedule E (Form 1040), IRS</a></li>
    <li><a href="{P527}" rel="noopener">Publication 527, Residential Rental Property, IRS</a></li>
  </ul>
  <p class="verified">Last verified: {VERIFIED}.</p>

  <section class="box">
    <h2>What we're planning</h2>
    <p>Books for landlords is not built yet. It's planned as $49 for the 2026 tax year: import bank statements, tag each line to a property and a Schedule E line, and check the report ties out. Nothing is charged, and we won't ask for payment details.</p>
    <a class="linkbtn alt" id="cta" href="{esc(books_path)}">See the plan and join the list</a>
  </section>
'''
    h += footer(LEGAL_LANDLORD, None, None)
    h += '<script>' + js_base(SLUG, PFX) + '''
QU.track('page_view', null, QU.first);
var tl = document.getElementById('template-link'); tl.setAttribute('href', QU.hop(tl.getAttribute('href'), 'le3'));
tl.addEventListener('click', function () { QU.track('template_click'); });
document.querySelectorAll('#cta, #cta-top').forEach(function (c) {
  c.setAttribute('href', QU.hop(c.getAttribute('href'), 'le3'));
  c.addEventListener('click', function () { QU.track('intent_click'); });
});
</script>
</body>
</html>
'''
    lint(h, 'le3')
    return {path: h}, path
if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow'); print(len(ANSWER.split()), 'answer words')
