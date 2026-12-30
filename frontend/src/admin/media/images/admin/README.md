---
kind: readme
domain: none
status: current
---

# Picture library editor

These modules serve the admin picture library and its image editor.

| Entry | Clauses | Purpose |
|---|---|---|
| [LibraryScreen.astro](LibraryScreen.astro), [ImageEditorScreen.astro](ImageEditorScreen.astro) | DES-ORG-3 | Load the list or selected image for the media routes. |
| [api.ts](api.ts) | — | Image-specific exports of the shared admin media API. |
| [components/](components/) | DES-SET-3 | Library, upload and image detail forms. |
| [libraryFilter.ts](libraryFilter.ts) | — | Read filter choices from the URL and select matching images. |
| [ssr.ts](ssr.ts) | — | Load image details or the list with the request credentials. |
| [usedFor.ts](usedFor.ts) | — | Media role choices and owner-facing labels. |

The image screens load records through `ssr.ts`; media action endpoints call `api.ts` to save, upload or delete.
