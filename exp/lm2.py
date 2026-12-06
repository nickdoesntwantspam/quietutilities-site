"""LM-COSTBASIS: 'How to figure cost basis' guide, DRIP/ESPP angle (lead magnet for /drip-espp-lots/).

INDEXABLE BY STUDIO LEAD'S CALL (2026-12-06 2:54 PM PT). This is an explicit exception to the default noindex rule for
studio test pages. Live builds use 'index, follow' and the page is added to sitemap.xml. Preview builds stay noindex.

Scope (PM spec): purchase price plus fees, reinvested dividends (DRIP) and ESPP shares as separate lots, where to find old broker
records, and 'how to determine cost basis of stock without records'. Skips inherited stock, gifted stock, and wash-sale determinations.
Factual wording only, sourced to IRS Publications 550 and 525. No tax advice, no correctness claims, no filing promises.
Events use the shared lb-events sink with generic event names (page_view, intent_click with tier=offer), test_id = slug.
The offer link carries utm_source=qu&utm_campaign=lm-costbasis (preview uses utm_source=qa so test clicks are flagged is_test).
"""
from lib import *

SLUG = 'how-to-figure-cost-basis'
PFX = ''
OFFER = '/drip-espp-lots/'
NOT_TAX = 'Not tax advice; verify with your broker/CPA.'
P550 = 'https://www.irs.gov/publications/p550'
P525 = 'https://www.irs.gov/publications/p525'
F3922 = 'https://www.irs.gov/forms-pubs/about-form-3922'
F1099B = 'https://www.irs.gov/forms-pubs/about-form-1099-b'
F8949 = 'https://www.irs.gov/forms-pubs/about-form-8949'

FAQ = [
 ('Is the cost basis my broker shows always the full number?',
  f'Not always. <a href="{P525}">Publication 525</a> says that for employee stock options granted on or after January 1, 2014, the basis on Form 1099-B does not reflect any amount you included in income when you got or exercised the option. '
  f'<a href="{P550}">Publication 550</a> says brokers report basis for covered securities, generally those you acquired after 2010, so older shares may not have basis reported. Compare the broker\'s figure with your own lot records.'),
 ('Do reinvested dividends have their own cost basis?',
  f'Yes. Publication 550 says the basis of shares you get by reinvesting distributions is the amount of the distribution used to buy each full or fractional share. Each reinvestment is its own lot with its own date.'),
 ('Does a lot list change what I owe?',
  'No. A list of lots only organizes the dates, share counts, and costs you already have. What a figure means for your tax return depends on your situation, so check with a tax professional.'),
 ('What does this guide leave out?',
  'Shares you inherited or were given as a gift, wash sales, and stock options other than the employee stock purchase plan shares described here. Those have their own rules in IRS publications; ask your broker or a tax professional.'),
]

def build(base='', robots='index, follow'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    src = 'qa' if base else 'qu'
    offer_href = f'{OFFER}?utm_source={src}&utm_campaign=lm-costbasis'
    title = 'How to Figure Cost Basis: Purchases, Reinvested Dividends and ESPP Shares'
    desc = ('How to figure cost basis for stock: purchase price plus fees, reinvested dividends (DRIP) and ESPP shares as separate lots, '
            'where to find old broker records, and what to do without records. Sourced to IRS Publications 550 and 525.')
    answer = ('To figure cost basis, start with what you paid for the shares plus purchase costs such as commissions, then track each purchase as its own lot. '
              'Reinvested dividends are separate lots whose basis is the amount reinvested, and employee stock purchase plan shares carry extra figures from your plan paperwork. '
              'The IRS sources are Publications 550 and 525.')
    faq = ''.join(f'<h3>{esc(q)}</h3><p>{a}</p>' for q, a in FAQ)
    h = head(title, desc, canon, robots)
    h += f'''<main class="wrap wide">
  <p class="eyebrow">For investors with dividend reinvestment or stock plan shares</p>
  <h1>How to figure cost basis</h1>
  <div class="answer"><p>{esc(answer)}</p></div>
  <p class="verified">Last verified: December 6, 2026, against IRS Publication 550 (2025) and Publication 525 (2025). {esc(NOT_TAX)}</p>
  <p class="cta-early"><a class="linkbtn alt offer-cta" id="cta-top" href="{esc(offer_href)}">Planned: a DRIP and ESPP lot list (not built yet)</a></p>

  <h2>Cost basis starts with what you paid</h2>
  <p>Publication 550 says the basis of stock you buy is generally the purchase price plus the costs of purchase, such as commissions and recording or transfer fees (<a href="{P550}">IRS Publication 550</a>). Divide the total by the number of shares to get a cost per share.</p>
  <p>Arithmetic example: 100 shares at $50.00 plus a $10 commission is $5,010 in total, or $50.10 per share. If a later sale covers 40 of those shares, the basis of those 40 shares is 40 × $50.10 = $2,004.</p>

  <h2>Treat each purchase as its own lot</h2>
  <p>A lot is one purchase: a date, a share count, and a total cost. Keeping lots separate matters because shares bought on different dates have different costs and different holding periods. Publication 550 says that if you can adequately identify the shares you sold, their basis is the cost of those particular shares. If you cannot, the basis is that of the shares you acquired first.</p>
  <p>Which lots a broker treats as sold by default can vary by broker and by account settings. Ask your broker what its default is and whether you can choose.</p>

  <h2>Reinvested dividends (DRIP) are separate lots</h2>
  <p>When dividends buy more shares, each reinvestment is a new purchase. Publication 550 says the basis of shares acquired by reinvesting distributions is the amount of the distribution used to buy each full or fractional share. The holding period of each new share starts the day after it was purchased.</p>
  <p>Arithmetic example: a $300 dividend that buys 6 shares at $50.00 creates a lot of 6 shares with a $300 basis ($50.00 per share). A quarterly dividend plan can create a new lot four times a year, plus fractional shares.</p>
  <p>If a dividend reinvestment plan lets you buy shares at a discount from market value, Publication 550 says your basis is the full fair market value on the dividend payment date, and the discount counts as dividend income.</p>

  <h2>ESPP shares: a lot plus extra figures</h2>
  <p>Employee stock purchase plan (ESPP) shares are also lots, and the paperwork from the plan adds figures to keep with each one: the grant date, the purchase (exercise) date, the option price you paid, and the market price on each of those dates. For shares you sold that you bought under a discount plan, the company should send Form 3922 (<a href="{F3922}">About Form 3922</a>), and Publication 525 says to keep it for your records.</p>
  <p>Publication 525 describes two cases, based on a holding period requirement: you meet it if you sell no earlier than the end of the later of 1 year after the shares were transferred to you or 2 years after the option was granted.</p>
  <div class="tablewrap"><table class="data">
    <caption class="hint" style="text-align:left;caption-side:top">Publication 525's example (100 shares; option price $20; $22 on the grant date; $23 on the purchase date; sold at $30)</caption>
    <thead><tr><th scope="col">Case</th><th class="r" scope="col">Shown as wages</th><th class="r" scope="col">Basis used for the gain</th><th class="r" scope="col">Capital gain</th></tr></thead>
    <tbody>
      <tr><td>Holding period met (sold 14 months after purchase)</td><td class="r">$200</td><td class="r">$2,000</td><td class="r">$800</td></tr>
      <tr><td>Holding period not met (sold 6 months after purchase)</td><td class="r">$300</td><td class="r">$2,300</td><td class="r">$700</td></tr>
    </tbody></table></div>
  <p>As Publication 525 explains it: when the holding period is not met, the ordinary income is the amount by which the market price on the purchase date exceeded the option price ($23 − $20 = $3 per share), and your basis goes up by that amount ($2,000 + $300 = $2,300). When it is met and the option was granted at a discount, the amount shown as wages is the lesser of two figures defined in the publication, and the rest of the gain is capital gain. Your plan's terms decide which case applies to each lot.</p>

  <h2>Why the broker's number can differ from yours</h2>
  <ul class="tight">
    <li>For options granted on or after January 1, 2014, Publication 525 says the basis on Form 1099-B won't reflect any amount you included in income when you got or exercised the option. For older options it may or may not.</li>
    <li>Publication 550 says brokers report basis for covered securities, generally those acquired after 2010.</li>
    <li>Shares that moved between brokers or came from a plan administrator can arrive with missing dates or costs.</li>
  </ul>
  <p>Form 8949 (<a href="{F8949}">About Form 8949</a>) has a column for adjustments to the basis reported on Form 1099-B (<a href="{F1099B}">About Form 1099-B</a>). What to enter is a question for a tax professional.</p>

  <h2>Where to find old broker records</h2>
  <ul class="tight">
    <li>Your broker's cost basis or lots page, and its trade confirmations and monthly or annual statements.</li>
    <li>Form 1099-B and Form 1099-DIV for each year you sold shares or received dividends.</li>
    <li>A previous broker, if the shares were transferred in. Ask whether the dates and costs came across.</li>
    <li>The transfer agent or plan administrator for a dividend reinvestment plan, which keeps its own purchase history.</li>
    <li>Your employer's stock plan portal and Form 3922 for ESPP purchases, plus pay statements and Form W-2 for income reported on those purchases.</li>
    <li>Prior years' tax returns, including Form 8949 and Schedule D, and bank or card statements that show what you paid.</li>
  </ul>

  <h2>How to determine cost basis of stock without records</h2>
  <p>Start by asking the places above, since a broker, transfer agent, or plan administrator often can reissue history that you no longer have. If gaps remain, these are the facts you generally need to rebuild one lot:</p>
  <ul class="tight">
    <li>The purchase date, the number of shares, and what you paid, including commissions.</li>
    <li>Any stock splits since the purchase. Publication 550 says to figure basis for splits the same way as stock dividends, so the share count changes and the total cost is spread across the new shares.</li>
    <li>For reinvested dividends, the dividend dates and amounts, which usually appear on statements and Form 1099-DIV.</li>
  </ul>
  <p>Public price histories can show what a share traded for on a given date, but a price history is not a record of what you paid. This guide can't tell you whether a rebuilt figure will be accepted by your broker or the IRS. Publication 550 says that if you can't adequately identify the shares you sold, the basis is that of the shares you acquired first. A tax professional can tell you what applies in your case.</p>

  <h2>Keep one row per lot</h2>
  <div class="tablewrap"><table class="data">
    <caption class="hint" style="text-align:left;caption-side:top">Layout example with the arithmetic from above (illustration only)</caption>
    <thead><tr><th scope="col">Lot</th><th scope="col">How acquired</th><th class="r" scope="col">Shares</th><th class="r" scope="col">Cost per share</th><th class="r" scope="col">Total basis</th><th scope="col">Source document</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>Purchase, $10 commission included</td><td class="r">100</td><td class="r">$50.10</td><td class="r">$5,010</td><td>Trade confirmation</td></tr>
      <tr><td>2</td><td>Dividend reinvestment</td><td class="r">6</td><td class="r">$50.00</td><td class="r">$300</td><td>Plan statement</td></tr>
      <tr><td>3</td><td>ESPP, holding period not met (Publication 525 example, 100 shares)</td><td class="r">100</td><td class="r">$23.00</td><td class="r">$2,300</td><td>Form 3922, pay statement</td></tr>
    </tbody></table></div>
  <p>Add the acquisition date, any adjustments, and where you found each figure, so you can show where a number came from.</p>

  <h2>Questions</h2>
  <div class="faq">{faq}</div>

  <section class="box">
    <h2>Want the lots organized for you?</h2>
    <p>A DRIP and ESPP lot list is planned: it would organize your own purchase and reinvestment records into a dated list. It is not built yet, the page is an interest list, nothing is charged, and we won't ask for payment details. It would not claim that any figure is correct.</p>
    <a class="linkbtn offer-cta" id="cta-bottom" href="{esc(offer_href)}">See the plan and join the list</a>
  </section>

  <h2>Sources</h2>
  <ul class="tight src">
    <li><a href="{P550}">Publication 550, Investment Income and Expenses (2025), IRS</a></li>
    <li><a href="{P525}">Publication 525, Taxable and Nontaxable Income (2025), IRS</a></li>
    <li><a href="{F3922}">About Form 3922, Transfer of Stock Acquired Through an Employee Stock Purchase Plan, IRS</a></li>
    <li><a href="{F1099B}">About Form 1099-B, IRS</a></li>
    <li><a href="{F8949}">About Form 8949, IRS</a></li>
  </ul>
  <p class="verified">Last verified: December 6, 2026.</p>
'''
    h += footer(NOT_TAX + ' This page is general information and education only, not tax, legal, accounting, or financial advice. '
                'It does not decide a cost basis, and it does not claim that any figure is correct. We are not affiliated with the IRS.', None, None, tracking=False)
    h = h.replace('  </footer>\n', '''    <p>Quiet Utilities. No cookies are set by this page. When you load it or press a button, we record the page, the button, and where you came from (the referring site's name and any utm tags), without your IP address or browser details. Your browser keeps one small flag saying it has visited this page, and nothing else, so we can count unique visits.</p>
  </footer>\n''')
    js = r'''
QU.track('page_view', null, QU.first);
document.querySelectorAll('.offer-cta').forEach(function (c) {
  c.addEventListener('click', function () { QU.track('intent_click', 'offer'); });
});
'''
    h += '<script>' + js_base(SLUG, PFX) + js + '</script>\n</body>\n</html>\n'
    lint(h, 'lm2', banned=True)
    return {path: h}, path

if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow')
