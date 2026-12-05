#!/usr/bin/env python3
"""Build the quietutilities.com channel-experiment pages (L-E1, L-E8, ...).

usage:
  build.py preview <repo_dir> --prefix preview-xxxx [page ...]
  build.py live    <repo_dir> [page ...]

preview: /<prefix>/<slug>/ and /<prefix>/<slug>/remove/, noindex, nofollow. Writes no sitemap, robots, or key file.
live:    indexable pages (index, follow) and their remove pages (noindex, follow); adds the indexable pages to sitemap.xml
         (existing entries are kept; lastmod changes only when the page's content hash changes, see exp/lastmod.json).
Pages: le1 le8 le4   (le3 le4 are added as they are built)
"""
import sys, os, re, json, hashlib, datetime, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import le1, le8, le4, le3
from lib import ORIGIN
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = {'le1': le1, 'le8': le8, 'le4': le4, 'le3': le3}
PREFIX_RE = re.compile(r'^preview-[a-z0-9]{2,16}$')

ap = argparse.ArgumentParser()
ap.add_argument('mode', choices=['preview', 'live'])
ap.add_argument('repo')
ap.add_argument('--prefix')
ap.add_argument('pages', nargs='*')
a = ap.parse_args()
if a.mode == 'preview' and not (a.prefix and PREFIX_RE.match(a.prefix)):
    raise SystemExit('preview needs --prefix preview-xxxx')
names = a.pages or list(PAGES)
base = f'/{a.prefix}' if a.mode == 'preview' else ''
robots_page = 'noindex, nofollow' if a.mode == 'preview' else 'index, follow'
rm_robots = 'noindex, nofollow' if a.mode == 'preview' else 'noindex, follow'

def write(repo, path, content, binary=False):
    d = os.path.join(repo, path.strip('/'))
    if path.endswith('/'):
        os.makedirs(d, exist_ok=True); d = os.path.join(d, 'index.html')
    else:
        os.makedirs(os.path.dirname(d), exist_ok=True)
    open(d, 'wb' if binary else 'w', **({} if binary else {'encoding': 'utf-8'})).write(content)

built = {}
paths = {n: f'{base}/{PAGES[n].SLUG}/' for n in PAGES}
for n in names:
    mod = PAGES[n]
    kw = {}
    if n == 'le1': kw['depr_path'] = paths['le8'] if 'le8' in names else None
    if n == 'le8': kw['template_path'] = paths['le1']
    if n == 'le1': kw['guide_path'] = paths['le4'] if 'le4' in names else None
    if n == 'le3':
        kw['template_path'] = paths['le1']
        kw['guide_path'] = paths['le4'] if 'le4' in names else None
    if n == 'le4':
        kw['template_path'] = paths['le1']
        kw['depr_path'] = paths['le8']
    pages, main = mod.build(base, robots_page, **kw)
    # remove pages are noindex always; fix robots for live
    for p, html_ in pages.items():
        if p.endswith('/remove/') and a.mode == 'live':
            html_ = html_.replace('content="noindex, nofollow"', 'content="noindex, follow"')
        write(a.repo, p, html_)
        built[p] = html_
    if n == 'le1':
        xl = os.path.join(a.repo, (f'{base}/{le1.SLUG}/{le1.XLSX}').strip('/'))
        os.makedirs(os.path.dirname(xl), exist_ok=True)
        subprocess.check_call([sys.executable, os.path.join(HERE, 'make_xlsx.py'), xl], stdout=subprocess.DEVNULL)

if a.mode == 'live':
    lm_path = os.path.join(HERE, 'lastmod.json')
    lm = json.load(open(lm_path)) if os.path.exists(lm_path) else {}
    today = datetime.date.today().isoformat()
    sm_path = os.path.join(a.repo, 'sitemap.xml')
    sm = open(sm_path).read()
    for n in names:
        slug = PAGES[n].SLUG
        if not getattr(PAGES[n], 'INDEXABLE', True): continue
        digest = hashlib.sha256(built[f'/{slug}/'].encode()).hexdigest()
        rec = lm.get(slug) or {}
        if rec.get('hash') != digest:
            rec = {'hash': digest, 'lastmod': today}; lm[slug] = rec
        entry = f'  <url><loc>{ORIGIN}/{slug}/</loc><lastmod>{rec["lastmod"]}</lastmod></url>\n'
        pat = re.compile(r'  <url><loc>' + re.escape(f'{ORIGIN}/{slug}/') + r'</loc>.*?</url>\n')
        sm = pat.sub(entry, sm) if pat.search(sm) else sm.replace('</urlset>', entry + '</urlset>')
    open(sm_path, 'w').write(sm)
    json.dump(lm, open(lm_path, 'w'), indent=2, sort_keys=True)
print('built', a.mode, names, 'base', base or '/')
