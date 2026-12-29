---
kind: readme
domain: none
status: current
---

# Frontend source

Other entries: `assets/` (bundled media), `components/` (shared UI), `env.d.ts` (environment
types), `layouts/` (page shells), `lib/` (infrastructure), `middleware.ts` (request boundary),
`pages/` (the four visitor endpoints and admin routes), and `styles/` (global.css for the admin; visitor styles are embedded in the design).
Visitor routes return complete Picture First documents, not Astro components or layout slots.
The admin keeps its shared `components/admin`, `components/ui` and `components/tokens`.

[designs/](designs/README.md) contains the portable page designs and their governing spec.
Picture First's authoritative font catalogue and own-look renderer stay inside that boundary.
`features/` adapts settings, authenticated Preview revisions and every public or snapshot route to Picture First. The request boundary preserves Preview's private caching and noindex headers; portable designs perform
no API or filesystem I/O. [Admin routes](pages/admin/README.md) supply the existing save actions and forms. The [layout](layouts/README.md) fixes authenticated admin presentation; [admin components](components/admin/README.md) share the heading action.
