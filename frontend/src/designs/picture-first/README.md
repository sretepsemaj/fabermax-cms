---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

Portable Picture First package; no CMS route consumes it yet. Callers own image, document and contact URLs. Home still requires three to six selected pieces; the selector may return fewer for a small library.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `cms.ts` | Current | DES-CMS-1..2 | Translate public CMS data and select Featured pictures |
| `library.ts` | Current | DES-PKG-1, DES-TPL-2 | Portable picture and document types |
| [motion/](motion/README.md) | Current | DES | Pure curves and standalone browser drivers |
| [screens/](screens/README.md) | Current | DES | Five-screen registry, resolution and style checks |
| [skin/](skin/README.md) | Current | DES | Embedded CSS and shared chrome |
| [templates/](templates/README.md) | Current | DES | Page renderers and content contracts |
