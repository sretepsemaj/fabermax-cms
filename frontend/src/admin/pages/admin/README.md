---
kind: readme
domain: DES
status: current
---

# Page editor and list

Admin page modules load records and assemble the Pages list and saved-page editor.

**Status:** Current
**Spec:** [Five-screen page designs](../../../site/designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [PagesScreen.astro](PagesScreen.astro) | Current | DES-ORG-3 | Load the list and compose creation, page and Menu controls. |
| [PageEditorScreen.astro](PageEditorScreen.astro), [loadPageEditor.ts](loadPageEditor.ts) | Current | DES-ORG-1 | Load the selected page and render its editor. |
| [PreviewScreen.astro](PreviewScreen.astro), [loadPreview.ts](loadPreview.ts) | Current | DES-ADM-2 | Serve the private GET or POST drawing in an isolated frame. |
| [actions/](actions/) | Current | — | Handle the page create, update and delete endpoints. |
| [allPageRows.ts](allPageRows.ts) | Current | DES-ADM-4 | Order and nest every page for the Pages and Site Profile lists. |
| [api.ts](api.ts) | Current | — | Authenticated page reads, edits and preview requests. |
| [types.ts](types.ts) | Current | — | Page list and detail types with the private SEO review flag. |
| [components/](components/) | Current | DES-ALL-2..3, DES-ADM-4 | Creation and editing forms, page lists and drawing notices. |
| [errors.ts](errors.ts) | Current | — | Translate page API errors into admin messages. |
| [menuParents.ts](menuParents.ts) | Current | — | Resolve a page’s menu parent choice for the editor. |
| [pageEditView.ts](pageEditView.ts) | Current | DES-ADM-2 | Prepare editor view data, including the published or draft Preview link. |
| [pageIndexView.ts](pageIndexView.ts) | Current | — | Read list-screen state from URL parameters. |
| [pagesEditor.ts](pagesEditor.ts) | Current | — | Preview and validate edited paths and confirm deletion in the browser. |
| [ssr/](ssr/) | Current | DES-ALL-2 | Authorize requests, load pages and template metadata, and diagnose drawing failures. |

`/admin/pages` selects the list screen. `/admin/pages/[id]` and `/admin/preview` return a loader response directly or pass its result to the screen.
