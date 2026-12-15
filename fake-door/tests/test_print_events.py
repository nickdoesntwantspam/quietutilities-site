"""E7/E9: the estate page's print summary and the print_save event wiring (page contract; behavior is in calc.test.mjs and the Worker test).

Run from the repo root:  python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
"""
import os, re, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

def page(slug):
    with open(os.path.join(REPO, slug, 'index.html'), encoding='utf-8') as f:
        return f.read()

EST, OPT = 'estate-sale-settlement-calculator', 'options-tracker'

class PrintPage(unittest.TestCase):
    def test_estate_page_has_one_print_summary_a_print_stylesheet_and_the_button_code(self):
        p = page(EST)
        self.assertEqual(p.count('id="print-summary"'), 1)
        self.assertIn('@media print', p)
        self.assertIn('body > *:not(#print-summary) { display:none !important; }', p)
        self.assertIn('.print-only { display:none; }', p)
        self.assertIn("QU.track('print_save', 'button')", p)
        self.assertIn('Print / save as PDF', p)

    def test_print_summary_is_a_direct_child_of_body_after_the_footer_and_starts_empty(self):
        p = page(EST)
        self.assertRegex(p, r'</footer>\s*<section id="print-summary" class="print-only" aria-label="Settlement summary for printing"></section>')

    def test_print_summary_template_has_no_link_brand_or_logo(self):
        p = page(EST)
        js = p[p.index('QU.estatePrint = function'):]
        js = js[:js.index('QU.estateRender = function')]
        for bad in ('<a ', 'href', '<img', 'Quiet Utilities', 'powered by', 'Company costs', 'Company net'):
            self.assertNotIn(bad, js, bad)
        self.assertIn('QU.ESTATE_LEGAL', js)
        self.assertIn('this page provides no contract terms or legal advice.', p)

    def test_options_page_has_no_print_summary_or_print_event(self):
        p = page(OPT)
        self.assertNotIn('print-summary', p)
        self.assertNotIn("QU.track('print_save'", p)

    def test_sitenav_block_is_hidden_in_print(self):
        self.assertIn('@media print{nav[data-qu="sitenav"]{display:none}}', page(EST))

class Events(unittest.TestCase):
    def test_page_script_sends_via_and_all_five_utm_fields_and_a_per_load_id(self):
        p = page(OPT)
        for key in ('via:', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'pv: pv', 'test_id: SLUG'):
            self.assertIn(key, p, key)
        self.assertIn("track('page_view', null, first)", p)

    def test_worker_insert_names_every_column_and_schema_documents_them(self):
        with open(os.path.join(REPO, '_worker', 'lb-events.js'), encoding='utf-8') as f:
            w = f.read()
        cols = re.search(r'INSERT INTO events \(([^)]*)\)', w).group(1)
        for c in ('utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'via', 'referrer_host', 'source_class', 'first_visit', 'tier', 'pv_id', 'is_test', 'is_dup', 'test_id', 'path', 'event'):
            self.assertIn(c, cols, c)
        with open(os.path.join(REPO, '_worker', 'schema.sql'), encoding='utf-8') as f:
            s = f.read()
        for c in ('utm_content', 'utm_term', 'via', 'first_visit', 'source_class', 'is_dup', 'test_id', 'print_save'):
            self.assertIn(c, s, c)

if __name__ == '__main__':
    unittest.main()
