---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/media/

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-GAL-1..2, DES-GAL-4, DES-LNK-1, DES-MOT-1, DES-PCE-1..3, DES-TPL-1..2, DES-TPL-5, DES-TTL-1 | Gallery and picture page declarations and rendering |
| `all.ts` | Current | DES-GAL-3..4 | Portable still whole-picture grid, intrinsic dimensions, native lazy loading, own metadata and local column rules |
| `view-switch.ts` | Current | DES-GAL-4 | Outline-only nav anchors and navigation-local 44px targets, em-sized symbols and native focus outlines |
| `header.ts` | Current | DES-GAL-2, DES-LNK-1 | Escaped optional introduction and strict collection/gallery links |

`renderMediaAll` takes the isolated gallery library, existing image/picture URL callbacks and
page context. Its grid-local 1280px threshold distinguishes the turned tablet from the laptop;
shared screen rules remain untouched. `renderViewSwitch` emits four squares toward `/all` and
one square back, both outline-only; neither uses scripts or visible words. `pictureFirst.sharedHeader`
appends the anchor after Menu, outside its fold. The direct `renderMediaCategory` API
adds a switch only with pictures and a routable two-part current address. All remaining scenes,
words, images and serialized motion scripts are unchanged after removing the enquiry paragraphs. `gallery-all.test.ts` and
`gallery-all-screens.test.ts` under frontend/tests/designs/picture-first verify these contracts,
including title-off, all five screens, both motion and colour preferences, JavaScript disabled
and open Menu. Styles are emitted only into gallery/grid documents with a switch.

`mediaPieceTemplate` declares Media/piece with required `image`, `backLabel`, `backPath`
string slots. `MediaPieceContent` is its portable input. `renderMediaPiece(site, library,
content, imageUrl, pieceUrl, askUrl?, currentPath?, options?)` returns a complete document;
callers own URLs. `renderMediaCategory(site, library, content, imageUrl, askUrl?, currentPath?, options?)`
retains the same positional API. Both `askUrl` parameters are ignored optional compatibility
slots, never invoked; pass `undefined` to reach the unchanged current-path/options slots.
Neither renderer offers per-picture enquiries. Gallery, grid and picture documents filter the
exact obsolete enquiry CSS rule locally; shared base CSS is unchanged. `pieceNeighbours(library, id)` returns original previous/next
same-category pieces in library order, without wrapping. Unknown IDs and missing
pieces are errors. Details preserve artist text in size, medium, price, description
order; empty details still have a page. `backPath` must be an absolute site path.

Collections optionally draw intro and `{label, href}` links beneath their title and before
covers. Categories share the link renderer. Absent/empty features add no markup or CSS;
existing complete-document fingerprints remain unchanged. Title-off retains its accessible
heading and meaningful intro/navigation without an empty band. Links accept ordinary site
paths and http(s) URLs only; text and attributes are escaped, and the existing page context
applies base-path callbacks only to site/document addresses. The real media editor exposes
intro and repeatable accessible link controls; Classic's separate links are unchanged.

Executed evidence: frontend/tests/designs/picture-first/collection-header.test.ts (synthetic
five-screen drawing, both motion settings, safety, callbacks and byte equality),
frontend/tests/features/pages/admin/page-title-editor.test.ts (real form/action add/edit/remove
and save), frontend/tests/designs/picture-first/home-gallery.test.ts and
frontend/tests/designs/picture-first/templates/flow-compatibility.test.ts (unchanged unrelated
goldens; gallery/picture changes separately compare complete preserved-base remainders).
