---
kind: readme
domain: none
status: current
---

# Site configuration

The admin settings loader shares its promise for a single request, so the page, editor and enclosing layout see one design choice without another settings fetch. The site cards describe which colours and fonts already work with the site’s own look and which controls take effect in stage 2. Help does not change form names or serialization. See the [settings stage table](../../designs/designs.md#des-set-3).

| Entry | Purpose |
|---|---|
| `admin/` | Site editor, form parsing and request-local settings loader |
| `core/` | Identity, theme and palette contracts and normalization |
| `public/` | Public settings loader |
