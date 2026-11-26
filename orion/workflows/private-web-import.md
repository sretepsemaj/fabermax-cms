---
kind: reference
domain: none
status: current
---

# Private source-based website migration experiment

Status: built on `feat/coordinated-design-starters`, following the user's
request to test actual public-site material privately. Not a commercial
launch, owner-approved redesign, CMS signup or public deployment.

## The first actual-data result

Source: https://rockymountainrfg.com/

- **167 URLs inventoried**: 84 main pages/articles and 83 category/archive
  URLs. All 84 main page/article paths are represented in the proposal.
- **120 source image files localized** as WebP. Another 258 image references
  remain recorded, not fetched in this bounded run. Many are repeated-size
  variants; this is not a claim of 378 distinct photographs.
- **27 pages have proposed metadata rewrites**. The other 57 retain source
  metadata and are explicitly marked for further review.
- The homepage and Albuquerque repair page have curated arrangements and
  proposed copy using source evidence. The Albuquerque landing-page stub
  is rebuilt from related, captured service pages—not invented offerings.
- The guide index is reconstructed from the 60 captured article paths.
  Articles and most other inner pages are a structured first pass, not
  individually finished editorial redesigns.
- Four obvious wording/spelling corrections have before/after records.
- Every extracted text block is either mapped or has a recorded editorial
  decision. This does **not** mean every original word appears on the new
  page: curated pages replace the source presentation while retaining the
  original content in the private comparison and raw archive.
- Forms, outgoing telephone/email links, embedded video and third-party
  integrations are disabled. Functional parity is not claimed.

The original website was only read over HTTP. No forms were submitted,
accounts created, invitations sent, domains changed or source-site content
modified. Customer text and image files remain outside the repository;
only the generic capture/preview tooling is committed.

## Viewing this experiment

The 84-page experiment is retained in the workspace below, but is no longer
the build currently served on port 8787. That port now shows the approved
one-page visual study at `/` and the neutral saved-family proof at
`/blueprint/` (see [blueprint-family.md](blueprint-family.md)).

When this earlier build is served with `preview_site_import.py serve`, its
comparison is at `/_review/`, also linked from its footer. Use only the
existing authorised SSH tunnel; do not expose a preview port through a
public proxy.

Current private workspaces:

- `/tmp/fabermax-roofing-real-source/`: original HTML, original image files,
  extraction, image status ledger and operator-authored `proposal.json`.
- `/tmp/fabermax-rocky-private/`: the current rendered proposal, metadata and
  coverage report, source/proposal comparison, screenshots and build checks.
- Earlier local iterations: `/tmp/fabermax-roofing-real-preview/` and
  `/tmp/fabermax-roofing-real-refined/`; these are not separate CMS accounts.

These folders are local temporary artefacts, not a permanent archive. Their
root permissions are private. Raw source is never placed in the served
`dist/` directory. Generated pages contain noindex metadata, local canonical
URLs, an unapproved-proposal notice and no active enquiry workflow.

## How the pipeline works

### Capture

`services/site_import/web/` contains bounded discovery, reading, image
localization and proposal mapping. It reuses the existing polite HTTP
fetcher, with a scoped opener:

- public HTTP(S), standard ports, no credentials or inherited HTTP proxies;
- same-origin request/redirect checks and public-IP resolution checks;
- robots.txt respected; at most 12 sitemap files, a page-attempt limit and
  an image-download limit; failures count toward the attempt limit;
- category/tag/author URLs inventoried but skipped by new captures;
- a main-content landmark is required; navigation, forms, scripts and
  embeds are not treated as page copy;
- raw HTML, checksums, original metadata, block IDs, links and disabled
  feature records retained;
- images fetched only from the allowed origin and decoded with byte/pixel
  limits; raw originals retained, derived pixels re-encoded locally with
  transparency preserved. Animated images are flagged as first-frame-only.

This is an operator CLI, not an internet-facing arbitrary-URL fetch API.
Do not expose it to untrusted callers without a separate network/egress
security review. The existing Squarespace fetch behaviour is unchanged
unless a guarded opener is explicitly supplied.

### Proposal

An external, strict JSON proposal contains the business name, design-family
key, navigation and edits keyed by the original page paths. Edits can include:

- title, description and opening copy;
- a captured image URL and reviewed image description;
- source-block references, including qualified references across pages;
- explicit before/after text corrections;
- additional sections using known templates/looks;
- index paths and explicit source-body/image/link presentation choices.

All content passes the usual FaberMax section/page validators. Only local,
imported page destinations are accepted for editorial links; captured image
references are resolved to local files. Unknown references, paths or template
looks are refused. The reusable template never receives customer content.

No database session, site record or export-run record is created. This is
an offline input/output experiment through the real CMS renderer. An
editable, invite-only customer site is a separate next implementation step.

### Review and safety

`/_review/` shows original/proposed metadata, original H1 counts, every URL's
proposal status, source blocks, corrections, presentation decisions and image
coverage. All source strings are escaped; no original scripts are rendered.

Checks cover every rendered page for metadata agreement, one H1, no forms
or iframes, image descriptions, local canonical URLs, noindex and resolvable
local references. Browser checks sample eight pages at phone/desktop widths
and abort/report any request leaving the local preview. They also check
layout overflow, image loading, keyboard FAQs and the mobile menu.

The local server binds to 127.0.0.1, disables directory listings and caching,
and sends a CSP blocking external resources, connections, frames and form
submission. Trusted Astro inline scripts remain allowed for navigation;
source scripts are not imported. Private preview metadata disables automatic
phone/email detection. These controls are not an authenticated remote preview
service and must not be mistaken for one.

## Repeatable commands

From the repository root, with frontend dependencies and Chromium installed:

```bash
.venv/bin/python backend/app/utils/scripts/preview_site_import.py capture \
  https://example.com/ --output /tmp/example-source

# Author/review proposal.json outside the repository, then build offline.
.venv/bin/python backend/app/utils/scripts/preview_site_import.py build \
  --capture /tmp/example-source --plan /tmp/example-source/proposal.json \
  --output /tmp/example-proposal --screenshots

.venv/bin/python backend/app/utils/scripts/preview_site_import.py serve \
  --output /tmp/example-proposal
```

Output must be new/empty. No environment file is loaded; imported database
configuration is redirected to a temporary runtime directory. Builds refuse
non-loopback origins in private mode. Normal exports explicitly reset private
preview flags, so they cannot inherit this mode accidentally.

## Verification and remaining work

- Backend: **1832 passed, 3 skipped**; Ruff and Pyright pass.
- Frontend check: **0 errors**, 15 hints; build passes.
- All 84 rendered-page checks and 16 sampled browser cases pass, with zero
  outgoing requests. Existing fictional-preview and scene checks also pass
  under the updated local-server policy.
- This is not a ranking guarantee, licensing determination or independent
  verification of roofing/legal claims, testimonials, credentials or locations.
- Finish the other 57 metadata reviews; assess duplicate articles using
  evidence rather than slugs alone. Category/archive treatment is provisional:
  assess search traffic and redirects before any real launch.
- Review the remaining image references and alt text; distinguish imagery,
  graphic navigation tiles, supplier logos and actual project photographs.
- Verify source claims and replace unedited source copy where appropriate.
- Test real forms, spam protection, privacy notices and delivery separately.
- Build authenticated proposal lifecycle/invitation/deletion controls before
  offering remote owner access. No owner invitation was sent in this pass.

When explicitly requested, stop the recorded preview process and remove its
private capture/build artefacts—not customer accounts or shared templates.
