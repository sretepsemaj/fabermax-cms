---
kind: readme
domain: none
status: current
---

# Media

The media feature supplies CMS picture records and the admin image library.

| Entry | Clauses | Purpose |
|---|---|---|
| [admin/](admin/) | — | Authenticated library queries, uploads, edits and deletion. |
| [core/](core/) | DES-GAL-3 | Media types, normalization, collection choices and artwork paths. |
| [images/](images/) | DES-SET-3 | Image record helpers and the [picture library editor](images/admin/README.md). |
| [public/](public/) | DES-CMS-1 | Fetch public media records for the drawing. |

The public page adapter calls `public/api.ts` for pictures; admin media routes use `images/admin/` to load and edit the library.
