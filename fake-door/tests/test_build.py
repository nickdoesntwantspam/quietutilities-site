"""Tests for fake-door/build.py: calculator pages, the "free" allowlist, SEO mode and the sitemap.

Run from the repo root:  python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
"""
import contextlib, importlib.util, io, json, os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.dirname(HERE)
REPO = os.path.dirname(FD)
spec = importlib.util.spec_from_file_location('fd_build', os.path.join(FD, 'build.py'))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

def cfg(slug):
    with open(os.path.join(HERE, slug + '.json'), encoding='utf-8') as f:
        return json.load(f)

def slurp(path):
    with open(path, encoding='utf-8') as f:
        return f.read()

def render(c, mode='preview', prefix='preview-t1'):
    return build.render_test(c, mode, prefix if mode == 'preview' else None)

def fails(c, needle, mode='preview'):
    with unittest.TestCase().assertRaises(SystemExit) as cm:
        render(c, mode)
    msg = str(cm.exception)
    assert needle in msg, f'{needle!r} not in {msg!r}'

CALC_SLUGS = ['options-tracker', 'estate-sale-settlement-calculator']


class FreeAllowlist(unittest.TestCase):
    def test_current_headings_build_without_free(self):
        # Studio Lead 2026-12-15: "free" comes off the two fake-door pages (it stays allowed on the /calculators/ hub).
        for slug in CALC_SLUGS:
            _, _, door, _ = render(cfg(slug))
            self.assertNotRegex(door, r'(?i)\bfree\b')

    def test_free_appears_once_on_the_page(self):
        for slug in CALC_SLUGS:
            _, _, door, rem = render(cfg(slug))
            self.assertEqual(len(re.findall(r'\bfree\b', door, re.I)), 0)
            self.assertEqual(len(re.findall(r'\bfree\b', rem, re.I)), 0)

    def test_other_banned_words_still_blocked_in_heading(self):
        for word in ('download', 'install', 'pre-order', 'preorder', 'reserve'):
            c = cfg('options-tracker')
            c['calculator']['heading'] = f'{word.capitalize()} options calculator'
            fails(c, 'banned word')

    def test_price_or_offer_words_in_heading_blocked(self):
        for h in ('Free trial options calculator', 'Free $49 options calculator', 'Free yearly options calculator',
                  'Free 30 day options calculator', 'Free forever options calculator', 'Free discount options calculator',
                  'Free pro plan options calculator', 'Free for subscribers options calculator'):
            c = cfg('options-tracker')
            c['calculator']['heading'] = h
            fails(c, 'calculator heading not allowed')

    def test_offer_words_added_after_qa_blocked_in_heading(self):
        words = ('limited time', 'Limited-Time', 'sale', 'SALE', 'bonus', 'gift', 'coupon', 'promo', 'Promo',
                 'unlimited', 'save', 'cheap', 'no credit card', 'No strings attached',
                 'giveaway', 'Giveaways', 'today only', 'Today Only', 'today-only')
        for slug in CALC_SLUGS:
            for w in words:
                c = cfg(slug)
                c['calculator']['heading'] = f'{w.capitalize()} options calculator'
                fails(c, 'calculator heading not allowed')

    def test_offer_words_added_after_qa_blocked_in_note(self):
        notes = ('Limited time.', 'On sale now.', 'A bonus for you.', 'Get a gift.', 'Use this coupon.',
                 'Promo inside.', 'Unlimited use.', 'Save more.', 'Cheap.', 'No credit card.',
                 'No strings attached.', 'Enter our giveaway.', 'Today only.')
        for slug in CALC_SLUGS:
            for n in notes:
                c = cfg(slug)
                c['calculator']['note'] = n
                fails(c, 'line under the calculator heading')

    def test_offer_words_match_whole_words_only(self):
        # "salesperson", "savings", "wholesale", "giftable" contain an offer word but are not one.
        for w in ('salesperson', 'savings', 'wholesale', 'giftable', 'promontory', 'giveawayish', 'pro forma'):
            c = cfg('options-tracker')
            c['calculator']['heading'] = f'{w.capitalize()} options calculator'
            render(c)
            c = cfg('options-tracker')
            c['calculator']['note'] = f'For the {w}.'
            render(c)

    def test_estate_sale_phrase_allowed_but_bare_sale_blocked(self):
        for h in ('Estate sale settlement calculator', 'Estate-sale settlement calculator'):
            c = cfg('estate-sale-settlement-calculator')
            c['calculator']['heading'] = h
            _, _, door, _ = render(c)
            self.assertIn(f'<h2 id="calc-heading">{h}</h2>', door)
        c = cfg('estate-sale-settlement-calculator')
        c['calculator']['note'] = 'For estate sale companies. What you type stays in your browser.'
        render(c)
        c = cfg('estate-sale-settlement-calculator')
        c['calculator']['heading'] = 'Free estate sale bonus calculator'
        fails(c, 'calculator heading not allowed')
        c = cfg('estate-sale-settlement-calculator')
        c['calculator']['heading'] = 'Free sale settlement calculator'
        fails(c, 'calculator heading not allowed')

    def test_heading_with_free_is_blocked(self):
        # Studio Lead 2026-12-15: the old "Free <what it computes> calculator" allowance is withdrawn for these pages.
        for slug, h in (('options-tracker', 'Free options-in-net-worth calculator'),
                        ('estate-sale-settlement-calculator', 'Free settlement and commission calculator')):
            c = cfg(slug)
            c['calculator']['heading'] = h
            fails(c, 'calculator heading not allowed')

    def test_heading_must_be_free_x_calculator(self):
        for h in ('Free options', 'Get it free: options calculator', 'Options calculator, free', 'Free calculator',
                  'Free options calculator and planner', 'Our free options calculator'):
            c = cfg('options-tracker')
            c['calculator']['heading'] = h
            fails(c, 'calculator heading')

    def test_free_in_note_under_heading_blocked(self):
        c = cfg('options-tracker')
        c['calculator']['note'] = 'Free to use, no email needed.'
        fails(c, 'line under the calculator heading')
        c['calculator']['note'] = 'No email needed, and the first month costs nothing.'
        fails(c, 'line under the calculator heading')

    def test_free_elsewhere_still_blocked(self):
        places = [
            ('promise', 'Use the free tool today. The options layer is in development.'),
            ('price_body', 'Free for the first year, then $49 a year (planned price).'),
            ('title', 'Free Options Calculator | Quiet Utilities'),
            ('description', 'A free options calculator. The planned options layer is in development.'),
            ('footer_legal', 'Free of charge. For education only.'),
            ('disclaimer', 'Free calculator, not advice.'),
            ('eyebrow', 'Free for options holders'),
            ('status_mid', 'This page is a free calculator and a launch list.'),
        ]
        for key, val in places:
            c = cfg('options-tracker')
            c[key] = val
            fails(c, 'banned word')

    def test_free_in_feature_card_blocked(self):
        c = cfg('options-tracker')
        c['features'][0]['body'] = 'Free grouped legs.'
        fails(c, 'banned word')

    def test_free_in_calculator_partial_blocked(self):
        tmp = tempfile.mkdtemp()
        calc_dir = os.path.join(tmp, 'calc')
        shutil.copytree(os.path.join(FD, 'calc'), calc_dir)
        part = os.path.join(calc_dir, 'options-tracker.math.html')
        with open(part, 'a', encoding='utf-8') as f:
            f.write('<p>Free forever.</p>\n')
        saved, build.CALC = build.CALC, calc_dir
        try:
            fails(cfg('options-tracker'), 'banned word')
        finally:
            build.CALC = saved
            shutil.rmtree(tmp)

    def test_heading_free_blocked_without_a_calculator(self):
        c = cfg('options-tracker')
        c.pop('calculator'); c.pop('seo')
        c['plans'] = [{'id': 'x', 'label': 'Join the list'}]
        c['name'] = 'Free options calculator'
        fails(c, 'banned word')

    def test_plain_fake_doors_still_ban_free(self):
        c = cfg('drip-espp-lots')
        render(c)  # builds as before
        c['promise'] += ' It is free.'
        fails(c, 'banned word')

    def test_only_the_example_address_is_allowed(self):
        c = cfg('options-tracker')
        c['footer_legal'] += ' Write to help@example.org.'
        fails(c, 'email address found')
        _, _, door, _ = render(cfg('options-tracker'))
        self.assertIn('name@example.com', door)


class SeoMode(unittest.TestCase):
    def robots(self, html):
        return re.search(r'<meta name="robots" content="([^"]+)"', html).group(1)

    def test_preview_is_noindex_nofollow(self):
        for slug in CALC_SLUGS:
            _, _, door, rem = render(cfg(slug), 'preview')
            self.assertEqual(self.robots(door), 'noindex, nofollow')
            self.assertEqual(self.robots(rem), 'noindex, nofollow')

    def test_live_is_index_follow_and_self_canonical(self):
        for slug in CALC_SLUGS:
            path, rpath, door, rem = render(cfg(slug), 'live')
            self.assertEqual(path, f'/{slug}/')
            self.assertEqual(self.robots(door), 'index, follow')
            self.assertIn(f'<link rel="canonical" href="https://quietutilities.com/{slug}/">', door)
            self.assertEqual(self.robots(rem), 'noindex')
            self.assertNotIn('/preview-', door)
            self.assertIn(f'href="/{slug}/remove/"', door)
            self.assertIn('>Remove your email</a>', door)

    def test_live_without_seo_stays_noindex_follow(self):
        c = cfg('options-tracker')
        c.pop('seo')
        _, _, door, _ = render(c, 'live')
        self.assertEqual(self.robots(door), 'noindex, follow')

    def test_seo_needs_a_calculator(self):
        c = cfg('drip-espp-lots')
        c['seo'] = True
        fails(c, 'seo mode needs a working calculator', 'live')

    def test_seo_must_be_literally_true(self):
        c = cfg('options-tracker')
        c['seo'] = 'yes'
        _, _, door, _ = render(c, 'live')
        self.assertEqual(self.robots(door), 'noindex, follow')

    def test_existing_plain_pages_unchanged(self):
        c = cfg('drip-espp-lots')
        _, _, door, _ = render(c, 'live')
        self.assertEqual(self.robots(door), 'noindex, follow')


class Sitemap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        shutil.copy(os.path.join(REPO, 'sitemap.xml'), self.tmp)
        # These tests start from a sitemap without the calculator entries, even after go-live
        # has added them to the repo's sitemap.xml.
        sm = os.path.join(self.tmp, 'sitemap.xml')
        with open(sm, encoding='utf-8') as f:
            xml = f.read()
        for slug in CALC_SLUGS:
            xml = re.sub(r'  <url><loc>' + re.escape('https://quietutilities.com/' + slug + '/') + r'</loc><lastmod>[^<]*</lastmod></url>\n', '', xml)
        with open(sm, 'w', encoding='utf-8') as f:
            f.write(xml)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_live(self, *slugs, lastmod='2026-12-17'):
        argv = ['build.py', 'live', self.tmp, '--lastmod', lastmod, *slugs]
        old = sys.argv
        sys.argv = argv
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                build.main()
        finally:
            sys.argv = old

    def locs(self):
        with open(os.path.join(self.tmp, 'sitemap.xml'), encoding='utf-8') as f:
            return build.SITEMAP_RE.findall(f.read())

    def test_live_adds_entries_once(self):
        before = self.locs()
        self.run_live(*CALC_SLUGS)
        after = self.locs()
        for slug in CALC_SLUGS:
            self.assertEqual(after.count(f'https://quietutilities.com/{slug}/'), 1)
        self.assertEqual(len(after), len(before) + 2)
        self.run_live(*CALC_SLUGS)
        self.assertEqual(self.locs(), after)
        xml = slurp(os.path.join(self.tmp, 'sitemap.xml'))
        self.assertIn('<loc>https://quietutilities.com/options-tracker/</loc><lastmod>2026-12-17</lastmod>', xml)
        self.assertTrue(xml.rstrip().endswith('</urlset>'))

    def test_preview_never_touches_sitemap(self):
        before = slurp(os.path.join(self.tmp, 'sitemap.xml'))
        old = sys.argv
        sys.argv = ['build.py', 'preview', self.tmp, '--prefix', 'preview-t1', *CALC_SLUGS]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                build.main()
        finally:
            sys.argv = old
        self.assertEqual(slurp(os.path.join(self.tmp, 'sitemap.xml')), before)

    def test_non_seo_live_never_touches_sitemap(self):
        before = self.locs()
        self.run_live('drip-espp-lots')
        self.assertEqual(self.locs(), before)

    def test_bad_lastmod_rejected(self):
        with self.assertRaises(SystemExit):
            self.run_live('options-tracker', lastmod='tomorrow')


class PageContract(unittest.TestCase):
    def test_estate_page_has_no_rival_names_or_vendor_prices(self):
        _, _, door, _ = render(cfg('estate-sale-settlement-calculator'))
        text = re.sub(r'<script.*?<\/script>|<style.*?</style>', '', door, flags=re.S)
        for bad in ('EstateSail', 'ProSale', 'Gavelist', 'EstateKit', '$99', '$139', '$189', '$79', 'As listed on', 'Published price'):
            self.assertNotIn(bad, text)
        self.assertNotIn('class="compare"', door)
        line = "Most estate-sale software charges per sale or tiers its monthly price up as you grow. Ours is planned as one flat monthly price."
        self.assertEqual(door.count(line), 1)

    def test_one_form_always_visible_and_posts_to_s(self):
        for slug in CALC_SLUGS:
            _, _, door, _ = render(cfg(slug))
            self.assertEqual(door.count('<form id="capture"'), 1)
            self.assertNotIn('id="capture" hidden', door)
            self.assertNotIn('class="btn intent"', door)
            self.assertIn("send('/s', o)", door)
            self.assertIn("o.tier = 'launch'", door)
            self.assertNotIn('<input type="email"', door.split('<main')[1].split('id="launch-list"')[0])
            # Fix 2 (UX PASS 2026-12-15): the email box now sits directly after the calculator, before the math.
            self.assertLess(door.index('</section>', door.index('<section class="calc"')), door.index('id="launch-list"'))
            self.assertLess(door.index('id="launch-list"'), door.index('id="how-the-math-works"'))
            self.assertLess(door.index('id="launch-list"'), door.index('id="planned-price"'))
            self.assertLess(door.index('id="launch-list"'), door.index('<footer'))

    def test_footer_is_outside_main(self):
        for slug in CALC_SLUGS:
            _, _, door, _ = render(cfg(slug))
            self.assertLess(door.index('</main>'), door.index('<footer'))

    def test_every_config_still_builds(self):
        for name in sorted(os.listdir(HERE)):
            if name.endswith('.json') and not name.startswith('_'):
                c = cfg(name[:-5])
                render(c, 'preview')
                render(c, 'live')


class UxCallsDec14(unittest.TestCase):
    def test_options_clear_all_resets_multiplier_to_template_default_100(self):
        # Clear all drops every leg and adds one fresh leg cloned from #leg-tpl,
        # whose multiplier is the default 100, so a changed value (e.g. 10) goes back to 100.
        src = slurp(os.path.join(FD, 'calc', 'options-tracker.js'))
        handler = src[src.index("getElementById('clear')"):]
        handler = handler[:handler.index('});')]
        self.assertIn("legsEl.innerHTML = '';", handler)
        self.assertIn('newLeg();', handler)
        _, _, door, _ = render(cfg('options-tracker'))
        tpl = door[door.index('<template id="leg-tpl">'):]
        tpl = tpl[:tpl.index('</template>')]
        m = re.search(r'data-f="k"[^>]*value="([^"]*)"', tpl)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), '100')

    def test_estate_clear_all_collapses_tier_section_and_focuses_first_input(self):
        # UX ruling 2026-12-14: estate Clear all empties every input, collapses
        # 'Optional: tiered commission' back to its default closed state, then
        # moves focus to the first input (g). Browser behaviour is checked in
        # headless Chrome; this guards the handler source.
        src = slurp(os.path.join(FD, 'calc', 'estate-sale-settlement-calculator.js'))
        handler = src[src.index("getElementById('clear')"):]
        handler = handler[:handler.index('\n  });')]
        self.assertIn("ids.forEach(function (i) { el[i].value = ''; });", handler)
        self.assertIn('tier.open = false;', handler)
        self.assertIn('el.g.focus();', handler)
        self.assertLess(handler.index('tier.open = false;'), handler.index('el.g.focus();'))
        _, _, door, _ = render(cfg('estate-sale-settlement-calculator'))
        self.assertIn('<details class="tier" id="tier">', door)
        self.assertNotIn('<details class="tier" id="tier" open>', door)
        self.assertIn('<input id="g" ', door)

    def test_optional_expanders_have_aria_hidden_chevron(self):
        for slug, label, count in (('estate-sale-settlement-calculator', 'Optional: tiered commission', 1),
                                   ('options-tracker', 'Adjusted basis (optional)', 3)):
            _, _, door, _ = render(cfg(slug))
            needle = f'<summary><span class="chev" aria-hidden="true"></span>{label}</summary>'
            self.assertEqual(door.count(needle), count, slug)
        self.assertIn(r'content:"\25B8"', door)
        self.assertIn(r'content:"\25BE"', door)


class EstatePinBlockDec14(unittest.TestCase):
    """UX E1: the pinned Client payout label and figure are one sticky block at top: 0."""

    def test_estate_payout_label_and_figure_are_wrapped_in_one_pin_block(self):
        src = slurp(os.path.join(FD, 'calc', 'estate-sale-settlement-calculator.js'))
        self.assertIn('<div class="res-pin"><p class="res-label">Client payout</p><p class="res-big">', src)
        self.assertIn("</p></div>' +", src)
        _, _, opts, _ = render(cfg('options-tracker'))
        self.assertNotIn('res-pin', slurp(os.path.join(FD, 'calc', 'options-tracker.js')))
        self.assertNotIn('class="pin-payout"', opts)

    def test_pin_block_sticks_at_top_zero_with_card_background_and_bottom_border(self):
        _, _, door, _ = render(cfg('estate-sale-settlement-calculator'))
        mq = door.index('@media (min-width: 800px)')
        block = door.index('.pin-payout .res-pin {')
        self.assertGreater(block, mq, 'pin rules must stay inside the 800px media query')
        rule = door[block:door.index('}', block)]
        for decl in ('position:sticky', 'top:0', 'background:var(--card)', 'padding:1rem .95rem 0'):
            self.assertIn(decl, rule)
        big = door.index('.pin-payout .res-pin .res-big {')
        rule = door[big:door.index('}', big)]
        for decl in ('padding-bottom:.5rem', 'border-bottom:1px solid var(--line)'):
            self.assertIn(decl, rule)
        self.assertNotIn('.pin-payout .res-label { position:sticky', door)
        self.assertNotIn('.pin-payout .res-big { position:sticky', door)

    def test_live_build_has_no_preview_paths_and_live_remove_links(self):
        for slug in ('options-tracker', 'estate-sale-settlement-calculator'):
            _, _, door, rem = render(cfg(slug), 'live')
            self.assertNotIn('preview-', door, slug)
            self.assertNotIn('preview-', rem, slug)
            self.assertIn(f'href="/{slug}/remove/"', door)
            self.assertIn('>Remove your email</a>', door)


if __name__ == '__main__':
    unittest.main()
