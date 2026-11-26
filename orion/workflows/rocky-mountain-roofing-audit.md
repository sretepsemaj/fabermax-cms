---
kind: reference
domain: none
status: current
---

# Rocky Mountain Roofing: public-source baseline

Update after the fictional starter: the user requested a private actual-data
experiment. That local-only pass now exists; see
[private-web-import.md](private-web-import.md) for scope, comparison views,
limitations and safeguards. The original audit below describes the earlier
read-only stage, not the current implementation status. No public launch or
owner invitation has occurred.

Status: initial read-only audit, 2026-11-01. No FaberMax site created,
no publication, no forms submitted and no changes to the source website.
The user is a roofing customer; a roofing contract is not itself permission
to reuse the contractor's website content. Obtain owner permission before
importing content/assets into a demonstration site.

## Scope and limits

Inspected server-returned HTML for six public pages:

- [Home](https://rockymountainrfg.com/)
- [Albuquerque roof repair](https://rockymountainrfg.com/roof-repair-albuquerque/)
- [Santa Fe roof repair](https://rockymountainrfg.com/roof-repair-santa-fe/)
- [About](https://rockymountainrfg.com/about-rocky-mountain-roofing-services/)
- [Contact](https://rockymountainrfg.com/contact-us/)
- [Get quote](https://rockymountainrfg.com/get-quote/)

Also inspected robots.txt, the sitemap index, and its page and post
sitemaps. This is not a full crawl, browser-rendered visual review,
accessibility audit, performance test or search-ranking assessment.
Search Console, analytics, conversions and backlink data were unavailable.
Raw responses and extraction results are temporary working files under
`/tmp/rockymountainrfg-audit/`, not a permanent source archive.

## What is already good

- WordPress/Beaver Builder site with deliberate SEO work, not a bare site.
- Relevant business/location titles and descriptions on sampled service
  and contact pages; Open Graph and Twitter metadata on the homepage.
- Service and location landing pages for Albuquerque and Santa Fe.
- robots.txt advertises an accessible sitemap index. Page sitemap has 24
  entries; post sitemap has 61 including Home. Together these list 84
  distinct URLs. Category sitemap contents were not inspected.
- Homepage includes Organization, WebSite and breadcrumb JSON-LD;
  sampled pages also contain schema.org microdata.
- Every HTML img in the six sampled pages has a nonempty alt attribute.
  This is a completeness observation, not proof of good descriptions.
- Visible calls to request an inspection/estimate and telephone links.
  Quote and contact forms exist; their delivery was not tested.

## Verified opportunities

| Finding | Evidence | Proposed improvement |
|---|---|---|
| About metadata describes the wrong page | About and Get quote both use `Roofing Estimate Albuquerque, Roof Estimates Santa Fe` and the exact same estimate-request description | Write unique metadata from each page's reviewed purpose/content; detect duplicates across the site |
| Homepage description is cut off in the source | Ends `for over 35 years. Fre ...`; this is the actual meta value, not search-engine truncation | Write a complete, concise description; align social descriptions |
| Canonical tags not found in sampled HTML | No canonical link or even canonical string in any of the six responses | Output explicit intended canonical URLs; verify redirects and indexing choices separately |
| Homepage heading structure needs cleanup | Three h1 elements, one empty | Use one clear page heading and meaningful section headings; not a claim of a Google multiple-h1 penalty |
| Service-page editing errors | Albuquerque page contains `Albquerque`, `Obiligation`, and a shingle-repair paragraph referring to a `Santa Fe roof leak` | Review locality, spelling and section relevance, not just keyword presence |
| Santa Fe metadata typo | Description says `Cal us` | Editorial check before publishing |
| Alt text is often filename-like or promotional | Examples: `RockyMountainRoofing_ParallaxImages6`, city/service/phone strings | Describe the actual image or linked purpose; use empty alt for genuinely decorative images |
| Structured data is generic | Sampled JSON-LD describes Organization/WebSite/BreadcrumbList/Person, not a RoofingContractor entity | Model the real roofing business and verified offices/contact details; avoid invented credentials, ratings or service claims |
| Content repeats within service pages | Repair introductions repeat the same assurances before lengthy detail sections | Preserve useful information while improving section hierarchy and removing unnecessary repetition |

The post sitemap also lists topic slugs both with and without `-2`, such
as `what-are-the-most-common-flat-roof-problems-in-new-mexico`. This is a
review flag only: those article bodies were not inspected, so duplicate
content has not been established. Do not delete or merge them on slug
similarity alone.

## Metadata example, proposed only

Current homepage title:

> Rocky Mountain Roofing Services, Roofing in Albuquerque, Santa Fe

Possible replacement:

> Albuquerque & Santa Fe Roofing | Rocky Mountain Roofing

Possible description, grounded in services and the free-inspection offer
visible on the source:

> Roof repair, replacement and inspections in Albuquerque and Santa Fe. Contact Rocky Mountain Roofing Services to request a free roof inspection.

These are drafts for review, not a promise of rankings. Search engines
may rewrite titles and snippets. Verify time-sensitive claims with the
owner before carrying them into new copy or structured data.

## Implications for the first construction starter

Decision after this audit: the first build will be a fictional roofing
starter, not a copy/import of this business. Reuse only the understanding
of business requirements; write original samples and use owned/licensed
images. See [the coordinated design implementation plan](design-family-starters-plan.md).
The migration stages below are conditional future work with permission.

This is more demanding than a five-page brochure. Preserve the service,
location and article architecture until a complete inventory and, ideally,
search-performance data justify changes. A simpler menu need not mean
fewer indexable pages or changed URLs.

Evaluate a coordinated header/footer plus recipes for Home, service,
location, article, About, project gallery and contact/quote pages. Inspect
the gallery, testimonials, video and specialist-service pages before
claiming feature coverage. Forms/CAPTCHA, spam protection and lead delivery
are functional migration requirements, not merely visual sections.

Suggested next stages:

1. Complete the public page/feature inventory and browser screenshots.
2. Review a representative homepage + service page + article design before
   committing to a whole-site redesign.
3. Obtain permission for the private import; preserve source references.
4. Audit FaberMax support for the needed content shapes, metadata,
   redirects, structured data and forms. Record gaps rather than assume
   support.
5. Import privately, compare content coverage and design, run a separate
   SEO review, then save only the reusable coordinated starter.

Success means a better reading and navigation experience, corrected
metadata/content issues, preserved useful URLs and content, and no lost
lead-generation functionality. Visual improvement and speed still need
measurement; this HTML audit does not establish either.
