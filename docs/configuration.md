---
title: Configuration
---

# Configuration

Everything is configured through `.env` (copy `.env.example`). The file is
deliberately short: only what differs between deployments is a variable; tuning
values are constants in `apps/server/core/config.py`, and everything a
deployment can't get wrong follows from **`ENVIRONMENT`**.

| Setting                  | `ENVIRONMENT=development` (local)                             | anything else (production)                                                                                                                                     |
| ------------------------ | ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Session cookies          | plain names, http                                             | `__Host-` prefixed, Secure (https only)                                                                                                                        |
| Sign-in                  | SSO + email/password; the admin also with `ADMIN_PASSWORD`    | SSO only (`ENABLE_LOCAL_LOGIN=true` to allow passwords); the admin with `ADMIN_USERNAME` + `ADMIN_PASSWORD_HASH` only                                          |
| Sign-up                  | open                                                          | closed until an admin opens it (backoffice **Platform** tab)                                                                                                   |
| Model keys               | a user's own, else the server's `OPENAI_API_KEY`, `HF_TOKEN`… | the user's own only; with `SERVER_LLM_FOR_ADMINS=true`, an admin without one uses the server's endpoint and key                                                |
| `/docs`, `/openapi.json` | on                                                            | off                                                                                                                                                            |
| Encryption key ring      | derived from `AUTH_SECRET_KEY`                                | `SECRETS_ENCRYPTION_KEYS` required                                                                                                                             |
| Startup checks           | none                                                          | refuses to boot without `DATABASE_URL`, `SECRETS_ENCRYPTION_KEYS`, a real `AUTH_SECRET_KEY`, an https `FRONTEND_URL`, a sign-in method and the admin's secrets |

What a production deployment sets, and how it is served, is in
[Production](./production.md); who can sign in, and with which keys, in
[Accounts, roles and keys](./accounts.md).

## Admin sign-in

The admin signs in at `/admin/login` with these secrets only (see
[Accounts, roles and keys](./accounts.md)).

| Variable              | What it sets                                                                                                |
| --------------------- | ----------------------------------------------------------------------------------------------------------- |
| `ADMIN_USERNAME`      | The admin's username: letters, digits, `.`, `_`, `-` (required outside development)                         |
| `ADMIN_PASSWORD_HASH` | Its password, as the argon2id hash `python -m server.cli hash-password` prints (required with the username) |
| `ADMIN_TOTP_SECRET`   | Optional: a base32 secret; the sign-in then asks for the authenticator app's 6-digit code                   |
| `ADMIN_PASSWORD`      | Development only: the password in clear, instead of the hash (production refuses to start with it)          |
| `ADMIN_HF_TOKEN`      | The admin's Hugging Face token (blank: `HF_TOKEN`); the admin's other keys are the server keys below        |

## Tabular drafts

See [Storage](./storage.md#tabular-drafts).

| Variable          | What it sets                                                               |
| ----------------- | -------------------------------------------------------------------------- |
| `OPENAI_API_KEY`  | The key of the OpenAI-compatible endpoint, sent only to `OPENAI_BASE_URL`  |
| `OPENAI_BASE_URL` | That endpoint (blank: OpenAI's)                                            |
| `HF_TOKEN`        | A Hugging Face token with write access; published repos are always private |
| `HF_NAMESPACE`    | Completes a bare repo name (blank: the token's own account)                |

## Local stack

`make dev` runs Next, the API, a job worker, Postgres, Redis and Qdrant.
`docker-compose.yml` fills in the in-network URLs (`DATABASE_URL`,
`REDIS_URL`, `QDRANT_URL`), the public URLs (`FRONTEND_URL`, `API_PUBLIC_URL`,
`NEXT_PUBLIC_API_BASE_URL`) from the ports, and `ENVIRONMENT=development` — so a
local `.env` needs little more than your own keys. Host ports follow this
project's dev lane (slot 2): web `3020`, API `8020`, Postgres `5452`, Redis
`6399`, Qdrant `6353` (its dashboard: `http://localhost:6353/dashboard`);
override with `NEXT_PORT`, `SERVER_PORT`, `POSTGRES_HOST_PORT`,
`REDIS_HOST_PORT`, `QDRANT_HOST_PORT`. They are published on `127.0.0.1` only,
and the web container gets none of the server's keys.

`REDIS_PASSWORD` in `.env` puts the local Redis behind a password, and
`docker-compose.yml` adds it to the server's and the worker's `REDIS_URL`. Use
hex (`openssl rand -hex 32`): it goes into that URL as is. `make dev-local`
reads `REDIS_URL` from `.env`, so set it there as
`redis://:<password>@localhost:6399/0`.

[Vector collections](./collections.md) need `QDRANT_URL` on the API and the
worker (`QDRANT_API_KEY` too when the Qdrant requires one: set in `.env`, the
local stack's Qdrant requires it, and its dashboard asks for it); without it the
Collections page says so and builds nothing. `QDRANT_COLLECTION_PREFIX`
(default `dataset_`) lets several deployments share one Qdrant, each with its
own prefix. The worker drops the collections under its prefix that none of
its rows names, once an hour; the first deployment to do so claims the prefix
(a `<prefix>claim` collection), and another one configured with the same
prefix then drops nothing and logs an error saying so.

`make dev-local` runs the API outside Docker (on `127.0.0.1:8020`, the
`SERVER_PORT` the front-end and the SSO callbacks expect, with a worker
inside the process — the CPU-heavy steps run on their own threads, so its
heartbeats never wait behind them) against the compose Postgres through its
host port. Give it a draft store you can write on the command line,
`DRAFT_STORE_URL=file://$PWD/data/drafts make dev-local` (`data/` is
gitignored): the default `/data/drafts` exists in the containers only, and the
API refuses to start on a draft store it cannot write. Not in `.env`: compose
passes `.env` to the containers, where that host path does not exist.

Dev accounts, seeded at startup by the local stack (`docker-compose.yml` sets
`SEED_DEV_USERS=true`; development only): `admin@example.com` /
`admin1234` and `user@example.com` / `user1234`. `DEV_ADMIN_PASSWORD` /
`DEV_USER_PASSWORD` in `.env` change them (72 bytes at most); outside
development, seeding refuses to run without them.

`DEBUG_LOGS=1` streams both servers' logs into an in-browser console (Ctrl+`),
in development only — it exposes raw logs, so never outside your machine.
