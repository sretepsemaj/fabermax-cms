---
kind: readme
domain: none
status: current
---

# Picture library editor

Upload and edit forms share the gallery placement controls. Both receive the admin request’s design flag: on Picture First, the picture layout preset and tags carry stage-3 help. Their stored values and save actions do not depend on the design.

The library and single-image editor both use the shared admin PageHeader. Their View site action opens Home; display of stored media metadata and the upload/save actions are independent of the shell theme.

| Entry | Purpose |
|---|---|
| `components/` | Library, upload and editing forms |
| `api.ts` | Image media API |
| `libraryFilter.ts` | Library filtering |
| `ssr.ts` | Admin image loaders |
| `usedFor.ts` | Media role choices and labels |
