---
kind: readme
domain: none
status: current
---

# Squarespace readers

[Importer requirements](../site-import.md). Live and saved imports use the Picture First reader. A shop item listed only in the sitemap joins its parent gallery; it does not become an empty page. Older callers may supply a design keyword, but it cannot select a different reader.

| File | Purpose |
|---|---|
| `__init__.py` | Package |
| `reader.py` | Source address, JSON envelope and Picture First entry point |
| `pages.py` | Source page kind classification |
| `products.py` | Product details and collection-title cleanup |
| `sitemap.py` | Source addresses |
| `picture_first.py` | Fidelity pages, shop provenance, item identities and genuine Home aliases |
| `picture_first_shop.py` | Product-to-picture adaptation and displayed shop banner cleanup |
| `fidelity_html.py` | Ordered words, pictures, source context and navigation |
| `fidelity_structure.py` | Layout versus unsupported-content classification |

Shops use the existing product reader, retaining source order and fullUrl paths. Raw archives
are never rewritten. Empty shops retain collection provenance so the mapper can refuse imports
without a source hub or explicit collection. Home-copy comparison ignores source identities,
not differing words or pictures; arbitrary non-Home pages remain distinct.
