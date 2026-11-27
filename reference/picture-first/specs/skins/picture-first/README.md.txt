---
kind: readme
domain: SKN
status: current
---

# Picture First package

**Status:** Current for SKN-PKG-1 and SKN-PKG-3 only.
**Spec:** [Skins](../skins.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | SKN-PKG-1, SKN-PKG-3 | Package API, tokens and escaped HTML fragments |
| `base.css` | Current | — | System tokens, shared chrome and scenes |
| `Home.css` | Current | — | One-screen Home layout |
| `Media.css` | Current | — | Media tracks |
| `Content.css` | Current | — | Content tracks and alternating sections |

Import `pictureFirst` from `index.ts`. It exposes the existing motion curve by identity,
light/dark color and fallback font tokens, an empty `symbols` collection, four synchronous
HTML fragment functions, and file URLs in `styles` (no CSS is loaded during import).

`sharedHeader(site, currentPath?)`, `sharedFooter(site)`, `homeHeader(site)` and
`homeFooter(site)` take `{ name, tagline, nav: readonly { label, path }[] }`.
All fields are plain text, escaped once including attribute values. Only exact path equality
adds the shared header's `on` class. URL validation is the caller's responsibility;
escaping is not URL sanitization. The menu link is markup only, not a controller.

Read `styles.base` and one of `styles.Home`, `styles.Media`, `styles.Content` as UTF-8.
Assemble browser CSS with:

```ts
resolveScreenMedia(screensCss() + baseCss + templateCss)
```

Both functions come from `src/screens/`. The base's `.g-body` takes `--gx` from `--side`,
so the screen registry is the only source of margins and queries. Phone is unconditional;
tablet, sideways and laptop are three ordered named queries. No authored resolved CSS is stored.
The visitor's system selects dark colors; fonts use local fallback stacks only.

Run `node --test tests/skins/picture-first.test.ts tests/screens/resolve-screen-media.test.ts`.
Tests cover package identity, assets, reference tokens, parsed hostile fragments, preference
selection, reduced motion and a real-folder stylesheet scan. Synthetic Chromium fixtures do
not prove reference-equivalent real pages. SKN-PF-1, SKN-PKG-2 and SKN-ICO-1 remain Planned:
no templates, generator integration, header/footer motion, populated symbols or fonts are built.
