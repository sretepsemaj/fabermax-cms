---
kind: readme
domain: DES
status: current
---

# frontend/src/site/

Picture First takes CMS records and draws complete HTML without fetching pages or pictures itself. Start at `route.ts` to follow a public address to its drawing.

**Status:** Current
**Spec:** [Five-screen page designs](designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [route.ts](route.ts) | Current | DES-ADM-1, DES-ADM-4, DES-ALL-2..3, DES-CON-2, DES-CRD-7, DES-GAL-1..3, DES-GAL-5, DES-HOM-1..2, DES-HOM-4, DES-LOOK-1, DES-LOOK-3, DES-MAP-1, DES-ONE-1, DES-ONE-3..4, DES-ORG-1..2, DES-ORG-5, DES-PCE-2, DES-PRT-2, DES-SUB-1, DES-TTL-1 | Match an address to Home, content, gallery, grid or picture; return HTML, a missing result or a drawing failure. |
| [designs.md](designs.md) | Current | DES | Rules for the visitor drawing, the admin controls that affect it, and frontend organization. |
| [read/](read/README.md) | Current | DES | Convert CMS records to drawing types for the router and renderers. |
| [public-head.ts](public-head.ts) | Current | — | Choose search and share metadata, including picture details and the caller’s canonical address. |
| [app-frame.ts](app-frame.ts) | Current | DES-APP-1 | Draw the FaberMax site's header, footer and look around an app screen such as login. |
| [admin-bar.ts](admin-bar.ts) | Current | DES-ADM-2..3, DES-SWT-3 | Build the member-only HTML and styles inserted by the visitor adapter. |
| [failure.ts](failure.ts) | Current | DES-ALL-2, DES-ALL-4 | Translate drawing errors into guidance for owners. |
| [draws.json](draws.json) | Current | — | Shared table of supported content, editable fields and rendering exceptions. |
| [draws.ts](draws.ts) | Current | DES-ALL-3, DES-CRD-1, DES-GAL-5, DES-HOM-2, DES-ONE-2, DES-ONE-5, DES-ONE-7, DES-ORG-4, DES-SET-4 | Read the capability table and project supported choices for editors. |
| [fonts.json](fonts.json) | Current | — | Catalogue of supported local typefaces, stacks and aliases. |
| [fonts.ts](fonts.ts) | Current | DES-LOOK-2 | Bind the catalogue to the Look part’s font resolver. |
| [page-kinds/](page-kinds/README.md) | Current | DES | Page renderers, their content contracts and shared document metadata. |
| [parts/](parts/README.md) | Current | DES | Shared header, footer, menu and site look. |
| [style/](style/README.md) | Current | DES | Embedded stylesheets and tokens used by the templates. |
| [motion/](motion/README.md) | Current | DES | Animation curves and scripts for slides, scrolling and cover labels. |
| [screens/](screens/README.md) | Current | DES | Screen registry, named media queries and stylesheet checks. |

The public and export adapters call `renderSitePage`, which reads CMS data and selects a renderer in `page-kinds/`.
