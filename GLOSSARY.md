# dataset-generator

Builds question/answer datasets from data sources, files and web pages, and keeps them as private dataset repos on the Hugging Face Hub.

## Language

### The chat's three things

The chat-first redesign ([ADR 0008](docs/adr/0008-chat-first-workshop.md)) names what a user works with. Until [#434](https://github.com/KevinDeBenedetti/dataset-generator/issues/434) and [#467](https://github.com/KevinDeBenedetti/dataset-generator/issues/467) land, the code still says `data_sources`, `recipes` and `vector_collections`.

**Collection**:
A data source and its stored, typed rows: where the rows come from (connector, settings, secret reference), their schema, the rows themselves as Parquet, their provenance and fingerprint.
_Avoid_: data source (retired, now a collection's origin), table, vector collection (now a knowledge)

**Dataset**:
What is built from one or more collections, reviewed and published to a Hub dataset repo. Its definition holds what a recipe held: steps, output kind (table, Q&A or corpus), target, visibility and schedule.
_Avoid_: recipe (retired), Hub dataset (alone), export

**Knowledge**:
A split of a Hub dataset embedded into Qdrant, which a chat can be grounded on and which answers with the rows it cites. Formerly a vector collection.
_Avoid_: collection, vector collection, index, vector store

**Confirmation card**:
What the chat shows for a write instead of running it: what will change, and a button the user clicks to run it. Every write goes through one; a publication to the Hub always does.
_Avoid_: dialog, prompt, approval (a review's decision on a draft)

### Retired terms

| Term | Replaced by | Since |
| --- | --- | --- |
| Data source (as a thing of its own) | **Collection**; the word survives only as a collection's origin | ADR 0008 |
| Recipe | The **dataset**'s definition | ADR 0008 |
| Vector collection | **Knowledge** | ADR 0008 |

### Datasets on the Hub

**Hub dataset repo**:
A dataset repository on the Hugging Face Hub that holds one dataset the app publishes: a Q&A dataset (its pairs, the job's review list and manifest when a job made it) or a table built from collections (its Parquet files and manifest), and its card. Private, unless a table's licence allows it to be public.
_Avoid_: Hub dataset (alone), export, remote dataset

**Dataset version**:
The content of a Hub dataset repo at one commit; every read returns one and every publication creates the next.
_Avoid_: snapshot, revision, state

**Moved dataset**:
A Hub dataset repo whose latest commit is no longer the one a draft was built from, because something was published or edited in between.
_Avoid_: conflict, stale repo

**App card**:
A dataset card the app wrote, and may therefore replace on the next publication; any other card belongs to the dataset's owner and is left as it is.
_Avoid_: generated card, README

### Building a Q&A dataset

**Incremental Q&A build**:
The making of a dataset's next version from the published one: pairs of unchanged sources are kept, pairs of changed sources are re-checked and regenerated, and new pairs are screened before they join.
_Avoid_: pipeline, generation run, sync

**Source**:
One piece of text a Q&A job generates pairs from and tracks for changes, such as one documentation file, one web page or one batch of a data source's rows.
_Avoid_: input, document, chunk

**Fact**:
A pair built directly from structured data, with no model call, and rebuilt on every run.
_Avoid_: deterministic pair, profile pair

### Rows

**Own row**:
A row of a dataset that the Q&A job publishing it generated.
_Avoid_: job pair, managed row

**Foreign row**:
A row of a dataset that the Q&A job publishing it did not generate, such as a pair added from a file; the job carries it through unchanged.
_Avoid_: external pair, unknown row

**Expected row**:
In a retrieval test, the row a query was taken from: the hit the knowledge should return for it.
_Avoid_: own row (a Q&A job's row), source row, target row

### Building a dataset from collections

**Data source**:
A collection's origin: a connector kind plus its settings and the reference to its secret, such as one data.gouv.fr resource, one uploaded CSV or one REST endpoint. No longer a thing of its own: what a user creates is a **collection**. A **Source** is something else: the text unit a Q&A job tracks.
_Avoid_: source (alone), input, feed

**Connector**:
The code that fetches a collection's rows from its data source and reports their provenance.
_Avoid_: adapter, importer, plugin

**Recipe** (retired, see **Dataset**):
What to do with a data source: its steps, its output kind (table, Q&A or corpus), its target Hub dataset repo and its schedule. Folded into the dataset's definition ([#467](https://github.com/KevinDeBenedetti/dataset-generator/issues/467)).
_Avoid_: pipeline, job, config

**Step**:
One transformation in a dataset's definition (formerly a recipe), such as select, rename, cast, filter, dedup or mask.
_Avoid_: operation, transform, rule (a quality rule checks rows, it does not change them)

**Provenance**:
Where and when a collection's rows came from: URL, resource id, fetch time, checksum, licence and producer.
_Avoid_: metadata, origin, lineage

**Fingerprint**:
The value that tells whether a collection's data source changed since its rows were last fetched.
_Avoid_: hash (alone), version, etag

**Run fingerprint**:
What a dataset run's draft depends on: its collections' fingerprints plus the dataset's definition (its steps, output, model, target and visibility). A scheduled run whose run fingerprint matches the last draft's builds nothing.
_Avoid_: fingerprint (alone) for it, draft hash

**Tabular draft**:
A draft whose rows are a Parquet file, reviewed as a whole before publication.
_Avoid_: table draft, staged dataset

### Signing in

**Sign-in provider**:
An outside account a user signs in with: Hugging Face, GitHub or Google. Users have no password and never sign in with a token; the admin signs in from the deployment's secrets, never through a provider.
_Avoid_: SSO (alone, it names the mechanism), login method, identity provider

**Linked account**:
A sign-in provider's account attached to a user, either at their first sign-in or explicitly from Settings while signed in. Two users are never merged because their emails match.
_Avoid_: identity (alone), connected account, merged account

**Publishing credential**:
The Hugging Face credential the app publishes a user's datasets with: their Hugging Face sign-in, or a Hugging Face token pasted in Settings. It is needed to publish, not to sign in.
_Avoid_: HF token (alone, it is one kind), sign-in token, API key
