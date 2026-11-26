---
kind: reference
domain: none
status: current
---

# Orion Assistant Domain Migration Pass 2

This document captures the boundary-cleanup approach used to make the Orion admin assistant safer to extend with new domains like Header Nav.

## Goal

Keep the assistant shell thin and move page/domain-specific behavior into domain-owned modules.

Shell should own:
- bootstrapping and DOM wiring
- generic action/submit routing
- pathname-to-context routing
- domain controller registration
- generic rendering and UI primitives
- generic message storage mechanics

Domains should own:
- bootstrap/seed copy
- text-intent behavior
- reset behavior
- focus side effects
- domain-specific action interpretation
- cross-domain handoff rules and copy

## Main smells that triggered the pass

- `controller/dispatch.ts` contained Site Profile and Site Config special-case submit logic
- `controller/index.ts` contained a hardcoded `/admin/site` reset branch
- `state/messages.ts` imported Site Profile card content for seed copy
- `shared/helpers/messageActions.ts` mixed shell and domain action ids without ownership boundaries
- new `siteProfile/` and `siteConfig/` folders existed, but shell files still owned too much behavior

## Pass 2 moves

### 1. Move bootstrap ownership into domains

Example target files:
- `src/features/orion/admin/assistant/siteProfile/messages/bootstrap.ts`
- `src/features/orion/admin/assistant/siteConfig/messages/bootstrap.ts`

Outcome:
- `state/messages.ts` stays generic
- domain opening/reset copy lives with the domain that owns it

### 2. Move reset and focus behavior into domains

Example target files:
- `src/features/orion/admin/assistant/siteConfig/controller/reset.ts`
- `src/features/orion/admin/assistant/siteConfig/controller/focus.ts`

Outcome:
- shell init no longer hardcodes page-specific reset or focus behavior

### 3. Extend domain controller hooks instead of adding shell branches

Useful optional hooks:
- `handleTextIntent`
- `resetState`

Outcome:
- `controller/dispatch.ts` can stay generic
- domains can own special submit/confirmation/handoff behavior

### 4. Move post-action UI side effects into domain controllers

Example:
- Site Config card-focus mapping after actions should live in `siteConfig/controller/index.ts`, not shell dispatch.

### 5. Replace fake shared ownership where practical

Example:
- `shared/types/step.ts` should become the real owner of the generic step-controller contract instead of re-exporting old `steps/types.ts`

### 6. Clarify action registry ownership

If one shared action registry remains, it should explicitly group:
- shell actions
- site profile actions
- site config actions

This avoids `shared/helpers/messageActions.ts` becoming an unlabeled dumping ground.

## Files to target first in future passes

Move out first:
- `src/features/orion/admin/assistant/controller/dispatch.ts`
- `src/features/orion/admin/assistant/controller/index.ts`
- `src/features/orion/admin/assistant/state/messages.ts`
- `src/features/orion/admin/assistant/shared/helpers/messageActions.ts`

Receive moved logic:
- `src/features/orion/admin/assistant/siteProfile/controller/index.ts`
- `src/features/orion/admin/assistant/siteProfile/workflow/index.ts`
- `src/features/orion/admin/assistant/siteProfile/messages/bootstrap.ts`
- `src/features/orion/admin/assistant/siteConfig/controller/index.ts`
- `src/features/orion/admin/assistant/siteConfig/controller/reset.ts`
- `src/features/orion/admin/assistant/siteConfig/controller/focus.ts`
- `src/features/orion/admin/assistant/siteConfig/messages/bootstrap.ts`
- `src/features/orion/admin/assistant/siteConfig/workflow/index.ts`

Keep as shell/shared owners:
- `src/features/orion/admin/assistant/context/pageContext.ts`
- `src/features/orion/admin/assistant/state/registry.ts`
- `src/features/orion/admin/assistant/render/*`
- `src/features/orion/admin/assistant/ui/*`
- `src/features/orion/admin/assistant/shared/helpers/json.ts`
- `src/features/orion/admin/assistant/shared/types/pageContext.ts`

Treat as compatibility scaffolding until later cleanup:
- `src/features/orion/admin/assistant/steps/siteProfileStep/*`
- `src/features/orion/admin/assistant/steps/siteConfigStep/*`
- `src/features/orion/admin/assistant/context/siteProfile.ts`
- `src/features/orion/admin/assistant/context/siteConfig.ts`
- shim-only re-export files under `shared/`

## Verification checklist

A pass like this is complete when:
- `controller/dispatch.ts` no longer contains page-specific copy branches for Site Profile or Site Config
- `controller/index.ts` no longer contains a hardcoded `/admin/site` reset branch
- `state/messages.ts` no longer imports domain card copy for seed behavior
- domain controllers own their own text-intent/reset/focus behavior
- `shared/types/step.ts` is a real owner rather than a re-export shim
- `npm run build` passes

## Important guardrail

Do not start the next domain migration by copying shell special cases forward.

The point of this pass is not to delete every old file immediately. The point is to make the shell generic enough that future domains start from the right ownership pattern.
