# Orion Site Profile Hermes Lane Final Assessment

## Final Verdict
The successful Hermes-lane run gives high confidence that the staged Orion `site_profile` contract is working end-to-end in a live runtime.

That confidence is not absolute, but it is strong enough to treat `site_profile` as the current runtime reference for staged collection domains.

The important distinction is this:
- the successful run validated the contract
- the earlier Hermes failure did not disprove the contract
- the earlier failure was a stale-volume environment problem, not a demonstrated product-flow defect

## What The Successful Run Proves
The successful run definitively validates these behaviors:

1. `GET /api/orion/v1/site-profile/context`
- returns the expected API envelope
- exposes staged summary/proposal structure
- is usable from the Hermes human-test lane, not just isolated backend tests

2. `POST /api/orion/v1/site-profile/decide`
- handles at least three real turn classes correctly:
  - content/update-like input
  - card-question input
  - save-like input
- returns a stable decision shape across those turns

3. `POST /api/orion/v1/site-profile/post-proposal`
- generates card-by-card staged summary/proposal output successfully
- carries the flow through all three cards in sequence
- preserves the key staged-domain rule: no backend persistence before final apply

4. `POST /api/orion/v1/site-profile/apply`
- persists the final proposal successfully
- completes in the live Hermes lane, not just in theory

5. Admin/public readback after apply
- admin readback reflects the applied proposal
- public readback reflects the applied proposal
- this materially strengthens confidence that apply is not a fake success response

6. Restore behavior after the test
- the test restores the original site profile successfully
- the flow test is not leaving Hermes permanently mutated after validation

In plain terms: the successful output proves the intended staged contract is real, executable, and internally coherent at runtime.

## What It Does Not Yet Prove
The successful run does not prove everything.

It does not yet prove:

1. broad conversational robustness
- only the tested turn shapes are validated
- it does not prove strong refinement behavior for messy add/remove/rename/keep-that-too edits across all cards

2. frontend UX correctness
- this is a runtime/API flow validation, not a full browser-behavior proof
- it does not prove the UI wording, transitions, review screens, or edit-from-final-review experience are polished

3. edge-case proposal quality
- it proves the system can generate and apply a coherent proposal
- it does not prove that all future businesses/site types will get equally strong starter pages or media vocabulary

4. failure-path quality
- it does not prove the system responds cleanly to malformed payloads, partial corruption, model weirdness, or unexpected persistence conflicts

5. long-term schema resilience in Hermes
- it proves the flow works on a clean runtime
- it does not prove the Hermes lane will stay healthy without operational hygiene around persisted volumes

So this is strong contract validation, not blanket proof that the entire product surface is done.

## Environment Failure Versus Product Failure
The stale Hermes volume issue should be described very plainly:

- it was an environment/runtime storage problem
- it was not a demonstrated Orion staged-flow defect
- the symptom was a missing database column from stale persisted backend data
- once the stale Docker volume was removed and Hermes rebuilt its DB, the exact same flow passed end-to-end

That means future engineers should not cite the earlier missing-column failure as evidence that `site_profile` was broken.
They should cite it as evidence that Hermes human-test uses persistent backend state and can produce false-negative failures when schema changes outrun the stored volume.

The right framing is:
- environment failure: stale persisted DB volume
- not contract failure: the staged endpoints themselves later passed
- not product conclusion: no basis to claim the flow was broken from that earlier error alone

## Confidence In Site Profile As A Reference Domain
From a runtime validation perspective, `site_profile` is now strong enough to be treated as the reference staged Orion domain.

Why:
- the full intended sequence passed in a live Hermes lane:
  - context
  - decide
  - post-proposal
  - apply
  - admin/public verification
  - restore
- the test explicitly validated the most important staged-domain invariant:
  - no persistence before final apply
- apply was verified through downstream reads, not just response status

My opinionated judgment:
- runtime confidence: high
- product polish confidence: moderate
- edge-case confidence: still limited

So yes, it is good enough to serve as the reference staged domain, but only in the narrow, correct sense:
- reference for contract shape and runtime flow
- not yet proof that every UX detail or update/refinement edge case is fully mature

## Minimal Operational Guidance
Future engineers using Hermes lane for similar validation should know only a few things:

1. Hermes human-test persists backend data in a Docker volume
- specifically `joycerobins_hermes_backend_data`
- not a repo-local `backend/data/test` folder

2. Missing-column or stale-schema errors should first be treated as environment problems
- especially after backend schema/model changes
- reset the persisted backend volume before calling the feature broken

3. A successful flow run here is meaningful
- because it exercises the live Hermes lane through Caddy/runtime boundaries
- not just direct unit-level or isolated local function calls

4. Do not overclaim from this one flow
- it proves the staged contract works
- it does not by itself prove all future domain-specific refinement behavior or frontend polish

## Direct Answers
1. Contract confidence
- High. The successful Hermes-lane run gives strong confidence that the staged `site_profile` contract is real and working end-to-end in runtime.

2. Proven behavior
- Context returns the expected staged contract.
- Decide handles tested content/question/save turns with stable shape.
- Post-proposal works across the staged sequence and does not persist early.
- Apply persists successfully.
- Admin/public readback reflects the applied profile.
- Restore behavior succeeds.

3. Not yet proven
- Rich conversational refinement quality.
- Full frontend UX correctness.
- Broad edge-case coverage.
- Failure-path polish.
- Long-term operational resilience without volume hygiene.

4. Environment caveat
- The earlier failure was caused by stale persisted Hermes backend volume state, not a demonstrated Orion flow defect. Future engineers should treat missing-column errors in Hermes as a likely stale-volume issue first.

5. Reference-quality judgment
- Yes. From a runtime validation perspective, `site_profile` is now strong enough to be treated as the reference staged Orion domain.

6. Minimal operational guidance
- Hermes uses a persistent backend Docker volume.
- Reset that volume when schema changes produce missing-column errors.
- Use successful Hermes-lane runs as meaningful runtime evidence.
- Do not confuse contract validation with complete UX maturity.