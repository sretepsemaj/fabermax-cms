---
kind: readme
domain: none
status: current
---

# Import application

[Importer requirements](../site-import.md). Every import is a Picture First import (DES-ONE-6).
Specifications are built before acquisition, drawing and persistence. The shared writer and prepared visitor/export gate remain the mutation boundary.

| File | Purpose |
|---|---|
| `__init__.py` | Package |
| `specs.py` | Page, media and document write specifications |
| `picture_first.py` | Source-led collection, navigation and exact destination mapping; omit the Home menu place even when a link resolves through an alias |
| `picture_first_shop.py` | Positive product prices, trailing sizes and missing-title advice |
| `picture_first_home.py` | Named Home doorways, captions and outside website stories |
| `picture_first_content.py` | Existing drawable story, image and contact sections |
| `collection_header.py` | Plain gallery introductions and document links |
| `descriptions.py` | Source-priority alt descriptions and review advice |
| `plain_text.py` | Safe sentence links and plain paragraphs |
| `text_chunks.py` | Bounded whole-word and paragraph splitting |
| `seo.py` | Factual draft search metadata |
| `prepared.py` | Pre-mutation upload identities and serialized prospective writes |
| `drawing.py` | Actual visitor/export drawing check, including sites with no settings row |
| `visibility.py` | Lost-word and lost-image verification |
| `writer.py` | Resolve assets and persist validated pages, structural gallery parents and old-address redirects in the active tenant; refuse a second import unless it replaces the first |
| `documents.py` | Linked document discovery and file names |
| `fresh.py` | Explicit fresh-import removal |
| `mapping.py` | The shared link value import sections use |
| `titles.py` | Shared title helpers |

An actual source hub wins over --collection. Without one, an explicit collection supplies the
new media parent and replaces the first gallery menu place; gallery labels remain independent
of titles. Product addresses resolve through reserved-then-stored media identities, never filenames.
Stock is not mapped. Doorways use existing Home photos and one button, plus ordinary outside-site
stories. Missing titles and deliberately moved links are advice, not not-moved failures.
