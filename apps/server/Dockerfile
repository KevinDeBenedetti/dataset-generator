# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183

# uv, for the stages that install or sync (dependencies, dev): prod runs from
# the virtualenv and gets no installer. Pinned by tag and digest (Renovate
# bumps both); `latest` would change the build under us.
FROM ghcr.io/astral-sh/uv:0.13.15@sha256:9e1afff0fa28872489c48436636abdb8b81f1a7cb4ad2052e73cb28b834f0027 AS uv

# =============================================================================
# Stage: base
# Base configuration shared by every stage
# =============================================================================
FROM python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f AS base

ENV DEBIAN_FRONTEND=noninteractive \
    UV_LINK_MODE=copy \
    PYTHONPATH=/app \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# =============================================================================
# Stage: dependencies
# Runtime packages only, no dev tools: the dev and the prod stages both copy
# this virtualenv. The models run on the OpenAI-compatible endpoint, so there
# is nothing to download into the image.
# =============================================================================
FROM base AS dependencies

COPY --from=uv /uv /uvx /bin/

# Copy only dependency files to maximize cache
COPY pyproject.toml uv.lock ./

# Use cache mount to speed up installation.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# =============================================================================
# Stage: dev
# Development environment
# =============================================================================
FROM base AS dev

COPY --from=uv /uv /uvx /bin/

# The port uvicorn listens on: set once, read by EXPOSE and the command.
ARG APP_PORT=8000
ENV PYTHON_ENV=development \
    PORT=${APP_PORT}

# curl for the healthcheck. This layer only depends on `base`, so it stays
# cached across Python dependency and source changes. The apt cache mounts keep
# downloaded packages warm across rebuilds (docker-clean is removed so the cache
# is actually retained).
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean \
    && apt-get update \
    && apt-get install -y --no-install-recommends curl

# Resolved virtualenv.
COPY --from=dependencies /app/.venv /app/.venv
COPY pyproject.toml uv.lock ./

# Copy source code
COPY ./apps/server .

EXPOSE ${APP_PORT}

# `uv sync` first so the persisted `.venv` volume (mounted over the image's
# venv in docker-compose) picks up dependency changes — otherwise newly added
# packages stay missing until the volume is manually recreated. It runs against
# the read-only pyproject.toml/uv.lock mounts and is a no-op when already synced.
# Then --reload-dir limits the watcher to the source so it does not watch
# /app/.venv (thousands of files, churned by bytecode writes).
CMD ["sh", "-c", "uv sync --frozen --no-dev && exec uv run --no-sync uvicorn server.main:app --host 0.0.0.0 --port ${PORT} --reload --reload-dir /app/server"]

# =============================================================================
# Stage: prod
# What Kubernetes runs — the API (default command) and the job worker
# (`python -m server.worker`), from one image. Non-root, no reload, tini as
# PID 1 so SIGTERM reaches uvicorn / the worker (which drains its runs).
# The root filesystem can be read-only as long as /tmp, $HOME and the draft
# store root (DRAFT_STORE_URL, /data/drafts by default, created below) are
# writable mounts; the draft store one persistent and shared by the API and the
# worker (docs/production.md, "Draft store").
# =============================================================================
FROM base AS prod

# The port uvicorn listens on: set once, read by EXPOSE, the healthcheck and
# the command.
ARG APP_PORT=8000

# pip goes too: the app runs from the uv virtualenv copied below, and the
# healthcheck uses the standard library only. The pip bundled with the base
# image carried the CVEs Trivy reported for this image, none from uv.lock.
# Debian security updates not yet folded into the python:3.14-slim tag (e.g.
# zlib1g CVE-2026-85091, HIGH in Trivy) are applied here rather than waiting
# for an upstream rebuild.
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean \
    && apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends tini \
    && useradd --system --uid 10001 --create-home --home-dir /home/app app \
    && install -d -o 10001 -g 10001 /data/drafts \
    && python -m pip uninstall --yes --root-user-action=ignore pip

ENV PATH=/app/.venv/bin:$PATH \
    HOME=/home/app \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    WEB_CONCURRENCY=1 \
    PORT=${APP_PORT}

COPY --from=dependencies /app/.venv /app/.venv
# The package lives at /app/server (PYTHONPATH=/app); alembic.ini's
# script_location is relative to /app.
COPY ./apps/server ./server

USER 10001
EXPOSE ${APP_PORT}

# Liveness only (no database): readiness is GET /ready, wired in the chart.
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.environ['PORT']}/health\", timeout=2)"]

ENTRYPOINT ["tini", "--"]
# --proxy-headers trusts X-Forwarded-* from FORWARDED_ALLOW_IPS (set it to the
# ingress's address, or rate limits see the proxy's IP for every client).
# Each uvicorn worker is a process of its own: keep WEB_CONCURRENCY small.
CMD ["sh", "-c", "exec uvicorn server.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --workers ${WEB_CONCURRENCY}"]
