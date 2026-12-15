---
title: Production
---

# Production

The variables, and what `ENVIRONMENT` decides, are in
[Configuration](./configuration.md).

## One public host

The ingress sends `/api/*` to the API (prefix stripped) and the rest to Next.
Set `FRONTEND_URL=https://<host>`; the API is then `https://<host>/api`
(override with `API_PUBLIC_URL`), the SSO callbacks to register are
`https://<host>/api/auth/google/callback` and
`https://<host>/api/auth/github/callback`, and there is no CORS to configure.
Behind a proxy set uvicorn's `FORWARDED_ALLOW_IPS` so rate limits see the client
address. Health: `GET /health` (liveness, no database) and `GET /ready` (Postgres).
With `RUN_MIGRATIONS_ON_STARTUP=false`, migrations are left to a deployment step
(they run under a Postgres advisory lock either way).

## Encryption keys

`SECRETS_ENCRYPTION_KEYS` encrypts the keys users store: generate an entry with
`python -m server.cli gen-key`, and **back it up apart from the database** —
losing it means every user re-enters their keys. Rotate by prepending a new key,
running `python -m server.cli rewrap-secrets`, then dropping the old one.

## Images and deployment

`.github/workflows/images.yml` builds the production images (`target: prod`) and
publishes them to GHCR: `ghcr.io/<owner>/dataset-generator-server` (the API **and**
the job worker — same image, the worker just runs `python -m server.worker`) and
`ghcr.io/<owner>/dataset-generator-next`. A release (the release-please PR merged
on `main`) makes `ci-cd.yml` call it to produce `:vX.Y.Z` and `:latest`, as does a
`v*` tag pushed by hand; a manual run from `main` tags `:sha-<short>`, or rebuilds
a release with `gh workflow run images.yml -f tag=vX.Y.Z`. Nothing is built from
other branches, and a tag that is not on `main` is refused. amd64 only unless the
`IMAGE_PLATFORMS` repository variable says otherwise (`linux/amd64,linux/arm64`).
A release is only deployable once that workflow is green — a tag without an image
leaves the deployment's migration Job in `ImagePullBackOff`. Each image gets a
signed SLSA provenance attestation, stored by GitHub and pushed to GHCR as a
referrer of the image (the tag still points to the image manifest), so a cluster
policy such as Kyverno can check it from the registry. Verify it from GitHub's
attestations API:

```sh
gh attestation verify oci://ghcr.io/<owner>/dataset-generator-server:vX.Y.Z -R <owner>/dataset-generator
```

or from the registry, as the cluster does:

```sh
gh attestation verify oci://ghcr.io/<owner>/dataset-generator-server@<digest> --owner <owner> --bundle-from-oci
```

What a deployment runs, from the server image:

| Workload      | Command                                              | Probes                                         |
| ------------- | ---------------------------------------------------- | ---------------------------------------------- |
| API           | *(image default)* uvicorn, `WEB_CONCURRENCY` workers | liveness `GET /health`, readiness `GET /ready` |
| Worker        | `python -m server.worker`                            | — (drains on SIGTERM)                          |
| Migration Job | `python -m server.cli migrate`                       | runs once per release, before the pods roll    |

Set `RUN_MIGRATIONS_ON_STARTUP=false` on the API and the worker when a Job migrates.
Containers run as uid 10001 and need no writable root filesystem, apart from the
[draft store](#draft-store).
`HF_HUB_OFFLINE` must stay unset (uploads and token checks need the Hub). Leave
`ENVIRONMENT` unset (= production), and do not set `ALLOW_ENV_CREDENTIALS`: it
no longer exists — production lends the server's keys for one thing only. With `SERVER_LLM_FOR_ADMINS=true`, admins who saved no
OpenAI-compatible key of their own call `OPENAI_BASE_URL` with
`OPENAI_API_KEY`: point them at a gateway you run (an in-cluster
`http://…:4000/v1` LiteLLM Service is fine) with a virtual key of its own, so
its budget and revocation stay in the gateway. Other users always bring their
own key.

Required in the deployment's secrets/config: `DATABASE_URL`, `AUTH_SECRET_KEY`,
`SECRETS_ENCRYPTION_KEYS`, `FRONTEND_URL` (https), `ADMIN_USERNAME` and
`ADMIN_PASSWORD_HASH` (optionally `ADMIN_TOTP_SECRET`, and `ADMIN_HF_TOKEN` for the
admin's Hub token), and at least one SSO pair
(`GOOGLE_CLIENT_ID`/`SECRET` or `GITHUB_CLIENT_ID`/`SECRET`); recommended:
`ADMIN_EMAILS`, `REDIS_URL`, `FORWARDED_ALLOW_IPS`. The Next image
needs only `API_INTERNAL_URL` (the API's in-cluster URL).

[Vector collections](./collections.md) are off until the API and the worker get
`QDRANT_URL` (and `QDRANT_API_KEY`); they embed on the users' endpoints, so
nothing more is needed.

## Draft store

A recipe run's rows, what its connector fetched and an uploaded data source's
file live in the **draft store**, `DRAFT_STORE_URL` (`file:///data/drafts` by
default, see [Storage](./storage.md)). The API and the worker both read and
write it: the worker fetches and builds a draft, the API previews, reviews and
publishes it. Mount one persistent volume at `/data/drafts` on both, with an
access mode that lets every pod reach it (`ReadWriteMany` when the API and the
worker can run on different nodes), writable by uid 10001 (`fsGroup: 10001`).
Without it, drafts are lost on restart, or one pod never sees the other's.
Size it from `QUOTA_DRAFT_BYTES_PER_USER` (2 GB a user by default) times the
active users; the worker deletes finished runs' folders every hour and any
older than `DRAFT_RETENTION_DAYS` (14 by default).

The API and the worker check the store when they start: they create the
directory if it is missing, then write, read back and delete a probe file.
When that fails, the process logs one error and exits non-zero (the API
before it serves, so the pod never turns ready):

```text
ERROR - The draft store /data/drafts (DRAFT_STORE_URL) is not writable by uid 10001: [Errno 13] Permission denied: '/data/drafts/.probe-…'. Mount a persistent volume there, writable by that uid (docs/production.md, 'Draft store').
```

## Upgrading

What a release changes in what a deployment must provide, newest first. A
release that is not listed changed nothing here: pull its images and roll.
Read every entry between the version you run and the one you deploy.

Under 0.x, **a minor bump means a breaking change for deployments**; patches
are safe to apply automatically. A breaking commit (`feat!:`, `fix!:` or a
`BREAKING CHANGE:` footer) bumps the minor, and a `feat` or a `fix` only the
patch (release-please's `bump-minor-pre-major` and
`bump-patch-for-minor-pre-major`, in
`.github/release/release-please-config-release.json`). A change that adds a
line below is marked breaking, so its release is a minor.

### Next release (unreleased, after v0.18.2)

- **Keys no longer read**: `REACTIVE_RESUME_URL`, `REACTIVE_RESUME_API_KEY`
  (the Resume page is removed). Delete them from the deployment.
- **Start-up check**: the API and the worker now refuse to start when the
  [draft store](#draft-store) cannot be written (one `ERROR` line naming the
  path and the uid, non-zero exit). A deployment without a writable volume at
  `/data/drafts` was already losing drafts; it now fails its rollout instead.

### v0.18.0

- **Required keys added** (outside development the server refuses to start
  without them, listing what is missing):
  - `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` (argon2id, from
    `python -m server.cli hash-password`). Optional: `ADMIN_TOTP_SECRET`
    (base32), `ADMIN_HF_TOKEN`.
  - A sign-in method: `GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET` or
    `GITHUB_CLIENT_ID`/`GITHUB_CLIENT_SECRET` (or `ENABLE_LOCAL_LOGIN=true`).
    Infomaniak no longer counts.
  - `DRAFT_STORE_URL` must be a `file:///` directory (default
    `file:///data/drafts`).
- **Volume added**: a persistent volume at `/data/drafts` on the API **and**
  the worker, writable by uid 10001 ([Draft store](#draft-store)). The image
  creates the directory; without a mount, drafts are lost on restart and a
  read-only root filesystem fails the first save.
- **Optional keys added**: `DRAFT_RETENTION_DAYS`, `QUOTA_DRAFT_BYTES_PER_USER`,
  `QUOTA_TOKENS_PER_RUN`, `UPLOAD_MAX_BYTES`, `ENGINE_MEMORY_LIMIT`,
  `ENGINE_THREADS`, `ENGINE_TIMEOUT_S` (each one's default is in
  `.env.example`).
- **Keys no longer read**: `INFOMANIAK_CLIENT_ID`, `INFOMANIAK_CLIENT_SECRET`,
  `CORPUS_REINDEX_URL`, `CORPUS_REINDEX_SECRET`, `HF_QA_DATASET_LICENSE`,
  `HF_QA_DATASET_LICENSE_LINK`, `HF_QA_DATASET_REPO`, `HF_DATASET_REPO`,
  `GITHUB_USERNAME`, `GITHUB_TOKEN`.
- **One-off steps**:
  - Users who signed in with Infomaniak or a Hugging Face token (`POST /auth/hf`
    is removed) sign in with Google or GitHub instead: an identity whose email
    the provider has verified lands on the existing account with that email,
    so their data stays theirs.
  - The `promote-admin` command is removed: the admin is the account made from
    `ADMIN_USERNAME` at each start; `ADMIN_EMAILS` still makes SSO accounts
    admins.
