---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/content/

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `contact.ts` | Current | DES-CNT-1, DES-SUB-1, DES-TPL-1, DES-TPL-3 | Contact renderer |
| `index.ts` | Current | DES-CON-2, DES-SUB-1, DES-TPL-4, DES-TTL-1 | Public declarations and rendering |
| `story.ts` | Current | DES-CNT-1, DES-CON-2, DES-SUB-1, DES-TPL-1, DES-TPL-3..4, DES-TTL-1 | Story renderer |
| `text.ts` | Current | DES-CNT-1..2, DES-CON-2, DES-SUB-1, DES-TPL-3 | Shared validated text/link rendering and exact blank-line paragraph splitting |

Story accepts zero to four picture sections, followed by ordered text sections.
Contact optionally draws the same text, questions and links after its static details.
Bodies and FAQ answers split on blank lines without trimming or losing separators.
Year-led paragraphs use a fixed-width year column and a separate rest element, preserving
all original whitespace. Non-year bodies without blank lines retain their previous
serialization. Only text headings equal to the page title (case-insensitively) are suppressed;
validation still applies. Contact details retain their static serialization.
Optional `navigation` entries render an escaped semantic row immediately below the title;
`pageContext` applies the caller's href transformation. `site.ts` supplies parent first,
then published menu children; childless pages omit the field and row entirely.
These renderer extensions are covered by
`frontend/tests/designs/picture-first/templates/content-flexible.test.ts`;
CMS mapping lives in `../../site.ts` and `../../sections.ts`; optional document
context lives in `../page-head.ts`.
