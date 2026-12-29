---
kind: readme
domain: none
status: current
---

# Frontend

The Astro application serves the CMS admin and draws visitor pages with Picture First. Static exports use the same drawing with a CMS snapshot instead of live data.

| Entry | Clauses | Purpose |
|---|---|---|
| [src/](src/README.md) | DES-ONE-1..3 | Application routes, admin features and the [portable visitor drawing](src/designs/picture-first/README.md). |
| [public/](public/README.md) | DES-LOOK-2 | Local assets served alongside the application. |
| [tests/](tests/README.md) | DES-ORG-5 | Find drawing, editor and export coverage, fixtures and shared helpers. |
| [astro.config.mjs](astro.config.mjs) | DES-ALL-4 | Select server or static output and configure base paths, adapter and request proxy. |
| [package.json](package.json) | — | Frontend dependencies and commands. |
| [package-lock.json](package-lock.json) | — | Resolved npm dependency versions. |
| [tsconfig.json](tsconfig.json) | — | TypeScript configuration for Astro source. |
| [tailwind.config.mjs](tailwind.config.mjs) | — | Tailwind content paths and theme configuration. |
| [.env.example](.env.example) | — | Template for site origin, allowed hosts and API addresses. |
| [.env.local.example](.env.local.example) | — | Example local environment overrides. |
