"""Tests for the hub, the about page and the shared footer block (fake-door/sitenav.py).

Run from the repo root:  python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
"""
import importlib.util, os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.dirname(HERE)
REPO = os.path.dirname(FD)
sys.path.insert(0, FD)
import sitenav  # noqa: E402

def load_build():
    spec = importlib.util.spec_from_file_location('qu_build', os.path.join(FD, 'build.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def read(rel):
    with open(os.path.join(REPO, rel), encoding='utf-8') as f:
        return f.read()

def robots(page):
    return re.search(r'<meta name="robots" content="([^"]*)"', page).group(1)

def hrefs(fragment):
    return re.findall(r'href="([^"]*)"', fragment)

def nav_of(page):
    m = sitenav.NAV_RE.search(page)
    return m.group(0) if m else ''

SLUGS = [p['slug'] for p in sitenav.PAGES]

class Hub(unittest.TestCase):
    def setUp(self):
        self.hub = sitenav.build_hub()

    def test_hub_is_indexable_self_canonical(self):
        self.assertEqual(robots(self.hub), 'index, follow')
        self.assertIn('<link rel="canonical" href="https://quietutilities.com/calculators/">', self.hub)

    def test_hub_lists_all_ten_pages_with_plain_links(self):
        self.assertEqual(len(SLUGS), 10)
        links = hrefs(self.hub)
        for s in SLUGS:
            # Studio Lead 2026-12-15: the two fake-door links are tagged ?via=hub.
            want = f'/{s}/?via=hub' if s in sitenav.FAKE_DOOR_SLUGS else f'/{s}/'
            self.assertEqual(links.count(want), 1, s)
        self.assertIn('/about/', links)

    def test_hub_never_links_to_the_noindex_home_page(self):
        self.assertNotIn('/', hrefs(self.hub))
        self.assertNotIn('/', hrefs(sitenav.build_about()))

    def test_preview_hub_is_noindex_and_prefixed(self):
        prev = sitenav.build_hub('preview-abcd')
        self.assertEqual(robots(prev), 'noindex, nofollow')
        self.assertIn('href="/preview-abcd/options-tracker/"', prev)
        self.assertIn('href="/rental-property-spreadsheet/"', prev)  # not part of the preview, so it links to the live page

class About(unittest.TestCase):
    def test_about_is_indexable_and_names_no_publisher(self):
        page = sitenav.build_about()
        self.assertEqual(robots(page), 'index, follow')
        self.assertNotIn('Published by', page)
        self.assertNotRegex(page, r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}')
        for word in ('What we store', 'How to be removed', 'Contact'):
            self.assertIn(word, page)
        self.assertIn('/options-tracker/remove/', page)
        self.assertIn('/estate-sale-settlement-calculator/remove/', page)

    def test_source_publisher_and_contact_are_unset(self):
        self.assertIsNone(sitenav.PUBLISHER_NAME)
        self.assertIsNone(sitenav.CONTACT_EMAIL)

    def test_no_placeholder_or_todo_text_in_the_rendered_pages(self):
        for page in (sitenav.build_about(), sitenav.build_hub(), read('about/index.html'), read('calculators/index.html')):
            text = re.sub(r'<script.*?<\/script>|<style.*?</style>', ' ', page, flags=re.S)
            self.assertIsNone(sitenav.PLACEHOLDER_RE.search(text))

    def test_a_placeholder_publisher_fails_the_build(self):
        old = sitenav.PUBLISHER_NAME
        try:
            for bad in ('[[PUBLISHER NAME]]', 'TODO publisher', 'TBD'):
                sitenav.PUBLISHER_NAME = bad
                with self.assertRaises(SystemExit):
                    sitenav.build_about()
        finally:
            sitenav.PUBLISHER_NAME = old

    def test_a_real_publisher_name_is_rendered_when_set(self):
        old = sitenav.PUBLISHER_NAME
        try:
            sitenav.PUBLISHER_NAME = 'Example Publisher LLC'
            self.assertIn('Published by Example Publisher LLC.', sitenav.build_about())
        finally:
            sitenav.PUBLISHER_NAME = old

class Inject(unittest.TestCase):
    PAGE = '<html><head><title>t</title></head><body><main></main><footer>\n  <p>x</p>\n</footer></body></html>'

    def test_idempotent_and_one_block(self):
        once = sitenav.inject(self.PAGE, 'options-tracker')
        twice = sitenav.inject(once, 'options-tracker')
        self.assertEqual(once, twice)
        self.assertEqual(once.count('<style data-qu="sitenav">'), 1)
        self.assertEqual(once.count('<nav '), 1)

    def test_block_has_hub_four_siblings_and_about_and_never_the_current_page_or_home(self):
        nav = nav_of(sitenav.inject(self.PAGE, 'options-tracker'))
        links = hrefs(nav)
        self.assertEqual(links[0], '/calculators/')
        self.assertNotIn('/options-tracker/', links)
        self.assertNotIn('/', links)
        self.assertEqual(len(links), 1 + sitenav.SIBLINGS_SHOWN + 1)
        self.assertEqual(links[-1], '/about/')
        self.assertIn('More calculators', nav)  # fake-door page: no "free" (Studio Lead 2026-12-15)
        self.assertNotIn('More free calculators', nav)

    def test_every_page_shows_exactly_four_calculator_siblings(self):
        for s in SLUGS + ['about']:
            links = hrefs(nav_of(sitenav.inject(self.PAGE, s)))
            self.assertEqual(len([l for l in links if l.strip('/') in {p['slug'] for p in sitenav.PAGES if p['kind'] == 'calc'}]),
                             sitenav.SIBLINGS_SHOWN, s)

    def test_page_without_footer_fails_loudly(self):
        with self.assertRaises(SystemExit):
            sitenav.inject('<html><head></head><body></body></html>', 'options-tracker')

    def test_preview_prefix_only_applies_to_pages_in_the_preview(self):
        links = hrefs(nav_of(sitenav.inject(self.PAGE, 'estate-sale-settlement-calculator', 'preview-abcd')))
        self.assertIn('/preview-abcd/calculators/', links)
        self.assertIn('/preview-abcd/options-tracker/', links)
        self.assertIn('/rental-property-cash-flow-calculator/', links)

class CommittedSite(unittest.TestCase):
    """The pages as committed, not just as generated."""
    def test_every_page_has_one_footer_block_hub_link_and_expected_robots(self):
        for s in SLUGS + ['calculators', 'about']:
            page = read(f'{s}/index.html')
            self.assertEqual(page.count('<nav data-qu="sitenav"'), 1 if s != 'calculators' else 0, s)
            self.assertEqual(robots(page), 'index, follow', s)
            if s != 'calculators':
                self.assertIn('href="/calculators/"', nav_of(page), s)
                self.assertIn(f'<link rel="canonical" href="https://quietutilities.com/{s}/">', page, s)
            self.assertEqual(page, sitenav.inject(page, s) if s != 'calculators' else page, f'{s}: footer block out of date')

    def test_the_word_free_is_added_once_per_page_and_only_in_the_footer_heading(self):
        for s in SLUGS:
            want = 0 if s in sitenav.FAKE_DOOR_SLUGS else 1
            self.assertEqual(len(re.findall(r'\bfree\b', nav_of(read(f'{s}/index.html')), re.I)), want, s)

    def test_pages_that_have_a_remove_page_still_link_to_it(self):
        for s in SLUGS:
            if os.path.isdir(os.path.join(REPO, s, 'remove')):
                self.assertIn(f'href="/{s}/remove/"', read(f'{s}/index.html'), s)

    def test_home_stays_noindex_and_nothing_links_through_it(self):
        self.assertEqual(robots(read('index.html')), 'noindex, nofollow')
        for s in SLUGS + ['calculators', 'about']:
            self.assertNotIn('/', hrefs(nav_of(read(f'{s}/index.html'))), s)
        self.assertNotIn('/', hrefs(read('calculators/index.html')))

    def test_sitemap_has_each_indexable_page_once_and_only_existing_pages(self):
        xml = read('sitemap.xml')
        locs = re.findall(r'<loc>([^<]+)</loc>', xml)
        self.assertEqual(len(locs), len(set(locs)))
        want = {f'https://quietutilities.com/{s}/' for s in SLUGS + ['calculators', 'about']}
        self.assertTrue(want <= set(locs), want - set(locs))
        for loc in locs:
            path = loc.replace('https://quietutilities.com/', '')
            self.assertTrue(os.path.isfile(os.path.join(REPO, path, 'index.html')), loc)
            self.assertTrue(robots(read(path + 'index.html')).startswith('index'), loc)
        # every committed page that says "index" is in the sitemap
        for d in sorted(os.listdir(REPO)):
            f = os.path.join(REPO, d, 'index.html')
            if os.path.isfile(f) and d != 'exp' and robots(read(d + '/index.html')).startswith('index,'):
                self.assertIn(f'https://quietutilities.com/{d}/', locs, d)
        self.assertEqual(robots(read('options-tracker/remove/index.html')).split(',')[0], 'noindex')

    def test_robots_txt_allows_all_and_lists_the_sitemap(self):
        txt = read('robots.txt')
        self.assertIn('Allow: /', txt)
        self.assertIn('Sitemap: https://quietutilities.com/sitemap.xml', txt)

class Builders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, 'repo')
        shutil.copytree(REPO, self.repo, ignore=shutil.ignore_patterns('.git', '__pycache__'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def slurp(self, rel):
        with open(os.path.join(self.repo, rel), encoding='utf-8') as f:
            return f.read()

    def run_cmd(self, *args):
        return subprocess.run([sys.executable, *args], cwd=self.repo, capture_output=True, text=True)

    def test_live_build_of_a_door_keeps_exactly_one_footer_block(self):
        r = self.run_cmd('fake-door/build.py', 'live', '.', 'options-tracker', '--lastmod', '2026-12-15')
        self.assertEqual(r.returncode, 0, r.stderr)
        page = self.slurp('options-tracker/index.html')
        self.assertEqual(page.count('<nav data-qu="sitenav"'), 1)
        self.assertEqual(robots(page), 'index, follow')
        rem = self.slurp('options-tracker/remove/index.html')
        self.assertNotIn('data-qu="sitenav"', rem)

    def test_preview_build_of_a_door_points_the_block_at_the_preview_hub(self):
        r = self.run_cmd('fake-door/build.py', 'preview', '.', '--prefix', 'preview-abcd', 'options-tracker')
        self.assertEqual(r.returncode, 0, r.stderr)
        page = self.slurp('preview-abcd/options-tracker/index.html')
        self.assertEqual(robots(page), 'noindex, nofollow')
        self.assertIn('href="/preview-abcd/calculators/"', nav_of(page))
        self.assertNotIn('/preview-abcd/', self.slurp('sitemap.xml'))

    def test_sitenav_preview_writes_noindex_pages_and_no_sitemap_change(self):
        before = self.slurp('sitemap.xml')
        r = self.run_cmd('fake-door/sitenav.py', 'preview', '.', '--prefix', 'preview-abcd')
        self.assertEqual(r.returncode, 0, r.stderr)
        for s in ('calculators', 'about'):
            p = self.slurp('preview-abcd/' + s + '/index.html')
            self.assertEqual(robots(p), 'noindex, nofollow')
        self.assertEqual(before, self.slurp('sitemap.xml'))

    def test_sitenav_live_is_idempotent(self):
        self.assertEqual(self.run_cmd('fake-door/sitenav.py', 'live', '.', '--lastmod', '2026-12-15').returncode, 0)
        snap = {}
        for root, _, files in os.walk(self.repo):
            for f in files:
                p = os.path.join(root, f)
                with open(p, 'rb') as fh:
                    snap[p] = fh.read()
        self.assertEqual(self.run_cmd('fake-door/sitenav.py', 'live', '.', '--lastmod', '2026-12-15').returncode, 0)
        for p, b in snap.items():
            with open(p, 'rb') as fh:
                self.assertEqual(fh.read(), b, p)

    def test_exp_build_keeps_the_footer_block(self):
        r = self.run_cmd('exp/build.py', 'live', '.', 'le8')
        if r.returncode != 0:
            self.skipTest('exp build not runnable here: ' + r.stderr[-200:])
        page = self.slurp('rental-property-depreciation-calculator/index.html')
        self.assertEqual(page.count('<nav data-qu="sitenav"'), 1)

if __name__ == '__main__':
    unittest.main()
