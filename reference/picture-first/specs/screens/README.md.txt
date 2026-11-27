---
kind: readme
domain: SCR
status: current
---

# src/screens/

Phone, tablet, sideways, and laptop, named once for every skin and template.

**Status:** Current for SCR-DEF-1..3; SCR-TEST-1 remains Planned
**Spec:** [Screens](screens.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `screens.md` | Current | SCR | Spec |
| `screens.ts` | Current | SCR-DEF-1, SCR-TEST-1 | Shared screen definitions, matching, CSS, and tested viewports |
| `stylesheet-check.ts` | Current | SCR-DEF-2..3 | Browser-free authored stylesheet checks |
| `resolve-screen-media.ts` | Current | — | Pure named-media resolution using SCREENS |

## Stylesheet checker (SCR-DEF-2, SCR-DEF-3)

`stylesheet-check.ts` exports pure `checkStylesheet(css, file)` and asynchronous
`checkStylesheets(projectRoot)`. The latter reads regular `.css` files recursively only in
`src/templates` and `src/skins`, without following symlinks; filesystem errors propagate.
Diagnostics are ordered by file, line and clause. Neither API writes files.

Run `node --test tests/screens/stylesheet-check.test.ts` for clause-named samples, traversal
and the real-folder regression test. No browser or dependencies are needed. Real template/skin
CSS now includes Picture First's package assets; the real-folder scan checks them automatically.
This is not real-page coverage.

This is bounded lexical checking of unescaped identifiers, not CSS validation or compilation.
It checks explicit width/aspect-ratio media features and numeric vh/dvh/lvh dimensions in
physical height declarations. Comments, strings, URLs, custom properties and support tests
are not declarations or media features. It does not decode escaped identifiers, substitute
custom-property values, resolve custom-media names, analyze logical sizes/writing modes,
preprocess CSS, fetch imports, or establish semantic compliance of indirect values.

## Named-media assembly

`resolveScreenMedia(css)` expands standalone named conditions from `SCREENS`, including
whitespace and nested media rules. Phone resolves to `all`. Ordinary preference conditions
and lexical literals remain unchanged. Unknown names and compound named conditions throw.
Registered custom-media declarations emitted by `screensCss()` are removed.
Use `resolveScreenMedia(screensCss() + baseCss + templateCss)`; this is a pure bounded
resolver, not generator integration or a general CSS compiler. Tests are in
`tests/screens/resolve-screen-media.test.ts`.

## Screen-test foundation (SCR-TEST-1)

`TESTED_SIZES` in `screens.ts` names the five tested viewports, not the layouts returned by
`screenFor`. Import `forEachScreen` from `tests/screens/screen-helper.ts` and call
`await forEachScreen(pageUrl, async (page, { size, motion }) => { /* assertions */ })`.
The URL may be `file:`, `data:`, or another HTML URL. Checks may also be synchronous.
Each size runs once with `no-preference` and once with `reduce`, configured before navigation
in a fresh Chromium context. The size object comes directly from `TESTED_SIZES`.
Resources close on success or failure; failures retain their cause and identify the case.
Launch failures report `Chromium browser is missing`; tests never download or skip browsers.

Run `node --test tests/screens/screen-helper.test.ts` for the self-contained fixture,
viewport/motion checks, and focused failure tests; run `node --test` for the full suite.
Playwright 1.65.0 and its Chromium must already be available.
This is partial evidence only: SCR-TEST-1 remains Planned. No generator exists and real
generated pages are not yet checked.
