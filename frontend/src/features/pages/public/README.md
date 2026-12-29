---
kind: readme
domain: DES
status: current
---

# Public page adapter

This adapter turns a visitor or Preview request into a Picture First response.

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs/designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [api.ts](api.ts) | Current | DES-ALL-1 | Fetch CMS pages, selecting the internal projection for ordinary visitors. |
| [pictureFirst.ts](pictureFirst.ts) | Current | DES-ONE-1, DES-ALL-1..2, DES-ALL-4, DES-MAP-1, DES-GAL-3, DES-SWT-3 | Draw the response, distinguish missing pages from failures and add the member bar when eligible. |
| [pictureFirstCopies.ts](pictureFirstCopies.ts) | Current | DES-ALL-1..2 | Server-only kept-copy reads, deduplicated writes and failure logging. |
| [pictureFirstPages.ts](pictureFirstPages.ts) | Current | DES-ALL-1 | Read published pages and the unpublished-address marker for this host. |
| [ssr.ts](ssr.ts) | Current | DES-ONE-3 | Load site settings in the request context. |

Astro page routes call `loadSiteConfig` and `pictureFirstResponse`; the adapter loads CMS data and calls the portable drawing or the strict export helper.
