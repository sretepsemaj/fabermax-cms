.PHONY: main backend test-main test-backend

main backend:
	sh scripts/dev-backend-local.sh

test-main test-backend:
	sh scripts/dev-backend-test.sh
