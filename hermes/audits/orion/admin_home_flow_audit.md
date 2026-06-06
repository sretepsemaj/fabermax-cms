# Orion Admin Home Flow Audit

## Observed Problem

Admin Home is already good at the “setup map” part of the job, but weak at the “launcher/orchestrator” part.

The current behavior splits into two different paths:

1. Button path
   - The seed Admin Home message adds a `Start Step 01` action in `frontend/src/features/orion/admin/assistant/messages.ts:3-15`.
   - Clicking that action is hard-wired in `frontend/src/features/orion/admin/assistant/assistantController.ts:132-136` to `window.location.href = '/admin/site-profile'`.

2. Text-intent path
   - Free-text messages on Admin Home call `decideAdminHomeRoute()` in `frontend/src/features/orion/admin/assistant/assistantController.ts:228-246`.
   - The backend decision service in `backend/app/services/orion/admin_home/decide.py` correctly classifies “start” requests and can deterministically return a route-to-Step-01 decision (`_is_start_request()` at `:240-253`, `_start_step_one_decision()` at `:256-276`, early return in `decide_admin_home_route()` at `:279-287`).
   - But the frontend Admin Home decision type expects `offer_route`, while the backend returns `offer_navigation`.

That contract mismatch is the main reason the assistant keeps answering instead of handing off. The backend often says “route to Step 01”; the frontend reads that response as “just show text”.

There is also a second, separate weakness: even when a handoff does happen, the Step 01 entry experience is still page-level and generic, not a true first-card launch.

## What Is Working

1. Admin Home is correctly framed as a launcher/setup map on the backend.
   - `backend/app/services/orion/admin_home/domain_context.py:20-33` explicitly says Admin Home may answer setup-step questions, explain ownership, offer Step 01, and route to a step, while not collecting values or saving data.
   - `backend/app/services/orion/admin_home/steps/site_profile.py:55-113` defines Step 01 as a structural setup domain, not a data-card collector.

2. Topic ownership and explanation routing are structurally decent.
   - `backend/app/services/orion/admin_home/context_select.py` maps topics to owning domains and can select the right step context.
   - `backend/app/services/orion/admin_home/decide.py:204-218` and `:221-237` can infer step/topic and generate fallback explanations.
   - This is why questions like “what is a footer step for?” are answered well.

3. The backend already knows how to treat generic start language as “go to Step 01”.
   - `_is_start_request()` in `backend/app/services/orion/admin_home/decide.py:240-253` catches “start”, “get started”, “begin”, “step 01”, “site profile”, and “first step”.
   - `decide_admin_home_route()` short-circuits before the model at `:282-287`, which is exactly the right idea for launcher behavior.

4. The frontend already has a clean route-based workflow split by page.
   - `frontend/src/features/orion/core/workflow/state.ts:21-27` maps `/admin` -> `admin_home`, `/admin/site-profile` -> `site_profile`, `/admin/site` -> `site_config`.
   - `frontend/src/features/orion/admin/assistant/assistantController.ts:81-97` normalizes workflow state per pathname.

5. Site Config is structurally closer to the target multi-card shape than Site Profile on the frontend.
   - `frontend/src/features/orion/core/workflow/siteConfig/cards/index.ts:15-21` registers all five cards.
   - `frontend/src/features/orion/admin/assistant/steps/siteConfigStep.ts` already supports card switching and card entry messages.

## Why The Step 01 Handoff Fails

The failure is multi-layered, but not equally.

Primary failure: frontend/backend contract mismatch
- Backend Admin Home returns `offer_navigation` and the mode `offer_navigation`.
  - Schema: `backend/app/schemas/orion/admin_home.py:10-15`, `:49-60`
  - Decision schema/instructions: `backend/app/services/orion/admin_home/decide.py:20-72`, `:83-114`
- Frontend Admin Home expects `offer_route` and mode `offer_route`.
  - `frontend/src/features/orion/core/workflow/adminHome/types.ts:1-15`
  - `frontend/src/features/orion/admin/assistant/assistantController.ts:235`
- Result: the backend can return a valid route, but the frontend action-render condition fails because it checks `decision.offer_route && decision.route`.

So for text like:
- “okay lets start”
- “lets go”
- “lets start with site profile”
- “so what do I do to start this build?”

the backend may already be doing the correct thing, but the frontend silently drops the navigation affordance.

Secondary failure: Admin Home does not own transition semantics explicitly enough
- Backend `decide.py` can say “route” and return a URL, but it does not return a stronger launcher contract such as:
  - current_domain = `admin_home`
  - target_domain_key = `site_profile`
  - transition_kind = `launch_step`
  - should_transition_now = true/false
  - entry_card_key = `site_type`
- Because of that, the handoff is still being treated as a generic link offer, not as a first-domain launch contract.

Tertiary failure: Step 01 entry is still page-seed based, not card-launch based
- `frontend/src/features/orion/admin/assistant/messages.ts:17-21` seeds non-Admin-Home pages with the page prompt (`context.step + context.title + context.prompt`).
- `frontend/src/features/orion/admin/assistant/pageContext.ts:30-40` defines the Site Profile page prompt as a broad introduction.
- `frontend/src/features/orion/core/workflow/state.ts:12-19` creates a new workflow with no `activeCardKey`.
- So even after navigation, the user lands in a generic Step 01 explanation instead of an explicit “You’re on Site Type...” guided first-card entry.

Net: the main break is frontend contract wiring, but the experience still would not be ideal even after that bug is fixed.

## Frontend Boundary Problems

1. Admin Home decision contract is stale.
   - `frontend/src/features/orion/core/workflow/adminHome/types.ts` is out of sync with the backend.
   - It still uses `offer_route` / `offer_route` instead of `offer_navigation` / `offer_navigation`.
   - This is a direct structural bug, not just naming drift.

2. Admin Home submit handling only knows how to append an answer plus optional link action.
   - `frontend/src/features/orion/admin/assistant/assistantController.ts:230-246`
   - It does not treat a launcher decision as a first-class workflow transition.
   - It just renders text and, if the action condition passes, adds a button.

3. `Start Step 01` button is wired as a bare redirect instead of a launch transition.
   - `frontend/src/features/orion/admin/assistant/assistantController.ts:132-136`
   - This works as a URL jump, but not as a workflow launch.
   - It does not initialize Site Profile state with an explicit `activeCardKey`, does not append a handoff message, and does not intentionally seed the Site Type card.

4. Site Profile startup is page-owned, not card-owned.
   - `frontend/src/features/orion/admin/assistant/messages.ts:17-21` uses page prompt seeding for every non-admin-home page.
   - `frontend/src/features/orion/core/workflow/state.ts:12-19` creates a blank collecting state with no card selection.
   - This makes Step 01 feel like another explainer page instead of an entered guided flow.

5. Site Profile frontend is still incomplete compared with the backend card model.
   - Backend Site Profile page context exposes three cards: `site_type`, `starter_pages`, `media` in `backend/app/services/orion/admin_home/steps/site_profile.py:82-98` and `backend/app/services/orion/site_profile/page_context.py:191-200`.
   - Frontend Site Profile card registry only registers `siteTypeCard` in `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts:7-21`.
   - The card key constants for `starter_pages` and `media` exist in `frontend/src/features/orion/core/workflow/siteProfile/cards/types.ts:3-10`, but there are no corresponding frontend card definitions wired into the registry.
   - That is not the root cause of the Admin Home handoff bug, but it is a transitional assumption that will make Step 01 launch behavior harder to standardize.

6. Visible context updating is asymmetric.
   - `frontend/src/features/orion/admin/assistant/stepPromptContext.ts:3-29` special-cases `site_config` and `contact_page`, but not `site_profile`.
   - On `/admin/site-profile`, the base page context is used, which is fine for page labels, but it reinforces that Site Profile launch is still page-first, not card-first.

## Backend Boundary Problems

1. The backend Admin Home logic is actually stronger than the frontend contract it feeds.
   - `backend/app/services/orion/admin_home/decide.py` already contains deterministic launcher logic for generic start intent.
   - So the main backend problem is not “bad decisioning”; it is that the decision shape is too weakly standardized for launcher semantics.

2. Admin Home decision shape is still generic navigation, not explicit launch orchestration.
   - Current shape in `backend/app/schemas/orion/admin_home.py:49-60`:
     - `mode`
     - `target_step_key`
     - `topic`
     - `answer`
     - `offer_navigation`
     - `route`
     - `action_label`
     - `reason`
   - Missing for a robust launcher contract:
     - `target_domain_key`
     - `transition_kind` or `launcher_intent`
     - `entry_card_key`
     - `should_open_first_prompt`
     - `should_transition_immediately` vs `offer_navigation`

3. Naming is inconsistent with the frontend legacy type.
   - Backend uses `offer_navigation`; frontend Admin Home uses `offer_route`.
   - Backend uses `offer_navigation` mode; frontend Admin Home uses `offer_route` mode.
   - This is exactly the kind of cross-layer drift that causes launcher bugs.

4. Admin Home stops at route recommendation, which leaves the entry experience underspecified.
   - `backend/app/services/orion/admin_home/decide.py:263-276` returns “Let’s start with Step 01: Site Profile.” plus route metadata.
   - It does not tell the frontend whether Admin Home itself should generate the first Site Profile prompt, or whether the Site Profile domain should.
   - That ownership ambiguity leaks upward into the assistant shell.

5. Backend Site Profile is already organized around a domain-local decision contract.
   - `backend/app/services/orion/site_profile/decide.py` and `backend/app/services/orion/site_profile/page_context.py` are already page/domain scoped, with card-aware rules.
   - That means the backend reference direction is correct: Admin Home should launch into Site Profile, not impersonate it.

## Correct Handoff Contract

The clean ownership boundary should be:

1. Admin Home owns launcher/orchestrator decisions.
   It should decide:
   - whether the user is asking a map question
   - whether they want to begin a step
   - which domain/page should open next

2. Site Profile owns the actual Step 01 guided flow.
   It should own:
   - first card selection
   - first real prompt
   - card-to-card switching
   - summary/proposal/apply behavior

3. The frontend shell owns the transition mechanics.
   It should:
   - interpret a launcher decision
   - switch page/domain state
   - initialize the new domain workflow
   - render the new domain’s entry message

Recommended standard handoff contract:
- Backend Admin Home returns:
  - `mode`: `answer_question | offer_navigation | launch_domain | unknown`
  - `target_domain_key`: `site_profile | site_config | header_nav | pages | media | footer | null`
  - `target_route`: string | null
  - `entry_card_key`: string | null
  - `answer`: string | null
  - `offer_navigation`: boolean
  - `action_label`: string | null
- Frontend shell behavior:
  - if `mode === 'launch_domain'`: perform the transition immediately or render a single “Start Step 01” action that is known to be launch-capable
  - initialize workflow with `domain=site_profile`, `step='collecting'`, `activeCardKey='site_type'`
  - render the Site Profile entry from the Site Profile controller/card layer, not from Admin Home

That is the clean future-domain pattern too: Admin Home launches; target domain speaks for itself.

## Proposed Target Flow

Target UX:

1. Admin Home explains steps.
2. Admin says “okay lets start”.
3. Admin Home decision resolves to `launch_domain` with `target_domain_key='site_profile'` and `entry_card_key='site_type'`.
4. Frontend transitions to `/admin/site-profile`.
5. Frontend initializes Site Profile workflow with `activeCardKey='site_type'`.
6. First visible assistant message is the Site Type entry prompt, not another generic Admin Home-style explanation.

For Step 01 specifically, the first experience should be:
- a brief domain intro if needed, but subordinate to the card flow
- the first real card prompt immediately
- no extra “start again” button inside Step 01

Best practical shape:
- Page title/header can still say “Step 01: Site Profile”.
- Assistant message should be the Site Type card’s `entryMessage` from `frontend/src/features/orion/core/workflow/siteProfile/cards/siteType/definition.ts:26-36`.
- Then the admin can answer directly.

What should not happen:
- Admin Home answering “to start, go to Site Profile” repeatedly.
- Landing on `/admin/site-profile` and getting only a generic step overview with no card-selected guided entry.

## File-by-File Recommendations

1. `frontend/src/features/orion/core/workflow/adminHome/types.ts`
   - Change first.
   - Replace legacy `offer_route` naming with backend-aligned `offer_navigation`.
   - Replace mode `offer_route` with `offer_navigation` or, better, introduce `launch_domain` if you want the stronger contract now.
   - This file is structurally wrong today.

2. `frontend/src/features/orion/admin/assistant/assistantController.ts`
   - Change second.
   - In Admin Home submit handling (`:230-246`), stop treating launcher results as only “answer + optional link”.
   - Add explicit handling for launch/route decisions.
   - At minimum, fix the condition from `decision.offer_route` to the correct backend field.
   - Better: route based on decision mode and target domain, not only presence of a URL.
   - Also replace the bare `start_step_01` redirect (`:132-136`) with a shared launch helper that initializes the target domain state.

3. `frontend/src/features/orion/core/workflow/state.ts`
   - Add domain-specific workflow initializers.
   - `createWorkflowForDomain('site_profile')` should probably seed `activeCardKey: 'site_type'`.
   - `createWorkflowForDomain('site_config')` should probably seed `activeCardKey: 'branding'` to match the clearer Site Config flow.
   - This file is structurally underpowered, not fully wrong.

4. `frontend/src/features/orion/admin/assistant/messages.ts`
   - Stop using only the broad page prompt as the first non-admin-home message.
   - Let domain launch seed a domain/card entry message.
   - Keep Admin Home seed ownership here, but move Step 01 entry ownership out.
   - This file still carries old transitional assumptions.

5. `frontend/src/features/orion/admin/assistant/domainRegistry.ts`
   - Keep mostly as-is.
   - It is structurally close to correct because it already centralizes domain-controller delegation.
   - It becomes the right place to call a shared domain launch helper if you keep launch logic on the frontend shell.

6. `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
   - Add an explicit “entry message for current/initial card” helper.
   - Let it expose the correct first prompt for `site_type`.
   - This file is structurally correct as the Site Profile orchestrator, but incomplete as an entry-flow owner.

7. `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
   - Expand to register the missing `starter_pages` and `media` cards, or at minimum stop pretending the page is multi-card if only one card is implemented.
   - Right now it is carrying transitional assumptions.

8. `frontend/src/features/orion/admin/assistant/pageContext.ts`
   - Keep the page-level Step 01 intro text for headers/seed fallback only.
   - Do not rely on it as the real launched-flow first prompt.
   - Structurally acceptable, but should no longer be the true launch experience owner.

9. `backend/app/services/orion/admin_home/decide.py`
   - Keep the deterministic start-intent shortcut.
   - Upgrade the return shape from generic navigation to explicit launch semantics.
   - This file is structurally right in intent, but under-specified in contract.

10. `backend/app/schemas/orion/admin_home.py`
   - Update together with `decide.py`.
   - Add `target_domain_key` and `entry_card_key` at minimum.
   - Consider a new launcher mode (`launch_domain` or `start_step`) rather than overloading `route`.

11. `backend/app/services/orion/admin_home/domain_context.py`
   - Keep mostly as-is.
   - Its behavioral framing is correct and should remain the reference for Admin Home.

12. `backend/app/services/orion/site_profile/page_context.py`
   - Keep as the reference for domain-owned guided entry.
   - The backend already understands Site Profile as a card-aware domain.

13. `backend/app/services/orion/site_profile/decide.py`
   - Keep structurally.
   - This is where Step 01 domain behavior belongs after launch.

14. `frontend/src/features/orion/admin/assistant/stepPromptContext.ts`
   - Optional cleanup after the main fix.
   - Once launch is card-owned, this file should only update visible shell labels, not imply first-prompt ownership.

## Ordered Fix Plan

1. Fix the broken Admin Home contract names first.
   - Align `frontend/src/features/orion/core/workflow/adminHome/types.ts` with backend `offer_navigation` naming.
   - Update `frontend/src/features/orion/admin/assistant/assistantController.ts` to use the aligned field.
   - This is the smallest safe fix for the “text says start but no handoff action appears” bug.

2. Add one explicit frontend launch helper.
   - Centralize Step launch behavior instead of using a bare `window.location.href` for `start_step_01`.
   - It should set/init the target workflow state and then navigate.

3. Seed target-domain workflow with an initial card.
   - In `frontend/src/features/orion/core/workflow/state.ts`, initialize:
     - `site_profile` -> `activeCardKey: 'site_type'`
     - `site_config` -> `activeCardKey: 'branding'`

4. Make Site Profile launch render the first real card prompt.
   - Use `siteTypeCard.entryMessage` as the initial assistant message after launch.
   - Stop relying on the generic page prompt as the actual first interactive experience.

5. Strengthen backend Admin Home decision shape.
   - Add `target_domain_key` and `entry_card_key` in `backend/app/schemas/orion/admin_home.py` and `backend/app/services/orion/admin_home/decide.py`.
   - Optionally add `launch_domain` mode once the frontend is ready.

6. Fill in or normalize Site Profile card structure.
   - Either implement frontend `starter_pages` and `media` cards, or explicitly reduce the frontend Step 01 contract to what is actually implemented.
   - Do this after the launcher bug is fixed so the first regression surface stays small.

7. Standardize the cross-domain launcher contract for future domains.
   - Admin Home decides target domain.
   - Frontend performs the launch.
   - Target domain emits first real prompt.

## Direct Answers

1. Current handoff behavior
- Why is Admin Home answering questions well?
  - Because backend Admin Home context selection and step/topic ownership are decent: `backend/app/services/orion/admin_home/context_select.py`, `domain_context.py`, and `decide.py` are all built around map-level explanation.
- Why is it failing to hand off into Step 01 cleanly?
  - Mainly because backend returns `offer_navigation` while frontend Admin Home checks `offer_route`.
  - Secondarily because even successful navigation still lands in a generic page intro instead of a true first-card entry.
- Is the problem mainly backend decisioning, frontend state transition, action wiring, or multiple layers?
  - Multiple layers, but the immediate bug is frontend action wiring / contract mismatch. The deeper UX weakness is frontend workflow initialization.

2. Start Step 01 action
- How is the `Start Step 01` action/button currently wired?
  - Seeded in `frontend/src/features/orion/admin/assistant/messages.ts:3-15`.
  - Clicked in `frontend/src/features/orion/admin/assistant/assistantController.ts:132-136`.
  - It just redirects to `/admin/site-profile`.
- What exactly should happen when it is clicked?
  - It should launch Step 01 as a domain transition: initialize Site Profile workflow state, set the first card, navigate, then show the first Site Profile prompt.
- Why is it not causing the correct guided Site Profile entry flow to appear?
  - Because the current click path only changes URL. It does not launch a card-aware Site Profile session. The next page seeds a generic page prompt instead.

3. Text-intent handoff
- For `okay lets start`, `lets go`, `lets start with site profile`, `okay what do I do`:
  - What does backend Admin Home `decide` return now?
    - For obvious start phrases, `backend/app/services/orion/admin_home/decide.py:282-287` returns a deterministic Step 01 route decision with `mode='route'`, `target_step_key='site_profile'`, `offer_navigation=True`, `route='/admin/site-profile'`, `action_label='Start Step 01'`.
    - For “okay what do I do”, it may return answer/explanation mode depending on model output and fallback logic.
  - What does frontend do with that return?
    - It appends assistant text, and only adds a route button if `decision.offer_route && decision.route` in `frontend/src/features/orion/admin/assistant/assistantController.ts:232-243`.
  - Where is the chain breaking?
    - At the exact field mismatch: backend sends `offer_navigation`; frontend checks `offer_route`.

4. Domain transition ownership
- Should Admin Home itself produce the first Step 01 prompt?
  - No.
- Or should frontend switch the workflow domain to `site_profile` and let `siteProfileStep` produce the first real prompt?
  - Yes. That is the clean ownership boundary.
- What is the clean ownership boundary?
  - Admin Home decides where to launch. Frontend performs the launch. Site Profile owns the first real Step 01 prompt.

5. Frontend workflow state
- Is frontend workflow state handling domain transition correctly?
  - Only partially. It switches by pathname correctly, but it does not initialize Site Profile as a launched guided flow.
- Is there a mismatch between Admin Home action handling, domain switching, card initialization, and prompt rendering?
  - Yes.
  - Action handling is button/link oriented.
  - Domain switching is pathname-based.
  - Card initialization is missing.
  - Prompt rendering is still page-seed based.

6. Backend Admin Home decision shape
- Is Admin Home `decide.py` returning enough structure to support a clean launch into Step 01?
  - Not really. It returns enough for a generic URL route, not enough for a robust launcher contract.
- If not, what exact fields are missing or misused?
  - Missing: `target_domain_key`, `entry_card_key`, explicit launch mode / transition kind.
  - Misused: generic `route` + `offer_navigation` are doing too much work.
- Should it be using clearer concepts like `redirect_domain`, `target_domain_key`, `offer_navigation`, launcher intent, start-step intent?
  - Yes. Especially `target_domain_key` and a dedicated launcher/start-step mode.

7. Prompt and entry-message shape
- What should the actual first Step 01 experience be after launch?
  - Show the Step 01 shell title, then immediately show the first Site Profile card prompt.
- Should it show a domain intro, the first card prompt, a Start button, or both?
  - Best version: brief domain framing in the page chrome, first card prompt in the assistant. No extra Start button.
- What currently causes the user to bounce back into generic explanation instead?
  - Admin Home free text often stays in answer mode because the route action is dropped by the contract mismatch, and Site Profile startup itself still uses a generic page prompt.

8. Similarity to future domains
- What Admin Home handoff pattern should all domains follow?
  - Admin Home answers high-level map questions, resolves intent, launches the owning domain, then gets out of the way.
- What exact frontend/backend handoff contract should become the standard?
  - Backend: `mode`, `target_domain_key`, `target_route`, optional `entry_card_key`, `offer_navigation`, `action_label`, `answer`.
  - Frontend: interpret launch vs answer, initialize workflow, then let the target domain render first prompt.

9. File-by-file recommendations
- Which files need changes first?
  - `frontend/src/features/orion/core/workflow/adminHome/types.ts`
  - `frontend/src/features/orion/admin/assistant/assistantController.ts`
  - `frontend/src/features/orion/core/workflow/state.ts`
- Which files are already structurally correct?
  - `backend/app/services/orion/admin_home/domain_context.py`
  - `backend/app/services/orion/site_profile/decide.py`
  - `backend/app/services/orion/site_profile/page_context.py`
  - `frontend/src/features/orion/admin/assistant/domainRegistry.ts`
- Which files are carrying old transitional assumptions?
  - `frontend/src/features/orion/admin/assistant/messages.ts`
  - `frontend/src/features/orion/core/workflow/adminHome/types.ts`
  - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
  - `frontend/src/features/orion/core/workflow/state.ts`

10. Migration order
- Smallest safe order:
  1. Fix Admin Home frontend/backend field-name mismatch.
  2. Add a shared frontend launch helper for Step transitions.
  3. Seed launched workflows with initial card keys.
  4. Make Site Profile launch render its first card prompt.
  5. Strengthen backend Admin Home decision shape.
  6. Normalize/complete Site Profile multi-card frontend structure.
