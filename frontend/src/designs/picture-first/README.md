---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/

Picture First takes CMS records and draws complete HTML without fetching pages or pictures itself. Start at `site.ts` to follow a public address to its drawing.

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [site.ts](site.ts) | Current | DES-ADM-1, DES-ADM-4, DES-ALL-2..3, DES-CON-2, DES-GAL-1..3, DES-GAL-5, DES-HOM-1..2, DES-LOOK-1, DES-LOOK-3, DES-MAP-1, DES-ONE-1, DES-ONE-3..4, DES-ORG-5, DES-PCE-2, DES-PRT-2, DES-SUB-1, DES-TTL-1 | Match an address to Home, content, gallery, grid or picture; return HTML, a missing result or a drawing failure. |
| [cms.ts](cms.ts) | Current | DES-CMS-1..3, DES-GAL-3, DES-TPL-5 | Translate public settings, pages and media into the site and gallery library; select Featured pictures. |
| [sections.ts](sections.ts) | Current | DES-ALL-2..3, DES-CON-1..2, DES-CRD-2..4, DES-MAP-2, DES-ORD-1 | Map saved sections to ordered story pictures, text, links and contact details. |
| [gallery.ts](gallery.ts) | Current | DES-GAL-3 | Identify gallery pictures and resolve leaf-gallery grid addresses. |
| [home-photos.ts](home-photos.ts) | Current | DES-ALL-2, DES-HOM-1 | Resolve Home’s own slide list separately from the gallery library. |
| [page-photos.ts](page-photos.ts) | Current | DES-ALL-2, DES-MAP-3 | Resolve section pictures with dimensions and alt text; describe invalid data with `MappingError`. |
| [library.ts](library.ts) | Current | DES-CMS-3, DES-PKG-1, DES-TPL-2, DES-TPL-5 | Types for the pictures, pieces and documents a template can use. |
| [public-head.ts](public-head.ts) | Current | — | Choose search and share metadata, including picture details and the caller’s canonical address. |
| [admin-bar.ts](admin-bar.ts) | Current | DES-ADM-2..3, DES-SWT-3 | Build the member-only HTML and styles inserted by the visitor adapter. |
| [failure.ts](failure.ts) | Current | DES-ALL-2, DES-ALL-4 | Translate drawing errors into guidance for owners. |
| [draws.json](draws.json) | Current | — | Shared table of supported content, editable fields and rendering exceptions. |
| [draws.ts](draws.ts) | Current | DES-ALL-3, DES-CRD-1, DES-GAL-5, DES-HOM-2, DES-ONE-2, DES-SET-4 | Read the capability table and project supported choices for editors. |
| [fonts.json](fonts.json) | Current | — | Catalogue of supported local typefaces, stacks and aliases. |
| [fonts.ts](fonts.ts) | Current | DES-LOOK-2 | Bind the catalogue to the Look part’s font resolver. |
| [look.ts](look.ts) | Current | — | Re-export look and header lettering helpers. |
| [templates/](templates/README.md) | Current | DES | Page renderers, their content contracts and shared document metadata. |
| [parts/](parts/README.md) | Current | DES | Shared header, footer, menu and site look. |
| [skin/](skin/README.md) | Current | DES | Embedded stylesheets and tokens used by the templates. |
| [motion/](motion/README.md) | Current | DES | Animation curves and scripts for slides, scrolling and cover labels. |
| [screens/](screens/README.md) | Current | DES | Screen registry, named media queries and stylesheet checks. |

The public and export adapters call `renderSitePage`, which reads CMS data and selects a renderer in `templates/`.
