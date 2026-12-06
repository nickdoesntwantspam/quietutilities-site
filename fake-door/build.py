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
         omitted from the sitemap. This script does not rewrite sitemap.xml
         or robots.txt (the landlord-books build owns those).

Configs in tests/_*.json are samples and are not built unless --config is passed
or the slug is named on the command line and only exists in a _*.json file.
"""
from __future__ import annotations

import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'tpl')
TESTS = os.path.join(HERE, 'tests')
ORIGIN = 'https://quietutilities.com'
SLUG_RE = re.compile(r'^[a-z][a-z0-9-]{0,38}$')
PLAN_RE = re.compile(r'^[a-z0-9][a-z0-9_-]{0,19}$')
PREFIX_RE = re.compile(r'^preview-[a-z0-9]{2,16}$')
EMAIL_RE = re.compile(r'[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}', re.I)
BANNED_RE = re.compile(r'\b(free|download|install|pre-order|preorder|reserve)\b', re.I)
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
    'rental-property-cash-flow-calculator', 'how-to-figure-cost-basis',  # exp/ lead-magnet pages (lm1, lm2)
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

def lint(text: str, label: str, require_disclaimer: bool, disclaimer: str | None) -> None:
    text = html.unescape(text)
    errors = []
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
    m = EMAIL_RE.search(text)
    if m:
        errors.append(f'email address found: {m.group(0)}')
    m = BANNED_RE.search(text)
    if m:
        errors.append(f'banned word found: {m.group(0)!r}')
    if errors:
        raise SystemExit(f'lint failed for {label}:\n  - ' + '\n  - '.join(errors))

def features_html(items: list) -> str:
    if not items:
        raise SystemExit('features: need at least one planned feature')
    parts = []
    for item in items:
        title = (item.get('title') or '').strip()
        body = (item.get('body') or '').strip()
        if not title or not body:
            raise SystemExit('features: each item needs title and body')
        parts.append(
            f'    <li><h2>{esc(title)} <span class="tag">Planned</span></h2>'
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
    robots_door = 'noindex, nofollow' if mode == 'preview' else 'noindex, follow'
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
        'PLAN_BUTTONS': plans_html(plans),
        'DISCLAIMER': esc(disclaimer),
        'REMOVE_HREF': esc(remove_path),
        'REMOVE_URL': esc(remove_url),
        'SOURCED_NOTES': sourced_notes_html(cfg.get('sourced_notes')),
        'MORE': more_html(cfg.get('more_link')),
        'FOOTER_LEGAL': esc(footer_legal),
        'SLUG_JS': js_str(slug),
        'DEFAULT_TIER_JS': js_str(default_tier),
    }
    door = open(os.path.join(TPL, 'fake-door.html'), encoding='utf-8').read()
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
    lint(door, f'{slug} fake door', True, disclaimer)
    lint(rem, f'{slug} remove', False, None)
    return door_path, remove_path, door, rem

def write_page(repo: str, url_path: str, html_text: str) -> str:
    rel = url_path.strip('/')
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
    print('built', args.mode, ' '.join(built))

if __name__ == '__main__':
    main()
