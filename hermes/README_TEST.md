# Hermes Human-Test Environment

Hermes should test the site through the UI when the goal is to judge whether a
normal admin can understand and complete a flow.

From the repo root:

```bash
make hermes-human-test
```

Then open:

```text
http://localhost:4080
```

Admin login defaults to:

```text
admin / test-password
```

This starts the real frontend, backend, and Caddy proxy in Docker. Backend
runtime data lives in the `hermes_backend_data` Docker volume, separate from
local, VPS-dev, and production data.

The start script loads `.env.vps-dev` and `.env.keys` when present. If
`OPENAI_API_KEY` is available and `ORION_MODEL_ENABLED` was not explicitly set
for the command, the Hermes lane enables Orion's model bridge automatically.

Useful overrides:

```bash
HERMES_HTTP_PORT=4081 make hermes-human-test
ADMIN_PASSWORD='something-local' make hermes-human-test
ORION_MODEL_ENABLED=true OPENAI_API_KEY='...' make hermes-human-test
```

If Hermes is opening the site through a VPS hostname instead of localhost, pass
that host through the frontend and backend allow lists:

```bash
HERMES_PUBLIC_SITE_URL=http://example.com:4080 \
ASTRO_ALLOWED_HOSTS=example.com \
HERMES_CORS_ORIGINS=http://example.com:4080 \
make hermes-human-test
```

For the current Hermes VPS hosts entry, use:

```bash
HERMES_PUBLIC_SITE_URL=http://hermes.vps:4080 \
ASTRO_ALLOWED_HOSTS=hermes.vps \
HERMES_CORS_ORIGINS=http://hermes.vps:4080 \
make hermes-human-test
```

Use this lane for human UI passes: log in, follow visible affordances, type
natural language into Orion, save through the UI, refresh, and confirm the site
reflects what a non-technical admin thinks they just did.
