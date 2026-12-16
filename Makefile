PYTHONPATH := $(PWD)

.PHONY: help env setup dev dev-local check-docker check-ports down reset logs clean nuke lint lint-server lint-client lock lock-check outdated upgrade precommit test test-ci models api-schema api-client api-check
.DEFAULT_GOAL := help

SERVER_DIR := apps/server
NEXT_DIR   := apps/next

# Compose volumes that hold only installed dependencies (rebuilt by `make dev`),
# as opposed to the data volumes: postgres18_data, qdrant_storage, redis_data
# and drafts.
DEP_VOLUMES := server_venv next_node_modules

# Local build output and caches that `clean` and `nuke` delete. `find` skips
# .git and .claude: .claude/worktrees/ holds other checkouts of this repository,
# whose dependencies are not this one's to delete.
CLEAN_DIRS  := node_modules .venv __pycache__ .pytest_cache .ruff_cache .next htmlcov
define clean_files
	@find . \( -path ./.git -o -path ./.claude \) -prune -o -type d \
		\( -false $(foreach d,$(CLEAN_DIRS),-o -name $(d)) \) -prune -print -exec rm -rf {} +
	@rm -fv .coverage coverage.xml
endef

# The stack's Compose project name, read from Compose itself (the directory name
# unless COMPOSE_PROJECT_NAME is set): its volumes carry it as a label.
compose_project = docker compose config 2>/dev/null | sed -n 's/^name: //p' | head -n1

## Show this help message.
help:
	@echo ""
	@echo "  Usage: make <target>"
	@echo ""
	@awk '/^## /{if (!desc) desc=substr($$0,4); next} /^[a-zA-Z_-]+:/{split($$0,a,":"); if(desc) printf "  \033[36m%-14s\033[0m %s\n", a[1], desc; desc=""; next} {desc=""}' $(MAKEFILE_LIST)
	@echo ""

## Create .env from .env.example if it does not exist.
env:
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example")

## Install all dependencies: Python server (uv) and the Next.js client (bun),
## then install the git hook shims declared in prek.toml. Frozen, like CI: a
## lockfile out of sync with its manifest fails here (fix with `make lock`).
setup:
	uv venv --clear && uv sync --locked
	cd $(NEXT_DIR) && bun install --frozen-lockfile && bun run api:generate
	uv run prek install

## Start the full stack with Docker (FastAPI + Next.js), building images if needed.
## Runs in the foreground with `--watch`: container logs stream live with a
## per-service prefix, and images rebuild automatically when dependencies change
## (source is bind-mounted, so edits hot-reload without a rebuild).
## Ctrl-C stops the stack (use `make down` if it was detached elsewhere).
## Run `DEBUG_LOGS=1 make dev` to enable the in-browser dev log console
## (FastAPI + Next.js logs streamed over SSE; toggle it with Ctrl-` in the UI).
dev: env check-docker check-ports
	@set -a; [ -f .env ] && . ./.env 2>/dev/null; set +a; \
	n="$${NEXT_PORT:-3020}"; s="$${SERVER_PORT:-8020}"; \
	printf '\n  \033[1;36m▶ Building & starting the stack — Ctrl-C stops it\033[0m\n'; \
	printf '    (service URLs are shown below once every service is healthy)\n\n'; \
	( \
	  health() { docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{end}}' "$$1" 2>/dev/null; }; \
	  until [ "$$(health server-fastapi)" = "healthy" ] && [ "$$(health next)" = "healthy" ]; do \
	    sleep 2; \
	  done; \
	  printf '\n  \033[1;32m✓ Dataset Generator — dev services ready\033[0m\n'; \
	  printf '    Next.js    →  http://localhost:%s\n' "$$n"; \
	  printf '    FastAPI    →  http://localhost:%s\n' "$$s"; \
	  printf '    API docs   →  http://localhost:%s/docs\n\n' "$$s"; \
	) & \
	waiter=$$!; \
	trap 'kill $$waiter 2>/dev/null || true' EXIT; \
	COMPOSE_MENU=false docker compose up --build --watch

## Ensure the Docker daemon is reachable, starting Docker Desktop if needed.
check-docker:
	@if docker info >/dev/null 2>&1; then exit 0; fi; \
	printf '  \033[1;33m⚠ Docker daemon not running — starting Docker Desktop...\033[0m\n'; \
	open -a Docker >/dev/null 2>&1 || true; \
	i=0; while [ $$i -lt 60 ] && ! docker info >/dev/null 2>&1; do sleep 1; i=$$((i+1)); done; \
	if ! docker info >/dev/null 2>&1; then \
		printf '  \033[1;31m✗ Docker daemon is not reachable. Start Docker Desktop and retry.\033[0m\n'; \
		exit 1; \
	fi

## Free the stack's host ports (Next, API, Postgres, Qdrant, Redis) if a crashed run left them bound.
## Releases this project's own containers via `compose down`; for anything else it
## diagnoses and aborts (it never kills the Docker daemon to "free" a port).
check-ports:
	@set -a; [ -f .env ] && . ./.env 2>/dev/null; set +a; \
	docker compose down --remove-orphans >/dev/null 2>&1 || true; \
	for p in "$${NEXT_PORT:-3020}" "$${SERVER_PORT:-8020}" "$${POSTGRES_HOST_PORT:-5452}" \
		"$${QDRANT_HOST_PORT:-6353}" "$${REDIS_HOST_PORT:-6399}"; do \
		holder="$$(lsof -nP -iTCP:$$p -sTCP:LISTEN +c0 -F c 2>/dev/null | sed -n 's/^c//p' | head -n1)"; \
		[ -z "$$holder" ] && continue; \
		cname="$$(docker ps --filter "publish=$$p" --format '{{.Names}}' 2>/dev/null | head -n1)"; \
		if [ -n "$$cname" ]; then \
			printf '  \033[1;31m✗ port %s is published by container "%s".\033[0m\n' "$$p" "$$cname"; \
			printf '     Stop it:  docker stop %s   then re-run make dev\n' "$$cname"; \
		elif printf '%s' "$$holder" | grep -qiE 'docker|vpnkit'; then \
			printf '  \033[1;31m✗ port %s is held by the Docker engine (%s) but no container maps it (stale binding).\033[0m\n' "$$p" "$$holder"; \
			printf '     Restart Docker Desktop to clear it, then re-run make dev.\n'; \
		else \
			printf '  \033[1;31m✗ port %s is in use by "%s" — stop that process, then re-run make dev.\033[0m\n' "$$p" "$$holder"; \
		fi; \
		exit 1; \
	done

## Run the FastAPI server locally with hot-reload (no Docker), on the project's
## API port (SERVER_PORT, 8020): the one the front-end and the SSO callbacks expect.
dev-local: env
	cd apps && EMBEDDED_WORKER=true uv run uvicorn --host 127.0.0.1 --port $${SERVER_PORT:-8020} server.main:app --reload --reload-dir server

## Stop and remove all containers (no-op if the Docker daemon is not running).
down:
	@docker info >/dev/null 2>&1 && docker compose down || true

## Purge every volume (server venv, node_modules and the data) and rebuild.
## Use after a dependency change: `make dev` keeps the volumes, so a stale
## venv would otherwise mask the new lockfile (e.g. an old litellm lingering).
## `make clean` is the gentler fix: it drops the dependency volumes only.
## WARNING: -v also drops postgres18_data, qdrant_storage, redis_data and
## drafts — the application database (users, refresh tokens, quality rules) is
## destroyed and rebuilt from migrations on the next `make dev`.
reset: env check-docker
	docker compose down -v --remove-orphans
	docker compose build
	@printf '  \033[1;32m✓ Volumes purged and images rebuilt — run `make dev`.\033[0m\n'

## Stream logs from all containers.
logs:
	docker compose logs -f

## Remove containers, built images and installed dependencies; keep the data.
## Docker: the containers, network, the images built here and the dependency
## volumes (server venv, node_modules). Host: node_modules, .venv, .next,
## htmlcov, coverage files and the Python caches (lockfiles kept).
## Kept: the postgres18_data, qdrant_storage, redis_data and drafts volumes,
## and .env. Next: `make setup` for the host tools, `make dev` for the stack.
clean: env
	@if docker info >/dev/null 2>&1; then \
		docker compose down --remove-orphans --rmi local; \
		project="$$($(compose_project))"; \
		if [ -z "$$project" ]; then \
			printf '  \033[1;31m✗ docker compose config failed: dependency volumes left in place.\033[0m\n'; \
			exit 1; \
		fi; \
		for v in $(DEP_VOLUMES); do \
			ids="$$(docker volume ls -q --filter "label=com.docker.compose.project=$$project" --filter "label=com.docker.compose.volume=$$v")"; \
			[ -z "$$ids" ] || docker volume rm $$ids; \
		done; \
	else \
		printf '  \033[1;33m⚠ Docker daemon not running — containers, images and volumes left as they are.\033[0m\n'; \
	fi
	$(clean_files)
	@printf '  \033[1;32m✓ Cleaned, data volumes kept — run `make setup`, then `make dev`.\033[0m\n'

## Delete everything: `clean`, plus every volume (the data too) and image.
## On top of what `clean` removes: the database, Qdrant, Redis and drafts
## volumes, the pulled Postgres, Qdrant and Redis images, and the generated
## API client and *.tsbuildinfo (`make setup` regenerates them).
## Kept: the source, the lockfiles, .env, data/ and urls/.
## Asks to type "nuke" first; `make nuke FORCE=1` skips the question.
nuke: env
	@if [ "$(FORCE)" != 1 ]; then \
		printf '\n  \033[1;31m☢ This deletes every container, image and volume of this stack —\033[0m\n'; \
		printf '  \033[1;31m  the application database, the Qdrant collections and the drafts included —\033[0m\n'; \
		printf '  \033[1;31m  and node_modules, .venv, .next and the caches on the host.\033[0m\n'; \
		printf '  Type "nuke" to confirm: '; \
		read answer; \
		[ "$$answer" = nuke ] || { printf '  Aborted, nothing deleted.\n'; exit 1; }; \
	fi
	@if docker info >/dev/null 2>&1; then \
		docker compose down --volumes --remove-orphans --rmi all; \
	else \
		printf '  \033[1;33m⚠ Docker daemon not running — containers, images and volumes left as they are.\033[0m\n'; \
	fi
	$(clean_files)
	@rm -rfv $(NEXT_DIR)/api/gen $(NEXT_DIR)/*.tsbuildinfo
	@printf '  \033[1;32m✓ Nuked — run `make setup`, then `make dev` to start from scratch.\033[0m\n'

## Lint and format the Python server (ruff + ty).
lint-server:
	uv run ruff check --fix
	uv run ruff format
	uv run ty check

## Lint and fix the Next.js client (bun).
lint-client:
	cd $(NEXT_DIR) && bun lint --fix

## Run all linters (server + client).
lint: lint-server lint-client

## Resync both lockfiles (uv.lock, apps/next/bun.lock) with pyproject.toml and
## package.json, without upgrading anything. Run it after editing a dependency
## by hand, then commit the lockfiles — CI installs with frozen lockfiles.
lock:
	uv lock
	cd $(NEXT_DIR) && bun install --lockfile-only

## Fail if a lockfile is out of sync with its manifest (what CI would reject).
lock-check:
	uv lock --check
	cd $(NEXT_DIR) && bun install --frozen-lockfile --dry-run >/dev/null
	@printf '  \033[1;32m✓ Lockfiles are in sync.\033[0m\n'

## Show available updates: Python direct deps (uv) and the Next.js client (bun).
## Read-only. "latest" can be a major bump or blocked by a cap (huggingface-hub<2).
outdated:
	@printf '\n  \033[1;36m▶ Python (direct dependencies)\033[0m\n'
	@uv tree --outdated --depth 1 | grep 'latest:' || echo "  all up to date"
	@printf '\n  \033[1;36m▶ Next.js client\033[0m\n'
	@cd $(NEXT_DIR) && bun outdated || true

## Upgrade every dependency within its declared constraints and rewrite both
## lockfiles. Releases younger than a week are skipped (`exclude-newer` in
## pyproject.toml, `minimumReleaseAge` in apps/next/bunfig.toml: the Renovate
## cooldown). Review the diff, then run `make lint test` before committing.
upgrade:
	uv lock --upgrade
	cd $(NEXT_DIR) && bun update
	@printf '  \033[1;32m✓ Lockfiles upgraded — review the diff, then run make lint test.\033[0m\n'

## Run pre-commit hooks on all files.
precommit:
	uv run prek run --all-files

## Run the test suite with coverage (HTML report).
## Needs a reachable Docker daemon: the suite spins up a throwaway Postgres
## (testcontainers). Set TEST_DATABASE_URL to reuse an existing Postgres instead.
test:
	uv run pytest -s -v $(SERVER_DIR)/tests/ \
		--cov=$(SERVER_DIR) \
		--cov-config=.coveragerc \
		--cov-report=term-missing \
		--cov-report=html

## Run tests for CI with XML coverage and a 70% threshold.
test-ci:
	uv run pytest -s -v $(SERVER_DIR)/tests/ \
		--cov=$(SERVER_DIR) \
		--cov-config=.coveragerc \
		--cov-report=xml \
		--cov-report=term-missing \
		--cov-fail-under=70

## Dump the OpenAPI schema straight from the app (no server needed) to
## apps/next/openapi.json — the committed contract the front-end client is
## generated from. Run it after changing an endpoint or schema, then commit it.
api-schema:
	@PYTHONPATH=$(PWD)/apps uv run python -m server.scripts.dump_openapi $(NEXT_DIR)/openapi.json

## Regenerate the schema, then the Next.js client (apps/next/api/gen, gitignored).
## `bun run dev|build|typecheck|test` regenerate the client on their own; this
## is for refreshing it right after an API change.
api-client: api-schema
	@cd $(NEXT_DIR) && bun run api:generate
	@printf '  \033[1;32m✓ Client regenerated in apps/next/api/gen/\033[0m\n'

## Fail if the committed OpenAPI schema has drifted from the server's code.
## Dumps the schema and diffs it — this is what CI runs.
api-check: api-schema
	@if ! git diff --exit-code -- $(NEXT_DIR)/openapi.json; then \
		printf '\n  \033[1;31m✗ apps/next/openapi.json is out of date.\033[0m\n'; \
		printf '     Regenerate it and commit the result:  make api-schema\n\n'; \
		exit 1; \
	fi
	@printf '  \033[1;32m✓ OpenAPI schema is in sync with the server.\033[0m\n'

## List models from the configured OpenAI-compatible provider (reads .env).
models:
	@set -a; . ./.env 2>/dev/null; set +a; \
	if [ -z "$$OPENAI_BASE_URL" ] || [ -z "$$OPENAI_API_KEY" ]; then \
		echo "⚠ OPENAI_BASE_URL or OPENAI_API_KEY is unset in .env"; \
		exit 1; \
	fi; \
	printf '\033[1;36m▶ Models from %s\033[0m\n' "$$OPENAI_BASE_URL"; \
	url="$${OPENAI_BASE_URL%/}/models"; \
	if resp="$$(curl -fsS "$$url" -H "Authorization: Bearer $$OPENAI_API_KEY")"; then \
		echo "$$resp" | jq -r '.data[]?.id' 2>/dev/null | sed 's/^/  • /'; \
	else \
		echo "  ⚠ request failed ($$url)"; \
	fi
