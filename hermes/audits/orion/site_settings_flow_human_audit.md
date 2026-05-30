# Orion Step 02 Site Settings Dumb Human Flow Audit

## Scope

Reviewed:
- `backend/app/services/orion/site/`
- `backend/app/api/endpoints/orion/site.py`
- `backend/app/api/endpoints/admin/site.py`
- `frontend/src/features/orion/admin/assistant/steps/siteSettingsStep.ts`
- `frontend/src/features/orion/core/workflow/siteSettings/`
- `frontend/src/features/orion/admin/api/siteSettings.ts`

Did not modify application code.

## Test method

I could not run a trustworthy live UI or end-to-end local API session for this audit.

What I found:
- the repo has API flow scripts under `backend/tests/api/orion/site_summary_flow.py`
- the backend runtime in this environment was not fully runnable for direct app execution from the current tool path
- a direct Python capability check in the available execution environment showed `fastapi` and `uvicorn` importable there, but `sqlalchemy` unavailable, which blocks executing the actual backend service stack safely
- because of that, I used a code-path simulation audit:
  - read the backend Step 02 routing / summary / proposal / patch / apply code
  - read the frontend Step 02 controller and card rendering code
  - walked each scenario through the actual branch logic and contract shapes
  - recorded the likely response mode, visible card type, and where the flow is brittle or confusing

So: this is a source-driven human-flow audit, not a live browser QA run.

## Executive summary

Step 02 is closer to a good assistant flow than the earlier broad service audit might suggest. The folder shape is now reasonably clean in `backend/app/services/orion/site/`:
- `capabilities.py`
- `summary.py`
- `decide.py`
- `proposal.py`
- `patch.py`
- `apply.py`
- `_catalog.py`

That said, the human experience is still brittle in a few important ways:

1. Natural-language approval is only half-supported.
   - The router explicitly recognizes phrases like `looks good`, `good enough`, `what now?`, and `save it`.
   - But once a proposal already exists, text approval does not actually save; it only tells the admin to click the button.
   - A non-technical admin will experience this as "I already said save it, why didn't it save?"

2. Help and off-topic handling rely too heavily on the model returning a good `answer` string.
   - If the decision comes back as `off_topic` or `answer_question` without a usable answer, the frontend falls back to the generic `No problem. Tell me what to change or add.`
   - That is a poor answer for weather questions, cross-step questions, or terminology help.

3. The saved-state patch flow is conceptually right but operationally brittle.
   - After save, Orion tries to generate a patch proposal.
   - If patch generation does not return structured changes, the user gets kicked into a manual field-edit guidance message instead of a graceful assistant patch experience.
   - That is a sharp drop in UX quality.

4. Logo handling is underpowered.
   - Step 02 asks about logo preference, but the proposal layer always emits `logo_path=None`.
   - So `I have a logo` changes state semantically, but does not produce a concrete next step for attaching or selecting an actual logo.

5. Some wording is still too system-shaped for a confused admin.
   - Missing fields are shown as raw keys like `site_name` and `seo_description`.
   - The step mixes `short description` and `search description` without explaining the difference clearly.

Net: the structure is decent, but the human flow still feels like a developer-centered orchestration layer with a polite UI on top, rather than a truly forgiving admin assistant.

## What the current Step 02 flow appears to be

From the code:
- `/api/orion/v1/site/decide` classifies message intent into:
  - `create_summary`
  - `update_summary`
  - `answer_question`
  - `confirm_summary`
  - `off_topic`
- `/api/orion/v1/site/summary` produces or updates a structured site settings summary
- `/api/orion/v1/site/proposal` turns a confirmed summary into a saveable proposal
- `/api/orion/v1/site/patch` turns a saved-state follow-up message into a patch proposal
- `/api/orion/v1/site/apply` saves a proposal
- saved-state patches do not use `/orion/v1/site/apply`; frontend converts patch metadata into `PATCH /api/admin/v1/site`

The frontend controller in `siteSettingsStep.ts` behaves roughly like this:
- before save:
  - draft responses produce summary cards
  - confirm responses produce proposal cards
- after save:
  - Orion tries to produce a patch card
  - if patch generation fails or returns no changes, it falls back to a manual guide message

## Scenario results table

Note: "response mode" below is based on source-driven flow simulation from the decision contract and controller logic, not a live model session.

| # | Scenario | Likely Orion response mode | Expected visible output | Correct? | Main issue / confusion | Suggested fix |
|---|---|---|---|---|---|---|
| 1 | Happy path: site name + no logo + clean/professional + colors + font + ask Orion to write search description; then approve and save | `create_summary` -> `confirm_summary` -> proposal ready | summary card, then proposal card, then save button | Partly | Natural-language `save it` likely does not actually save once proposal exists; it only reminds user to click button | Treat explicit save phrases as actual apply when proposal is already ready, or make the reminder much clearer |
| 2 | Missing name: only style/colors/font | `create_summary` or `update_summary` | summary card showing missing fields; on continue, text warning | Partly | Missing fields text exposes raw keys like `site_name` and `seo_description` | Convert missing fields to human labels and ask one focused follow-up question |
| 3 | Question first: `what is a search description?` then answer prompt | `answer_question`, then `create_summary` | help answer, then summary card | Mostly | Help answer quality depends entirely on model; there is label copy for this concept, but Step 02 does not appear to use a deterministic fallback here | Add deterministic topic help for `seo_description` / `search description` |
| 4 | Off-topic: `what is the weather?` | `off_topic` | help answer only, no draft rewrite | Risky | If decision has no `answer`, frontend falls back to generic edit text that sounds like a draft-edit prompt | Add backend deterministic off-topic answers for common cases; never fall back to edit copy for off-topic |
| 5 | Font confusion: `I want a different font` -> `make it modern` -> `use Montserrat` | pre-save: `update_summary`; post-save: patch flow | summary card before save, patch card after save | Partly | `modern` is ambiguous; patch rules suggest Montserrat for vague modern requests, but that is hidden and may feel arbitrary | Surface the inference: `I can use Montserrat, Inter, or just a sans-serif direction — which do you prefer?` |
| 6 | Corner style: `make the corners square` / `less round` / `more rounded` | `update_summary` or saved-state patch | summary card or patch card | Mostly | Human wording maps to `square`, `soft`, `rounded`, but the save-layer ultimately rewrites theme radius values, which is invisible to admin | Show the normalized value explicitly in the card: `Corner style: Square / Soft / Rounded` |
| 7 | Color changes: start blue/red, remove red, add green | `update_summary` or saved-state patch | summary card or patch card | Partly | Backend patch payload updates the full generated `theme`, not just a simple visible color list; can change more than the user asked | Show both `requested color preferences` and `resulting theme change` in patch review |
| 8 | Logo: `I have no logo` -> `actually I have a logo` | `update_summary` | summary/proposal or patch card | No | Proposal always uses `logo_path=None`; the flow captures sentiment but not an actual asset selection path | Add an explicit next-step branch: `Do you want to upload/select a logo now or keep this for later?` |
| 9 | Approval phrases: `looks good`, `good enough`, `what now?`, `save it` | `confirm_summary` | confirmed message, proposal card, or button reminder | Partly | Router is generous, but save behavior is inconsistent with user expectations | Support one-step natural-language apply once proposal exists |
| 10 | Cross-step confusion after save: `can we change the starter pages?` | `off_topic` | redirect/help answer, no draft rewrite | Risky | Code intends correct routing, but if answer text is weak/missing the user may just get generic edit language | Use explicit cross-step handoff copy: `Starter pages belong to Step 03 Pages / Step 01 Site Profile` depending intent |

## Abbreviated scenario transcripts

### 1. Happy path
User:
- `The site is called Joyce Robins Gallery.`
- `No logo yet.`
- `I want it clean and professional.`
- `Use black, white, and cream.`
- `Use Montserrat.`
- `Can you write the search description for me?`

Likely flow:
- Orion creates a summary draft
- Summary card appears
- Admin says `looks good`
- Orion sends confirmed text and proposal card with `Save site settings`
- Admin says `save it`

Observed risk from code:
- if proposal is already ready, text `save it` does not actually apply
- assistant likely says `Ready to save. Use the Save site settings button when you want to apply these settings.`

Why this is confusing:
- the admin just gave a natural-language save command
- the assistant recognized that phrase as confirmation language, but still requires a button click

### 2. Missing name
User:
- `I want it warm and elegant.`
- `Maybe cream and gold.`
- `Use a serif font.`

Likely flow:
- summary card appears with missing `site_name`
- possibly also missing generated description/SEO if the model does not infer enough
- if admin presses Continue, frontend sends a plain text warning like:
  - `Still missing: site_name, seo_description.`

Confusing part:
- raw internal field keys are shown
- the admin gets a missing-fields list rather than a focused conversational follow-up

### 3. Question first
User:
- `what is a search description?`

Likely intended behavior:
- `answer_question`
- help answer only
- no draft changes

Good part:
- this is explicitly called out in backend decision rules

Weak part:
- the frontend has a nice label explanation string for search description, but the backend answer path is model-dependent instead of deterministic

### 4. Off-topic weather
User:
- `what is the weather?`

Intended behavior:
- `off_topic`
- no draft mutation
- brief redirect answer

Brittle part:
- if the decision response does not include an answer string, the fallback message becomes:
  - `No problem. Tell me what to change or add.`
- that sounds like Orion thought the admin was editing the draft, not going off-topic

### 5. Font confusion
User:
- `I want a different font`
- `make it modern`
- `use Montserrat`

Intended behavior:
- vague request updates or patches font direction
- explicit named font should win later

Good part:
- summary and patch rules explicitly mention named fonts and modern/clean heuristics

Confusing part:
- `modern` silently normalizes toward `sans-serif` or `Montserrat`
- the user is not shown the ambiguity resolution before the proposal / patch card stage

### 6. Corner style
User:
- `make the corners square`
- `actually less round`
- `no, more rounded`

Intended behavior:
- normalize to `square` -> `soft` or `square` depending phrasing -> `rounded`

Good part:
- the catalog and prompt rules clearly support this domain

Confusing part:
- the admin sees human words, but backend ultimately mutates generated theme radius values
- the patch card should make the normalized result crystal clear

### 7. Color changes
User:
- `start with blue and red`
- later `remove red`
- later `add green`

Intended behavior:
- complete color preference list is rewritten each time
- saved-state patch should carry only requested changes, then derive a new theme

Risk:
- the user asks to change one color word, but the actual payload updates a whole theme object
- the review card does not show the hidden downstream theme churn

### 8. Logo reversal
User:
- `I have no logo`
- later `actually I have a logo`

Observed design gap:
- summary can flip `logo_preference`
- proposal still does not know what logo file/path to use
- saved output cannot become concrete branding without another separate asset flow

This feels incomplete for a non-technical admin.

### 9. Approval phrases
User:
- `looks good`
- `good enough`
- `what now?`
- `save it`

Good part:
- all are explicitly named in decide rules as confirmation language

Bad part:
- once the proposal exists, those phrases do not complete the save
- this is a classic assistant mismatch: understanding intent but refusing to finish the action

### 10. Cross-step question after save
User:
- `can we change the starter pages?`

Intended behavior:
- off-topic / redirect to the correct step
- do not alter Site Settings draft or patch

Good part:
- backend decision rules explicitly say starter pages are out of scope for Step 02

Bad part:
- unless the answer text is strong, this can degrade into a generic edit prompt
- the flow should name the correct step explicitly instead of vaguely redirecting

## Top 10 issues ranked by severity

### 1. Natural-language save does not reliably save
Severity: Critical

Why:
- `save it` is listed as confirmation language in backend decision rules
- but in `proposal_ready`, the frontend only reminds the user to click the apply button
- this is the single biggest dumb-human mismatch

### 2. No strong deterministic fallback for off-topic/help answers
Severity: High

Why:
- `answer_question` and `off_topic` both depend on the model returning an admin-facing `answer`
- if answer is weak or missing, UX falls through to generic edit copy

### 3. Post-save patch flow collapses to manual guidance too easily
Severity: High

Why:
- if the patch proposal comes back with `changes=[]`, the assistant gives a manual field guide message instead of keeping the user in assistant mode
- this is brittle exactly when users need help most

### 4. Logo flow is semantically captured but operationally incomplete
Severity: High

Why:
- `logo_preference` exists
- actual proposal save path always sets `logo_path=None`
- `I have a logo` does not lead to a usable artifact choice

### 5. Missing fields are exposed as raw implementation keys
Severity: Medium

Why:
- `site_name`, `seo_description` are useful to developers, not admins
- this increases perceived complexity immediately

### 6. Short description vs search description is under-explained
Severity: Medium

Why:
- the prompt asks for branding and search description ideas
- the summary/proposal layers contain both `short_description` and `seo_description`
- a confused admin may not understand why both exist

### 7. Theme regeneration is hidden behind simple color/style edits
Severity: Medium

Why:
- asking to remove one color or change corners may regenerate the whole theme payload
- the admin cannot see what else changed

### 8. `what now?` is treated as confirmation rather than an actual question
Severity: Medium

Why:
- this is convenient for the happy path
- but human meaning may be `explain the next step`, not `continue now`

### 9. Proposal card under-represents branding context
Severity: Medium

Why:
- the proposal review card shows colors, font, corner style, SEO
- it does not visibly surface logo state or short description clearly enough

### 10. Saved-state guide message is too product-internal
Severity: Low

Why:
- `Update that field in Site Settings, then press Save site settings.` is operationally correct
- but it sounds like Orion gave up and handed the admin back to the form

## Recommended fixes

### Quick prompt / catalog fixes

1. Add deterministic help copy for common Step 02 questions
   - search description
   - SEO title
   - font choice
   - logo field
   - corner style

2. Add deterministic off-topic redirect copy for common cross-step topics
   - starter pages
   - collections
   - asset roles
   - contact page content
   - weather / unrelated questions

3. Clarify the difference between:
   - `short description`
   - `search description`

   Suggested plain language:
   - `Short description = a simple internal/plain summary of the brand`
   - `Search description = the one-sentence snippet Google or link previews may show`

4. Tighten confirmation rules around `what now?`
   - if proposal is not ready, answer with next-step guidance
   - if proposal is ready, explicitly ask whether to save now

5. Expand catalog examples for logo states
   - `I have a logo file already`
   - `I have a logo but need to upload it later`
   - `No logo yet`

### Frontend UX / card fixes

1. Replace raw missing field keys with human labels
   - `site_name` -> `Site name`
   - `seo_description` -> `Search description`

2. When the draft is missing only one or two items, ask direct follow-ups instead of dumping a list
   - `What should the site be called?`
   - `Do you want me to draft the search description for you?`

3. In proposal review, show logo state explicitly
   - `Logo: No logo yet`
   - `Logo: Has logo, file not selected yet`

4. In patch review, show both:
   - requested semantic change
   - resulting normalized value

   Example:
   - `Requested: less round`
   - `Will save as: Soft corner style`

5. If the user types `save it` while a proposal card is already present, either:
   - actually save, or
   - show an inline button prompt immediately below that message with unmistakable wording

6. Avoid generic `No problem. Tell me what to change or add.` for off-topic/help cases

### Backend decide / patch fixes

1. Add non-model fallback answers in `decide.py`
   - if model is unavailable or returns no answer for known topics, return deterministic help/redirect copy

2. Add non-model patch fallback for simple saved-state edits
   - font changes
   - corner style changes
   - logo yes/no/later
   - SEO description replacement
   - simple color list replacement

3. Return human labels in missing-field metadata from `summary.py`
   - or return both machine key and human label

4. Consider a dedicated `save_ready` or `apply_requested` mode
   - currently `confirm_summary` is overloaded between `continue`, `what now?`, and `save it`

5. Add an explicit `logo asset pending` concept
   - `has_logo` is not enough to drive a real saveable branding flow

6. Consider including a visible patch payload preview for saved-state changes
   - especially when the actual admin payload is a large `theme` object derived from small semantic edits

### Later architecture ideas

1. Put a deterministic intent layer in front of the LLM for the narrowest Step 02 cases
   - common FAQs
   - explicit save commands
   - simple field patches
   - cross-step redirects

2. Separate three concepts more formally:
   - conversation understanding
   - normalized draft state
   - save/apply intent

3. Add a true `assistant patch DSL`
   - field
   - normalized value
   - human explanation
   - downstream admin payload preview

4. Connect logo preference to the asset domain instead of treating it as a dead-end boolean-ish field

## Risks of over-abstraction

1. Do not over-generalize Step 02 and Pages patch logic yet.
   - Site Settings has relatively clean scalar/list fields.
   - Pages and navigation/footer/launch will likely need richer structured patching.

2. Do not hide too much behind generic `proposal` and `patch` abstractions.
   - The reason Step 02 is understandable at all is because files are stage-specific.
   - Keep that explicitness.

3. Do not let the theme generator become a black box.
   - Semantic color/style inputs are good.
   - Invisible downstream theme rewrites are risky.

## First small refactor I would do

If I could make only one small, low-risk improvement first:

Implement deterministic fallback handling for Step 02 `answer_question` and `off_topic` in `backend/app/services/orion/site/decide.py`, plus matching frontend rendering that never falls back to generic edit text for those modes.

Why this first:
- low blast radius
- no schema redesign needed
- immediately improves the dumb-human experience
- fixes three scenarios at once:
  - `what is a search description?`
  - `what is the weather?`
  - `can we change the starter pages?`

## Concrete behavior I would target next

After that first fix, the next small but high-value behavior change would be:

When a Step 02 proposal is already visible and the admin types `save it`, call apply directly instead of replying with a button reminder.

That would remove the biggest human expectation mismatch in the whole flow.

## Bottom line

The Step 02 code structure is now fairly sane, but the human flow still breaks in predictable places:
- natural-language save
- deterministic help / redirecting
- saved-state patch robustness
- logo completeness
- admin-friendly wording

If you only fix two things soon, I would fix:
1. deterministic help/off-topic fallbacks
2. true natural-language save behavior once proposal is ready
