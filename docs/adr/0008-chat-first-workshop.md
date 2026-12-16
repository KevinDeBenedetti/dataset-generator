---
title: "8. The workshop is driven from one chat: collections, datasets and knowledge"
---

# 8. The workshop is driven from one chat: collections, datasets and knowledge

Amends [ADR 0001](./0001-open-data-workshop.md),
[ADR 0004](./0004-draft-rows-as-parquet.md) and
[ADR 0006](./0006-review-before-publication.md). Map:
[#416](https://github.com/KevinDeBenedetti/dataset-generator/issues/416).

## Context

ADR 0001 made the app a workshop: a data source, a recipe run on it, a draft,
a review, a Hub dataset repo. Each step has its own page (sources, recipes,
generate, drafts, quality, runs, collections), and a user crosses five of them
to publish one table.

The redesign puts the whole journey in one chat that answers with live UI
(cards, tables, charts and forms) built with
[OpenUI](https://www.openui.com): the model writes OpenUI Lang, and our own
React components render it. Research on OpenUI 1.3.0 is in
[#425](https://github.com/KevinDeBenedetti/dataset-generator/issues/425).

That journey needs words a user can say in a chat. Today *collection* names a
Hub split embedded into Qdrant, a *data source* holds no rows of its own, and
a *recipe* is a definition the user never sees as a thing.

Alternatives considered:

- Keep the pages and add a chat beside them. Two ways to do everything, and
  the chat would only be a shortcut to forms.
- Run OpenUI end to end in Next.js: the LLM call and the tool loop in a Next
  route. The secrets, the LiteLLM configuration and every tool already live in
  FastAPI, and would be duplicated.
- Store a collection's rows in Postgres as JSONB. Fixed tables cannot hold any
  schema, and millions of rows belong to DuckDB (ADR 0003).

## Decision

Taken by the owner on 2026-12-16
([#424](https://github.com/KevinDeBenedetti/dataset-generator/issues/424)).

- **Vocabulary.** A **collection** is a data source and its stored, typed
  rows. A **dataset** is what is built from one or more collections, reviewed
  and published to a Hub dataset repo. A **knowledge** is today's vector
  collection, renamed. Recipes fold into the dataset's definition: there is no
  recipe of its own any more. The terms are in [GLOSSARY.md](../../GLOSSARY.md).
- **Where a collection lives.** Its catalogue entry and its schema are rows of
  Postgres; its rows are Parquet files on the storage volume, read with
  DuckDB, as tabular drafts already are (ADR 0004). Postgres JSONB is used only
  if rows must one day be edited one by one inside a collection.
- **Where OpenUI runs.** The component library, the system prompt generated
  from it, the parser and the rendering live in `apps/next`. FastAPI keeps the
  LiteLLM call, the tool loop and the stream: the browser parses and renders
  what it streams.
- **What the chat may change.** Reads run freely. Every write comes back as a
  **confirmation card** and runs only once the user confirms it. A publication
  to the Hub always needs that click.
- **One migration.** The new Collection model and the rename of vector
  collections to Knowledge land in one migration
  ([#434](https://github.com/KevinDeBenedetti/dataset-generator/issues/434),
  which absorbed #445).

What it changes in earlier decisions:

| ADR | Was | Now |
| --- | --- | --- |
| [0001](./0001-open-data-workshop.md) | Data source → recipe → draft → review → publication, one page per step; vector collections kept beside it. | Collection → dataset → draft → review → publication, driven from the chat; vector collections become knowledges. The pages the chat replaces are retired ([#423](https://github.com/KevinDeBenedetti/dataset-generator/issues/423)). |
| [0004](./0004-draft-rows-as-parquet.md) | Only a tabular draft's rows are Parquet on storage. | A collection's rows are Parquet on storage too, with the same lifecycle rules: the file goes when its collection is deleted. |
| [0006](./0006-review-before-publication.md) | Nothing is published without an approval. | Unchanged, and the chat adds a second gate: the publication itself is a confirmation card the user clicks. The scheduled "publish what passes" exception is not run from the chat and is left as ADR 0006 states it. |

## Consequences

- The vocabulary changes in code, API, UI, translations and docs; until
  [#434](https://github.com/KevinDeBenedetti/dataset-generator/issues/434) and
  [#467](https://github.com/KevinDeBenedetti/dataset-generator/issues/467) land,
  the code still says `data_sources`, `recipes` and `vector_collections`.
- The rename frees `/collections` for structured data: routes, the Next pages
  and `services/collections.py` move to Knowledge in the same migration, with
  an **Upgrading** entry in `docs/production.md` for each renamed key or route.
- Storage grows: collections keep rows between runs, where a data source
  fetched them for each run. Production sizes the volume for collections and
  drafts together.
- The model must write valid OpenUI Lang without the paid Thesys repair: the
  prototype ([#426](https://github.com/KevinDeBenedetti/dataset-generator/issues/426))
  measures it, and the golden-prompt eval
  ([#433](https://github.com/KevinDeBenedetti/dataset-generator/issues/433))
  keeps it measured.
- FastAPI's tool schemas must reach a prompt generated at build time in
  `apps/next`, with a drift check
  ([#429](https://github.com/KevinDeBenedetti/dataset-generator/issues/429)).
- No write happens behind the user's back: every tool that changes something
  returns a proposal the chat shows as a card
  ([#428](https://github.com/KevinDeBenedetti/dataset-generator/issues/428),
  [#431](https://github.com/KevinDeBenedetti/dataset-generator/issues/431)).

Governs: [#416](https://github.com/KevinDeBenedetti/dataset-generator/issues/416) and every child issue of that map.
