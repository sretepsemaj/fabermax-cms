# Orion Domain Translation Workflow

Use this checklist when cleaning up translations for an Orion assistant domain.

The goal is to make each domain work in another admin language without scattering copy across unrelated namespaces. Site Profile is the current reference implementation.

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
```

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

### Layout namespace loading

The floating Orion assistant gets labels from:

```text
frontend/src/layouts/BaseLayout.astro
```

Make sure the domain namespace is loaded for admin pages.

Current Site Profile example:

```ts
const adminContext = await loadAdminContext(Astro, [
  'admin/orion/assistant',
  'admin/orion/site_profile',
  'admin/site_profile/starter_setup',
]);
```

When adding another domain namespace, add it here unless the layout is refactored to load namespaces by route.

If the assistant may display or derive labels from a non-Orion admin namespace, load that supporting namespace here too.

Example:

- Site Profile Orion copy comes from `admin/orion/site_profile`.
- Site Profile setup type/page labels and action notices come from `admin/site_profile/starter_setup`.

## Suggested Key Groups

For each domain, prefer grouped keys like this:

```text
admin.orion.{domain}.step
admin.orion.{domain}.title
admin.orion.{domain}.goal
admin.orion.{domain}.prompt

admin.orion.{domain}.card.{card_key}.entry
admin.orion.{domain}.card.{card_key}.success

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

Only add keys that are actively used. Do not create a huge catalog ahead of the implementation.

## Domain Versus Admin Page Copy

Do not mix Orion assistant copy with admin page copy.

Admin page UI copy belongs under page namespaces such as:

```text
backend/app/i18n/{locale}/admin/index/site_profile.json
backend/app/i18n/{locale}/admin/site/branding.json
backend/app/i18n/{locale}/admin/site_profile/starter_setup.json
backend/app/i18n/{locale}/admin/index/actions.json
```

Orion assistant/domain flow copy belongs under:

```text
backend/app/i18n/{locale}/admin/orion/{domain}.json
```

Example distinction:

- The page heading `Website-Profil einrichten` belongs to `admin/index/site_profile.json`.
- The assistant card message `Sag mir, für welches Unternehmen...` belongs to `admin/orion/site_profile.json`.
- The Site Profile save notice belongs to `admin/site_profile/starter_setup.json`.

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

3. Smoke test page/domain support namespaces when the page has translated dropdown labels, starter previews, save notices, or redirect messages.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend python3 - <<'PY'
from app.services.i18n.loader import load_i18n_messages
messages = load_i18n_messages(locale='de', fallback_locale='en', namespaces=['admin/site_profile/starter_setup'])
assert messages['admin.site_profile.starter_setup.actions.saved']
assert messages['admin.site_profile.starter_setup.types.service_portfolio.label']
print('domain support i18n smoke passed')
PY
```

4. Compare page `t(...)` keys against the JSON namespaces loaded by that page. If a key is missing, the fallback may quietly leak English in another language.

5. Run the frontend build.

```bash
cd frontend
npm run build
```

6. Manual browser check in the admin UI.

Check at least:

- assistant launcher/title/input labels
- domain starter message
- card review title/description
- card success message
- save/confirmed guidance
- transfer card message and button
- admin page card labels and helper text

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

Use this as the pattern for Site Config next.
