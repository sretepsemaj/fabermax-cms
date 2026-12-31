---
kind: readme
domain: none
status: current
---

# Backend application

Saved-copy imports: [services/site_import](services/site_import/README.md),
invoked by `utils/scripts/import_squarespace.py`.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `main.py` | Application entry point; internal Picture First copy router mounted only under /internal |
| `api/` | API endpoints; internal Picture First page projection returns published pages and an unpublished-requested-address boolean without draft content, using the copy boundary's tenant/host/path guards; the stored page design never selects a renderer; `GET /api/public/v1/app-look` gives the default (FaberMax) site's settings, header, footer and published pages on every address, for login, signup and the admin's look (DES-APP-1..3) |
| [cms/](cms/README.md) | CMS definitions and starters; byte-mirrored Picture First drawing/write capabilities |
| `core/` | Configuration |
| `db/` | Database setup and migrations; 0018 adds durable Picture First copies and copy-only SQLite site-delete cascade; 0021 adds nullable recipe-gallery provenance with no ownership backfill |
| `i18n/` | Translations |
| `models/` | Database models, including tenant/address-keyed PictureFirstPageCopy and private generated-gallery origin on CmsPage |
| `schemas/` | Validated input/output shapes; page_content/slot_section.py validates optional feature_split picture size/side and word alignment/size/colour without adding defaults. story_colors.py checks strict six-digit hex values and site_config.py accepts optional recent story colours and normalizes legacy design input to Picture First. StoryPageSettings distinguishes an omitted picture_split from the two explicit content/contact choices; copy/page-projection paths reject unsafe/encoded traversal, HTML is limited to 5 MiB UTF-8 and PictureFirstPagesRead exposes no draft fields |
| [services/](services/README.md) | Domain operations, including site import |
| `utils/` | Shared utilities and command-line scripts, including the private Picture First Blueprint preview; no scene-sheet/sign-off build |
| `requirements.txt` | Runtime dependencies |
