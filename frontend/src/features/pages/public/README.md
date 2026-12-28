---
kind: readme
domain: DES
status: current
---

# Public page adapter

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs/designs.md)

`pictureFirstResponse` is called before Classic response/status handling in all four
public routes. Visitors on every live site always receive a fresh page, a kept copy or
a Picture First 404. Successfully loaded absence/unpublished data outranks unrelated
load failures and stale copies. Ordinary SSR uses `getCmsPages`' explicit
`pictureFirstAddress` option to select the host-scoped `/internal/picture-first/pages`
projection. It contains published pages plus only an unpublished-address boolean;
`pictureFirstPages` converts that into a content-free marker for the absence check.
This avoids trusting the browser-facing published-only list to reveal drafts and
prevents a colliding picture from bypassing an unpublished page. No draft content
or identity is returned. Authenticated Preview overlays only the selected revision (including a draft)
on its own request-local page list. Only `/admin/preview` relative to the deployment base is the Preview route. A picture ending in `/admin/preview` inside a collection still uses the visitor policies. Preview and demo-link responses do not use kept copies.
Real visitor snapshot exports use the shared export drawing helper: required-page failures
throw structured page-naming issues, while absent addresses get Picture First 404. No export
accesses kept copies or inserts a member bar. Rejected page, media or footer loads fail
visitor exports with a structured page issue; live and preview footer defaults are unchanged.
There is no Classic fallback. The header load runs for either Look and feeds live, preview, snapshot and not-found chrome.

`pictureFirstCopies` is server-only (Node crypto, no browser imports). It selects the
internal endpoint from the SSR API origin and forwards only the visitor host, not
credentials. Keys include backend origin, site ID, host and normalized site path.
Saves start without awaiting on the response path; both synchronous and asynchronous
errors are logged safely, and failures permit retries. Writes are serialized per
key, with only the latest waiting draw retained. The hash cache records committed
writes, never a newer in-flight hash that an older request could overwrite.
Network waits, including response-body reads, are bounded to two seconds. Only
successful draw HTML is persisted, before member-bar insertion. The process map is
an optimization; copies survive restarts in the existing backend database.

DES-ALL-2 adds only structured recovery diagnostics: the original MappingError crosses
from the portable classic result, and `copyFailure` adds section position, saved ID and
reason code when present. Every added field uses the existing one-line credential/secret
cleaning. The existing technical message, visitor response decisions and bytes remain;
no diagnostic fetch or copy write is added to the response path. Unknown errors have no
invented section. Admin diagnostics reuse only the existing copy reader, not its saver.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `pictureFirst.ts` | Current | DES-ALL-1..2, DES-HOM-1, DES-MAP-1, DES-SWT-3 | Eligibility, data/absence precedence, drawing, failure recovery and member bar |
| `pictureFirstCopies.ts` | Current | DES-ALL-1..2 | Server-only internal HTTP and hash deduplication |
| `api.ts` | Current | — | Public page API; explicit ordinary Picture First SSR projection selection |
| `pictureFirstPages.ts` | Current | DES-ALL-1 | Bounded host-only internal page projection and unpublished marker |
| `ssr.ts` | Current | — | Existing site/page SSR loads |
| `deriveNavItems.ts` | Current | — | Existing page navigation |
| `sectionNavItems.ts` | Current | — | Existing section navigation |
| `registry.ts` | Current | — | Existing Classic renderer registry |
| `components/` | Current | — | Unchanged Classic page components |

Evidence: frontend/tests/features/pages/public/pictureFirst-reasons.test.mjs
(real structured mapper/log fields, cleaning and unchanged kept response),
frontend/tests/features/pages/public/pictureFirst-copies.test.mjs,
pictureFirst-regressions.test.mjs (real page loader and reverse-completion saves),
pictureFirst.test.ts and pictureFirst-admin-bar.test.ts; portable 404 geometry in
frontend/tests/designs/picture-first/not-found-screens.test.mjs. No live data or
compatibility goldens are changed. DES-ALL-4 adds frontend/tests/features/export/picture-first.test.mjs
for the actual CLI and snapshot adapter, and backend/tests/services/export/test_picture_first_export.py
for precheck/build protocol, cleanup and static artifact/browser evidence.
