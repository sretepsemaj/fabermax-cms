---
kind: reference
domain: none
status: current
---

# Leave Your Website Subscription Plan

Status: drafted 2026-10-27. Next: M1 (connect a GitHub repository).

## Goal

People and small businesses on Squarespace, Wix and similar builders pay
every month for a site that rarely changes. FaberMax moves that site to code
they own, hosted for free, and lets them keep editing it by talking to Orion
instead of dragging blocks around.

The offer in one line: **leave your website subscription, keep your website.**

Done means a customer with a Squarespace or Wix site can, without the
operator touching a database or their accounts:

- bring their pages, text and images into FaberMax,
- publish them to a GitHub repository in their own account,
- point their own domain at it, with email untouched and the same page
  addresses, and
- cancel the old subscription, then keep editing in plain language.

Non-goals for now: hosting sites under FaberMax's own accounts (owner
decision, 2026-10-27: customers own their GitHub account and repository),
shops and payments, bookings, members areas, blogs with comments.

## Who it is for

- Artists and makers showing their work (Wendy is the first).
- People who need a résumé or portfolio site.
- Small local businesses anywhere in the world whose site is a few pages:
  what they do, photos, hours, contact.

What they share: the site changes a few times a year, and the monthly bill
does not. They are not developers and will not install tools.

## Why FaberMax wins

- **No monthly bill for the site itself.** Static files on GitHub Pages cost
  nothing to host and stay online even if the customer never pays FaberMax
  again.
- **They own it.** The code is in their GitHub repository. FaberMax pushes
  with a deploy key that can reach that one repository and that they can
  revoke at any time.
- **Easier than a block builder.** "Change my opening hours", "add these
  three photos to the gallery": Orion does the edit and shows it before
  anything is saved. This is the hardest promise in the plan and the one
  that matters most; see Risks.
- **Moving is the product.** Wix offers almost no export and Squarespace a
  partial one. FaberMax reads the public site and rebuilds it.

## Design principle: logic first, Orion explains

Plain code does the work that can be checked; the language model only
explains and answers questions. This keeps Orion reliable and cheap.

- Every check (DNS records, email MX records, GitHub access, import
  results) returns the same plain shape: what was checked, pass or fail,
  and the exact facts, such as "MX record missing: expected
  mx1.purelymail.com, found none".
- Every check has its own plain-text message, so the admin works with
  Orion switched off or the model failing. Orion makes it friendlier and
  answers "what does that mean?".
- Orion sees one step at a time: the current step, its guide and its check
  results, never the whole site. Calls stay short, cheap and hard to
  confuse.
- Written step-by-step guides (moving from Squarespace, transferring a
  domain) carry the knowledge; Orion follows them instead of working it
  out each time.
- A small model by default, a stronger one only for rare hard moments,
  within a per-site token budget.
- Every check has tests. Log where customers get stuck; each new case
  becomes a new check.

## Pricing (to validate, not decided)

- Hypothesis: a one-time price around 50 USD to move and publish a site,
  against the hundreds per year a builder subscription costs. Optionally a
  small yearly editing pass for admin access and Orion help, with a token
  budget per site. If it lapses, the site stays online.
- Stay below the cheapest monthly AI subscription: anyone technical can do
  this with a coding agent; FaberMax sells the guided path to people who
  will not.
- Orion's cost is small and measurable: in October 2026 each call used about
  750 to 2,600 input and 35 to 100 output tokens on a small model, a few
  dozen calls per setup. The real cost to watch is support time.
- Referral links to the low-cost services FaberMax recommends (registrars,
  Purelymail), where they offer a referral program, always disclosed on
  the page. Small per customer, nothing extra for the customer.
- Sell worldwide through a merchant of record (Paddle, Lemon Squeezy or
  similar) so sales tax and VAT are handled per country.

## What exists today (2026-10-27)

- Sites, pages built from sections, media, theme and settings, per-site
  admin access; Orion guides site profile and site settings setup.
- Static export of a site's published pages, a per-site SSH deploy key, and
  a push to GitHub with readiness checks. An existing CNAME file in the
  repository is preserved.
- Missing: any way to tell FaberMax which repository a site publishes to
  (Wendy's was entered in the database), custom domain handling, importing
  from another builder, and Orion edits after setup.

## Milestones

Each milestone ships on its own and is useful without the next.

### M1: Connect a GitHub repository (S)

A card on the export page where the customer pastes their repository's
address. The backend checks it (github.com, owner and name), saves it as the
site's publish target, and tests the connection with the deploy key. The
card walks through the steps, each with a link:

1. Create a free GitHub account.
2. Create a public repository with "Add a README file" ticked.
3. Paste the repository's address here.
4. Copy the deploy key into the repository's deploy keys, with write access.
5. Test the connection and publish; then turn on GitHub Pages (deploy from
   the main branch, root folder).

No template repository: a plain one works, so there is nothing extra to
maintain. Add a template only if customers get stuck on these steps.
Built 2026-10-27 on branch feat/connect-github-repository.

### M2: Their own domain (M)

- A domain field; the export writes it into the repository's CNAME file.
- The exact DNS records to add, filled in with their domain and GitHub
  account, and a live check from the VPS showing what is right and what is
  still missing.
- An email safety check: read the domain's MX records before and after the
  switch and warn if they would change or have changed.
- A reminder to turn on "Enforce HTTPS" once the domain answers.

### M3: Moving guide on the FaberMax site (S)

"Moving from Squarespace" and "Moving from Wix" pages: keep or transfer the
domain, keep email working, switch with no downtime, cancel the old plan
only after the switch is confirmed. For email on their domain, recommend
Purelymail: very low cost and reliable, the same spirit as FaberMax. Doubles
as marketing.

### M4: Import from Squarespace or Wix (L, hard)

"Paste your site's address and Orion rebuilds it."

1. Discover pages from the site's sitemap.xml (both builders publish one).
2. Fetch each page; Squarespace serves finished HTML, Wix mostly builds
   pages in the browser and may need a headless browser.
3. Extract headings, text, images and links; download the images into the
   site's media.
4. Map each page to FaberMax templates and sections; Orion fills in what
   the rules cannot decide.
5. Keep the same paths; where a path must change, publish a redirect page.
6. The customer reviews every page before anything is published.

Only with the customer's consent, for a site they own.

### M5: Edit by talking to Orion (L, hard)

After setup, Orion takes plain requests ("change my hours to...", "add
these photos to the gallery", "make the headings darker"), shows the change
and saves only when approved. A per-site token budget, and plain code
instead of the model wherever an answer is predictable.

### M6: Leave the old registrar (S)

Optional guide to transfer the domain to a low-cost registrar, once the new
site is live, and to move email on the domain to Purelymail, keeping the
MX check from M2.

## Risks

- **Orion is not good enough at M4 and M5.** The whole offer rests on these
  being easier than a block builder. Measure with real sites before
  promising it on the landing page; keep a manual path for everything.
- **Imports break on unusual sites.** Start with simple sites (few pages,
  text and images) and say so; collect failures as test cases.
- **Email breaks during the switch.** The MX check in M2 is required, not
  optional.
- **Support time eats the margin.** Every step the customer can get wrong
  needs a check and a clear message in the admin.
- **GitHub changes or limits Pages.** The export is plain static files; any
  static host can serve them.

## Open questions

- The price, and whether there is a yearly editing pass.
- Whether Wendy's site can be shown as the example on the FaberMax site.
- Which builder to import from first: Squarespace (easier to read) or Wix
  (fewer ways out, so more need).
- Signup stays invite-only until payments exist (decision of 2026-10-26).
