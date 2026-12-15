#!/usr/bin/env python3
"""Build a quietutilities.com fake-door test from tests/<slug>.json.

usage:
  build.py preview <repo_dir> --prefix preview-xxxx [slug ...]
  build.py live     <repo_dir> [slug ...]
  build.py preview  <repo_dir> --prefix preview-xxxx --config tests/_example.json

preview: /<prefix>/<slug>/ and /<prefix>/<slug>/remove/ with noindex, nofollow.
         Does not write sitemap.xml, robots.txt, or the IndexNow key.
live:    /<slug>/ with noindex, follow; /<slug>/remove/ with noindex.
         The privacy line's visible remove URL and href are the final path
         (/<slug>/remove/), never a /preview-xxxx/ path. The fake door is
         omitted from the sitemap. This script does not rewrite robots.txt
         (the landlord-books build owns it).

SEO mode ("seo": true in the config, only allowed with a "calculator" block):
         live door is "index, follow", self-canonical, and gets one sitemap.xml
         entry (added once; --lastmod sets the date). Previews stay
         "noindex, nofollow"; the remove page stays noindex.

Calculator pages ("calculator" block): built from tpl/calculator.html plus
         calc/<partial>.{calc,math,after-price,after-form}.html and calc/<partial>.js.
         The word "free" is allowed only in the calculator heading, written
         "Free <what it computes> calculator", with no price or offer words in
         it or in the note under it. Everything else on the page stays linted.

Configs in tests/_*.json are samples and are not built unless --config is passed
or the slug is named on the command line and only exists in a _*.json file.
"""
from __future__ import annotations

import argparse, datetime, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sitenav

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'tpl')
TESTS = os.path.join(HERE, 'tests')
CALC = os.path.join(HERE, 'calc')
ORIGIN = 'https://quietutilities.com'
SLUG_RE = re.compile(r'^[a-z][a-z0-9-]{0,38}$')
PLAN_RE = re.compile(r'^[a-z0-9][a-z0-9_-]{0,19}$')
PREFIX_RE = re.compile(r'^preview-[a-z0-9]{2,16}$')
EMAIL_RE = re.compile(r'[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}', re.I)
BANNED_RE = re.compile(r'\b(free|download|install|pre-order|preorder|reserve)\b', re.I)
# "free" allowlist: allowed only in the calculator heading of a page that has a working
# calculator, as "Free <what it computes> calculator", with no price or offer words in it
# or in the note under it. Every other use of "free" stays banned.
CALC_HEADING_RE = re.compile(r'^Free [A-Za-z][A-Za-z \-]{2,80} calculator$')
PRICEY_RE = re.compile(
    r'[$€£%\d]|\b(price|priced|prices|pricing|cost|costs|trial|offer|offers|plan|plans|month|monthly|'
    r'year|yearly|annual|annually|forever|discount|off|deal|subscription|subscriber|subscribers|member|members|'
    r'customer|customers|signup|upgrade|premium|pay|paid|charge|charged)\b',
    re.I)
# Offer words and phrases added after QA (Dec 14). Word boundaries, case-insensitive, so
# "salesperson" or "savings" do not match. Checked only in the calculator heading and the note
# under it, like PRICEY_RE.
OFFER_RE = re.compile(
    r'\b(limited[ -]time|sales?|bonus(?:es)?|gifts?|coupons?|promo|unlimited|save|cheap|' +
    r'no[ -]credit[ -]card|no[ -]strings(?:[ -]attached)?|giveaways?|today[ -]only)\b',
    re.I)
# "estate sale" names the kind of sale the estate calculator settles; it is not an offer.
# Only that exact phrase (space or hyphen) is exempt from the "sale" check.
ESTATE_SALE_RE = re.compile(r'\bestate[ -]sales?\b', re.I)
EXAMPLE_EMAIL = 'name@example.com'  # the one address allowed in the invalid-email message
SITEMAP_RE = re.compile(r'<loc>([^<]+)</loc>')
REQUIRED_BANNER = (
    'Not built yet.',
    "Nothing is charged, and we won't ask for payment details.",
)
REQUIRED_PRIVACY = 'You can ask to be removed anytime at '
REQUIRED_REMOVE = "If that email was on the list, it's been removed."
RESERVED = {
    'converter', 'ntfs', 'iphone-backup', 'fake-door',
    'rental-property-bookkeeping-software', 'rental-property-tax-software',
    'landlord-books',  # stays on the dedicated landlord-books build
    'rental-property-spreadsheet', 'rental-property-depreciation-calculator',  # exp/ channel-experiment pages
    'landlord-software-comparison', 'schedule-e-expense-categories',
    'rental-property-cash-flow-calculator', 'drip-espp-cost-basis',  # exp/ lead-magnet pages (lm1, lm2)
    'calculators', 'about',  # sitenav.py hub and about page
}

def esc(s: str) -> str:
    return html.escape(s, quote=True)

def load_json(path: str) -> dict:
    with open(path, encoding='utf-8') as f:
        return json.load(f)

def discover_config(slug: str) -> str:
    direct = os.path.join(TESTS, f'{slug}.json')
    if os.path.isfile(direct):
        return direct
    for name in sorted(os.listdir(TESTS)):
        if name.startswith('_') and name.endswith('.json'):
            path = os.path.join(TESTS, name)
            try:
                data = load_json(path)
            except Exception:
                continue
            if data.get('slug') == slug:
                return path
    raise SystemExit(f'no config for slug {slug!r} in {TESTS}')

def all_slugs() -> list[str]:
    out = []
    for name in sorted(os.listdir(TESTS)):
        if name.startswith('_') or not name.endswith('.json'):
            continue
        data = load_json(os.path.join(TESTS, name))
        if (data.get('status') or '').strip().lower() == 'parked':
            continue
        out.append(data['slug'])
    return out

def free_heading_ok(heading: str, note: str) -> list[str]:
    """Return the reasons the "free" allowlist does not apply (empty list means allowed)."""
    errors = []
    if not CALC_HEADING_RE.match(heading):
        errors.append('calculator heading must read "Free <what it computes> calculator"')
    rest = re.sub(r'^Free ', '', heading)
    if BANNED_RE.search(rest):
        errors.append('calculator heading has a second banned word')
    if PRICEY_RE.search(heading) or OFFER_RE.search(ESTATE_SALE_RE.sub(' ', heading)):
        errors.append('calculator heading has a price or offer word')
    if BANNED_RE.search(note) or PRICEY_RE.search(note) or OFFER_RE.search(ESTATE_SALE_RE.sub(' ', note)):
        errors.append('the line under the calculator heading has a banned, price or offer word')
    return errors

def lint(text: str, label: str, require_disclaimer: bool, disclaimer: str | None,
         free_heading: str | None = None) -> None:
    text = html.unescape(text)
    errors = []
    scan = text
    if free_heading is not None:
        needle = f'<h2 id="calc-heading">{free_heading}</h2>'
        if text.count(needle) != 1:
            errors.append('calculator heading must appear exactly once')
        scan = text.replace(needle, '')
    if require_disclaimer and not (disclaimer or '').strip():
        errors.append('missing disclaimer')
    if require_disclaimer:
        for phrase in REQUIRED_BANNER:
            if phrase not in text:
                errors.append(f'missing banner phrase: {phrase!r}')
        if REQUIRED_PRIVACY not in text:
            errors.append('missing privacy removal line')
    if 'remove' in label.lower() and REQUIRED_REMOVE not in text:
        errors.append('missing constant remove reply')
    m = EMAIL_RE.search(scan.replace(EXAMPLE_EMAIL, ''))
    if m:
        errors.append(f'email address found: {m.group(0)}')
    m = sitenav.PLACEHOLDER_RE.search(sitenav.visible_text(text))
    if m:
        errors.append(f'placeholder or TODO marker found: {m.group(0)!r}')
    m = BANNED_RE.search(scan)
    if m:
        errors.append(f'banned word found: {m.group(0)!r}')
    if errors:
        raise SystemExit(f'lint failed for {label}:\n  - ' + '\n  - '.join(errors))

def features_html(items: list, level: str = 'h2') -> str:
    if not items:
        raise SystemExit('features: need at least one planned feature')
    parts = []
    for item in items:
        title = (item.get('title') or '').strip()
        body = (item.get('body') or '').strip()
        if not title or not body:
            raise SystemExit('features: each item needs title and body')
        parts.append(
            f'    <li><{level}>{esc(title)} <span class="tag">Planned</span></{level}>'
            f'<p>{esc(body)}</p></li>'
        )
    return '\n'.join(parts)

def plans_html(plans: list) -> str:
    if not plans:
        raise SystemExit('plans: need at least one price point')
    parts = []
    for i, plan in enumerate(plans):
        pid = (plan.get('id') or '').strip()
        label = (plan.get('label') or '').strip()
        if not PLAN_RE.match(pid):
            raise SystemExit(f'plans: invalid id {pid!r}')
        if not label:
            raise SystemExit('plans: each plan needs a label')
        attr_id = ' id="intent"' if i == 0 else ''
        parts.append(
            f'    <button type="button" class="btn intent"{attr_id} '
            f'data-tier="{esc(pid)}">{esc(label)}</button>'
        )
    return '\n'.join(parts)

def comparison_html(cmp: dict | None) -> str:
    if not cmp:
        return ''
    heading = (cmp.get('heading') or 'How this is meant to compare').strip()
    as_of = (cmp.get('as_of') or '').strip()
    source = (cmp.get('source') or '').strip()
    columns = cmp.get('columns') or []
    rows = cmp.get('rows') or []
    if len(columns) < 2 or not rows or not as_of or not source:
        raise SystemExit('comparison: need heading columns, rows, as_of, and source')
    head = ''.join(f'<th>{esc(c)}</th>' for c in columns)
    body = []
    for row in rows:
        if not isinstance(row, list) or len(row) != len(columns):
            raise SystemExit('comparison: each row must match the column count')
        tds = []
        for i, cell in enumerate(row):
            if i == 0:
                tds.append(f'<td>{esc(cell)}</td>')
            else:
                tds.append(f'<td data-label="{esc(columns[i])}">{esc(cell)}</td>')
        body.append('<tr>' + ''.join(tds) + '</tr>')
    asof = f'Figures as of {esc(as_of)}. {esc(source)}'
    return (
        f'  <section class="compare">\n'
        f'    <h2>{esc(heading)}</h2>\n'
        f'    <p class="asof">{asof}</p>\n'
        f'    <div class="tablewrap"><table class="stack">\n'
        f'      <thead><tr>{head}</tr></thead>\n'
        f'      <tbody>\n        ' + '\n        '.join(body) + '\n      </tbody>\n'
        f'    </table></div>\n'
        f'  </section>\n'
    )

def sourced_notes_html(notes) -> str:
    if not notes:
        return ''
    if not isinstance(notes, list):
        raise SystemExit('sourced_notes: must be a list')
    parts = []
    for note in notes:
        text = (note.get('text') or '').strip()
        link = (note.get('link') or '').strip()
        label = (note.get('link_label') or link).strip()
        as_of = (note.get('as_of') or '').strip()
        if not text or not link or not as_of:
            raise SystemExit('sourced_notes: each note needs text, link, and as_of')
        if not link.startswith('https://'):
            raise SystemExit(f'sourced_notes: link must be https: {link!r}')
        host = link.split('/')[2].lower()
        if not (host == 'irs.gov' or host.endswith('.gov')):
            raise SystemExit(f'sourced_notes: tax facts must be on a .gov host: {link}')
        if as_of not in text:
            raise SystemExit(f'sourced_notes: as_of {as_of!r} must appear in the note text')
        parts.append(
            f'<p>{esc(text)} <a href="{esc(link)}" rel="noopener">{esc(label)}</a>.</p>'
        )
    return '  <aside class="sourced">\n    ' + '\n    '.join(parts) + '\n  </aside>\n'


def more_html(more: dict | None) -> str:
    if not more:
        return ''
    href = (more.get('href') or '').strip()
    text = (more.get('text') or '').strip()
    if not text or not href.startswith('/'):
        raise SystemExit('more_link: need text and a root-relative href')
    return f'  <p><a class="more" href="{esc(href)}">{esc(text)}</a></p>\n'

def status_text(mid: str) -> str:
    mid = (mid or '').strip()
    if not mid:
        mid = 'This page is an interest list.'
    if not mid.endswith('.'):
        mid += '.'
    return f"{REQUIRED_BANNER[0]} {mid} {REQUIRED_BANNER[1]}"

def js_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=True)

def read_partial(name: str, ext: str, required: bool) -> str:
    if not SLUG_RE.match(name):
        raise SystemExit(f'calculator.partial: invalid name {name!r}')
    path = os.path.join(CALC, f'{name}.{ext}')
    if not os.path.isfile(path):
        if required:
            raise SystemExit(f'calculator partial missing: {path}')
        return ''
    with open(path, encoding='utf-8') as f:
        return f.read().rstrip('\n') + '\n'

SENTENCE_SPLIT_RE = re.compile(r'(?<=[.!?])\s+')

def qa_html(items) -> str:
    """Short visible Q and A (calculator pages only). Each answer is 2 to 3 sentences. No FAQ schema."""
    if not items:
        return ''
    if not isinstance(items, list):
        raise SystemExit('qa: must be a list')
    parts = []
    for item in items:
        q = (item.get('q') or '').strip()
        a = (item.get('a') or '').strip()
        if not q or not a:
            raise SystemExit('qa: each item needs q and a')
        n = len([s for s in SENTENCE_SPLIT_RE.split(a) if s.strip()])
        if not 2 <= n <= 3:
            raise SystemExit(f'qa: the answer to {q!r} must be 2 to 3 sentences, found {n}')
        parts.append(f'    <h3>{esc(q)}</h3>\n    <p>{esc(a)}</p>')
    return ('  <section class="qa narrow" id="questions">\n    <h2>Questions and answers</h2>\n' + '\n'.join(parts) + '\n  </section>\n')

def calc_tokens(cfg: dict, calc: dict, tokens: dict) -> tuple[dict, str | None]:
    """Extra tokens for tpl/calculator.html. Returns (tokens, heading that needs the free allowlist or None)."""
    name = (calc.get('partial') or '').strip()
    heading = (calc.get('heading') or '').strip()
    note = (calc.get('note') or '').strip()
    noscript = (calc.get('noscript') or '').strip()
    capture_line = (calc.get('capture_line') or '').strip()
    if not (name and heading and note and noscript and capture_line):
        raise SystemExit('calculator: partial, heading, note, noscript and capture_line are required')
    free_heading = None
    # Studio Lead 2026-12-15: "free" is removed from the fake-door pages, so a calculator heading with "free" is refused.
    if re.search(r'\bfree\b', heading, re.I):
        raise SystemExit('calculator heading not allowed to use "free" (Studio Lead 2026-12-15: no "free" on fake-door pages)')
    if BANNED_RE.search(heading):
        raise SystemExit(f'calculator heading has a banned word: {BANNED_RE.search(heading).group(0)!r}')
    if PRICEY_RE.search(heading) or OFFER_RE.search(ESTATE_SALE_RE.sub(' ', heading)):
        raise SystemExit('calculator heading not allowed: price or offer word in the calculator heading')
    if BANNED_RE.search(note) or PRICEY_RE.search(note) or OFFER_RE.search(ESTATE_SALE_RE.sub(' ', note)):
        # Studio Lead 2026-12-15: headings no longer say "free"; the line under the heading keeps the same word checks.
        raise SystemExit('calculator: the line under the calculator heading has a banned, price or offer word')
    disclaimer = (cfg.get('disclaimer') or '').strip()
    under_form = (f'    <p class="disc">{esc(disclaimer)}</p>\n'
                  if calc.get('disclaimer_under_form') else '')
    with open(os.path.join(TPL, 'calc-common.js'), encoding='utf-8') as f:
        common_js = f.read().rstrip('\n')
    out = dict(tokens)
    out.update({
        'CALC_HEADING': esc(heading),
        'CALC_NOTE': esc(note),
        'NOSCRIPT': esc(noscript),
        'CALC_HTML': read_partial(name, 'calc.html', True),
        'MATH_HTML': read_partial(name, 'math.html', True),
        'QA_HTML': qa_html(cfg.get('qa')),
        'AFTER_PRICE_HTML': read_partial(name, 'after-price.html', False),
        'AFTER_FORM_HTML': read_partial(name, 'after-form.html', False),
        'EXTRA_CSS': read_partial(name, 'css', False),
        'PRINT_HTML': read_partial(name, 'print.html', False),
        'FEATURES_HEADING': esc((calc.get('features_heading') or 'What the planned tool adds').strip()),
        'FEATURES': features_html(cfg.get('features') or [], 'h3'),
        'FORM_HEADING': esc((calc.get('form_heading') or 'Join the launch list').strip()),
        # Fix 3 (UX PASS 2026-12-15): heading and button are set per page; defaults keep the old wording.
        'CAPTURE_HEADING': esc((calc.get('capture_heading') or calc.get('form_heading') or 'Join the launch list').strip()),
        'FORM_BUTTON': esc((calc.get('form_button') or calc.get('form_heading') or 'Join the launch list').strip()),
        'CAPTURE_LINE': esc(capture_line),
        'FORM_DISCLAIMER': under_form,
        'COMMON_JS': common_js,
        'CALC_JS': read_partial(name, 'js', True).rstrip('\n'),
    })
    return out, free_heading

def render_test(cfg: dict, mode: str, prefix: str | None) -> tuple[str, str, str, str]:
    slug = (cfg.get('slug') or '').strip()
    if not SLUG_RE.match(slug) or slug in RESERVED:
        raise SystemExit(f'invalid or reserved slug: {slug!r}')
    name = (cfg.get('name') or '').strip()
    if not name:
        raise SystemExit('name is required')
    for key in ('pass_bar', 'kill_bar', 'readout'):
        if not str(cfg.get(key) or '').strip():
            raise SystemExit(f'{key} is required (record it even though it is not shown on the page)')
    disclaimer = (cfg.get('disclaimer') or '').strip()
    if not disclaimer:
        raise SystemExit('disclaimer is required')

    base_path = f'/{prefix}/{slug}' if prefix else f'/{slug}'
    door_path = base_path + '/'
    remove_path = base_path + '/remove/'
    calc = cfg.get('calculator')
    seo = cfg.get('seo') is True
    if seo and not calc:
        raise SystemExit('seo mode needs a working calculator; pages without one stay noindex')
    if mode == 'preview':
        robots_door = 'noindex, nofollow'
    else:
        robots_door = 'index, follow' if seo else 'noindex, follow'
    robots_remove = 'noindex, nofollow' if mode == 'preview' else 'noindex'

    title = (cfg.get('title') or f'{name} | Quiet Utilities').strip()
    description = (cfg.get('description') or '').strip()
    if not description:
        raise SystemExit('description is required')
    og_title = (cfg.get('og_title') or name).strip()
    og_desc = (cfg.get('og_description') or description).strip()
    eyebrow = (cfg.get('eyebrow') or '').strip()
    promise = (cfg.get('promise') or '').strip()
    if not promise:
        raise SystemExit('promise is required')
    price_heading = (cfg.get('price_heading') or 'Intended price').strip()
    price_body = (cfg.get('price_body') or '').strip()
    if not price_body:
        raise SystemExit('price_body is required')
    footer_legal = (cfg.get('footer_legal') or '').strip()
    if not footer_legal:
        raise SystemExit('footer_legal is required')
    plans = cfg.get('plans') or []
    default_tier = plans[0]['id'] if plans else ''

    remove_url = ORIGIN + remove_path
    tokens = {
        'TITLE': esc(title),
        'DESCRIPTION': esc(description),
        'CANONICAL': esc(ORIGIN + door_path),
        'ROBOTS': esc(robots_door),
        'OG_TITLE': esc(og_title),
        'OG_DESCRIPTION': esc(og_desc),
        'EYEBROW': esc(eyebrow),
        'H1': esc(name),
        'PROMISE': esc(promise),
        'STATUS': esc(status_text(cfg.get('status_mid') or '')),
        'FEATURES': features_html(cfg.get('features') or []),
        'COMPARISON': comparison_html(cfg.get('comparison')),
        'PRICE_HEADING': esc(price_heading),
        'PRICE_BODY': esc(price_body),
        'PLAN_BUTTONS': '' if calc else plans_html(plans),
        'DISCLAIMER': esc(disclaimer),
        'REMOVE_HREF': esc(remove_path),
        'REMOVE_URL': esc(remove_url),
        'SOURCED_NOTES': sourced_notes_html(cfg.get('sourced_notes')),
        'MORE': more_html(cfg.get('more_link')),
        'FOOTER_LEGAL': esc(footer_legal),
        'SLUG_JS': js_str(slug),
        'DEFAULT_TIER_JS': js_str(default_tier),
    }
    free_heading = None
    if calc:
        tokens, free_heading = calc_tokens(cfg, calc, tokens)
    door = open(os.path.join(TPL, 'calculator.html' if calc else 'fake-door.html'), encoding='utf-8').read()
    for k, v in tokens.items():
        door = door.replace('{{' + k + '}}', v)
    leftover = re.findall(r'\{\{[A-Z0-9_]+\}\}', door)
    if leftover:
        raise SystemExit(f'unreplaced tokens in fake door: {leftover}')

    rem_tokens = {
        'NAME': esc(name),
        'CANONICAL': esc(ORIGIN + remove_path),
        'ROBOTS': esc(robots_remove),
        'BACK_HREF': esc(door_path),
        'SLUG_JS': js_str(slug),
    }
    rem = open(os.path.join(TPL, 'remove.html'), encoding='utf-8').read()
    for k, v in rem_tokens.items():
        rem = rem.replace('{{' + k + '}}', v)
    leftover = re.findall(r'\{\{[A-Z0-9_]+\}\}', rem)
    if leftover:
        raise SystemExit(f'unreplaced tokens in remove: {leftover}')

    if mode == 'live' and ('/preview-' in door or '/preview-' in rem):
        raise SystemExit(
            f"{slug}: live HTML must not contain a /preview- path; "
            f"the privacy line URL and href must be the final /{slug}/remove/ path"
        )

    # Lint page text, not the raw config keys that never appear (pass_bar etc. stay off the page).
    lint(door, f'{slug} fake door', True, disclaimer, free_heading)
    lint(rem, f'{slug} remove', False, None)
    return door_path, remove_path, door, rem

def sitemap_add(repo: str, loc: str, lastmod: str) -> bool:
    """Add one <url> entry to sitemap.xml if it is not there. Returns True if the file changed."""
    path = os.path.join(repo, 'sitemap.xml')
    with open(path, encoding='utf-8') as f:
        xml = f.read()
    if loc in SITEMAP_RE.findall(xml):
        return False
    if '</urlset>' not in xml:
        raise SystemExit('sitemap.xml has no </urlset>')
    entry = f'  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod></url>\n'
    xml = xml.replace('</urlset>', entry + '</urlset>', 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)
    return True

def write_page(repo: str, url_path: str, html_text: str) -> str:
    rel = url_path.strip('/')
    parts = rel.split('/')
    if parts[-1] != 'remove':  # door pages get the shared footer block; remove pages stay as they are
        prefix = parts[0] if parts[0].startswith('preview-') else ''
        html_text = sitenav.inject(html_text, parts[-1], prefix)
    dest = os.path.join(repo, rel)
    os.makedirs(dest, exist_ok=True)
    out = os.path.join(dest, 'index.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html_text)
        if not html_text.endswith('\n'):
            f.write('\n')
    return out

def main() -> None:
    ap = argparse.ArgumentParser(description='Build quietutilities.com fake-door tests')
    ap.add_argument('mode', choices=('preview', 'live'))
    ap.add_argument('repo')
    ap.add_argument('--prefix', help='preview path prefix, e.g. preview-c4e1')
    ap.add_argument('--config', help='explicit config path (for _example.json)')
    ap.add_argument('--lastmod', help='sitemap lastmod for seo pages, YYYY-MM-DD (default: today)')
    ap.add_argument('slugs', nargs='*')
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    if not os.path.isdir(repo):
        raise SystemExit(f'repo not found: {repo}')

    prefix = args.prefix
    if args.mode == 'preview':
        if not prefix or not PREFIX_RE.match(prefix):
            raise SystemExit('preview mode requires --prefix preview-xxxx (2-16 alphanumeric chars after preview-)')
    else:
        if prefix:
            raise SystemExit('do not pass --prefix in live mode')
        prefix = None

    configs = []
    if args.config:
        configs.append(args.config)
    elif args.slugs:
        configs.extend(discover_config(s) for s in args.slugs)
    else:
        slugs = all_slugs()
        if not slugs:
            raise SystemExit('no tests/*.json configs to build (pass --config for a sample)')
        configs.extend(discover_config(s) for s in slugs)

    built = []
    for path in configs:
        cfg = load_json(path)
        if (cfg.get('status') or '').strip().lower() == 'parked':
            raise SystemExit(f"{cfg.get('slug')!r} is parked; not building. Use a non-parked config.")
        door_path, remove_path, door, rem = render_test(cfg, args.mode, prefix)
        write_page(repo, door_path, door)
        write_page(repo, remove_path, rem)
        built.append(door_path)
        built.append(remove_path)
        if args.mode == 'live' and cfg.get('seo') is True:
            lastmod = args.lastmod or datetime.date.today().isoformat()
            if not re.match(r'^\d{4}-\d{2}-\d{2}$', lastmod):
                raise SystemExit('--lastmod must be YYYY-MM-DD')
            if sitemap_add(repo, ORIGIN + door_path, lastmod):
                built.append('sitemap.xml')
    print('built', args.mode, ' '.join(built))

if __name__ == '__main__':
    main()
