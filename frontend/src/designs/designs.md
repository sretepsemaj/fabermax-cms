---
kind: spec
domain: DES
status: planned
appendix: none
---

# Five-screen page designs

**Status:** Planned. Governing spec for the `DES` domain
([registry](../../../architecture.md#domain-code-registry)), covering `frontend/src/designs/`.

The Picture First page designs, moved from the FaberMax CMS builder, draw a site's public pages
for five screens: phone and tablet, each upright and sideways, and laptop.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Screens](#screens) | DES-SCR-1 | 1 Planned |

## Screens

### DES-SCR-1

**Every public page is right on all five screens.**
Every page a design draws MUST be checked in a real browser at the five screens in
`backend/app/cms/screens.py`, with no sideways scroll.

*Why:* a site is seen on phones and tablets turned either way as often as on a laptop.

Status: Planned · Verified by: not built
