.PHONY: main backend test-main test-backend hermes-human-test hermes-human-test-down

main backend:
	sh scripts/dev-backend-local.sh

test-main test-backend:
	sh scripts/dev-backend-test.sh

hermes-human-test:
	sh scripts/dev-hermes-human-test.sh

hermes-human-test-down:
	docker compose -f docker-compose.hermes.yml down
