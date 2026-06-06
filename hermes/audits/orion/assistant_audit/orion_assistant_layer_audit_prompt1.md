# Hermes Prompt: Orion Assistant Layer Audit

Use this prompt to investigate and audit the frontend Orion assistant layer.

## Goal

Produce a concrete architectural audit of the Orion assistant frontend so we can standardize:

- workflow structure
- shared helper boundaries
- domain step orchestration
- card system structure
- message/review rendering ownership
- page-context ownership
- consistency across `site_profile`, `site_config`, and future domains

This audit should help us decide what belongs in:

- assistant shell
- domain step controllers
- domain card folders
- workflow shared helpers
- domain-local workflow files
- true frontend core infrastructure

The outcome should be a practical cleanup plan, not a vague style critique.

## Important current direction

Assume these product and architecture decisions are intentional:

1. Orion frontend should support multiple domains through a consistent shape.
2. `site_profile` is being rebuilt as the cleaner reference domain.
3. `site_config` works today, but likely contains older transitional patterns.
4. The frontend should own in-memory workflow state and draft state.
5. Backend Orion endpoints should be treated as action/workflow endpoints, not generic CRUD.
6. `site_profile` public flow is moving toward:
   - `GET /context`
   - `POST /decide`
   - `POST /post-proposal`
   - `POST /apply`
7. Internal card summary helpers may exist, but public frontend flow should stay simple.
8. We want consistent domain structure without forcing fake symmetry where it does not help.

## Key questions to answer

Please investigate and answer these directly:

### 1. Assistant shell boundaries

- What should `assistantController.ts` own long-term?
- What should it stop owning?
- Which current responsibilities are real shell concerns?
- Which current responsibilities are domain logic and should move elsewhere?

### 2. Step controller pattern

- Is the `*Step.ts` controller pattern still the right orchestration layer?
- If yes, what should every step controller own?
- What should be standardized across all step controllers?
- What should stay domain-specific?

### 3. Card system structure

- What is the best consistent file shape for frontend domain cards?
- How should assistant card files and workflow card files relate?
- What should live in:
  - `admin/assistant/cards/...`
  - `core/workflow/<domain>/cards/...`
- What is duplicated today?
- What should be standardized before we build more cards?

### 4. Shared helpers vs domain files

- Which helpers are truly shared and should remain in `core/workflow/shared/`?
- Which files currently pretend to be shared but are really domain-specific?
- Which repeated helpers should be centralized now?
- Where should generic display, text, and confirmation utilities live?

### 5. Message and review ownership

- Should `core/messages.ts` continue to exist?
- If not, how should message builders be split?
- Should each domain own:
  - summary message builders
  - proposal message builders
  - confirmed/edit/apply messages
  - review-card rendering helpers
- What tiny message primitives, if any, should remain shared?

### 6. Page context ownership

- Should page-context bootstrap live in assistant-layer files instead of `core`?
- What context should be frontend-owned?
- What context should eventually come from backend `/context`?
- What should the frontend stop hardcoding?

### 7. Type ownership

- What should remain in `frontend/src/features/orion/core/types.ts`?
- What should move into domain workflow folders?
- What unions or broad shared types are becoming risky?
- How should shared UI shell types be separated from domain workflow contracts?

### 8. Site Profile vs Site Config consistency

- Which parts of `site_profile` are already cleaner than `site_config`?
- Which parts of `site_config` are still the better pattern?
- What exact frontend structure should both domains converge on?
- What should be fixed now before more domains are added?

### 9. Future domain readiness

- Based on the current assistant layer, what structure would scale cleanly to:
  - `header_nav`
  - `footer`
  - more page-template domains
  - other multi-card setup flows
- What current patterns will become painful if copied forward?

## Files and areas to inspect

Review at least these paths:

- `frontend/src/features/orion/admin/assistant/`
- `frontend/src/features/orion/admin/components/OrionAssistant.astro`
- `frontend/src/features/orion/core/`
- `frontend/src/features/orion/core/workflow/`
- `frontend/src/features/orion/core/workflow/shared/`
- `frontend/src/features/orion/core/workflow/siteProfile/`
- `frontend/src/features/orion/core/workflow/siteConfig/`
- `frontend/src/features/orion/core/workflow/contactPage/`

Pay special attention to:

- `frontend/src/features/orion/admin/assistant/assistantController.ts`
- `frontend/src/features/orion/admin/assistant/steps/`
- `frontend/src/features/orion/admin/assistant/cards/`
- `frontend/src/features/orion/admin/assistant/messages.ts`
- `frontend/src/features/orion/admin/assistant/stepPromptContext.ts`
- `frontend/src/features/orion/core/messages.ts`
- `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/core/storage.ts`
- `frontend/src/features/orion/core/workflow/index.ts`
- `frontend/src/features/orion/core/workflow/shared/confirmation.ts`
- `frontend/src/features/orion/core/workflow/shared/text.ts`
- `frontend/src/features/orion/core/workflow/shared/display.ts`

## Required output structure

Write the audit as a Markdown report with these sections:

1. `# Orion Assistant Layer Audit`
2. `## Scope`
3. `## Executive Summary`
4. `## What Is Working`
5. `## What Is Transitional or Legacy`
6. `## Boundary Problems`
7. `## Standardization Recommendations`
8. `## Proposed Target File Shape`
9. `## Migration Order`
10. `## Risks If We Do Nothing`
11. `## Direct Answers`

## Expectations for the audit

- Be opinionated and specific.
- Name files and folders directly.
- Call out structural drift, not just code style.
- Distinguish real shared infrastructure from fake shared files.
- Favor a repeatable architecture for future Orion domains.
- Avoid recommending a giant abstract framework.
- Prefer explicit, inspectable domain structure over magic.
- Include concrete migration advice in order, not just observations.

## Preferred framing

Audit this as if the system is trying to become:

- a clean multi-domain assistant shell
- with explicit domain step controllers
- with standardized card systems
- with minimal fake-global logic
- and with backend `/context` + `/decide` + `/post-proposal` (/patch-proposal for site config)  + `/apply` flows becoming the standard model

The point of this audit is to help us clean the frontend into a durable pattern before we copy mistakes into the rest of Orion.

write all your finding to the /Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/hermes/audits/orion/assistant_audit/orion_assistant_layer_audit_prompt.md the file already in the project.