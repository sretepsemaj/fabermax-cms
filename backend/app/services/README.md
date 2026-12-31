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

`site_starters/` keeps only what signup and the site profile use (DES-ONE-6): `picture_first.py` composes Home's pictures and link, and `cover.py` supplies a tenant cover picture when no published site photo exists.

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
| [site_import/](site_import/README.md) | Live, saved-run and in-FaberMax copy import into Picture First pages |
| `site_profile/` | Site profiles |
| `site_starters/` | Signup's starting Home pictures and tenant cover (DES-ONE-6) |
| `sites/` | Site context and lifecycle |
