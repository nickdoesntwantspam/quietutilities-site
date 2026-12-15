"""QA follow-ups H-1 and I-1.

H-1: on /calculators/ and /about/ the word "free" is allowed only in an explicit list of strings.
I-1: no placeholder or TODO text on any page a builder writes, including the Q&A answers.

Run from the repo root:  python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
"""
import glob, os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.dirname(HERE)
REPO = os.path.dirname(FD)
sys.path.insert(0, HERE)
sys.path.insert(0, FD)
import sitenav  # noqa: E402
from test_build import cfg, render  # noqa: E402

def read(rel):
    with open(os.path.join(REPO, rel), encoding='utf-8') as f:
        return f.read()

class FreeOnHubAndAbout(unittest.TestCase):
    def test_current_pages_pass_and_use_only_the_allowed_strings(self):
        for slug, page in (('calculators', sitenav.build_hub()), ('about', sitenav.build_about())):
            sitenav.check_free(page, slug)
        hub = sitenav.build_hub()
        self.assertEqual(len(re.findall(r'(?i)\bfree\b', hub)), 3)  # title, og:title, h1; the hub has no footer block
        self.assertEqual(len(re.findall(r'(?i)\bfree\b', sitenav.build_about())), 1)  # the footer heading only

    def test_committed_pages_pass(self):
        sitenav.check_free(read('calculators/index.html'), 'calculators')
        sitenav.check_free(read('about/index.html'), 'about')

    def test_a_stray_free_in_the_hub_text_fails(self):
        hub = sitenav.build_hub().replace('<p class="lede">', '<p class="lede">It is free. ', 1)
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub, 'calculators')

    def test_a_second_free_in_the_hub_title_fails(self):
        hub = sitenav.build_hub().replace('Guides | Quiet Utilities</title>', 'Guides, free | Quiet Utilities</title>', 1)
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub, 'calculators')

    def test_free_in_the_hub_meta_description_or_og_description_fails(self):
        hub = sitenav.build_hub()
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub.replace('<meta name="description" content="', '<meta name="description" content="Free ', 1), 'calculators')
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub.replace('<meta property="og:description" content="', '<meta property="og:description" content="Free ', 1), 'calculators')

    def test_the_allowed_title_string_does_not_excuse_a_copy_elsewhere(self):
        hub = sitenav.build_hub().replace('<p class="lede">', '<p class="lede">Free calculators and guides. ', 1)
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub, 'calculators')

    def test_a_missing_allowed_string_is_not_a_problem_but_a_stray_one_still_fails(self):
        hub = sitenav.build_hub().replace('<h1>Free calculators and guides</h1>', '<h1>Calculators and guides</h1>', 1)
        sitenav.check_free(hub, 'calculators')
        with self.assertRaises(SystemExit):
            sitenav.check_free(hub + '<p>free</p>', 'calculators')

    def test_a_catalog_description_with_free_fails_the_hub_build(self):
        old = sitenav.PAGES[0]['desc']
        try:
            sitenav.PAGES[0]['desc'] = old + ' Free to use.'
            with self.assertRaises(SystemExit):
                sitenav.build_hub()
        finally:
            sitenav.PAGES[0]['desc'] = old

    def test_free_in_the_about_page_fails_the_build(self):
        old = sitenav.PUBLISHER_NAME
        try:
            sitenav.PUBLISHER_NAME = 'Free Example LLC'
            with self.assertRaises(SystemExit):
                sitenav.build_about()
        finally:
            sitenav.PUBLISHER_NAME = old

    def test_the_footer_heading_constant_is_the_one_allowed_form_on_about(self):
        about = sitenav.build_about()
        sitenav.check_free(about, 'about')
        with self.assertRaises(SystemExit):
            sitenav.check_free(about.replace('<h2 id="qu-sitenav-h">More free calculators</h2>', '<h2 id="qu-sitenav-h">More free free calculators</h2>'), 'about')

    def test_similar_words_are_not_flagged(self):
        sitenav.check_free(sitenav.build_about().replace('<p class="lede">', '<p class="lede">Carefree and freedom. ', 1), 'about')

class PlaceholdersEverywhere(unittest.TestCase):
    def test_todo_in_the_estate_qa_answer_fails_the_build(self):
        c = cfg('estate-sale-settlement-calculator')
        c['qa'][0]['a'] = 'TODO write this answer. It has two sentences.'
        with self.assertRaises(SystemExit) as cm:
            render(c)
        self.assertIn('placeholder or TODO', str(cm.exception))

    def test_other_markers_in_a_question_or_description_fail_the_build(self):
        for marker in ('[[publisher]]', 'TBD', 'FIXME', 'Lorem ipsum', 'PLACEHOLDER'):
            c = cfg('options-tracker')
            c['qa'][1]['q'] = 'What is adjusted basis ' + marker + '?'
            with self.assertRaises(SystemExit, msg=marker):
                render(c)
            c = cfg('options-tracker')
            c['description'] += ' ' + marker
            with self.assertRaises(SystemExit, msg=marker):
                render(c)

    def test_the_word_placeholder_as_an_input_attribute_is_not_a_marker(self):
        sitenav.check_placeholders('<input placeholder="e.g. 2,500"><p>Fine.</p><script>var a = [[1]]; // TODO' + '<' + '/script>', 'x')

    def test_a_clean_build_still_passes(self):
        for slug in ('options-tracker', 'estate-sale-settlement-calculator'):
            render(cfg(slug))

    def test_every_committed_page_is_clean(self):
        pages = glob.glob(os.path.join(REPO, '**', 'index.html'), recursive=True)
        self.assertGreater(len(pages), 20)
        for f in pages:
            with open(f, encoding='utf-8') as fh:
                sitenav.check_placeholders(fh.read(), os.path.relpath(f, REPO))

    def test_exp_build_refuses_a_page_with_a_todo(self):
        tmp = tempfile.mkdtemp()
        try:
            repo = os.path.join(tmp, 'repo')
            shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            p = os.path.join(repo, 'exp', 'le8.py')
            with open(p, encoding='utf-8') as f:
                src = f.read()
            self.assertIn('Rental property depreciation calculator', src)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(src.replace('Rental property depreciation calculator', 'TODO Rental property depreciation calculator', 1))
            r = subprocess.run([sys.executable, 'exp/build.py', 'live', '.', 'le8'], cwd=repo, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('placeholder or TODO', r.stderr + r.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    unittest.main()
