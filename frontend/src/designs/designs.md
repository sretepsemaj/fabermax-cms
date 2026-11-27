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
for five screens: phone and tablet, each upright and sideways, and laptop. The builder's code as
of commit `c8d7663` is kept unchanged in `reference/picture-first/` until the move is finished;
"as the builder did" below means that code.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Screens](#screens) | DES-SCR-1 | 1 Planned |
| [Package](#package) | DES-PKG-1 | 1 Planned |
| [Templates](#templates) | DES-TPL-1, DES-TPL-2 | 2 Planned |
| [CMS data](#cms-data) | DES-CMS-1, DES-CMS-2 | 2 Planned |

## Screens

### DES-SCR-1

**Every public page is right on all five screens.**
Every page a design draws MUST be checked in a real browser at the five screens in
`backend/app/cms/screens.py`, with motion on and reduced, with no sideways scroll.

*Why:* a site is seen on phones and tablets turned either way as often as on a laptop.

Status: Planned · Verified by: not built

## Package

### DES-PKG-1

**The designs run anywhere the CMS runs.**
The Picture First designs (screens, skin, motion and templates) MUST live in
`frontend/src/designs/picture-first/` and MUST draw a page without reading any file: styles are
carried in modules the code imports, so the same code works under plain Node, in tests and in the
built Astro server. Code in `frontend/src/designs/` MUST import nothing at run time from outside
that folder; it MAY import CMS types with `import type`.

*Why:* the builder read its stylesheets from disk, which breaks once the CMS is built for live.

Status: Planned · Verified by: not built

## Templates

### DES-TPL-1

**The pages look as the builder drew them.**
Home, the gallery index, a gallery category, the story page and the contact page MUST keep the
builder's render function names and parameters, and for the same input MUST produce the same HTML
as the builder did, except where DES-TPL-2 says otherwise.

*Why:* the operator approved these pages at five screens in the builder; moving them must not
change them.

Status: Planned · Verified by: not built

### DES-TPL-2

**Every picture appears, with only the details it has.**
A picture's medium, size and price MUST each be shown only when set, in that order, exactly as
written; a picture with none of them MUST still appear in its gallery category.

*Why:* in the CMS every gallery picture is a piece, but not every piece has its details filled in.

Status: Planned · Verified by: not built

## CMS data

### DES-CMS-1

**The designs draw from the CMS's own data.**
A translator MUST turn a site's settings, its pages and its public pictures, as the CMS front end
loads them, into the site and picture library the designs draw from. Only gallery pictures with a
collection, category and slug take part, in the CMS's order; their medium is the materials joined
with ", ", and size and price are kept exactly as written. The menu is the published top-level
pages shown in the menu, in menu order. A picture that cannot be drawn (no width or height) is left
out and reported by name, never silently.

*Why:* the operator keeps editing in the CMS admin; the designs must show what is saved there.

Status: Planned · Verified by: not built

### DES-CMS-2

**Home shows the pictures marked Featured.**
Home MUST show the pictures marked Featured, in the CMS's order, at most six; with fewer than
three, it MUST add the first other pictures in order until there are three.

*Why:* the Featured checkbox is how the operator chooses Home's pictures.

Status: Planned · Verified by: not built
