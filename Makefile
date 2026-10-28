.PHONY: setup main seed seed-admin stop backend frontend test test-postgres migration orion-log screenshots screenshots-setup

setup:
	sh scripts/setup-venv-local.sh

seed seed-admin: setup
	. ./scripts/load-local-env.sh; \
	DATA_DIR="$${DATA_DIR:-$$(pwd)/backend/data/dev}"; \
	DB_PATH="$${DB_PATH:-$$DATA_DIR/app.db}"; \
	DATABASE_URL="$${DATABASE_URL:-sqlite:///$$DB_PATH}"; \
	export DATA_DIR DB_PATH DATABASE_URL; \
	ADMIN_USERNAME="$${ADMIN_USERNAME:-admin}" \
	ADMIN_PASSWORD="$${ADMIN_PASSWORD:-password}" \
	PYTHONPATH=backend \
	.venv/bin/python backend/app/utils/scripts/create_admin_user.py

main: setup seed
	SKIP_SEED=true bash scripts/dev-venv-local.sh

stop:
	-pkill -f "$$(pwd)/.venv/bin/python.*uvicorn app.main:app" 2>/dev/null || true
	-pkill -f "\.venv/bin/uvicorn app.main:app --host" 2>/dev/null || true
	-pkill -f "$$(pwd)/frontend/node_modules/.bin/astro dev" 2>/dev/null || true

backend: setup
	sh scripts/dev-backend-local.sh

frontend: setup
	bash scripts/dev-frontend-local.sh

test:
	cd backend && ../.venv/bin/python -m pytest

# The same suite on Postgres. The database is emptied and rebuilt, so it must
# be a throwaway one whose name ends in _test (default: fabermax_cms_test over
# the local socket).
test-postgres:
	cd backend && CMS_TEST_DATABASE_URL="$${CMS_TEST_DATABASE_URL:-postgresql+psycopg:///fabermax_cms_test}" \
		../.venv/bin/python -m pytest

# Generate a migration from model changes, compared against a throwaway
# database at the latest revision; real data is never used.
migration:
	@test -n "$(m)" || { echo 'usage: make migration m="describe the change"'; exit 1; }
	@tmp=$$(mktemp -d) && trap 'rm -rf "$$tmp"' EXIT && cd backend && \
		DATA_DIR="$$tmp" DATABASE_URL="sqlite:///$$tmp/migration.db" ../.venv/bin/alembic upgrade head && \
		DATA_DIR="$$tmp" DATABASE_URL="sqlite:///$$tmp/migration.db" ../.venv/bin/alembic revision --autogenerate -m "$(m)"

# Orion's runtime log, pretty-printed. Pick the entries with:
#   site=<site id>                 default 1
#   domain=site_profile|site_config
#   step=decide|proposal
#   layer=service|endpoint|payload
#   last=<how many>                default 1
#   day=YYYY-MM-DD                 default today
# For example: make orion-log step=proposal layer=payload last=5
site ?= 1
domain ?= site_profile
step ?= decide
layer ?= service
last ?= 1
day ?= $(shell date +%F)

orion-log:
	python3 backend/app/utils/scripts/view_orion_log.py logs/runtime/orion/sites/$(site)/$(domain)/setup/$(step)/$(layer)/$(day).jsonl --last $(last)

# Pictures of a site's pages as visitors see them, at phone and desktop width,
# into backend/data/screenshots/<site>/ (never committed). Development only.
#   make screenshots site=joyce-check [label=before] [pieces=2]
screenshots:
	@test -n "$(site)" || { echo 'usage: make screenshots site=<slug> [label=before] [pieces=2]'; exit 1; }
	.venv/bin/python backend/app/utils/scripts/screenshot_site.py --site $(site) $(if $(label),--label $(label)) $(if $(pieces),--pieces $(pieces))

# Playwright's small headless browser, once per machine (about 270 MB, outside the repository).
screenshots-setup:
	.venv/bin/python -m playwright install --only-shell chromium
