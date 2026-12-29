---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/

The five-screen page designs that draw a site's public pages, including portable Picture First picture pages and not-found documents. The public adapter keeps durable visitor copies under DES-ALL-1; DES-ALL-4 requires visitor snapshot exports to draw every required address or fail with named reasons, without substitute documents. DES-ONE-1 applies that same drawing to every site, including Preview and demos; historical identity values are not switches. DES-ONE-3/4 remove the previous visitor implementation and make Picture First the spec's sole drawing reference. Route and snapshot adapters stay outside this portable package.

The Picture First admin story card groups its drawn fields under Picture, Words, Button and Look (DES-CRD-1). It saves picture size and side independently (DES-CRD-2/3), and can line up, scale and recolour just that story’s words (DES-CRD-4). Black and white are one-click choices even without an exact match in the site palette (DES-CRD-5). Without an override, live, Preview and export documents retain their original bytes, including pages saved with the older page-wide split.

The visitor drawing is independent of the authenticated admin shell. DES-ADM-1/2 keep the admin in FaberMax's default theme and put the route back to the public drawing beside each screen heading. DES-ADM-3 gives this shell its FaberMax mark; the site's name remains the Home heading. DES-ADM-4 shares the full Pages list with Site Profile and reserves starter suggestions for empty sites. Login and signup use the fixed FaberMax frame without authenticated tools. Authenticated Preview frames the complete visitor drawing separately from admin CSS. DES-ONE-2 and the DES-SET-3 inventory govern the controls offered for all stored design flags.

**Status:** Current
**Spec:** [Five-screen page designs](designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `designs.md` | Current | DES | Spec |
| [picture-first/](picture-first/README.md) | Current | DES | Portable renderers, embedded styles and CMS translator consumed by the public adapter for every site |
