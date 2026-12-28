---
kind: readme
domain: none
status: current
---

# Squarespace readers

[Importer requirements](../site-import.md). Live and saved imports use the Picture First reader. A shop item listed only in the sitemap joins its parent gallery; it does not become an empty page. The legacy reader remains available for plan compatibility.

| File | Purpose |
|---|---|
| `__init__.py` | Package |
| `reader.py` | Classic orchestration and explicit Picture First dispatch |
| `pages.py` | Classic page reading |
| `products.py` | Shared product reading and collection-title cleanup; Classic output unchanged |
| `sitemap.py` | Source addresses |
| `picture_first.py` | Fidelity pages, shop provenance, item identities and genuine Home aliases |
| `picture_first_shop.py` | Product-to-picture adaptation and displayed shop banner cleanup |
| `fidelity_html.py` | Ordered words, pictures, source context and navigation |
| `fidelity_structure.py` | Layout versus unsupported-content classification |

Shops use the existing product reader, retaining source order and fullUrl paths. Raw archives
are never rewritten. Empty shops retain collection provenance so the mapper can refuse imports
without a source hub or explicit collection. Home-copy comparison ignores source identities,
not differing words or pictures; arbitrary non-Home pages remain distinct.
