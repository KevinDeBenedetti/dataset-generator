# Dataset Generator

[![CI/CD](https://img.shields.io/github/actions/workflow/status/KevinDeBenedetti/dataset-generator/ci-cd.yml?style=for-the-badge&label=CI%2FCD)](https://github.com/KevinDeBenedetti/dataset-generator/actions/workflows/ci-cd.yml) [![Release](https://img.shields.io/github/v/release/KevinDeBenedetti/dataset-generator?style=for-the-badge)](https://github.com/KevinDeBenedetti/dataset-generator/releases) [![License](https://img.shields.io/github/license/KevinDeBenedetti/dataset-generator?style=for-the-badge)](LICENSE)

> Turns your files, web pages and open data into question/answer and tabular
> datasets, reviewed as drafts and published to your Hugging Face account — for
> anyone training or evaluating language models.

## Features

- **Open data to the Hub**: upload a CSV, TSV, JSON, Parquet or Excel file,
  shape it with recipe steps (select, rename, cast, filter, dedup, mask) and a
  live preview, review the table's schema, profile and personal-data report,
  then publish it as Parquet with its licence and attribution — public when
  the licence allows it
- **Hugging Face as the source of truth**: the **Datasets** section reads every
  published dataset from the Hub with your own token — data table, rendered
  card, per-column statistics, files and version history with row-level diffs
- **Two sources of Q&A**: uploaded files (PDF/image, transcribed by your
  LLM) and single web pages
- **Drafts before publication**: every generation waits as a draft (a numbered
  run, pairs idempotent by content hash) to review, check for duplicates and
  rule failures, then publish as a **private** dataset repo
- **Vector collections**: embed a split of a published dataset into Qdrant
  with your endpoint's embedding model, then search it and run a retrieval
  test that shows which questions don't find their own answer
- **Two models, your own keys**: one LLM for every step and one embedding
  model, on each user's OpenAI-compatible key and endpoint, the LLM picked on
  the **Models** page
- **Per-user isolation**: datasets, runs and settings belong to their owner;
  keys are encrypted at rest and never returned by any route

## Prerequisites

- Docker Desktop — the stack runs with Docker Compose
- An OpenAI-compatible API key, and a Hugging Face token with write access

## Usage

```sh
cp .env.example .env   # then add your keys
make dev               # builds if needed, streams the logs; Ctrl-C stops the stack
```

The web app listens on `http://127.0.0.1:3020`, the API on `8020`; `make help`
lists every target.

→ Full usage guide: [Getting Started](https://kevindebenedetti.github.io/dataset-generator/getting-started)

## Development

```sh
make lint                      # server and client linters
make test                      # the suite, against a throwaway Postgres (needs Docker)
uv run prek run --all-files    # every git hook
make api-client                # regenerate the committed OpenAPI contract and the client
```

→ Tests, hooks and the API contract: [Development](https://kevindebenedetti.github.io/dataset-generator/development)

## Documentation

Full documentation is available at **https://kevindebenedetti.github.io/dataset-generator/**.
It is generated from the `docs/` directory and published by the docs hub, which picks up pushed changes within 12 hours.

- [Configuration](https://kevindebenedetti.github.io/dataset-generator/configuration) — `.env`, what `ENVIRONMENT` decides, the local stack
- [Production](https://kevindebenedetti.github.io/dataset-generator/production) — one public host, encryption keys, images and deployment
- [Accounts, roles and keys](https://kevindebenedetti.github.io/dataset-generator/accounts) — SSO sign-in, admins, per-user keys
- [Jobs](https://kevindebenedetti.github.io/dataset-generator/jobs) and [Storage](https://kevindebenedetti.github.io/dataset-generator/storage)
- [Data sources](https://kevindebenedetti.github.io/dataset-generator/sources) and [Recipes](https://kevindebenedetti.github.io/dataset-generator/recipes) — files to tables, steps, quality report
- [Datasets on Hugging Face](https://kevindebenedetti.github.io/dataset-generator/datasets) — browsing, statistics and versions of the published datasets
- [Vector collections](https://kevindebenedetti.github.io/dataset-generator/collections) — Qdrant collections built from a dataset's split, searched and tested

## Security

To report a vulnerability, see [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE). The server renders PDFs with
[PyMuPDF](https://pymupdf.readthedocs.io/), licensed under the AGPL-3.0 (or a
commercial license from Artifex): check its terms before running a modified
version of this server as a network service.
