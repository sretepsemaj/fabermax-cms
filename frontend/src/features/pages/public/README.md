---
kind: readme
domain: DES
status: current
---

# Public page adapter

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs/designs.md)

`pictureFirstResponse` is called before Classic response/status handling in all four
public routes. Ordinary opted-in visitors always receive a fresh page, a kept copy or
a Picture First 404. Successfully loaded absence/unpublished data outranks unrelated
load failures and stale copies. Ordinary SSR uses `getCmsPages`' explicit
`pictureFirstAddress` option to select the host-scoped `/internal/picture-first/pages`
projection. It contains published pages plus only an unpublished-address boolean;
`pictureFirstPages` converts that into a content-free marker for the absence check.
This avoids trusting the browser-facing published-only list to reveal drafts and
prevents a colliding picture from bypassing an unpublished page. No draft content
or identity is returned. Classic/browser/preview/export page loading is unchanged.
The portable renderer retains its result contract for
exempt preview/export consumers; Classic and demo gates still return null.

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

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `pictureFirst.ts` | Current | DES-ALL-1, DES-HOM-1, DES-MAP-1, DES-SWT-3 | Eligibility, data/absence precedence, drawing, failure recovery and member bar |
| `pictureFirstCopies.ts` | Current | DES-ALL-1 | Server-only internal HTTP and hash deduplication |
| `api.ts` | Current | — | Public page API; explicit ordinary Picture First SSR projection selection |
| `pictureFirstPages.ts` | Current | DES-ALL-1 | Bounded host-only internal page projection and unpublished marker |
| `ssr.ts` | Current | — | Existing site/page SSR loads |
| `deriveNavItems.ts` | Current | — | Existing page navigation |
| `sectionNavItems.ts` | Current | — | Existing section navigation |
| `registry.ts` | Current | — | Existing Classic renderer registry |
| `components/` | Current | — | Unchanged Classic page components |

Evidence: frontend/tests/features/pages/public/pictureFirst-copies.test.mjs,
pictureFirst-regressions.test.mjs (real page loader and reverse-completion saves),
pictureFirst.test.ts and pictureFirst-admin-bar.test.ts; portable 404 geometry in
frontend/tests/designs/picture-first/not-found-screens.test.mjs. No live data or
compatibility goldens are changed.
