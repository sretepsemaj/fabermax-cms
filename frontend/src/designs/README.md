---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/

The design spec and its portable drawing live together here. Picture First renders every visitor site.

**Status:** Current
**Spec:** [Five-screen page designs](designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [designs.md](designs.md) | Current | DES | Rules for the visitor drawing, the admin controls that affect it, and frontend organization. |
| [picture-first/](picture-first/README.md) | Current | DES | Read CMS data, choose a page type and draw the complete visitor document. |

The public adapter, export checker and admin drawing diagnostics call `picture-first/site.ts` with CMS data.
