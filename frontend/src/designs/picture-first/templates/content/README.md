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
| `contact.ts` | Current | DES-CNT-1, DES-LNK-1, DES-PRT-2, DES-SUB-1, DES-TPL-1, DES-TPL-3 | Contact renderer |
| `index.ts` | Current | DES-CON-2, DES-CRD-3..4, DES-TPL-4, DES-TTL-1 | Public declarations and rendering |
| `story.ts` | Current | DES-CNT-1..2, DES-CON-2, DES-CRD-2..4, DES-LNK-1, DES-ORD-1, DES-PRT-2, DES-SCR-1, DES-SUB-1, DES-TPL-1, DES-TPL-3..4, DES-TTL-1 | Story renderer |
| `words.ts` | Current | DES-CRD-4..5 | Scene-local alignment, scaled responsive word sizes and explicit ink (including inline links); only selected rules are emitted |
| `text.ts` | Current | DES-CNT-1..2, DES-CON-2, DES-LNK-1, DES-TPL-3 | Shared validated text/link rendering and exact blank-line paragraph splitting |

`picture_split: "half"` adds a story-local body class and equal-width scene grids on sideways/laptop screens taller than 500px. Picture order, image fit, text line caps and motion are retained. Absence and `picture_larger` emit neither class nor CSS.

DES-CRD-2/3: `StorySection` can override picture size and side independently. Only chosen tracks receive the override classes; their local tall-wide rules follow the legacy split styles. A larger picture gets three fifths of the columns and a 90svh height cap. Without a section choice no new CSS or markup is emitted.

Story accepts zero to four picture sections and text in any saved order. `ContentStoryContent.order`
is supplied only for non-natural order, keeping complete natural-order HTML unchanged. CMS content
and contact pages both use this renderer; optional/repeated/empty contacts retain their positions.
The public legacy Contact renderer optionally draws text, questions and links after static details.
Admin/backend enforcement owns the four-picture editing limit, excluding contact photos.
Bodies and FAQ answers split on blank lines without trimming or losing separators.
All paragraph paths recognize only whole `[words](address)` sentence links. The shared
inline renderer escapes labels and literal text, validates site paths, credential-free
http(s), mailboxes and telephone destinations, and leaves prefixing to pageContext once.
No-link documents, year rows, styles and scripts retain their existing fingerprints.
Headingless pictures may carry an empty body instead of imported placeholder HTML;
long adjacent text remains in following text sections, without another photo.
Year-led paragraphs use a fixed-width year column and a separate rest element, preserving
all original whitespace. Non-year bodies without blank lines retain their previous
serialization. Only text headings equal to the page title (case-insensitively) are suppressed;
validation still applies. Contact details retain their static serialization.
Optional `navigation` entries render an escaped semantic row immediately below the title;
`pageContext` applies the caller's href transformation. The menu part supplies parent first,
then published menu children; childless pages omit the field and row entirely.
These renderer extensions are covered by
`frontend/tests/designs/picture-first/templates/content-flexible.test.ts`;
CMS mapping lives in `../../site.ts` and `../../sections.ts`; optional document
context lives in `../page-head.ts`.
