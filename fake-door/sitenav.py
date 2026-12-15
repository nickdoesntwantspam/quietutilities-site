#!/usr/bin/env python3
"""Site navigation for quietutilities.com: the /calculators/ hub, the /about/ page, and the shared
"More free calculators" footer block that goes on every calculator and guide page.

usage:
  sitenav.py live <repo_dir> [--lastmod YYYY-MM-DD]
      writes /calculators/ and /about/ (index, follow), adds both to sitemap.xml (once),
      and injects the footer block into the ten pages listed in PAGES.
  sitenav.py preview <repo_dir> --prefix preview-xxxx
      writes /<prefix>/calculators/ and /<prefix>/about/ (noindex, nofollow). No sitemap, no other page touched.

inject(html, slug, prefix) is also called by fake-door/build.py and exp/build.py when they write a page, so a
rebuilt page keeps its footer. It is idempotent: the block is replaced, never duplicated.

The block never links to "/" (noindex, nofollow). The hub is reached from the footer of every page in PAGES.
"""
from __future__ import annotations

import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'tpl')
ORIGIN = 'https://quietutilities.com'
API = 'https://lb-events.nick-apps.workers.dev'
PREFIX_RE = re.compile(r'^preview-[a-z0-9]{2,16}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
SITEMAP_RE = re.compile(r'<loc>([^<]+)</loc>')

# The only place the footer heading is written. Acquisition's plan asks for exactly this text.
NAV_HEADING = 'More free calculators'
# Studio Lead 2026-12-15: the fake-door rule bans "free", so the two fake-door pages use this heading instead.
NAV_HEADING_FAKE_DOOR = 'More calculators'
FAKE_DOOR_SLUGS = ('options-tracker', 'estate-sale-settlement-calculator')


def nav_heading(slug: str) -> str:
    return NAV_HEADING_FAKE_DOOR if slug in FAKE_DOOR_SLUGS else NAV_HEADING


def hub_link(slug: str, prefix: str = '') -> str:
    """Hub card link. The two fake doors are tagged ?via=hub so D1 can tell hub-referred visits apart.
    Previews stay untagged: the preview path is not the live page.
    """
    h = href(slug, prefix)
    return h + '?via=hub' if (slug in FAKE_DOOR_SLUGS and not prefix) else h
HUB_ANCHOR = 'All calculators and guides'
ABOUT_ANCHOR = 'About Quiet Utilities and privacy'
SIBLINGS_SHOWN = 4

# kind: 'calc' pages are the sibling pool for the footer block; 'guide' pages are only in the hub.
# Order matters: the footer shows the first SIBLINGS_SHOWN calc pages other than the current one.
PAGES = [
    dict(slug='options-tracker', kind='calc', name='Options-in-net-worth calculator',
         desc="Enter your stock, cash and margin figures plus each option leg to see options inside your net worth. "
              "A planned options layer is in development and isn't available yet."),
    dict(slug='estate-sale-settlement-calculator', kind='calc', name='Estate sale settlement calculator',
         desc="Enter gross sales, the company commission rate (%), reimbursed expenses and card fees to see commission, client payout, "
              "company revenue from the sale and company net. A planned estate-sale manager is in development and isn't available yet."),
    dict(slug='rental-property-cash-flow-calculator', kind='calc', name='Rental property cash flow calculator',
         desc="Enter rent, vacancy, mortgage and operating costs to see monthly and annual cash flow, net operating income, "
              "cap rate and cash-on-cash. Planning estimates, not tax figures."),
    dict(slug='rental-property-depreciation-calculator', kind='calc', name='Rental property depreciation calculator',
         desc="A straight-line, 27.5-year mid-month depreciation schedule for a residential rental building, with land value left out."),
    dict(slug='rental-property-spreadsheet', kind='calc', name='Rental property spreadsheet for Schedule E',
         desc="A plain .xlsx rental property income and expense spreadsheet in Schedule E line order for tax year 2026."),
    dict(slug='drip-espp-cost-basis', kind='guide', name='DRIP and ESPP cost basis guide',
         desc="How to figure cost basis for dividend-reinvestment and employee stock-purchase shares, sourced to IRS "
              "Publication 550, Form 3922 and Form 8949."),
    dict(slug='rental-property-bookkeeping-software', kind='guide', name='Rental property bookkeeping software guide',
         desc="What rental property bookkeeping software should do, spreadsheet vs software, and a line-by-line Schedule E "
              "worksheet with IRS sources."),
    dict(slug='rental-property-tax-software', kind='guide', name='Rental property tax software guide',
         desc="Rental property tax software vs bookkeeping software: what each does for Schedule E and how to check your totals tie out."),
    dict(slug='landlord-software-comparison', kind='guide', name='Rental property software compared',
         desc="A neutral look at what three landlord tools and a spreadsheet list for Schedule E reports, plans and bank "
              "connections, as of Dec 2026. Not tax advice."),
    dict(slug='schedule-e-expense-categories', kind='guide', name='Schedule E expense categories',
         desc="Each rental expense line on Schedule E (Form 1040), lines 5 through 19, in plain words with IRS sources."),
]
BY_SLUG = {p['slug']: p for p in PAGES}
# Pages that exist under /<prefix>/ in a preview build. Everything else in a preview links to the live path.
PREVIEW_SLUGS = {'calculators', 'about', 'options-tracker', 'estate-sale-settlement-calculator'}

# Contact and publisher. Naming the legal publisher is Nick's decision (Acquisition plan E3, Studio Lead go Dec 15).
# TODO(Nick): the publisher name and a public contact address are not decided. Until they are, both stay None and the
# about page omits those lines. build_about() refuses to write a page that contains a placeholder or TODO marker, and
# tests/test_sitenav.py keeps that true, so a placeholder can never ship.
PUBLISHER_NAME: str | None = None
CONTACT_EMAIL: str | None = None
PLACEHOLDER_RE = re.compile(r'\[\[|\]\]|TODO|PLACEHOLDER|TBD|FIXME|lorem', re.I)

NAV_ATTR = 'data-qu="sitenav"'
NAV_RE = re.compile(r'[ \t]*<nav data-qu="sitenav".*?</nav>\n?', re.S)
STYLE_RE = re.compile(r'[ \t]*<style data-qu="sitenav">.*?</style>\n?', re.S)
NAV_CSS = (
    'nav[data-qu="sitenav"]{margin:0 0 1rem;max-width:48rem}'
    'nav[data-qu="sitenav"] h2{font-size:1rem;margin:0 0 .3rem;line-height:1.25}'
    'nav[data-qu="sitenav"] ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:0 1.1rem}'
    'nav[data-qu="sitenav"] a{display:inline-block;min-height:2.75rem;padding:.7rem 0;line-height:1.3}'
    '@media print{nav[data-qu="sitenav"]{display:none}}'
)

def esc(s: str) -> str:
    return html.escape(s, quote=True)

def href(slug: str, prefix: str = '') -> str:
    if prefix and slug in PREVIEW_SLUGS:
        return f'/{prefix}/{slug}/'
    return f'/{slug}/'

def nav_html(slug: str, prefix: str = '') -> str:
    """The footer block for the page <slug>. Links: hub, up to four other calculators, and the about page."""
    sibs = [p for p in PAGES if p['kind'] == 'calc' and p['slug'] != slug][:SIBLINGS_SHOWN]
    items = [f'<li><a href="{esc(href("calculators", prefix))}">{esc(HUB_ANCHOR)}</a></li>']
    for p in sibs:
        items.append(f'<li><a href="{esc(href(p["slug"], prefix))}">{esc(p["name"])}</a></li>')
    if slug != 'about':
        items.append(f'<li><a href="{esc(href("about", prefix))}">{esc(ABOUT_ANCHOR)}</a></li>')
    return (f'    <nav {NAV_ATTR} aria-labelledby="qu-sitenav-h">\n      <h2 id="qu-sitenav-h">{esc(nav_heading(slug))}</h2>\n'
            '      <ul>\n        ' + '\n        '.join(items) + '\n      </ul>\n    </nav>\n')

def inject(page: str, slug: str, prefix: str = '') -> str:
    """Put the footer block before the last </footer> and its CSS before </head>. Replaces an existing block."""
    page = STYLE_RE.sub('', NAV_RE.sub('', page))
    i = page.rfind('</footer>')
    if i < 0 or page.find('</head>') < 0:
        raise SystemExit(f'sitenav: {slug} has no </footer> or no </head>')
    i = page.rfind('\n', 0, i) + 1  # start of the </footer> line, so the footer tag keeps its own indentation
    page = page[:i] + nav_html(slug, prefix) + page[i:]
    j = page.find('</head>')
    page = page[:j] + f'  <style data-qu="sitenav">{NAV_CSS}</style>\n' + page[j:]
    check_fake_door_free(page, slug)
    return page


def check_fake_door_free(page: str, slug: str) -> None:
    """Studio Lead 2026-12-15: no "free" on the two fake-door pages, including the footer block added here
    (build.py lints the door before this block is injected, so the check lives here)."""
    if slug not in FAKE_DOOR_SLUGS:
        return
    m = FREE_RE.search(page)
    if m:
        ctx = page[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')
        raise SystemExit(f'sitenav: fake-door page {slug} uses "free" (not allowed, footer block included): ...{ctx}...')

def read_tpl(name: str) -> str:
    with open(os.path.join(TPL, name), encoding='utf-8') as f:
        return f.read()

def fill(tpl: str, tokens: dict) -> str:
    for k, v in tokens.items():
        tpl = tpl.replace('{{' + k + '}}', v)
    left = re.findall(r'\{\{[A-Z0-9_]+\}\}', tpl)
    if left:
        raise SystemExit(f'sitenav: unreplaced tokens {left}')
    return tpl

def page_tokens(slug: str, prefix: str, title: str, desc: str, h1: str, body: str, preview: bool) -> dict:
    path = f'/{prefix}/{slug}/' if prefix else f'/{slug}/'
    return {
        'TITLE': esc(title), 'DESCRIPTION': esc(desc), 'CANONICAL': esc(ORIGIN + path),
        'ROBOTS': 'noindex, nofollow' if preview else 'index, follow',
        'OG_TITLE': esc(h1), 'OG_DESCRIPTION': esc(desc),
        'H1': esc(h1), 'BODY': body,
        'SLUG_JS': json.dumps(slug), 'API_JS': json.dumps(API), 'PFX_JS': json.dumps(prefix or ''),
    }

def visible_text(page: str) -> str:
    """What a visitor or a search result can read: page text plus the meta description and og text. No scripts, styles or attribute names."""
    metas = ' '.join(re.findall(r'<meta (?:name="description"|property="og:[a-z]+") content="([^"]*)"', page))
    body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', body) + ' ' + metas)

def check_placeholders(page: str, label: str) -> None:
    """No placeholder, TODO or lorem text in what a visitor can read. Used for every page the builders write."""
    m = PLACEHOLDER_RE.search(visible_text(page))
    if m:
        raise SystemExit(f'{label}: would render a placeholder or TODO marker: {m.group(0)!r}')

# The word "free" on the hub and about page. Allowed only in these exact rendered strings (Acquisition's wording):
# the hub's title, og:title and h1, and the footer heading. Anywhere else on these two pages it fails the build.
FREE_RE = re.compile(r'\bfree\b', re.I)
FREE_ALLOWED = {
    'calculators': (
        '<title>Free Calculators and Guides | Quiet Utilities</title>',
        '<meta property="og:title" content="Free calculators and guides">',
        '<h1>Free calculators and guides</h1>',
    ),
    'about': (),
}

def check_free(page: str, slug: str) -> None:
    rest = page
    for allowed in FREE_ALLOWED[slug] + (f'<h2 id="qu-sitenav-h">{esc(NAV_HEADING)}</h2>',):
        if allowed in rest:
            rest = rest.replace(allowed, '', 1)
    m = FREE_RE.search(rest)
    if m:
        ctx = rest[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')
        raise SystemExit(f'sitenav: {slug} uses "free" outside the allowed strings: ...{ctx}...')

def check_clean(page: str, slug: str) -> None:
    check_placeholders(page, f'sitenav: {slug}')
    check_free(page, slug)
    text = visible_text(page)
    if not CONTACT_EMAIL and re.search(r'[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}', text, re.I):
        raise SystemExit(f'sitenav: {slug} shows an email address but CONTACT_EMAIL is not set')

def build_hub(prefix: str = '') -> str:
    preview = bool(prefix)
    groups = (('Calculators and tools', 'calc'), ('Guides', 'guide'))
    parts = []
    for heading, kind in groups:
        lis = []
        for p in PAGES:
            if p['kind'] != kind:
                continue
            lis.append(f'      <li><h3><a href="{esc(hub_link(p["slug"], prefix))}">{esc(p["name"])}</a></h3><p>{esc(p["desc"])}</p></li>')
        parts.append(f'    <section>\n    <h2>{esc(heading)}</h2>\n    <ul class="cards">\n' + '\n'.join(lis) + '\n    </ul>\n    </section>')
    body = ('    <p class="lede">Quiet Utilities publishes calculators, a spreadsheet and plain-language guides. Anything you type into a '
            'calculator stays in your browser. This is education only, not tax, legal or investment advice.</p>\n'
            + '\n'.join(parts) + '\n')
    tokens = page_tokens('calculators', prefix, 'Free Calculators and Guides | Quiet Utilities',
                         'Calculators, a spreadsheet and guides from Quiet Utilities: options in net worth, estate sale settlements, '
                         'rental property cash flow and depreciation, Schedule E, and DRIP and ESPP cost basis.',
                         'Free calculators and guides', body, preview)
    tokens['ABOUT_HREF'] = esc(href('about', prefix))
    tokens['ABOUT_ANCHOR'] = esc(ABOUT_ANCHOR)
    out = fill(read_tpl('page.html'), tokens)
    # Studio Lead 2026-12-15: 44px tap target for the hub card title links. Hub only (/about/ shares page.html).
    assert out.count('</head>') == 1
    out = out.replace('</head>', '  <style data-qu="hub-tap">.cards h3 a{display:inline-block;padding:.75rem 0;margin:-.75rem 0}</style>\n</head>', 1)
    check_clean(out, 'calculators')
    return out

def build_about(prefix: str = '') -> str:
    preview = bool(prefix)
    opt_rm, est_rm = '/options-tracker/remove/', '/estate-sale-settlement-calculator/remove/'
    pub = ''
    if PUBLISHER_NAME:
        pub = f'    <p>Published by {esc(PUBLISHER_NAME)}.</p>\n'
    contact = ("    <p>This site does not publish a contact address yet. If you want your email removed from a list, use the remove "
               "form for the page where you joined.</p>\n")
    if CONTACT_EMAIL:
        contact = f'    <p>To contact us, email {esc(CONTACT_EMAIL)}.</p>\n'
    body = (
        '    <p class="lede">Quiet Utilities publishes small calculators, a spreadsheet and guides, and tests interest in a few '
        'apps that are not built yet. When a page has a launch list for an app that is not built, it says so near the top.</p>\n'
        + pub +
        '    <section>\n    <h2>What we store</h2>\n'
        '    <ul>\n'
        '      <li>When you load a page or press a button, we record the page, the button, and where you came from: the referring '
        "site's name and any utm tags. We do not record your IP address or browser details.</li>\n"
        '      <li>No cookies are set. Your browser keeps one small flag saying it has visited a page, and nothing else, so we can '
        'count unique visits.</li>\n'
        '      <li>What you type into a calculator stays in your browser.</li>\n'
        "      <li>If you submit your email to a launch list, we store it with the page you submitted from, and we'll only email you "
        "about that app's launch.</li>\n"
        '    </ul>\n    </section>\n'
        '    <section>\n    <h2>How to be removed</h2>\n'
        f'    <p>Enter your email on the remove page for the list you joined: <a href="{esc(href("options-tracker", prefix))}remove/">options tracker</a> '
        f'or <a href="{esc(href("estate-sale-settlement-calculator", prefix))}remove/">estate sale settlement calculator</a>. '
        'You see the same confirmation whether or not the email was on the list. Other pages with an email form link to their own remove page.</p>\n'
        '    </section>\n'
        '    <section>\n    <h2>Contact</h2>\n' + contact + '    </section>\n'
    )
    tokens = page_tokens('about', prefix, 'About Quiet Utilities and Privacy | Quiet Utilities',
                         'What Quiet Utilities stores when you visit a page, how a launch-list email is used, and how to ask to be removed.',
                         'About Quiet Utilities and privacy', body, preview)
    tokens['ABOUT_HREF'] = esc(href('about', prefix))
    tokens['ABOUT_ANCHOR'] = esc(ABOUT_ANCHOR)
    out = inject(fill(read_tpl('page.html'), tokens), 'about', prefix)
    check_clean(out, 'about')
    return out

def write(repo: str, url_path: str, text: str) -> None:
    dest = os.path.join(repo, url_path.strip('/'))
    os.makedirs(dest, exist_ok=True)
    with open(os.path.join(dest, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(text if text.endswith('\n') else text + '\n')

def sitemap_set(repo: str, slug: str, lastmod: str) -> None:
    """Add the page to sitemap.xml, or move its lastmod. One entry per URL."""
    path = os.path.join(repo, 'sitemap.xml')
    with open(path, encoding='utf-8') as f:
        xml = f.read()
    loc = f'{ORIGIN}/{slug}/'
    entry = f'  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod></url>\n'
    pat = re.compile(r'  <url><loc>' + re.escape(loc) + r'</loc>.*?</url>\n')
    if pat.search(xml):
        xml = pat.sub(entry, xml)
    else:
        if '</urlset>' not in xml:
            raise SystemExit('sitemap.xml has no </urlset>')
        xml = xml.replace('</urlset>', entry + '</urlset>', 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)

def exp_lastmod_set(repo: str, slug: str, lastmod: str) -> None:
    """exp/build.py keeps each page's sitemap date in exp/lastmod.json; keep it in step so a rebuild does not move it back."""
    path = os.path.join(repo, 'exp', 'lastmod.json')
    if not os.path.isfile(path):
        return
    with open(path, encoding='utf-8') as f:
        lm = json.load(f)
    if slug in lm:
        lm[slug]['lastmod'] = lastmod
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(lm, f, indent=2, sort_keys=True)

def main() -> None:
    ap = argparse.ArgumentParser(description='Build the quietutilities.com hub, about page and footer block')
    ap.add_argument('mode', choices=('preview', 'live'))
    ap.add_argument('repo')
    ap.add_argument('--prefix')
    ap.add_argument('--lastmod', help='sitemap lastmod for the pages this run changes, YYYY-MM-DD (live only)')
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    if not os.path.isdir(repo):
        raise SystemExit(f'repo not found: {repo}')
    if a.mode == 'preview':
        if not a.prefix or not PREFIX_RE.match(a.prefix):
            raise SystemExit('preview mode requires --prefix preview-xxxx')
        write(repo, f'/{a.prefix}/calculators/', build_hub(a.prefix))
        write(repo, f'/{a.prefix}/about/', build_about(a.prefix))
        print('built preview', f'/{a.prefix}/calculators/', f'/{a.prefix}/about/')
        return
    if a.prefix:
        raise SystemExit('do not pass --prefix in live mode')
    lastmod = a.lastmod
    if not lastmod or not DATE_RE.match(lastmod):
        raise SystemExit('live mode needs --lastmod YYYY-MM-DD')
    write(repo, '/calculators/', build_hub())
    write(repo, '/about/', build_about())
    sitemap_set(repo, 'calculators', lastmod)
    sitemap_set(repo, 'about', lastmod)
    for p in PAGES:
        f = os.path.join(repo, p['slug'], 'index.html')
        with open(f, encoding='utf-8') as fh:
            old = fh.read()
        new = inject(old, p['slug'])
        if new != old:
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(new)
            sitemap_set(repo, p['slug'], lastmod)
            exp_lastmod_set(repo, p['slug'], lastmod)
    print('built live /calculators/ /about/ and the footer block on', len(PAGES), 'pages')

if __name__ == '__main__':
    main()
