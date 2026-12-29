---
kind: readme
domain: none
status: current
---

# Backend services

Saved-copy and Picture First page-fidelity import behavior is documented in
[site_import/](site_import/README.md) and its governing
[spec](site_import/site-import.md). The CLI lives at
`backend/app/utils/scripts/import_squarespace.py`.

Starters stage their coordinated family settings and draft pages in the tenant's transaction. `site_starters/picture_first.py` composes sample stories and Home pictures/links, not a translation of saved owner pages. If no published site photo exists, `site_starters/cover.py` creates an original replaceable content image. Profile setup uses the same Home composer when it creates a managed page. Blueprint's linked approach page holds its example story. Blueprint, roofing and migration demo builders supply their own snapshot media and use the strict local export pipeline.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `errors.py` | Domain errors |
| `auth/` | Authentication and access |
| [cms_pages/](cms_pages/README.md) | Page operations; DES-ALL-3 raw capability enforcement and exact legacy-occurrence grandfathering, plus DES-ORD-1 tenant-scoped picture limits |
| `custom_domain/` | Domain configuration |
| [export/](export/README.md) | Visitor-site export; DES-ALL-4 drawing precheck, structured failures and run-local cleanup |
| `footer/` | Footer settings |
| `header_nav/` | Header settings |
| `i18n/` | Translation services |
| `media/` | Media acquisition, storage and administration; _paths.py reserves gallery slug all at allocation only (DES-GAL-3), retaining tenant/deleted/excluded-row suffix behavior and legacy unrelated saves |
| `menu/` | Menu operations |
| `orion/` | Assisted planning |
| `page_templates/` | Page templates |
| `picture_first_copies.py` | DES-ALL-1 save_copy/read_copy: atomic tenant/path upsert, SHA-256 conditional non-rewrite, UTC draw time; caller commits |
| `redirects/` | Old-address redirects |
| [site_config/](site_config/README.md) | Site configuration, Look preservation and generated font catalogue resource |
| [site_demos/](site_demos/README.md) | Blueprint's Picture First snapshot, original illustrations, loopback serving and private review |
| [site_import/](site_import/README.md) | Live, artist-folder and saved-run import |
| `site_profile/` | Site profiles |
| `site_starters/` | Plan without writes; stage the family, tenant cover and drawable pages together. A standalone media landing starts as a content page until it has gallery categories. |
| `sites/` | Site context and lifecycle |
