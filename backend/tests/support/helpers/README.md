---
kind: readme
domain: none
status: current
---

# Test helpers

Shared synthetic inputs and assertions for [backend tests](../../README.md).

| File | Purpose |
|---|---|
| `__init__.py` | Package |
| `site_import_look.py` | Synthetic full home, header and split/combined doorway variants; scoped and unused CSS, Proxima Nova with misleading body class and product images bracketing the header |
| `import_look_compat.py` | Compare legacy reader/mapper output and frozen Picture First import results, including historical target identities, in disposable subprocesses. Check added recipe gallery provenance against the source plan and compare all original fields to the frozen mapper |
| `site_import_shop.py` | Offline four-shop and Home-doorway source, independent expected fields, saved manifests and identifiable image bytes |
| `site_import.py` | Base synthetic Squarespace source |
| `site_import_picture_first.py` | Mary-like source and drawable-value assertions |
| `site_import_saved.py` | Saved inputs with a manifest for the source-led mapper's actual asset set, snapshots and network denial |
| `site_import_gate.py` | Disposable gate setup and exact site-state snapshots |
| `site_import_fidelity.py` | Description and text fidelity sources |
| `admin_auth.py` | Authentication helpers |
| `cms_pages.py` | CMS page helpers |
| `custom_domain.py` | Domain helpers |
| `export.py` | Export helpers |
| `media.py` | Media helpers |
| `menu.py` | Navigation helpers |
| `sites.py` | Site and tenancy helpers |
