# Quiet Utilities fake-door builder

Reusable $0 test pages for quietutilities.com. One JSON config per test; the build writes `/<slug>/` and `/<slug>/remove/`.

Runbook (checklist, readout SQL, undo): `/Users/nick/bots/studio/apps/fake-door-template/TEMPLATE.md`

```
python3 fake-door/build.py preview <repo> --prefix preview-xxxx <slug>
python3 fake-door/build.py live <repo> <slug>
```

Configs live in `tests/<slug>.json`. Files starting with `_` are samples and are not built unless you pass the path explicitly.

Events go to the existing `lb-events` Worker / `lb_events` D1, keyed by `test_id` (the slug). The landlord-books test keeps its original event names.

This folder is builder source, not a product page.
