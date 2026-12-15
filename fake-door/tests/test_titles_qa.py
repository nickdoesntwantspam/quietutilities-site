"""E4/E5/E6 on the two calculator pages: retitles, the short visible Q&A, and the page rules that must keep holding.

Run from the repo root:  python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
"""
import html, os, re, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.dirname(HERE)
REPO = os.path.dirname(FD)
sys.path.insert(0, HERE)
from test_build import build, cfg, render  # noqa: E402

def page(slug):
    with open(os.path.join(REPO, slug, 'index.html'), encoding='utf-8') as f:
        return f.read()

def meta(p, attr, val):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, val), p)
    return html.unescape(m.group(1)) if m else None

def title(p):
    return html.unescape(re.search(r'<title>([^<]*)</title>', p).group(1))

def qa_pairs(p):
    sec = re.search(r'<section class="qa narrow" id="questions">(.*?)</section>', p, re.S).group(1)
    return [(html.unescape(q), html.unescape(a)) for q, a in re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', sec, re.S)]

def sentences(a):
    return [s for s in re.split(r'(?<=[.!?])\s+', a) if s.strip()]

OPT, EST = 'options-tracker', 'estate-sale-settlement-calculator'

class Titles(unittest.TestCase):
    def test_options_title_description_og(self):
        p = page(OPT)
        self.assertEqual(title(p), 'Options Tracker for LEAPS and Spreads: Net Worth Calculator | Quiet Utilities')
        self.assertEqual(meta(p, 'property', 'og:title'), 'Options tracker for LEAPS and spreads: net worth calculator')
        d = meta(p, 'name', 'description')
        self.assertEqual(meta(p, 'property', 'og:description'), d)
        self.assertIn("The planned options layer is in development and isn't available yet.", d)
        self.assertIn('<h1>Options tracker: see your LEAPS and spreads in your net worth</h1>', p)

    def test_estate_title_description_og(self):
        p = page(EST)
        self.assertEqual(title(p), 'Estate Sale Commission and Settlement Calculator | Quiet Utilities')
        self.assertEqual(meta(p, 'property', 'og:title'), 'Estate sale commission and settlement calculator')
        d = meta(p, 'name', 'description')
        self.assertEqual(meta(p, 'property', 'og:description'), d)
        self.assertIn("The planned estate-sale manager is in development and isn't available yet.", d)

    def test_titles_and_descriptions_are_unique_across_the_sitemap_pages(self):
        slugs = re.findall(r'<loc>https://quietutilities.com/([^<]+)/</loc>', open(os.path.join(REPO, 'sitemap.xml'), encoding='utf-8').read())
        titles = [title(page(s)) for s in slugs]
        descs = [meta(page(s), 'name', 'description') for s in slugs]
        self.assertEqual(len(set(titles)), len(titles))
        self.assertEqual(len(set(descs)), len(descs))

    def test_no_price_or_offer_words_added_to_meta(self):
        for s in (OPT, EST):
            p = page(s)
            for text in (title(p), meta(p, 'name', 'description'), meta(p, 'property', 'og:title')):
                self.assertNotRegex(text, r'(?i)\b(free|download|install|reserve|pre-?order|discount|deal)\b|\$')

class QA(unittest.TestCase):
    EXPECTED = {
        OPT: ['How do I include options in my net worth?', 'What is adjusted basis after a roll?', "How is a poor man's covered call valued?"],
        EST: ['How is an estate sale commission calculated?', 'What goes on an estate sale settlement statement?', 'Do expenses reduce the commission?'],
    }

    def test_questions_are_the_planned_ones_and_visible(self):
        for s, qs in self.EXPECTED.items():
            p = page(s)
            self.assertEqual([q for q, _ in qa_pairs(p)], qs)
            self.assertEqual(p.count('id="questions"'), 1)
            self.assertNotIn('<details', re.search(r'<section class="qa.*?</section>', p, re.S).group(0))

    def test_each_answer_is_two_or_three_sentences(self):
        for s in self.EXPECTED:
            for q, a in qa_pairs(page(s)):
                self.assertIn(len(sentences(a)), (2, 3), q)

    def test_no_faq_schema(self):
        for s in self.EXPECTED:
            p = page(s)
            self.assertNotIn('application/ld+json', p)
            self.assertNotIn('FAQPage', p)

    def test_answers_use_only_formulas_and_figures_already_on_the_page(self):
        for s in self.EXPECTED:
            p = page(s)
            math = html.unescape(re.search(r'id="how-the-math-works".*?</section>', p, re.S).group(0))
            for q, a in qa_pairs(p):
                for fig in re.findall(r'[+−-]?\$[\d,]+\.\d\d|\d+%', a):
                    self.assertIn(fig.lstrip('+'), math, f'{q}: {fig} is not in the page math')

    def test_expenses_answer_matches_the_page_math(self):
        a = dict(qa_pairs(page(EST)))['Do expenses reduce the commission?']
        self.assertTrue(a.startswith('Not in this calculator.'))
        self.assertIn('Expenses and card fees come off after commission', page(EST))

    def test_build_rejects_a_one_or_four_sentence_answer(self):
        c = cfg(OPT)
        for bad in ('One sentence only.', 'One. Two. Three. Four.'):
            c['qa'] = [{'q': 'Q?', 'a': bad}]
            with self.assertRaises(SystemExit):
                render(c)

    def test_lint_still_applies_to_the_answers(self):
        c = cfg(OPT)
        c['qa'] = [{'q': 'Q?', 'a': 'It is free to use. You can also download it.'}]
        with self.assertRaises(SystemExit):
            render(c)

    def test_a_page_without_qa_has_no_qa_section(self):
        c = cfg(OPT)
        c.pop('qa')
        _, _, door, _ = render(c)
        self.assertNotIn('id="questions"', door)

class PageRules(unittest.TestCase):
    RIVALS = ('Sharesight', 'Snowball', 'EstateSail', 'ProSale', 'Gavelist', 'EstateKit')

    def text(self, slug):
        return html.unescape(re.sub(r'<script.*?<\/script>|<style.*?</style>', ' ', page(slug), flags=re.S))

    def test_no_rival_names_on_either_page(self):
        for s in (OPT, EST):
            for name in self.RIVALS:
                self.assertNotIn(name, self.text(s), (s, name))

    def test_options_keeps_the_education_only_line_and_the_not_built_wording(self):
        t = self.text(OPT)
        self.assertGreaterEqual(t.count('For education only, not investment advice. This calculator does not recommend trades.'), 2)
        self.assertIn('Not built yet.', t)
        self.assertIn('$49 a year (planned price)', t)

    def test_estate_keeps_the_no_legal_advice_line_and_the_not_built_wording(self):
        t = self.text(EST)
        self.assertIn('this page provides no contract terms or legal advice.', t)
        self.assertIn('Not built yet.', t)
        self.assertIn('(planned price)', t)

    def test_no_invented_proof(self):
        for s in (OPT, EST):
            self.assertNotRegex(self.text(s), r'(?i)\b(testimonial|trusted by|used by|rated|\d+ ?\+? (users|customers|companies)|as seen)\b')

if __name__ == '__main__':
    unittest.main()
