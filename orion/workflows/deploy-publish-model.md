---
kind: reference
domain: none
status: current
---

# Step 07 Publishing Model

This is the durable product operating model for CMS publishing. It is not a code design doc.

## Final model

Use one persistent GitHub repository per customer website.

The CMS database is the editable source of truth. The customer repository is the published website target, not the editable source of truth.

## Publishing rules

- One repository per customer website.
- One `main` branch.
- GitHub Pages publishes from the root of `main`.
- Do not create a new repository for each export.
- Do not use a `gh-pages` branch for the MVP.
- Do not store CMS application source code in the customer repository.
- Every publish updates the same customer repository.
- Each publish replaces the previous generated static site contents in that repository.

## Customer ownership

- The customer owns the published website repository whenever possible.
- The live website should continue working even if FaberMax access ends.
- FaberMax sells the builder, editing tools, AI features, backups, and republishing workflow.
- FaberMax does not sell continued ownership of the deployed website itself.

## Backup and restore model

- Keep a separate FaberMax project backup for the editable CMS state.
- The customer repository and the project backup are separate things.
- Customer repository = current published site.
- FaberMax backup = restorable editable project state.

## Change handling

- If the customer changes files directly in GitHub, do not automatically treat those changes as CMS edits.
- If they return later, restore from the latest FaberMax backup unless an import system exists in the future.

## Implementation reminder

While implementing Step 07, keep the final shape in mind:

```text
CMS database / FaberMax backup -> export snapshot -> generated static site -> customer-owned GitHub repo main branch
```

The customer repo is the publish target. The CMS and FaberMax backup remain the editable project source.
