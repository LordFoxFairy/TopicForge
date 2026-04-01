UV ?= uv

.PHONY: help bootstrap feature plan lint format test test-one check

help:
	@printf "Available targets:\n"
	@printf "  make bootstrap\n"
	@printf "  make feature DESC=\"Add a useful capability\"\n"
	@printf "  make plan\n"
	@printf "  make lint\n"
	@printf "  make format\n"
	@printf "  make test\n"
	@printf "  make test-one TEST=tests/unit/test_smoke.py\n"
	@printf "  make check\n"

bootstrap:
	$(UV) sync --group dev

feature:
	@test -n "$(DESC)" || (echo 'Usage: make feature DESC="Add a useful capability"' >&2; exit 1)
	@.specify/scripts/bash/create-new-feature.sh --json "$(DESC)"

plan:
	@.specify/scripts/bash/setup-plan.sh --json

lint:
	$(UV) run ruff check .

format:
	$(UV) run ruff format .

test:
	$(UV) run pytest

test-one:
	@test -n "$(TEST)" || (echo 'Usage: make test-one TEST=tests/unit/test_smoke.py' >&2; exit 1)
	$(UV) run pytest $(TEST)

check: lint test
