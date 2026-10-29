# Section Builder Contract

Status: S4a, 2026-10-29. Operators run it from a script; the admin flow
("describe a section", preview, keep) is S4b. Part of
`agent-sections-plan.md` (S4).

## Job

Turn a request in plain words, the site's photos and words, and its style
guide into one slot section: a layout (HTML with slots), its CSS, and the
values that fill the slots. People then edit the values by hand; only the
agent (or an operator) changes the layout.

## Model

`ORION_SECTION_BUILDER_MODEL` (default `gpt-5.4`), with its own output
limit and timeout (`ORION_SECTION_BUILDER_*`), apart from Orion's small
model. OpenAI only for now.

## Receives

| Field | What |
|---|---|
| `task` | `new_section`, or `change_section` when `current` is given |
| `request` | the customer's words |
| `style_guide` | the site's style guide, as stored |
| `content.copy` | the words to use, as given |
| `content.images` | each image's path, description, title and size |
| `collections` | the site's collections with their piece counts and categories |
| `current` | the section being changed: source, css, values |
| `previous_attempt` | on a retry: the refused answer and why |

The rules, the `fm-*` components and the theme variables are in the system
prompt (`services/orion/section_builder/contract.py`), the same for every
call, so the provider can reuse them at the cached price.

## Returns

`description`, `tags`, `source`, `css`, `values_json` (the values as a
JSON string, keyed by slot name) and `notes` (what it could not do).

## Checks

Every answer goes through the same checks as a layout saved in the admin
(`app/cms/slot_layouts`: tags, attributes, slots, CSS, values), and two
more: no values for slots the layout lacks, and no images that were not
given. A refused answer is tried once more with the reason; a second
refusal is reported and nothing is kept.

## May not

Invent words or facts (prices, names, quotes, dates), use images it was not
given, use raw colors or fonts, write scripts or link outside files. The
code checks what it can; inventing words is for the reviewer (S4c).

## Cost

Each call is a runtime event (`section_builder.attempt`, domain `pages`)
with the site, model, input, cached and output tokens, seconds and the
outcome. `view_orion_log.py` shows them; the per-site budget is set from
these numbers once there are enough of them.

## Running it

    ops/live.sh build_section.py --site joyce-robins \
        --request "my newest necklace large on the left, its story on the right" \
        --image <media file key> --copy-file story.txt

Nothing changes until `--apply`; each result is saved under
`orion/sections/<site>/` in the data folder, and `--saved <file> --page /
--apply` adds a saved one without another call.
