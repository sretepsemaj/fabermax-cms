---
kind: reference
domain: none
status: current
---

# Orion

Orion is the lightweight agent-engineering layer for this CMS project.

It is not a runtime framework yet. It is a set of practical contracts that help us decide:

- what an agent is allowed to change
- which customer tier a task belongs to
- how much the run cost
- whether the run actually succeeded
- which model or workflow should be tried next

## Project Layers

- `backend/`: FastAPI, SQLAlchemy, schemas, services, and API contracts.
- `frontend/`: Astro admin UI and public rendering.
- `orion/`: agent task tiers, safety boundaries, workflow contracts, run logs, and evaluation rubrics.

## First Use

Before an agent edits the CMS:

1. Pick a task tier from `task-tiers/tiers.md`.
2. Check file boundaries in `safety/edit-boundaries.md`.
3. Use the relevant workflow contract in `workflows/`.
4. Review `run-logs/structured-event-logging.md` if the task needs structured training or replay logs.
5. Copy `run-logs/run-log-template.md` for the run.
6. Score the run with `rubrics/agent-run-rubric.md`.

## Language Contract

- System/schema language is English.
- Admin UI copy follows `site_profile.localization.admin_locale`.
- Public content is whatever the site owner writes.
- Never translate JSON keys, enum values, database columns, API resource names, or route identifiers.
- Translate only human-visible admin UI copy.

## Current Editing Surface

The first Orion contracts cover:

- header navigation settings
- footer settings
- page/content edits
- API envelope and schema safety
- cost tracking and model experiment notes
- domain harness structure and build pattern in `workflows/domain-harness-blueprint.md`
