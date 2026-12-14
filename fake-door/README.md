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

This folder is builder source, not a product page.
