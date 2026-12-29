---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/content/

The story renderer draws ordered CMS content, including contact sections. A separate contact renderer serves the standalone template API.

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-CON-2, DES-CRD-3..4, DES-TPL-4, DES-TTL-1 | Content types, template declarations and exports for both renderers. |
| [story.ts](story.ts) | Current | DES-CNT-1..2, DES-CON-2, DES-CRD-2..4, DES-LNK-1, DES-ORD-1, DES-PRT-2, DES-SCR-1, DES-SUB-1, DES-TPL-1, DES-TPL-3..4, DES-TTL-1 | Render picture scenes, text and optional contact sections in saved order. |
| [contact.ts](contact.ts) | Current | DES-CNT-1, DES-LNK-1, DES-PRT-2, DES-SUB-1, DES-TPL-1, DES-TPL-3 | Render the standalone contact template with its details and trailing text. |
| [text.ts](text.ts) | Current | DES-CNT-1..2, DES-CON-2, DES-LNK-1, DES-TPL-3 | Validate and render paragraphs, inline links and contact details. |
| [words.ts](words.ts) | Current | DES-CRD-4..5 | Set alignment, size and ink for an individual story’s words. |

`site.ts` calls `renderContentStory`; `story.ts` and `contact.ts` use shared text helpers and page parts.
