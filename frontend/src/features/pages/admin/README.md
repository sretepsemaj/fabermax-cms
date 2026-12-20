---
kind: readme
domain: DES
status: current
---

# Admin page drawing diagnostics and capabilities

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs/designs.md)

DES-ALL-2 diagnostics are server-only, request-local and limited to published Picture First
pages. The editor reuses its single settings load and supplied slot-layout labels; its saved
page is checked with full public pages, media, footer, metadata and URL/image callbacks.
Only a failed draw reads a kept copy, via `pictureFirstCopies(...).read()`. The admin uses
only its timestamp, never its HTML. Escaped technical details sit behind a native summary.
Drafts have no visitor-copy notice. A failed loader/renderer gets generic owner language.

For Picture First, the Home title help distinguishes the admin name from a public heading. The section editor identifies supported sections and explains the stage-3 expansion. Both reuse the editor’s request-local design choice.

Home's page settings now offer an off-by-default navigation switch while its site name or logo always links Home. Show under explains the parent’s choice. When `menuParentChoice.hasChildren` is true, Page settings also offers “Show the pages under it as a dropdown”. Off leaves the children on the parent page; on shows them under the parent in both header menus. The update action distinguishes an unchecked switch from a page that did not offer it. The update action keeps Home's root path and any saved menu label/order.

The Pages screen reuses the existing full pages prop and loads shared public rendering
inputs once, not per row. Each published page is drawn once; drafts never are. A label
lookup is shared when needed. Marks disappear after repair on the next load, with no
stored error state or cross-tenant cache. Classic/missing/unknown designs perform no
diagnostic page, media, footer, label or copy I/O. Forms, authorization and action routes
are unchanged; no diagnostic script or endpoint is exposed to the browser.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `api.ts` | Current | — | Admin API with private list/detail review-state normalization |
| `types.ts` | Current | — | Private admin list/detail projection with the imported SEO review flag |
| `errors.ts` | Current | — | Existing admin error messages |
| `menuParents.ts` | Current | — | Existing menu parent choices |
| `pageEditView.ts` | Current | DES-ADM-2 | Editor view data, including the published path or authenticated saved-draft Preview for the heading action |
| `pageIndexView.ts` | Current | — | Existing Pages view preparation |
| `pagesEditor.ts` | Current | — | Existing menu browser controls |
| `ssr/` | Current | DES-ALL-2 | Existing admin loaders and read-only drawing diagnosis |
| `components/` | Current | DES-ALL-2, DES-ALL-3, DES-ORD-1, DES-TTL-1 | Existing forms/cards plus diagnostic notices and list marks |
| `ssr/drawing.ts` | Current | DES-ALL-2 | Public-equivalent snapshots, original structured failures, owner labels and read-only editor/list diagnosis |
| `components/editPage/PageContentSection.astro` | Current | DES-CNT-3 | Hand off the design and saved content to the section editor; no page-wide picture size control |
| `components/editPage/EditPage.astro` | Current | DES-ALL-2, DES-ORD-1, DES-TTL-1 | Existing single settings gate, notice above unchanged title/picture-limited form |
| `components/createPage/CreatePage.astro` | Current | DES-ALL-2 | Share the list diagnosis across existing Pages cards |
| `allPageRows.ts` | Current | DES-ADM-4 | Read-only preorder for both Pages and Site Profile: Home first, then roots and siblings by nav order (unset last), path and ID. Missing parents become roots; disconnected cycles are visited once. |
| `components/createPage/PageListSection.astro` | Current | DES-ALL-2, DES-ADM-4 | Shared nested editor links with actual page titles, counts and draft, SEO and drawing indicators; independent of menu visibility |

DES-ALL-3 reuses this same settings result for Home/content/contact sections and media editing. Picture First offers only recursively drawn fields and supported layouts, with no Show all, older-type group, variant Look or custom-layout escape hatch. Its story card instead offers picture size and side plus word alignment, size and colour. EditPage passes the section editor its site’s palette dots, recent custom colours and actual scene background using the existing settings read. Unsupported saved sections are opaque read-only items with Delete/Undo; supported sections have undrawn values removed from content_json. Home links use site paths and effective-source guards; media keeps heading/intro/title plus normal page administration. Classic controls/serialization and DES-ALL-2 notices remain unchanged. `frontend/tests/features/pages/admin/draws-editor.test.mjs` builds the real components with backend metadata faked offline and tests actual action payloads, allowed edits, nested list operations, operator restrictions and legacy undo.

The private imported-SEO mark also reaches the real editor through getAdminPage, not the
shared public CmsPage normalizer. PageSeoSection offers an initially unticked review checkbox
only on marked pages, inside the existing EditPage form (including the media SEO wrapper).
The update action sends seo_checked: true only when ticked; normal full-form saves still send
SEO values but are not themselves confirmation. Executed verification:
frontend/tests/features/pages/admin/seo-review-editor.test.mjs compiles the real editors,
loads the actual private API normalizer and update action against a fake network, and checks
content/contact/Home/media plus legacy pages in Chromium. The existing
frontend/tests/features/pages/admin/seo-list.test.mjs also passed with draft/drawing labels unchanged.

Evidence: `frontend/tests/features/pages/admin/drawing-notices.test.mjs` builds all three
real Astro components with a fake backend and observes the actual renderer in Chromium.
It covers successful/broken/repaired pages, copy dates and failed lookups, backend failure,
escaping and keyboard summary access, shared load/draw counts, Classic/unknown/draft
exclusions, and no kept HTML, copy writes or browser diagnostic I/O. The existing
`page-title-editor.test.ts` and `picture-limit-editor.test.ts` retain editing/control checks
with additional public diagnostic requests faked offline.
