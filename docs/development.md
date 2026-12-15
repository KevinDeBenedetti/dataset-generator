---
title: Development
---

# Development

## Tests and coverage

The suite runs against a **real PostgreSQL instance**, started as a throwaway
container by [testcontainers](https://testcontainers-python.readthedocs.io/), so
a reachable Docker daemon is required. One container is shared by the whole
session and the schema is recreated around each test. To reuse an already-running
Postgres instead (and skip the container), point `TEST_DATABASE_URL` at it —
be aware the suite drops and recreates its tables there.

A test never reaches the app's own database (`DATABASE_URL`, else the dev
stack's Postgres on port 5452): its connections are refused, as in CI, unless
it asks for the per-test database with the `datasets_db` fixture
(`apps/server/tests/conftest.py`). A service that opens its own sessions
imports `get_scoped_db` from `server.core.database`, which a test enforces.

```sh
# Run tests with coverage (HTML report in htmlcov/index.html)
make test

# Run tests for CI (XML report, enforces 70% minimum)
make test-ci

# Run the git hooks (includes the tests on push)
uv run prek run --all-files
```

CI runs the suite with coverage on every push, printed in the job log; the job
fails below the threshold, **70%**.

## Git hooks

Hooks are managed by [prek](https://prek.j178.dev/) and declared in a single
`prek.toml` at the repo root — there is no `.pre-commit-config.yaml`. The shims
are installed by `make setup` (`uv run prek install`).

Two things keep the hooks honest with CI: the linters run through `uv run` /
`bun run`, so they use the versions already pinned in `pyproject.toml` and
`apps/next/package.json`; and everything prek ships natively (whitespace, EOF,
YAML/JSON/TOML syntax, private keys, …) uses `repo = "builtin"` — offline, no
environment to build, no `rev` to bump.

Three security hooks run too: gitleaks on the staged changes (the version CI
pins, reading `.gitleaks.toml`), and zizmor and actionlint on the GitHub
workflows. `renovate-config-validator` checks `renovate.json` (`--strict`):
Renovate stops every update on a config it refuses. CI's "Workflow and
Dockerfile linters" job runs it, with hadolint, zizmor and actionlint.

Every remote hook is pinned to a commit, with its tag in a `# frozen:` comment
— a tag can be moved to other code, a commit can't — and hadolint's image by
digest. `uv run prek update` keeps them that way: it moves each one to its
newest tag at least a week old (`[update]` in `prek.toml`). It leaves the
hadolint image alone: bump its digest with the `rev`.

```sh
uv run prek run --all-files      # every hook, every file
uv run prek run                  # staged files only
uv run prek run ruff             # a single hook
uv run prek run --stage pre-push # includes the test suite
uv run prek update               # move the remote hooks to newer pinned commits
uv run prek util list-builtins   # what "builtin" provides
```

`hadolint-docker` needs a running Docker daemon, and the `pytest` hook (pre-push
only) needs one too — the suite starts a throwaway Postgres.

## API schema and client

`apps/next/openapi.json` is the committed contract between the two apps. The
TypeScript client is **generated from it, never committed**: `apps/next/api/gen/`
is gitignored and rebuilt before every `bun run dev`, `build`, `typecheck` and
`test` (`pre*` scripts), like a dependency. The hand-written wrappers the app
actually imports (`api/sdk.ts`, `api/types.ts`) sit one level up.

```sh
# After changing an endpoint or schema: dump the contract (no server needed),
# regenerate the client, then commit openapi.json
make api-client

# What CI runs (`API schema drift` job): fails when openapi.json is stale
make api-check

# Optional, while working on the API: regenerate the client whenever the
# running FastAPI server's schema changes (OPENAPI_INPUT overrides the URL)
cd apps/next && bun run api:watch
```

A few details keep generation deterministic:

- The dump preserves the app's own key order rather than sorting it — the
  generator emits operations in schema order, so sorting would churn the diff.
- The generator runs from an isolated install in `apps/next/openapi-codegen`:
  it needs the TypeScript 5 compiler API, which the app's typescript@7 (native
  tsgo) no longer ships.
- `openapi-ts.config.ts` sets `baseUrl: false` on the client plugin, so no base
  URL is baked into `client.gen.ts` from whatever input was used; `api/sdk.ts`
  supplies the real one at runtime from `NEXT_PUBLIC_API_BASE_URL`.

## Interface languages

The interface is in English and French ([next-intl](https://next-intl.dev/)).
The language is the reader's choice, kept in the `dg-locale` cookie; without
it, the first language their browser asks for that the interface has, else
English. Addresses carry no language prefix.

- Texts live in `apps/next/messages/en.json` and `fr.json`, one namespace per
  area (`nav`, `shell`, `login`, `home`…). A component reads them with
  `useTranslations('<namespace>')`.
- Add a text to both files: a test fails when a key, or a `{placeholder}`, is
  in one language only, and the type check refuses a key missing from
  `en.json`.
- Messages are ICU: `{name}` is a placeholder, so a literal brace is quoted
  (`'{type: none|header}'`, shown without the quotes). A test formats every
  message and fails on one next-intl cannot read.
- A new language: its code in `LOCALES` (`apps/next/i18n/config.ts`), its
  messages file, its name under `language` in every file, and how it says
  "N units ago" (`AGO_STYLE` in `apps/next/lib/utils.ts`).
  On the server: its code in `LOCALES` (`apps/server/core/i18n.py`) and its
  catalog `apps/server/core/locales/<code>.json`. Only the catalogs of the
  languages listed there are ever opened.

Every page is translated. Dates, counts, sizes, percentages and relative times
follow the language too: the formatters of `apps/next/components/hub/format.ts`
and `relativeTime` in `apps/next/lib/utils.ts` take it as their last argument
(`useLocale()`).

The API answers in the same language: it reads the `dg-locale` cookie (else
`Accept-Language`) in `apps/server/core/i18n.py`. English stays in the code;
`apps/server/core/locales/fr.json` holds the French of the job texts, platform
switches, run metrics and the server's own messages (errors, skip reasons),
matched when they are served. A message the server didn't write, such as an
error from Hugging Face or GitHub, stays as it came. To translate a new
server message, add its English template, with the same `{placeholders}`, and
its French under `messages`: a test checks the placeholders match.

## Pull requests

A change that adds a key a deployment must set, stops reading one, or changes
a volume, a port or a permission adds its line to
[Upgrading](./production.md#upgrading) in the same pull request, under the
next release's entry.

`.github/workflows/pr-description.yml` keeps the description of every pull
request opened from a branch of this repository up to date: on each push,
Claude Code reads the commits and the diff and rewrites a managed block at the
top of the description, between `<!-- pr-description:start -->` and
`<!-- pr-description:end -->`. Write your own notes outside that block: they are
kept. It rewrites the title too (`update-title`), as a Conventional Commit
header: with squash merges, the title is the commit release-please reads, and a
title that fails the checks is left as it was. Bot and fork pull requests are skipped, and the workflow sits outside
`ci-cd.yml`, so a failure never blocks a merge.

It runs the shared
[`pr-description` workflow](https://github.com/KevinDeBenedetti/github-workflows/blob/main/docs/workflows/pr-description.md)
on the owner's Claude subscription, through the `CLAUDE_CODE_OAUTH_TOKEN`
repository secret (`claude setup-token`). Without the secret the job only
prints a warning.

## Dependencies

`make upgrade` rewrites both lockfiles within the declared constraints, skipping
releases younger than a week (`exclude-newer` in `pyproject.toml`,
`minimumReleaseAge` in `apps/next/bunfig.toml` — the same cooldown as
Renovate); review the diff, then `make lint test`. Each cap or skipped release
in `pyproject.toml` says why next to it: huggingface-hub stays below 2 until
the Hub code is checked against 2.x, and PyMuPDF skips 2.0, whose import costs
seconds and hundreds of megabytes in every process.

A security fix younger than a week gets in through `minimumReleaseAgeExcludes`
in `apps/next/bunfig.toml`, exact versions only (`"name@1.2.3"`), with the
reason and the date the entry can go next to it. Drop the entry once the
release is a week old.
