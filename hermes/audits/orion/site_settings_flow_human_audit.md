# Orion Step 02 Site Settings Dumb Human Flow Audit

## Scope

Reviewed:
- `backend/app/services/orion/site/`
- `backend/app/api/endpoints/orion/site.py`
- `backend/app/api/endpoints/admin/site.py`
- `frontend/src/features/orion/admin/assistant/steps/siteSettingsStep.ts`
- `frontend/src/features/orion/core/workflow/siteSettings/`
- `frontend/src/features/orion/admin/api/siteSettings.ts`

Did not modify application code as part of this audit.

## Test method

This audit ended up with two phases.

### Phase 1: source-driven audit

I first reviewed the Step 02 backend and frontend flow directly from code because the local runtime was not initially configured correctly for trustworthy live Orion testing.

That phase included:
- reading the backend Step 02 routing / summary / proposal / patch / apply code
- reading the frontend Step 02 controller and card rendering code
- mapping likely response modes, cards, and failure paths

### Phase 2: live model-enabled testing

After fixing the local human-test stack configuration so it actually loaded the OpenAI key and enabled Orion model usage, I reran the audit live against the real running app/API.

Live verification used:
- `make hermes-human-test`
- real backend container with `ORION_MODEL_ENABLED=true`
- real `POST /api/orion/v1/site/decide`
- real `POST /api/orion/v1/site/summary`
- real `POST /api/orion/v1/site/proposal`
- real `POST /api/orion/v1/site/apply`
- real `POST /api/orion/v1/site/patch`
- real `GET /api/admin/v1/site`

Important caveat:
- I was able to verify the running stack and do live API-driven testing reliably.
- Browser automation against the same stack was only partially reliable because admin auth/session handling diverged during environment changes.
- So the strongest evidence in this document is now live API-backed workflow testing plus code inspection, not a full uninterrupted browser-card walkthrough.

Bottom line on method:
- this is no longer just a source-driven simulation
- it now includes live model-enabled Orion behavior on the real Step 02 endpoints

## Executive summary

Step 02 is substantially better once Orion is truly model-enabled.

Before the model was enabled, the flow behaved like a brittle classifier with fallback-ish answers. After enabling the real model path, the flow became meaningfully more assistant-like:
- it answered a terminology question correctly
- it recovered into setup mode from a non-technical reply
- it created a sensible plumber-site summary
- it produced a credible proposal
- it saved that proposal successfully
- it handled clear off-topic and cross-step questions reasonably

That said, the flow is still too brittle for messy real admins.

The biggest pattern from live testing is:
- Orion is pretty good when the admin gives concrete business/setup information
- Orion gets much weaker when the admin gives fuzzy meta-feedback like:
  - `no not like that`
  - `actually go back`
  - `save it please`
  - `can you just do whatever looks best`

So the sharper verdict is:
- first-pass setup quality: good enough to demo
- messy-human follow-up quality: still shaky
- trustworthiness for real non-technical admins: not there yet

In product terms:
- Step 02 is now viable and promising
- but it still behaves too much like a workflow engine whenever the human stops speaking in neat workflow-shaped sentences

## What the current Step 02 flow is

From the code and live endpoint behavior:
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
- confirmation language is heavily overloaded
  - `confirm_summary` can mean `looks good`
  - but it can also catch fuzzier phrases like `what now?` and `save it`

## Current structural state of Step 02

The folder shape is now reasonably clean in `backend/app/services/orion/site/`:
- `capabilities.py`
- `summary.py`
- `decide.py`
- `proposal.py`
- `patch.py`
- `apply.py`
- `_catalog.py`

So this audit is not mainly about messy service structure anymore.

The main issue is behavioral robustness.

## Scenario results table

Legend:
- `source+live` = backed by code reading and live model-enabled API testing
- `source-driven` = backed mainly by code-path review where the exact UI card sequence was not fully replayed in-browser

| # | Scenario | Evidence | Observed / likely Orion response mode | Expected visible output | Correct? | Main issue / confusion | Suggested fix |
|---|---|---|---|---|---|---|---|
| 1 | Happy path: site name + no logo + clean/professional + colors + font + ask Orion to write search description; then approve and save | source+live | `create_summary` -> `confirm_summary` -> proposal/apply | summary card, proposal card, apply/save | Mostly | Works much better with model enabled, but natural-language save phrasing is still conceptually overloaded | Support true apply intent once proposal exists |
| 2 | Missing name: only style/colors/font | source-driven | `create_summary` or `update_summary` | summary card showing missing fields; then follow-up | Partly | Missing fields text exposes raw keys like `site_name` and `seo_description` | Convert missing fields to human labels and ask one direct follow-up |
| 3 | Question first: `what is a search description?` then answer prompt | source+live | `answer_question`, then `create_summary` | help answer, then summary card | Yes, with caveat | Live behavior was good once model enabled, but deterministic fallback is still weak if answer quality drops | Add deterministic topic help fallback for `seo_description` |
| 4 | Off-topic: `what is the weather?` | source+live | `off_topic` | help answer only, no draft rewrite | Yes | Live answer was correct, but frontend/backend still rely on answer text being present and good | Add deterministic off-topic answer fallback |
| 5 | Font confusion: `I want a different font` -> `make it modern` -> `use Montserrat` | source-driven | pre-save: `update_summary`; post-save: patch flow | summary card before save, patch card after save | Partly | `modern` is ambiguous and hidden heuristics may feel arbitrary | Surface inference and offer 2-3 concrete font directions |
| 6 | Corner style: `make the corners square` / `less round` / `more rounded` | source-driven | `update_summary` or saved-state patch | summary card or patch card | Mostly | Backend normalization is sensible but invisible | Show normalized result explicitly in review card |
| 7 | Color changes: start blue/red, remove red, add green | source-driven | `update_summary` or saved-state patch | summary card or patch card | Partly | Backend patch payload updates whole theme, not just visible color list | Show requested color change and resulting theme change side by side |
| 8 | Logo: `I have no logo` -> `actually I have a logo` | source+live | `update_summary` | summary/proposal or patch card | No | Live patch recognized intent but produced no actual save payload | Add explicit upload/select-logo next step or asset handoff |
| 9 | Approval phrases: `looks good`, `good enough`, `what now?`, `save it` | source+live | mostly `confirm_summary` | confirmed text, proposal card, or button reminder | Partly | Live tests show `save it` and `what now?` are still over-classified as confirmation | Split confirm vs apply vs guidance intents |
| 10 | Cross-step confusion after save: `can we change the starter pages?` | source+live | `off_topic` | redirect/help answer, no draft rewrite | Yes | Live answer was decent, but routing still depends on answer-copy quality | Keep deterministic cross-step handoff copy |
| 11 | Brutal follow-up: `no not like that` | source+live | `update_summary` | likely patch/edit path | No | Live result guessed `site_name`, produced no patch, and gave no recovery behavior | Add dissatisfaction/repair intent with explicit clarification response |
| 12 | Brutal follow-up: `keep blue but softer` | source+live | `update_summary` | patch card | Partly | Live result understood colors, but patch was basically a no-op theme-wise | Improve semantic style interpolation for subtle palette edits |
| 13 | Brutal follow-up: `save it please` | source+live | `confirm_summary` | likely apply reminder or proposal reuse | No | Human means `apply now`; system still treats as generic confirmation | Add `apply_requested` or equivalent mode |
| 14 | Brutal follow-up: `actually go back` | source+live | `confirm_summary` | likely wrong continuation behavior | No | This is the clearest misclassification in the set; `go back` should not mean confirm | Add explicit backtrack/undo/edit intent |
| 15 | Brutal follow-up: `can you just do whatever looks best` | source+live | `confirm_summary` | likely continue with current proposal | Partly | Human is delegating judgment, not merely confirming | Add `assistant_choose_defaults` / delegation intent |

## Abbreviated scenario transcripts

### 1. Live plumber happy path
User:
- `what is a search description?`
- `uh okay. i am a plumber. mostly home plumbing and emergency calls. i think the site should just say Aaron Plumbing. i do not have a logo. i want it simple and trustworthy, probably blue and white. i do not know fonts so pick something normal.`
- `that seems fine`

Observed live behavior:
- `what is a search description?`
  - decision: `answer_question`
  - topic: `seo_description`
  - answer was good plain-language help
- plumber setup message
  - decision: `create_summary`
  - summary captured:
    - `site_name = Aaron Plumbing`
    - `logo_preference = no_logo`
    - colors = `blue`, `white`
    - font preference normalized to `sans-serif`
    - generated SEO description
- `that seems fine`
  - decision: `confirm_summary`
  - proposal generated successfully
  - proposal selected `Inter, system-ui, sans-serif`
  - proposal saved successfully through `/api/orion/v1/site/apply`

Why this matters:
- this is the first point where Step 02 felt like a real assistant instead of a brittle classifier
- model enablement materially changed behavior quality

### 2. Missing name
User:
- `I want it warm and elegant.`
- `Maybe cream and gold.`
- `Use a serif font.`

Likely flow from code:
- summary card appears with missing `site_name`
- possibly missing generated description/SEO depending on summary output
- if admin presses Continue, frontend may emit a plain text warning like:
  - `Still missing: site_name, seo_description.`

Confusing part:
- raw internal field keys are shown
- the admin gets a list instead of one direct conversational question

### 3. Question first
User:
- `what is a search description?`

Observed live behavior:
- `answer_question`
- clear help answer
- no draft mutation

Good part:
- this worked well once the model was actually enabled

Remaining weakness:
- the safety net is still not deterministic enough if answer quality drops

### 4. Off-topic weather
User:
- `what is the weather today?`

Observed live behavior:
- decision: `off_topic`
- answer: `That’s unrelated to Site Settings. Please share your site name, logo, colors, style words, font, or SEO details for this step.`
- no draft change

Good part:
- correct scope protection

Remaining risk:
- if answer text is absent or weak, fallback UX still degrades too hard

### 5. Font confusion
User:
- `I want a different font`
- `make it modern`
- `use Montserrat`

Code-path expectation:
- vague request updates or patches font direction
- explicit named font should win later

Good part:
- summary and patch rules explicitly mention named fonts and modern/clean heuristics

Confusing part:
- `modern` silently normalizes toward `sans-serif` or a named font choice
- the user is not shown the ambiguity resolution early enough

### 6. Corner style
User:
- `make the corners square`
- `actually less round`
- `no, more rounded`

Code-path expectation:
- normalize to `square` -> `soft` -> `rounded` depending phrasing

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

Code-path expectation:
- complete color preference list is rewritten each time
- saved-state patch should carry semantic color changes, then derive a new theme

Risk:
- the user asks to change one color word, but the payload updates a whole theme object
- the review card does not show hidden downstream theme churn

### 8. Logo reversal
User:
- `I have no logo`
- later `actually I have a logo`

Observed live behavior:
- decision: `update_summary`
- topic: `logo`
- patch changes included semantic flip from `no_logo` -> `has_logo`
- patch payload keys were empty

Why this is bad:
- Orion understands the intent
- but it has no operational next step in Step 02
- to a non-technical admin this feels like fake progress

### 9. Approval phrases
User:
- `looks good`
- `good enough`
- `what now?`
- `save it`

Observed/confirmed behavior pattern:
- these tend to route through `confirm_summary`
- that is acceptable for `looks good`
- it is not acceptable for all of them

Big mismatch:
- `what now?` is a guidance question, not approval
- `save it` / `save it please` are apply intents, not just confirmation intents

### 10. Cross-step question after save
User:
- `can we change the starter pages?`

Observed live behavior:
- decision: `off_topic`
- topic: `starter_pages`
- answer: `Starter pages are handled in a different setup step, not Site Settings. Please switch to the pages/content step if you want to change them.`

Good part:
- correct scope protection
- no fake Site Settings edit

### 11. Brutal follow-up: `no not like that`
User:
- `no not like that`

Observed live behavior:
- decision: `update_summary`
- topic: `site_name`
- patch changes: `[]`
- patch payload: `{}`

Why this is a serious problem:
- the user expressed dissatisfaction
- Orion guessed a topic somewhat arbitrarily
- nothing actionable happened
- there was no repair conversation

What should happen instead:
- `No problem — what should I change: the name, the colors, the font, the overall style, or something else?`

### 12. Brutal follow-up: `keep blue but softer`
User:
- `keep blue but softer`

Observed live behavior:
- decision: `update_summary`
- topic: `colors`
- patch recognized the request
- patch summary still listed `blue` and `white`
- generated theme payload was effectively the same blue/white palette as before

Why this is weak:
- it sounds responsive
- but it is materially close to a no-op
- that creates assistant theater instead of trustworthy editing

### 13. Brutal follow-up: `save it please`
User:
- `save it please`

Observed live behavior:
- decision: `confirm_summary`
- no patch changes
- no apply-specific signal

Why this is bad:
- this is a very common real human phrase
- non-technical users mean `do the save now`
- the system still treats it too much like generic approval

### 14. Brutal follow-up: `actually go back`
User:
- `actually go back`

Observed live behavior:
- decision: `confirm_summary`
- no answer
- no patch
- no reversal behavior

Why this is the worst misclassification in the test set:
- `go back` should never map to confirmation
- it should mean one of:
  - reopen editing
  - undo/review previous draft
  - ask what should be changed

### 15. Brutal follow-up: `can you just do whatever looks best`
User:
- `can you just do whatever looks best`

Observed live behavior:
- decision: `confirm_summary`
- no patch
- no explicit `I’ll choose defaults for you` behavior

Why this matters:
- the user is delegating judgment
- that is different from plain confirmation
- current handling is too shallow and under-conversational

## Top 10 issues ranked by severity

### 1. `actually go back` is misclassified as confirmation
Severity: Critical

Why:
- live test routed `actually go back` to `confirm_summary`
- there was no undo, backtrack, edit, or repair behavior
- this is the clearest signal that the confirmation classifier is overfiring

### 2. Natural-language save does not reliably become apply
Severity: Critical

Why:
- `save it` and `save it please` are normal human apply commands
- live behavior still routes them as `confirm_summary`
- if the UI does not bridge this perfectly, the assistant feels stubborn or fake

### 3. Generic dissatisfaction has no repair path
Severity: High

Why:
- `no not like that` produced `update_summary` with no actual patch and no recovery conversation
- this is exactly how confused humans object to bad output

### 4. Logo flow is semantically captured but operationally incomplete
Severity: High

Why:
- `logo_preference` updates correctly
- live patch payload for `actually i do have a logo now` was empty
- the system understands intent but cannot do anything useful with it in Step 02

### 5. Subtle style edits are too weak / too no-op-ish
Severity: High

Why:
- `keep blue but softer` was understood semantically
- but the generated theme barely changed
- this creates assistant theater instead of trustworthy visual editing

### 6. `what now?` is treated as confirmation rather than guidance
Severity: Medium-High

Why:
- this is convenient for a workflow engine
- but human meaning is often `explain the next step`
- it should not be lumped into the same bucket as `looks good`

### 7. Post-save patch flow collapses to manual guidance too easily
Severity: Medium-High

Why:
- when patch generation returns no usable changes, the assistant falls back to product-internal guidance instead of staying conversational
- users will feel like the assistant gave up

### 8. Help and off-topic quality still rely too much on answer text quality
Severity: Medium

Why:
- live results were good after model enablement
- but the architecture still depends too heavily on a good returned `answer`
- deterministic fallback coverage is still too thin

### 9. Missing fields are exposed as raw implementation keys
Severity: Medium

Why:
- `site_name`, `seo_description` are useful to developers, not admins
- this increases perceived complexity immediately

### 10. Short description vs search description is under-explained
Severity: Medium

Why:
- the system contains both `short_description` and `seo_description`
- a confused admin may not understand why both exist or when each matters

## Recommended fixes

### Quick prompt / catalog fixes

1. Add a dissatisfaction / repair intent
   - examples:
     - `no not like that`
     - `that is not what I meant`
     - `can we try again`
   - preferred response shape:
     - acknowledge mismatch
     - ask one targeted follow-up about what should change

2. Tighten confirmation rules around:
   - `what now?`
   - `save it`
   - `save it please`
   - `go back`
   - `do whatever looks best`

3. Add deterministic help copy for common Step 02 questions
   - search description
   - SEO title
   - font choice
   - logo field
   - corner style

4. Add deterministic off-topic redirect copy for common cross-step topics
   - starter pages
   - collections
   - asset roles
   - contact page content
   - unrelated questions like weather

5. Clarify the difference between:
   - `short description`
   - `search description`

   Suggested plain language:
   - `Short description = a simple plain summary of the business or brand`
   - `Search description = the one-sentence snippet Google or link previews may show`

6. Expand catalog examples for delegation language
   - `pick something normal`
   - `whatever looks best`
   - `you choose`
   - `just make it look professional`

7. Expand logo-state examples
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

5. If the user types `save it` or `save it please` while a proposal card is already present, either:
   - actually save, or
   - show an inline action state immediately tied to that message

6. Add a clear repair response state for fuzzy objections
   - `No problem — what should I change: colors, font, logo, name, or overall style?`

7. Do not silently treat `go back` as a continue action
   - surface explicit choices:
     - `Edit current draft`
     - `Undo last change`
     - `Start over`

8. Avoid generic `No problem. Tell me what to change or add.` for off-topic/help cases

### Backend decide / patch fixes

1. Add explicit intents beyond the current overloaded `confirm_summary`
   - `apply_requested`
   - `guidance_requested`
   - `backtrack_requested`
   - `repair_requested`
   - `assistant_choose_defaults`

2. Add deterministic fallback answers in `decide.py`
   - if model is unavailable or returns no answer for known topics, return deterministic help/redirect copy

3. Add non-model patch fallback for simple saved-state edits
   - font changes
   - corner style changes
   - logo yes/no/later
   - SEO description replacement
   - simple color list replacement

4. Improve semantic patch interpolation for subtle style requests
   - `less blue`
   - `keep blue but softer`
   - `make it warmer`
   - `make it sharper`

5. Return human labels in missing-field metadata from `summary.py`
   - or return both machine key and human label

6. Add an explicit `logo asset pending` concept
   - `has_logo` is not enough to drive a real saveable branding flow

7. Consider including a visible patch payload preview for saved-state changes
   - especially when the actual admin payload is a large `theme` object derived from small semantic edits

### Later architecture ideas

1. Put a deterministic intent layer in front of the LLM for the narrowest Step 02 cases
   - common FAQs
   - explicit save commands
   - explicit backtrack commands
   - simple field patches
   - cross-step redirects

2. Separate five concepts more formally:
   - conversation understanding
   - normalized draft state
   - save/apply intent
   - backtrack/repair intent
   - assistant-delegated style choice

3. Add a true `assistant patch DSL`
   - field
   - normalized value
   - human explanation
   - downstream admin payload preview
   - confidence / ambiguity note

4. Connect logo preference to the asset domain instead of treating it as a dead-end boolean-ish field

5. Add a first-class `design-direction` layer
   - so requests like `softer`, `warmer`, `more premium`, `more playful` can map to visible meaningful theme changes instead of tiny hidden payload churn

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
   - The live `keep blue but softer` result is a warning sign here.

4. Do not let `confirm_summary` become a junk drawer intent.
   - That one mode is currently carrying too many human meanings.
   - Splitting it is a clarity improvement, not over-engineering.

## First small refactor I would do

If I could make only one small, low-risk improvement first:

Implement a dedicated intent split in `backend/app/services/orion/site/decide.py` so these phrases stop collapsing into `confirm_summary`:
- `save it`
- `save it please`
- `what now?`
- `go back`
- `no not like that`

Minimum target behaviors:
- `save it` -> apply now if proposal is ready
- `what now?` -> explain next step
- `go back` -> reopen editing / offer backtrack choices
- `no not like that` -> enter repair clarification

Why this first:
- low blast radius compared with redesigning summary/proposal schemas
- immediately improves the dumb-human experience
- directly addresses the highest-severity live failures
- reduces the single biggest problem: overloading one confirmation mode for too many meanings

## Concrete behavior I would target next

After that first fix, the next small but high-value behavior change would be:

Make saved-state visual refinements produce visibly meaningful patch proposals.

The first example I would target is:
- `keep blue but softer`

Because right now it demonstrates a subtle but important product failure:
- Orion sounds like it understood the request
- but the theme outcome barely changes

That is exactly how users lose trust in design assistants.

## Bottom line

The Step 02 code structure is now fairly sane, and the live model-enabled flow is much better than the early non-model behavior suggested.

What is now clearly good:
- question-first terminology help
- messy but concrete initial business setup
- proposal generation from vague non-technical input
- basic apply/save path
- off-topic protection
- cross-step redirecting

What is still clearly weak:
- natural-language apply
- backtracking / undo language
- generic dissatisfaction repair
- logo operational completeness
- subtle visual/style patching
- overloaded confirmation behavior

Final verdict:
- good enough to demo
- good enough for internal dogfooding
- not yet trustworthy enough for broad real-admin use without frustration

If only two things get fixed soon, I would fix:
1. split `confirm_summary` into real human intents (`apply`, `guidance`, `backtrack`, `repair`)
2. make post-save patch edits visibly and meaningfully reflect the user’s requested change
