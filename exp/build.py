#!/usr/bin/env python3
"""Build the quietutilities.com channel-experiment pages (L-E1, L-E8, ...).

usage:
  build.py preview <repo_dir> --prefix preview-xxxx [page ...]
  build.py live    <repo_dir> [page ...]

preview: /<prefix>/<slug>/ and /<prefix>/<slug>/remove/, noindex, nofollow. Writes no sitemap, robots, or key file.
live:    indexable pages (index, follow) and their remove pages (noindex, follow); adds the indexable pages to sitemap.xml
         (existing entries are kept; lastmod changes only when the page's content hash changes, see exp/lastmod.json).
Pages: le1 le8 le4 le3 lm1 lm2   (lm1/lm2 = lead-magnet pages, indexable by Studio Lead's call 2026-12-06; name pages explicitly)
"""
import sys, os, re, json, hashlib, datetime, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import le1, le8, le4, le3, lm1, lm2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fake-door'))
import sitenav
from lib import ORIGIN
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = {'le1': le1, 'le8': le8, 'le4': le4, 'le3': le3, 'lm1': lm1, 'lm2': lm2}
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



def restore_transactions_grid(path, orig_ws):
    """LibreOffice stops the Transactions grid and its data validations at row 1001. Put them back to the original last row
    by patching the sheet XML (keeps the cached values), then check the result."""
    import zipfile, openpyxl
    last = orig_ws.max_row
    want = sorted(str(d.sqref) for d in orig_ws.data_validations.dataValidation)
    zin = zipfile.ZipFile(path)
    wbx = zin.read('xl/workbook.xml').decode(); rels = zin.read('xl/_rels/workbook.xml.rels').decode()
    rid = re.search(r'<sheet [^>]*name="Transactions"[^>]*r:id="([^"]+)"', wbx).group(1)
    target = re.search(r'<Relationship [^>]*Id="%s"[^>]*Target="([^"]+)"' % rid, rels) or re.search(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="%s"' % rid, rels)
    name = 'xl/' + target.group(1).lstrip('/').replace('xl/', '')
    x = zin.read(name).decode()
    m = re.search(r'<dimension ref="A1:F(\d+)"/>', x); cur = int(m.group(1))
    if cur != last:
        x = x.replace(m.group(0), f'<dimension ref="A1:F{last}"/>')
        x = re.sub(r'sqref="(?P<c>[A-F])2:(?P=c)%d"' % cur, lambda mm: f'sqref="{mm.group("c")}2:{mm.group("c")}{last}"', x)
        r2 = re.search(r'<row r="2"[^>]*>.*?</row>', x, re.S).group(0)
        rowtag = re.match(r'<row r="2"([^>]*)>', r2).group(1)
        cells = re.findall(r'<c r="([A-F])2"( s="\d+")?/>', r2)
        extra = ''.join(f'<row r="{n}"{rowtag}>' + ''.join(f'<c r="{c}{n}"{s_}/>' for c, s_ in cells) + '</row>' for n in range(cur + 1, last + 1))
        x = x.replace('</sheetData>', extra + '</sheetData>', 1)
        tmp = path + '.tmp'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
            for it in zin.infolist():
                zout.writestr(it, x.encode() if it.filename == name else zin.read(it.filename))
        zin.close(); os.replace(tmp, path)
    b = openpyxl.load_workbook(path)['Transactions']
    got = sorted(str(d.sqref) for d in b.data_validations.dataValidation)
    assert got == want and b.max_row == last, f'grid not restored: {got} rows {b.max_row}'

def recalc_xlsx(path):
    """Write cached formula values with LibreOffice headless so previewers that do not recalculate show numbers.
    The recalculated file replaces the original only if sheets, hidden states, validations and every formula are unchanged."""
    import shutil, tempfile, openpyxl
    exe = shutil.which('soffice') or shutil.which('libreoffice')
    if not exe:
        print('WARN: soffice not found; xlsx has no cached values'); return
    tmp = tempfile.mkdtemp()
    try:
        subprocess.check_call([exe, '--headless', '--calc', '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', tmp, path],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        out = os.path.join(tmp, os.path.basename(path))
        a, b = openpyxl.load_workbook(path), openpyxl.load_workbook(out)
        assert [(w.title, w.sheet_state, len(w.data_validations.dataValidation)) for w in a] == [(w.title, w.sheet_state, len(w.data_validations.dataValidation)) for w in b], 'sheet structure changed'
        n = 0
        for w in a:
            for row in w.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and c.value.startswith('='):
                        assert b[w.title][c.coordinate].value == c.value, f'formula changed at {w.title}!{c.coordinate}'; n += 1
        restore_transactions_grid(out, a['Transactions'])
        shutil.copyfile(out, path)
        print(f'xlsx recalculated with LibreOffice: {n} formulas unchanged, cached values written')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def assert_no_preview(repo, paths):
    """Fail the build if any live page or the xlsx-adjacent HTML still points at a /preview- path."""
    bad = []
    for p in paths:
        f = os.path.join(repo, p.strip('/'), 'index.html') if p.endswith('/') else os.path.join(repo, p.strip('/'))
        if os.path.exists(f) and '/preview-' in open(f, encoding='utf-8').read():
            bad.append(p)
    if bad: raise SystemExit('live build refused: /preview- found in ' + ', '.join(bad))

def write(repo, path, content, binary=False):
    parts = path.strip('/').split('/')
    if not binary:
        sitenav.check_placeholders(content, path)  # no placeholder or TODO text on any page this script writes
    if not binary and path.endswith('/') and parts[-1] != 'remove':  # the shared footer block goes on every page this script writes
        content = sitenav.inject(content, parts[-1], parts[0] if parts[0].startswith('preview-') else '')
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
    if hasattr(mod, 'build') and n in ('le1', 'le3', 'le4'):
        kw['books_path'] = (base + '/landlord-books/') if base else '/landlord-books/'
    # Always pass sibling paths, even if this invocation only rebuilds one page.
    # Otherwise a preview/live build of le1 alone drops the depreciation and
    # Schedule E guide links (they are live content, not optional).
    if n == 'le1':
        kw['depr_path'] = paths['le8']
        kw['guide_path'] = paths['le4']
    if n == 'le8':
        kw['template_path'] = paths['le1']
    if n == 'le3':
        kw['template_path'] = paths['le1']
        kw['guide_path'] = paths['le4']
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
        recalc_xlsx(xl)

if a.mode == 'live':
    assert_no_preview(a.repo, list(built))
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
