# Quiet Utilities fake-door builder

Reusable $0 test pages for quietutilities.com. One JSON config per test; the build writes `/<slug>/` and `/<slug>/remove/`.

Runbook (checklist, readout SQL, undo): `/Users/nick/bots/studio/apps/fake-door-template/TEMPLATE.md`

```
python3 fake-door/build.py preview <repo> --prefix preview-xxxx <slug>
python3 fake-door/build.py live <repo> <slug>
```

Configs live in `tests/<slug>.json`. Files starting with `_` are samples and are not built unless you pass the path explicitly.

Events go to the existing `lb-events` Worker / `lb_events` D1, keyed by `test_id` (the slug). The landlord-books test keeps its original event names.

## Calculator pages and SEO mode

A config with a `calculator` block builds from `tpl/calculator.html` (a working calculator, then math, planned features, planned price, and one always-visible email form after the results). The calculator's markup and script live in `calc/<partial>.calc.html`, `.math.html`, optional `.after-price.html` and `.after-form.html`, and `.js`; shared helpers (parsing, money format, tracking, the email form) are in `tpl/calc-common.js`. Events: `page_view` on load, `tool_use` (tier `calc`, once per load, first visitor edit only), `email_submit` via `/s` (tier `launch`). The slug must be in the Worker's `PREFIXES` list (`''`) or `tool_use` gets a 400.

`"seo": true` (calculator pages only) makes the **live** door `index, follow`, self-canonical, and adds one `sitemap.xml` entry (once; `--lastmod YYYY-MM-DD`). Previews stay `noindex, nofollow` and never touch the sitemap. Without `seo`, live stays `noindex, follow` and out of the sitemap, as before.

The word "free" is allowed in exactly one place: the calculator heading, written `Free <what it computes> calculator`, with no price or offer words in it or in the `calculator.note` line under it. Everywhere else it stays banned, along with `download`, `install`, `pre-order`, `preorder`, `reserve`, and email addresses (the one exception is the invalid-email example `name@example.com`).

Tests (from the repo root):

```
python3 -m unittest discover -s fake-door/tests -p 'test_*.py'
node --test fake-door/tests/calc.test.mjs
```



## Calculator mode vs SEO mode (runbook note)

- **Calculator mode** (a config with a `calculator` block): a working calculator first, then the math, planned features, planned price and one always-visible email form. Preview builds are `noindex, nofollow`.
- **SEO mode** (`"seo": true`, calculator pages only): the live page is `index, follow`, self-canonical, and gets one sitemap entry. Without it the live door stays `noindex, follow` and out of the sitemap.
- **Clear all** on the options calculator drops every leg and adds one fresh leg cloned from the template, so the multiplier goes back to 100 (a changed value such as 10 does not stick). The estate calculator's Clear all also closes the tiered-commission section. Reset to example restores the example figures.
- **Title and meta**: set `title`, `og_title` and `description` in the config. Keep the "planned / not built" wording in the description. The H1 is `name`.
- **Q&A**: add a `qa` list (`q` and `a`) for a short visible Q and A under the math. Each answer must be 2 to 3 sentences (the build refuses anything else), and it goes through the same banned-word lint as the page. Use only formulas and figures already on the page. No FAQ schema.

## Events and D1 columns

Pages send events to the `lb-events` Worker, which writes one row per event to D1 `events` and one per email to `leads`. Each of these is its own column, not a packed string:

- `events`: `event`, `path`, `test_id` (the slug), `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `via`, `referrer_host`, `source_class` (campaign, internal, organic, referral or direct), `first_visit`, `tier`, `pv_id`, `is_test`, `is_dup`.
- `leads`: `email`, `test_id`, `tier`, the same five `utm_*` columns, `via`, `referrer_host`, `source_class`, `is_test`.
- Pageview-level record: every load writes a `page_view` event with `path`, `test_id`, the campaign columns, `first_visit` and a random per-load `pv_id`. A tool or button event from the same load carries the same `pv_id`, so "visits that printed" or "visits that emailed" is a join on `pv_id`. No IP, no user agent, no cookie, no persistent visitor id.
- Events on the two calculator fake doors: `page_view`, `tool_use` (tier `calc`), `intent_click`, `template_click`, `cta_click`, `email_submit` (tier `launch`), `unsubscribe`. New: `print_save` (tier `button`), sent when someone presses "Print / save as PDF" on the estate page. The Worker accepts it on that slug only.
- `/calculators/` and `/about/` send `page_view` only (`test_id` `calculators` and `about`).

`print_save` is rejected (400, ignored by the page) until the Worker with this change is deployed; the page and the print stylesheet work without it. No migration is needed because it is a new value in `events.event`, not a new column. Readout:

```sql
SELECT count(*) AS prints, count(DISTINCT pv_id) AS visits_that_printed
FROM events WHERE test_id = 'estate-sale-settlement-calculator' AND event = 'print_save' AND is_test = 0;
```

## Hub, about page and the footer block

`fake-door/sitenav.py` owns the indexable `/calculators/` hub, the indexable `/about/` page (what is stored, how to be removed, contact), and the "More free calculators" footer block that sits at the end of the footer of the ten pages in `PAGES` (hub link, four other calculators, About link). The block never links to `/` (that page is noindex, nofollow), so the hub is the crawl path.

```
python3 fake-door/sitenav.py live . --lastmod YYYY-MM-DD        # writes /calculators/ and /about/, sitemap entries, footer block on the ten pages
python3 fake-door/sitenav.py preview . --prefix preview-xxxx    # /preview-xxxx/calculators/ and /about/ (noindex, nofollow), no sitemap
```

`fake-door/build.py` and `exp/build.py` call `sitenav.inject` whenever they write a page (not remove pages), so a rebuilt page keeps its block. The block is replaced, never duplicated. `tests/test_sitenav.py` checks the committed pages, so a page that loses its block fails the tests.

The word "free" appears in the block heading (Acquisition's wording). It is one constant, `NAV_HEADING`, in `sitenav.py`.

Publisher and contact: `PUBLISHER_NAME` and `CONTACT_EMAIL` in `sitenav.py` are `None` until Nick decides. While they are `None` the about page leaves those lines out. `build_about()` refuses to write a page that contains a placeholder or TODO marker, and the tests keep that true.
This folder is builder source, not a product page.
