---
kind: readme
domain: none
status: current
---

# Frontend source

Other entries: `assets/` (bundled media), `components/` (shared UI), `env.d.ts` (environment
types), `layouts/` (page shells), `lib/` (infrastructure), `middleware.ts` (request boundary),
`pages/` (routes), and `styles/` (Classic and shared styles).

[designs/](designs/README.md) contains the portable page designs and their governing spec.
Picture First's authoritative font catalogue and own-look renderer stay inside that boundary.
`features/` adapts settings, live/preview APIs and snapshot exports; portable designs perform
no API or filesystem I/O. [Admin routes](pages/admin/README.md) supply the existing save actions and forms. The [layout](layouts/README.md) fixes authenticated admin presentation; [admin components](components/admin/README.md) share the heading action.
