---
kind: reference
domain: none
status: current
---

# Import Organizer

Status: first version 2026-10-29 (templates-plan.md, T5a). Code:
`backend/app/services/orion/site_organizer/` (the agent) and
`backend/app/services/site_import/apply/{sources,outline,outline_values}.py`
(the catalog and the checks).

## Why

The importer moves a site's pages, words, photos and documents across
faithfully, but page for page: the old site's shape comes with them. Its
"continued" pages, a portfolio page that repeats the menu, an empty page,
a contact page that also holds a biography. Rearranging that by hand in
the admin is the same chore Squarespace leaves people with. The organizer
does it: it plans the new site from the starter's templates and fills it
with the old site's own content, and a person reviews the plan before
anything is written.

## What it is given

- The site: name, business type (the starter), style guide, contact email.
- The starter's recipes, as the model of a good site for that business.
- Every built-in template: what it is for, its looks, its slots with hints.
- The collection made by code: its page, each category's page, how many
  pieces it has and a cover photo id (`c1`...). Gallery pages that are not
  series are listed as fixed pages.
- The old home, text and contact pages, as a catalog with ids: each line of
  text (`t1`..., with its length), each photo (`i1`..., with its
  description, the heading it sat under and the line before it), each
  document (`d1`...), and the page's links, emails and phones.

## What it answers

```json
{
  "summary": "two or three sentences for the owner",
  "pages": [{"path": "/about", "title": "About", "menu_label": "About", "kind": "content",
             "from_pages": ["/about", "/mary-silverwood-about-continued"],
             "sections": [{"template": "feature_split", "variant": "photo_right",
                           "values_json": "{\"title\": {\"text\": [\"t3\"]}, \"photo\": {\"image\": \"i10\"}}"}]}],
  "menu": ["/pastels", "/about", "/press", "/contact"],
  "dropped": [{"path": "/portfolios", "reason": "repeats the collection's pages"}],
  "notes": "what it could not do"
}
```

Slot values refer to content by id: text `{"text": ["t4", "t5"]}` (or short
words of its own: titles, labels, a one-line intro), images `{"image": "i3"}`
or a cover `{"image": "c1"}`, links to a page path, another site, mailto: or
tel:, or a document `{"document": "d2"}`, and the collection by its key.
It never retypes the old words, so it cannot change or invent them.

## Checks (code, before anything is written)

- Every template and look exists; every slot exists; every id is in the
  catalog; every link to a page goes to a page of the new site.
- Each section passes the same checks as one saved in the admin (lengths,
  links, images), with stand-ins for files stored only at apply time.
- Every old page is in some page's `from_pages` or in `dropped` with a
  reason; every document is linked; "/" exists; no path clashes with the
  collection's pages.
- All problems are collected and sent back at once; up to three attempts.
- Lines and photos it left unused are listed, page by page, in the plan's
  notes for the review.

## Using it

```
ops/live.sh import_squarespace.py --site <slug> --from <old address> \
    --starter maker_studio --collection <key> [--galleries-as-series] --orion
ops/live.sh import_squarespace.py ... --outline latest --apply [--fresh]
```

`--orion` shows the plan and saves it as `outline.json` beside the run's
`plan.json`; nothing is written. `--outline latest` applies that saved plan
without asking Orion or reading the old site again, so what was reviewed is
what is made. Each call is logged with its tokens (`view_orion_log.py`).

## Cost

Mary Silverwood's site (7 old pages, about 2,000 words, 8 documents): about
29,000 tokens in and 4,000 out over two calls with gpt-5.4, under 40
seconds; roughly ten cents.

## Learned on the first runs

- Asked to keep pages "readable", it cut 90 lines of an artist's CV. The
  rules now say every line of a kept page stays, long lists included.
- Without descriptions it put the wrong person's photo with a biography.
  Each photo now carries the heading and line it sat with.
- It wraps its own words as `{"text": "Pastels"}`; that is accepted.

## Next

- The plan shown in the admin, with Apply, instead of the command line.
- "Ask Orion" in the page editor (T5b): one request, one brief, carried out
  by code.
