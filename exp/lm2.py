"""LM-COSTBASIS: 'How to figure cost basis' guide, DRIP/ESPP angle (lead magnet for /drip-espp-lots/).

INDEXABLE BY STUDIO LEAD'S CALL (2026-12-06 2:54 PM PT). This is an explicit exception to the default noindex rule for
studio test pages. Live builds use 'index, follow' and the page is added to sitemap.xml. Preview builds stay noindex, nofollow.

Path (UX layout spec, 2026-12-06): /drip-espp-cost-basis/. Title and H1 keep PM's target phrase 'How to figure cost basis'.
Scope (PM + UX): purchase price plus fees, reinvested dividends (DRIP) and ESPP shares as separate lots, where to find
old broker records, and 'how to determine cost basis of stock without records'. Skips inherited stock, gifted stock,
and wash-sale determinations. Citations are only IRS Publication 550, Form 3922, and Form 8949. No tax advice, no
correctness claims, no filing promises. Events: page_view and cta_click (cta_click needs a Worker allowlist or prefix
before it is stored). Offer href carries utm_source, utm_campaign=lm-costbasis, and via=guide.
Preview hrefs use utm_source=qa so review clicks are flagged is_test on the offer page.
"""
from lib import *

SLUG = 'drip-espp-cost-basis'
PFX = ''
OFFER = '/drip-espp-lots/'
VIA = 'guide'
CAMPAIGN = 'lm-costbasis'
P550 = 'https://www.irs.gov/publications/p550'
F3922 = 'https://www.irs.gov/forms-pubs/about-form-3922'
F8949 = 'https://www.irs.gov/forms-pubs/about-form-8949'

EXTRA_CSS = r'''
    .wrap.wide.lm-b { padding-top: 1rem; }
    .lm-b .eyebrow { margin: 0 0 .45rem; }
    .lm-b h1 { font-size: clamp(1.55rem, 5.6vw, 2.55rem); margin: 0 0 .5rem; }
    .lm-b .answer { margin: .45rem 0 .35rem; padding: .7rem .85rem; font-size: 1.02rem; }
    .lm-b .verified { margin: .15rem 0 .45rem; }
    .lm-b .cta-early { margin: 0 0 .35rem; }
    .lm-b .cta-early .disc, .lm-b .offer-box .disc, .lm-b footer .disc { margin: .4rem 0 0; font-size: 1rem; }
    .toc { background: var(--card); border: 1px solid var(--line); border-radius: .7rem; padding: .9rem 1.1rem; margin: 1.2rem 0; }
    .toc strong { display: block; margin-bottom: .3rem; }
    .toc ul { margin: 0; padding-left: 1.1rem; }
    .toc li { margin: 0; }
    .toc a { display: inline-block; padding: .45rem 0; min-height: 2.75rem; line-height: 1.4; }
    .example-badge { display: inline-block; font-size: .75rem; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; color: #4a3b00; background: #fff1c2; border-radius: .3rem; padding: .15rem .45rem; margin: 0 0 .5rem; }
    .offer-box { background: var(--card); border: 1px solid var(--line); border-radius: 1rem; padding: 1.25rem 1.2rem; box-shadow: var(--shadow); margin: 1.6rem 0; }
    .offer-box h2 { margin-top: 0; }
    footer a { display:inline-block; min-height:2.75rem; padding:.55rem 0; line-height:1.4; vertical-align:middle; }
    .cover-links a { display:inline-block; min-height:2.75rem; padding:.55rem 0; line-height:1.4; vertical-align:middle; }
    .src a { display: inline-block; padding: .55rem 0; min-height: 2.75rem; line-height: 1.4; }
'''

LINE_29 = '$29 one-time, for a dated lot list built from your own dividend-reinvestment and stock-purchase-plan records.'
LINE_SORT = 'You pick how the list is sorted, for example by date. This does not choose a tax lot method and does not decide gain or loss.'
HONEST = "It isn't available yet, and nothing is charged. We'll email you when it's ready, and you'll only be asked to pay then, if you still want it."
FOOTER_LIVE = ('Not tax advice; verify with your broker/CPA. This page is general information, not tax, legal, or accounting advice. '
               'The list is organized from your own records. It does not claim a cost basis is correct, and it does not fix a broker\'s records.')

def build(base='', robots='index, follow'):
    path = f'{base}/{SLUG}/'
    canon = ORIGIN + path
    src = 'qa' if base else 'qu'
    offer_href = f'{OFFER}?utm_source={src}&utm_campaign={CAMPAIGN}&via={VIA}'
    remove_href = '/drip-espp-lots/remove/'
    remove_url = ORIGIN + remove_href
    title = 'How to Figure Cost Basis for DRIP and ESPP Shares'
    desc = ('How to figure cost basis for dividend-reinvestment and employee stock-purchase shares: purchase records, reinvested dividends, '
            'and Form 3922, plus where to find old broker records. Sourced to IRS Publication 550, Form 3922, and Form 8949.')
    answer = ('Cost basis is the amount you use, with the sale price, when you report a sale of shares. Dividend-reinvestment and employee stock-purchase plans often create many small purchases, each with its own date and cost. This page is about keeping those records and points to IRS Publication 550, Form 3922, and Form 8949. Education only, not tax or financial advice.')
    disc = 'Not tax advice; verify with your broker/CPA.'
    h = head(title, desc, canon, robots, extra_head=f'  <style>\n{EXTRA_CSS}  </style>\n')
    offer_block = f'''    <p>{esc(LINE_29)}</p>
    <p>{esc(LINE_SORT)}</p>
    <p>{esc(HONEST)}</p>
    <a class="linkbtn offer-cta" data-placement="{{placement}}" href="{esc(offer_href)}">See the plan and join the list</a>
    <p class="disc">{esc(disc)}</p>'''
    h += f'''<main class="wrap wide lm-b">
  <p class="eyebrow">From your own purchase records</p>
  <h1>How to figure cost basis</h1>
  <div class="answer"><p>{esc(answer)}</p></div>
  <p class="verified">Last verified: December 6, 2026, against IRS Publication 550 (2025), About Form 3922, and About Form 8949. {esc(disc)}</p>
  <p class="cta-early"><a class="linkbtn alt offer-cta" id="cta-top" data-placement="top" href="{esc(offer_href)}">See the plan and join the list</a>
  <span class="disc">{esc(disc)}</span></p>

  <nav class="toc" aria-label="On this page">
    <strong>On this page</strong>
    <ul>
      <li><a href="#what-for">What this page is for</a></li>
      <li><a href="#records">Where to find the records</a></li>
      <li><a href="#without-records">How to determine cost basis of stock without records</a></li>
      <li><a href="#drip">Dividend reinvestment (DRIP)</a></li>
      <li><a href="#espp">Employee stock purchase plans and Form 3922</a></li>
      <li><a href="#form-8949">Selling shares and Form 8949</a></li>
      <li><a href="#example">A worked example</a></li>
      <li><a href="#does-not">What this guide does not do</a></li>
      <li><a href="#sources">Sources</a></li>
    </ul>
  </nav>

  <h2 id="what-for">What this page is for</h2>
  <p>This page is about record-keeping: dates, share counts, and amounts from your own statements. It does not decide a cost basis and does not replace a broker or a tax professional.</p>
  <p>Publication 550 says the basis of stock you buy is generally the purchase price plus the costs of purchase, such as commissions and recording or transfer fees (<a href="{P550}">IRS Publication 550</a>).</p>

  <h2 id="records">Where to find the records</h2>
  <p>These are places people often look. This is a “where to look” list, not a claim that any of these documents is complete:</p>
  <ul class="tight">
    <li>Broker monthly or annual statements, trade confirmations, and the broker's cost-basis or lots page.</li>
    <li>Dividend-reinvestment confirmations and statements from a transfer agent or plan administrator.</li>
    <li>Employee stock-plan statements from your employer's plan portal.</li>
    <li>Any Form 3922 the employer sent for employee stock purchase plan shares (<a href="{F3922}">About Form 3922</a>).</li>
    <li>Prior-year tax returns that already list a sale, including any Form 8949 you filed.</li>
  </ul>

  <h2 id="without-records">How to determine cost basis of stock without records</h2>
  <p>Start by asking the places listed above. A broker, transfer agent, or plan administrator can often reissue history that you no longer have.</p>
  <p>If gaps remain, the facts you generally need to rebuild one lot from any records you can still get are the purchase date, the number of shares, and what you paid, including commissions. For reinvested dividends, the dividend dates and amounts usually appear on statements.</p>
  <p>A public price history can show what a share traded for on a given date, but it is not a record of what you paid. This guide cannot tell you whether a rebuilt figure will be accepted by your broker or the IRS. {esc(disc)}</p>

  <h2 id="drip">Dividend reinvestment (DRIP)</h2>
  <p>When dividends buy more shares, each reinvestment is a new purchase with its own date and cost. Publication 550 says the basis of shares acquired by reinvesting distributions is the amount of the distribution used to buy each full or fractional share, and that the holding period of each new share starts the day after it was purchased (<a href="{P550}">IRS Publication 550</a>).</p>
  <p>If a dividend reinvestment plan lets you buy shares at a discount from market value, Publication 550 says your basis is the full fair market value on the dividend payment date, and the discount is included in dividend income.</p>

  <h2 id="espp">Employee stock purchase plans and Form 3922</h2>
  <p>Employee stock purchase plan shares are also lots. Form 3922 is an information form about shares from an employee stock purchase plan. It reports grant and purchase dates and the values the form lists. Keep the form with your records, and use the form and <a href="{P550}">Publication 550</a> for what the figures mean (<a href="{F3922}">About Form 3922</a>).</p>
  <p>This page does not compute compensation income, capital gain, or a holding period.</p>

  <h2 id="form-8949">Selling shares and Form 8949</h2>
  <p>Form 8949 is used to report sales of capital assets. The form has spaces for the date acquired, the date sold, the proceeds, and the cost or other basis. See <a href="{F8949}">About Form 8949</a> and the form instructions for how the IRS describes those columns.</p>
  <p>This guide does not fill Form 8949 and does not file it, and it does not promise a filing.</p>

  <section id="example">
    <h2>Example: organizing a few purchases into a lot list</h2>
    <p class="example-badge">Example only</p>
    <p>Example only. These are made-up round figures, not a real account. This is not tax advice, and it does not calculate cost basis, gain, loss, or tax due.</p>
    <h3>What the statements show</h3>
    <div class="tablewrap">
      <table class="stack">
        <thead><tr><th scope="col">Date</th><th scope="col">What the statement shows</th><th scope="col">Shares</th><th scope="col">Amount on the record</th></tr></thead>
        <tbody>
          <tr><td data-label="Date">15 Mar 2024</td><td data-label="What the statement shows">Dividend reinvestment</td><td data-label="Shares">2.50</td><td data-label="Amount on the record">$425</td></tr>
          <tr><td data-label="Date">15 Jun 2024</td><td data-label="What the statement shows">Dividend reinvestment</td><td data-label="Shares">2.40</td><td data-label="Amount on the record">$432</td></tr>
          <tr><td data-label="Date">15 Sep 2024</td><td data-label="What the statement shows">Dividend reinvestment</td><td data-label="Shares">2.35</td><td data-label="Amount on the record">$428</td></tr>
          <tr><td data-label="Date">31 Mar 2024</td><td data-label="What the statement shows">Employee stock purchase (see Form 3922 for the dates and values the form reports)</td><td data-label="Shares">50</td><td data-label="Amount on the record">$1,500 (the amount paid in this example)</td></tr>
        </tbody>
      </table>
    </div>
    <h3>The same rows as a lot list</h3>
    <div class="tablewrap">
      <table class="stack">
        <thead><tr><th scope="col">Lot</th><th scope="col">Date acquired (from the record)</th><th scope="col">Shares</th><th scope="col">Recorded cost</th></tr></thead>
        <tbody>
          <tr><td data-label="Lot">1</td><td data-label="Date acquired (from the record)">15 Mar 2024</td><td data-label="Shares">2.50</td><td data-label="Recorded cost">$425</td></tr>
          <tr><td data-label="Lot">2</td><td data-label="Date acquired (from the record)">31 Mar 2024</td><td data-label="Shares">50</td><td data-label="Recorded cost">$1,500</td></tr>
          <tr><td data-label="Lot">3</td><td data-label="Date acquired (from the record)">15 Jun 2024</td><td data-label="Shares">2.40</td><td data-label="Recorded cost">$432</td></tr>
          <tr><td data-label="Lot">4</td><td data-label="Date acquired (from the record)">15 Sep 2024</td><td data-label="Shares">2.35</td><td data-label="Recorded cost">$428</td></tr>
        </tbody>
      </table>
    </div>
    <p>This table only organizes the records. It does not choose a tax lot method and does not decide gain or loss.</p>
    {offer_block.format(placement="example").replace('class="linkbtn offer-cta"', 'class="linkbtn offer-cta" id="cta-example"')}
  </section>

  <h2 id="does-not">What this guide does not do</h2>
  <ul class="tight">
    <li>It is not tax advice.</li>
    <li>It does not choose a lot method, such as first-in first-out or specific identification.</li>
    <li>It does not figure gain or loss.</li>
    <li>It does not correct a broker's records.</li>
    <li>It does not claim that a figure is the correct basis.</li>
    <li>It does not cover inherited stock or stock received as a gift.</li>
    <li>It does not cover wash-sale determinations.</li>
  </ul>

  <h2 id="sources">Sources</h2>
  <ul class="tight src">
    <li><a href="{P550}">Publication 550, Investment Income and Expenses (2025), IRS</a></li>
    <li><a href="{F3922}">About Form 3922, Transfer of Stock Acquired Through an Employee Stock Purchase Plan, IRS</a></li>
    <li><a href="{F8949}">About Form 8949, Sales and Other Dispositions of Capital Assets, IRS</a></li>
  </ul>
  <p class="verified">Last verified: December 6, 2026.</p>

  <section class="offer-box" id="cta-bottom-box">
    <h2>Want a dated lot list?</h2>
    {offer_block.format(placement='bottom').replace('class="linkbtn offer-cta"', 'class="linkbtn offer-cta" id="cta-bottom"')}
  </section>
</main>
  <footer>
    <p class="disc">{esc(FOOTER_LIVE)} Education only, not tax or financial advice. We are not affiliated with the IRS.</p>
    <p>Quiet Utilities. No cookies are set by this page. When you load it or press a button, we record the page, the button, and where you came from (the referring site's name and any utm tags), without your IP address or browser details. Your browser keeps one small flag saying it has visited this page, and nothing else, so we can count unique visits. You can ask to be removed anytime at <a href="{esc(remove_href)}">{esc(remove_url)}</a>.</p>
  </footer>
'''
    js = r'''
QU.track('page_view', null, QU.first);
var VIA = 'guide';
document.querySelectorAll('.offer-cta').forEach(function (c) {
  c.setAttribute('href', QU.hop(c.getAttribute('href'), VIA));
  c.addEventListener('click', function () { QU.track('cta_click', c.getAttribute('data-placement')); });
});
'''
    h += '<script>' + js_base(SLUG, PFX) + js + '</script>\n</body>\n</html>\n'
    lint(h, 'lm2', banned=True)
    return {path: h}, path

if __name__ == '__main__':
    build('/preview-test', 'noindex, nofollow')
