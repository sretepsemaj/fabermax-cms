---
kind: reference
domain: none
status: current
---

# Orion Domain Translation Workflow

Use this checklist when cleaning up translations for an Orion assistant domain.

The goal is to make each domain work in another admin language without scattering copy across unrelated namespaces. Site Profile and Admin Home are the current reference implementations.

## Ownership Rule

Keep generic assistant shell copy in the shared assistant namespace.

Use:

```text
backend/app/i18n/{locale}/admin/orion/assistant.json
```

for copy that belongs to the assistant UI everywhere:

- launcher label
- assistant title
- input label
- placeholder
- clear / continue / go back
- collapse / expand / close labels
- truly generic edit or error copy

Keep domain-specific Orion flow copy in a domain namespace.

Use:

```text
backend/app/i18n/{locale}/admin/orion/{domain}.json
```

Examples:

```text
backend/app/i18n/en/admin/orion/site_profile.json
backend/app/i18n/de/admin/orion/site_profile.json
backend/app/i18n/en/admin/orion/site_config.json
backend/app/i18n/de/admin/orion/site_config.json
```

Domain-specific copy includes:

- domain step title and goal if it is only used by that domain
- domain starter/bootstrap prompt
- card entry messages
- card success messages
- card reminder messages that tell the admin to review/apply in the page UI
- card edit prompts
- card return prompts after switching back to a card
- card switch/route-offer button labels
- review card titles and descriptions
- save/confirmed/review guidance
- transfer/handoff messages to the next setup step
- transfer/handoff button labels
- domain proposal labels
- domain error text that names the domain

## Source Of Truth Pattern

A completed domain owns the transfer message to the next domain.

Examples:

- Site Profile owns the message/button that sends the admin to Site Config.
- Site Config owns the message/button that sends the admin to Header Nav.
- Header Nav should own the message/button that sends the admin to the next step.

Preferred key shape:

```text
admin.orion.{domain}.transfer.{next_domain}.message
admin.orion.{domain}.transfer.{next_domain}.label
```

Example:

```text
admin.orion.site_profile.transfer.site_config.message
admin.orion.site_profile.transfer.site_config.label
```

Admin page action/notice copy should live with the page or domain that owns the form action.

Use per-page or per-domain action files instead of growing one global action file forever.

Examples:

```text
backend/app/i18n/{locale}/admin/index/actions.json
backend/app/i18n/{locale}/admin/auth.json
backend/app/i18n/{locale}/admin/site_profile/starter_setup.json
backend/app/i18n/{locale}/admin/{domain}/actions.json
```

Good ownership examples:

- Admin Home language save notices belong to `admin/index/actions.json`.
- Auth login failure belongs to `admin/auth.json`.
- Site Profile starter setup save notices belong to `admin/site_profile/starter_setup.json`.
- Site Config save notices should eventually belong to a Site Config action namespace.
- Pages create/update/delete notices should eventually belong to a Pages action namespace.

The old shared file can shrink over time:

```text
backend/app/i18n/{locale}/admin/actions.json
```

Do not move every key at once. Move one action group when touching that domain, update the redirect key, update namespace loading, then remove the old key.

Route button labels on a hub page should also live with that hub page.

For Admin Home dashboard cards and Admin Home Orion route-offer buttons, use:

```text
backend/app/i18n/{locale}/admin/index/actions.json
```

Example route label keys:

```text
admin.index.actions.route.site_profile
admin.index.actions.route.site_config
admin.index.actions.route.header_nav
admin.index.actions.route.pages
admin.index.actions.route.media
admin.index.actions.route.footer
```

This avoids trusting backend/model-provided English labels such as `Start Step 01` or `Edit Header Navigation` when the UI is in another language.

## Files To Inspect For Each Domain

Replace `{domain}` with the domain folder name, such as `siteProfile` or `siteConfig`.

### Backend i18n files

Check existing shared assistant keys:

```text
backend/app/i18n/en/admin/orion/assistant.json
backend/app/i18n/de/admin/orion/assistant.json
```

Create or update domain files:

```text
backend/app/i18n/en/admin/orion/{domain_snake}.json
backend/app/i18n/de/admin/orion/{domain_snake}.json
```

Use snake case for the backend namespace filename:

```text
site_profile.json
site_config.json
header_nav.json
```

Check page/domain-owned admin UI and action namespaces too. These are not Orion chat copy, but Orion cards/pages often depend on them for buttons, saved notices, setup dropdown labels, and starter previews.

Examples:

```text
backend/app/i18n/{locale}/admin/index/actions.json
backend/app/i18n/{locale}/admin/index/site_profile.json
backend/app/i18n/{locale}/admin/site_profile/starter_setup.json
backend/app/i18n/{locale}/admin/auth.json
backend/app/i18n/{locale}/admin/{domain}/actions.json
```

Use these for POST/redirect notice messages and route button labels that belong to that page/domain.

Do not keep adding domain-specific save notices to the old global action namespace forever:

```text
backend/app/i18n/{locale}/admin/actions.json
```

Move action keys into the page/domain namespace when touching that domain.

### Assistant label builders

Shared assistant shell labels live here:

```text
frontend/src/features/orion/admin/assistant/shared/context/labels.ts
```

Domain labels live here:

```text
frontend/src/features/orion/admin/assistant/{domain}/context/labels.ts
```

The aggregate label payload is composed here:

```text
frontend/src/features/orion/admin/assistant/shared/context/assistantLabels.ts
```

Make sure new domain labels are included through the domain label builder already imported by `assistantLabels.ts`.

### Page context and bootstrap messages

Check page context:

```text
frontend/src/features/orion/admin/assistant/{domain}/context/pageContext.ts
```

Check initial/bootstrap messages:

```text
frontend/src/features/orion/admin/assistant/{domain}/messages/bootstrap.ts
```

The floating assistant uses page context through:

```text
frontend/src/features/orion/admin/assistant/shared/context/pageContext.ts
frontend/src/features/orion/admin/assistant/state/messages.ts
```

If a starter card or initial instruction is still English, inspect these files first.

### Workflow labels and review cards

Core workflow labels live here:

```text
frontend/src/features/orion/core/workflow/{domain}/labels.ts
```

Review card copy often lives here:

```text
frontend/src/features/orion/core/workflow/{domain}/review.ts
frontend/src/features/orion/core/workflow/{domain}/messages.ts
```

Card-specific review copy may live here:

```text
frontend/src/features/orion/core/workflow/{domain}/cards/**/review.ts
```

Card entry/success messages may live here:

```text
frontend/src/features/orion/core/workflow/{domain}/cards/**/definition.ts
```

If those card definitions are plain constants, either:

- thread translated labels into the place that emits the message, or
- create a small helper that returns the translated message for that card.

Do not leave active user-facing card copy trapped only in static English constants.

### Domain controllers and completion handlers

Check for hardcoded messages in:

```text
frontend/src/features/orion/admin/assistant/{domain}/controller/index.ts
frontend/src/features/orion/admin/assistant/{domain}/controller/completion.ts
frontend/src/features/orion/admin/assistant/{domain}/workflow/index.ts
frontend/src/features/orion/admin/assistant/{domain}/submit/index.ts
frontend/src/features/orion/admin/assistant/{domain}/actions/index.ts
```

Common hardcoded copy to move:

- already loaded / already saved message
- use SAVE SETTINGS guidance
- transfer to next step message
- route button label
- card entry after switching card
- card success after apply/confirm
- card reminder after an assistant-side confirm/save attempt
- card edit prompt after `Change something`
- card return prompt after switching cards
- model route-offer/switch button labels

### Layout namespace loading

The floating Orion assistant gets labels from:

```text
frontend/src/layouts/BaseLayout.astro
```

Make sure the domain namespace is loaded for admin pages.

Current Site Profile/Admin Home example:

```ts
const adminContext = await loadAdminContext(Astro, [
  'admin/index/actions',
  'admin/orion/assistant',
  'admin/orion/admin_home',
  'admin/orion/site_profile',
  'admin/site_profile/starter_setup',
]);
```

When adding another domain namespace, add it here unless the layout is refactored to load namespaces by route.

If Orion route buttons use page-owned action labels, load that page action namespace here too. For example, Admin Home route labels use `admin/index/actions`.

If the assistant may display or derive labels from a non-Orion admin namespace, load that supporting namespace here too.

Example:

- Site Profile Orion copy comes from `admin/orion/site_profile`.
- Site Profile setup type/page labels and action notices come from `admin/site_profile/starter_setup`.

### Admin Page Namespace Loading

Each Astro admin page declares the page namespaces it needs through:

```text
frontend/src/lib/admin/context.ts
```

Typical page usage:

```ts
const { messages, t, tf } = await loadAdminContext(Astro, [
  'admin/index/header',
  'admin/index/actions',
  'admin/orion/assistant',
  'admin/orion/admin_home',
]);
```

When moving an action key into a page/domain namespace, make sure the page that resolves the redirect notice loads that namespace.

Examples:

- `/admin/action/language/save` redirects to `/admin?message_key=admin.index.actions.language.saved`.
- `/admin/index.astro` must load `admin/index/actions`.
- `/admin/action/site-profile/save` redirects to `/admin/site-profile?message_key=admin.site_profile.starter_setup.actions.saved`.
- `/admin/site-profile.astro` must load `admin/site_profile/starter_setup`.

Auth example:

- `/admin/action/auth/login` redirects to `/admin/auth?error_key=admin.auth.failed`.
- `/admin/auth.astro` must load `admin/auth`.
- It does not need to load `admin/actions` if no remaining notice key comes from there.

### Redirect Notice Keys

POST routes usually return notice keys through:

```text
frontend/src/lib/admin/actionMessages.ts
```

Look for:

```ts
redirectWithMessageKey(path, key)
redirectWithErrorKey(path, key)
```

When migrating language keys:

1. Add the new key to the domain/page namespace.
2. Update the POST route to use the new key.
3. Ensure the destination page loads the namespace.
4. Search for the old key.
5. Remove the old key from the shared namespace only after no references remain.

## Suggested Key Groups

For each domain, prefer grouped keys like this:

```text
admin.orion.{domain}.step
admin.orion.{domain}.title
admin.orion.{domain}.goal
admin.orion.{domain}.prompt

admin.orion.{domain}.card.{card_key}.entry
admin.orion.{domain}.card.{card_key}.success
admin.orion.{domain}.card.{card_key}.reminder
admin.orion.{domain}.card.{card_key}.edit_prompt
admin.orion.{domain}.card.{card_key}.return_prompt
admin.orion.{domain}.card.{card_key}.switch_label

admin.orion.{domain}.preview.{card_key}.title
admin.orion.{domain}.preview.{card_key}.description
admin.orion.{domain}.preview.proposal_title
admin.orion.{domain}.preview.proposal_description

admin.orion.{domain}.confirmed_review
admin.orion.{domain}.ready_review
admin.orion.{domain}.save_settings_hint

admin.orion.{domain}.transfer.{next_domain}.message
admin.orion.{domain}.transfer.{next_domain}.label
```

For page/domain action files, prefer grouped keys like this:

```text
admin.{page_or_domain}.actions.{thing}.saved
admin.{page_or_domain}.actions.{thing}.save_failed
admin.{page_or_domain}.actions.route.{target_domain}
admin.{page_or_domain}.actions.create.failed
admin.{page_or_domain}.actions.update.saved
admin.{page_or_domain}.actions.delete.failed
```

Examples:

```text
admin.index.actions.language.saved
admin.index.actions.language.save_failed
admin.index.actions.route.site_profile
admin.site_profile.starter_setup.actions.saved
admin.site_profile.starter_setup.actions.save_failed
admin.auth.failed
```

Only add keys that are actively used. Do not create a huge catalog ahead of the implementation.

## Domain Versus Admin Page Copy

Do not mix Orion assistant copy with admin page copy.

Admin page UI copy belongs under page namespaces such as:

```text
backend/app/i18n/{locale}/admin/index/site_profile.json
backend/app/i18n/{locale}/admin/site_config/branding.json
backend/app/i18n/{locale}/admin/site_profile/starter_setup.json
backend/app/i18n/{locale}/admin/index/actions.json
backend/app/i18n/{locale}/admin/{domain}/actions.json
```

Orion assistant/domain flow copy belongs under:

```text
backend/app/i18n/{locale}/admin/orion/{domain}.json
```

Example distinction:

- The page heading `Website-Profil einrichten` belongs to `admin/index/site_profile.json`.
- The assistant card message `Sag mir, für welches Unternehmen...` belongs to `admin/orion/site_profile.json`.
- The Site Profile save notice belongs to `admin/site_profile/starter_setup.json`.
- The Admin Home language save notice `Sprache gespeichert.` belongs to `admin/index/actions.json`.
- The auth login error `Anmeldung fehlgeschlagen.` belongs to `admin/auth.json`.
- The Admin Home route button `Schritt 01 starten` belongs to `admin/index/actions.json`.

Shared assistant shell copy belongs under:

```text
backend/app/i18n/{locale}/admin/orion/assistant.json
```

Example:

- `Orion Assistant`
- `Your answer`
- `Activate Orion`
- `Assistant is active`

## Validation Checklist

After wiring a domain translation pass:

1. Search for hardcoded English strings in the domain frontend files.

```bash
rg "English phrase here" frontend/src/features/orion
```

2. Smoke test the backend i18n namespace.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend python3 - <<'PY'
from app.services.i18n.loader import load_i18n_messages
messages = load_i18n_messages(locale='de', fallback_locale='en', namespaces=['admin/orion/site_profile'])
assert messages['admin.orion.site_profile.card.site_type.entry']
print('orion domain i18n smoke passed')
PY
```

3. Smoke test page/domain support namespaces when the page has translated dropdown labels, starter previews, save notices, route labels, or redirect messages.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend python3 - <<'PY'
from app.services.i18n.loader import load_i18n_messages
messages = load_i18n_messages(locale='de', fallback_locale='en', namespaces=['admin/site_profile/starter_setup'])
assert messages['admin.site_profile.starter_setup.actions.saved']
assert messages['admin.site_profile.starter_setup.types.service_portfolio.label']
print('domain support i18n smoke passed')
PY
```

4. Smoke test page/domain action namespaces if route or notice keys moved.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend python3 - <<'PY'
from app.services.i18n.loader import load_i18n_messages
messages = load_i18n_messages(locale='de', fallback_locale='en', namespaces=['admin/index/actions'])
assert messages['admin.index.actions.route.site_profile']
assert messages['admin.index.actions.language.saved']
print('admin page actions i18n smoke passed')
PY
```

5. Compare page `t(...)` keys against the JSON namespaces loaded by that page. If a key is missing, the fallback may quietly leak English in another language.

6. Search for old shared action keys after migrating them.

```bash
rg "admin\\.actions\\.(language|auth|site_profile)" frontend/src backend/app/i18n
```

7. Run the frontend build.

```bash
cd frontend
npm run build
```

8. Manual browser check in the admin UI.

Check at least:

- assistant launcher/title/input labels
- domain starter message
- card review title/description
- card success message
- save/confirmed guidance
- transfer card message and button
- admin page card labels and helper text
- POST/redirect success and error notices
- hub/dashboard route buttons
- Orion route-offer buttons
- auth/login errors if auth keys moved

## Site Profile Reference

Site Profile uses this split now:

```text
backend/app/i18n/{locale}/admin/orion/site_profile.json
backend/app/i18n/{locale}/admin/index/site_profile.json
backend/app/i18n/{locale}/admin/site_profile/starter_setup.json
frontend/src/features/orion/admin/assistant/siteProfile/context/labels.ts
frontend/src/features/orion/admin/assistant/siteProfile/messages/bootstrap.ts
frontend/src/features/orion/admin/assistant/siteProfile/controller/completion.ts
frontend/src/features/orion/core/workflow/siteProfile/labels.ts
frontend/src/features/orion/core/workflow/siteProfile/review.ts
frontend/src/features/orion/core/workflow/siteProfile/messages.ts
```

Important Site Profile examples:

```text
admin.orion.site_profile.card.site_type.entry
admin.orion.site_profile.card.site_type.success
admin.orion.site_profile.preview.site_type.title
admin.orion.site_profile.preview.site_type.description
admin.orion.site_profile.transfer.site_config.message
admin.orion.site_profile.transfer.site_config.label
admin.site_profile.starter_setup.actions.saved
admin.site_profile.starter_setup.actions.save_failed
admin.site_profile.starter_setup.types.service_portfolio.label
admin.site_profile.starter_setup.pages.about.slug
```

Use this as the pattern for domains with a compact setup flow.

## Site Config Reference

Site Config uses this split now:

```text
backend/app/i18n/{locale}/admin/orion/site_config.json
backend/app/i18n/{locale}/admin/site_config/*.json
frontend/src/features/orion/admin/assistant/siteConfig/context/labels.ts
frontend/src/features/orion/admin/assistant/siteConfig/messages/bootstrap.ts
frontend/src/features/orion/admin/assistant/siteConfig/controller/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/controller/completion.ts
frontend/src/features/orion/admin/assistant/siteConfig/workflow/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/actions/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/submit/index.ts
frontend/src/features/orion/core/workflow/siteConfig/labels.ts
frontend/src/features/orion/core/workflow/siteConfig/review.ts
frontend/src/features/orion/core/workflow/siteConfig/messages.ts
```

Important Site Config Orion examples:

```text
admin.orion.site_config.step
admin.orion.site_config.title
admin.orion.site_config.prompt
admin.orion.site_config.card.branding.entry
admin.orion.site_config.card.branding.success
admin.orion.site_config.card.branding.reminder
admin.orion.site_config.card.branding.edit_prompt
admin.orion.site_config.card.branding.return_prompt
admin.orion.site_config.card.branding.switch_label
admin.orion.site_config.preview.branding.title
admin.orion.site_config.preview.branding.description
admin.orion.site_config.confirmed.loaded
admin.orion.site_config.confirmed.already_loaded
admin.orion.site_config.apply_success
admin.orion.site_config.transfer.header_nav.label
```

Site Config has one extra trap worth remembering: the static card definitions still carry structural fallback strings in:

```text
frontend/src/features/orion/core/workflow/siteConfig/cards/**/definition.ts
```

Those constants are acceptable as inactive/fallback metadata only. Active assistant messages should be emitted through translated labels from `admin/orion/site_config.json`.

## Admin Home Reference

Admin Home now uses this split:

```text
backend/app/i18n/{locale}/admin/index/*.json
backend/app/i18n/{locale}/admin/index/actions.json
backend/app/i18n/{locale}/admin/orion/admin_home.json
backend/app/i18n/{locale}/admin/orion/assistant.json
```

Admin Home dashboard/page copy lives in:

```text
backend/app/i18n/{locale}/admin/index/header.json
backend/app/i18n/{locale}/admin/index/site_profile.json
backend/app/i18n/{locale}/admin/index/site.json
backend/app/i18n/{locale}/admin/index/navigation.json
backend/app/i18n/{locale}/admin/index/pages.json
backend/app/i18n/{locale}/admin/index/media.json
backend/app/i18n/{locale}/admin/index/footer.json
backend/app/i18n/{locale}/admin/index/launch.json
```

Admin Home action and route button copy lives in:

```text
backend/app/i18n/{locale}/admin/index/actions.json
```

Important Admin Home action examples:

```text
admin.index.actions.language.saved
admin.index.actions.language.save_failed
admin.index.actions.route.site_profile
admin.index.actions.route.site_config
admin.index.actions.route.header_nav
admin.index.actions.route.pages
admin.index.actions.route.media
admin.index.actions.route.footer
```

Admin Home Orion assistant copy lives in:

```text
backend/app/i18n/{locale}/admin/orion/admin_home.json
```

Important Admin Home Orion examples:

```text
admin.orion.admin_home.step
admin.orion.admin_home.title
admin.orion.admin_home.goal
admin.orion.admin_home.prompt
admin.orion.admin_home.start_step_01
admin.orion.admin_home.open_step
admin.orion.admin_home.fallback_answer
```

Shared Orion activation UI stays in:

```text
backend/app/i18n/{locale}/admin/orion/assistant.json
```

Examples:

```text
admin.orion.activation.label
admin.orion.activation.activate
admin.orion.activation.deactivate
admin.orion.activation.status_active
```

Auth page copy and auth action notices live in:

```text
backend/app/i18n/{locale}/admin/auth.json
```

Example:

```text
admin.auth.failed
```
