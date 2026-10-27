.PHONY: setup main seed seed-admin stop backend frontend test test-postgres migration test-main test-backend hermes-human-test hermes-human-test-down \
	orion-log-help \
	orion-decide-endpoint orion-decide-service orion-decide-payload \
	orion-decide-endpoint-5 orion-decide-service-5 orion-decide-payload-5 \
	orion-proposal-endpoint orion-proposal-service orion-proposal-payload \
	orion-proposal-endpoint-5 orion-proposal-service-5 orion-proposal-payload-5 \
	orion-site-config-decide-endpoint orion-site-config-decide-service orion-site-config-decide-payload \
	orion-site-config-decide-endpoint-5 orion-site-config-decide-service-5 orion-site-config-decide-payload-5 \
	orion-site-config-proposal-endpoint orion-site-config-proposal-service orion-site-config-proposal-payload \
	orion-site-config-proposal-endpoint-5 orion-site-config-proposal-service-5 orion-site-config-proposal-payload-5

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

test-main test-backend:
	sh scripts/dev-backend-test.sh

hermes-human-test:
	sh scripts/dev-hermes-human-test.sh

hermes-human-test-down:
	docker compose -f docker-compose.hermes.yml down

# Orion logs are kept per site; pick one with ORION_SITE=<site id> (default 1).
ORION_SITE ?= 1
ORION_LOGS = logs/runtime/orion/sites/$(ORION_SITE)

orion-log-help:
	@echo "Orion log shortcuts, for site $(ORION_SITE) (another: make <target> ORION_SITE=2):"
	@echo "  make orion-decide-endpoint"
	@echo "  make orion-decide-service"
	@echo "  make orion-decide-payload"
	@echo "  make orion-decide-endpoint-5"
	@echo "  make orion-decide-service-5"
	@echo "  make orion-decide-payload-5"
	@echo "  make orion-proposal-endpoint"
	@echo "  make orion-proposal-service"
	@echo "  make orion-proposal-payload"
	@echo "  make orion-proposal-endpoint-5"
	@echo "  make orion-proposal-service-5"
	@echo "  make orion-proposal-payload-5"
	@echo "  make orion-site-config-decide-endpoint"
	@echo "  make orion-site-config-decide-service"
	@echo "  make orion-site-config-decide-payload"
	@echo "  make orion-site-config-decide-endpoint-5"
	@echo "  make orion-site-config-decide-service-5"
	@echo "  make orion-site-config-decide-payload-5"
	@echo "  make orion-site-config-proposal-endpoint"
	@echo "  make orion-site-config-proposal-service"
	@echo "  make orion-site-config-proposal-payload"
	@echo "  make orion-site-config-proposal-endpoint-5"
	@echo "  make orion-site-config-proposal-service-5"
	@echo "  make orion-site-config-proposal-payload-5"

orion-decide-endpoint:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/endpoint/$$(date +%F).jsonl --last 1

orion-decide-service:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/service/$$(date +%F).jsonl --last 1

orion-decide-payload:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/payload/$$(date +%F).jsonl --last 1

orion-decide-endpoint-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/endpoint/$$(date +%F).jsonl --last 5

orion-decide-service-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/service/$$(date +%F).jsonl --last 5

orion-decide-payload-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/decide/payload/$$(date +%F).jsonl --last 5



orion-proposal-endpoint:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/endpoint/$$(date +%F).jsonl --last 1

orion-proposal-service:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/service/$$(date +%F).jsonl --last 1

orion-proposal-payload:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/payload/$$(date +%F).jsonl --last 1

orion-proposal-endpoint-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/endpoint/$$(date +%F).jsonl --last 5

orion-proposal-service-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/service/$$(date +%F).jsonl --last 5

orion-proposal-payload-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_profile/setup/proposal/payload/$$(date +%F).jsonl --last 5


orion-site-config-decide-endpoint:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/endpoint/$$(date +%F).jsonl --last 1

orion-site-config-decide-service:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/service/$$(date +%F).jsonl --last 1

orion-site-config-decide-payload:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/payload/$$(date +%F).jsonl --last 1

orion-site-config-decide-endpoint-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/endpoint/$$(date +%F).jsonl --last 5

orion-site-config-decide-service-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/service/$$(date +%F).jsonl --last 5

orion-site-config-decide-payload-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/decide/payload/$$(date +%F).jsonl --last 5

orion-site-config-proposal-endpoint:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/endpoint/$$(date +%F).jsonl --last 1

orion-site-config-proposal-service:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/service/$$(date +%F).jsonl --last 1

orion-site-config-proposal-payload:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/payload/$$(date +%F).jsonl --last 1

orion-site-config-proposal-endpoint-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/endpoint/$$(date +%F).jsonl --last 5

orion-site-config-proposal-service-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/service/$$(date +%F).jsonl --last 5

orion-site-config-proposal-payload-5:
	python3 backend/app/utils/scripts/view_orion_log.py $(ORION_LOGS)/site_config/setup/proposal/payload/$$(date +%F).jsonl --last 5
