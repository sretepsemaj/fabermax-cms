---
kind: readme
domain: none
status: current
---

# Shared admin UI

`layout/` contains PageShell, sections and PageHeader. PageHeader places a real new-tab View site link beside the title and leaves room for Back. Callers pass the translator with the `admin/index/header` namespace; the default destination is Home. The saved-page editor supplies its page-specific destination. Login and signup pass `preLogin` to omit the action.

`actions/`, `alerts/`, `cards/` and `fields/` provide controls and presentation shared by the editors. On authenticated screens the enclosing layout sets fixed theme variables; a control's value still comes from the real site.
