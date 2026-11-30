---
title: Jobs
---

# Jobs

The API **queues** dataset jobs; a worker (`python -m server.worker`, the `worker`
service) executes them, with the owner's own keys. Any number of workers can run
(`FOR UPDATE SKIP LOCKED`), and a worker only claims the runs of jobs it knows: one
older than a job (an old pod during a rolling deploy) leaves its runs queued for
a newer one. In the local stack the worker restarts on every source change, like
the API. A run whose worker dies becomes **interrupted** after two minutes and is
never re-run on its own. A worker runs `WORKER_CONCURRENCY` runs at once
(default `1`). SIGTERM drains for `WORKER_DRAIN_SECONDS`. Per-user quotas: `QUOTA_ACTIVE_RUNS`, `QUOTA_RUNS_PER_DAY`,
`QUOTA_DATASETS` (`0` = unlimited). A file or web page draft is made in its
request, without the worker: it does not count towards `QUOTA_RUNS_PER_DAY`.

Runs start from the app, or on a schedule set in it: a
[resume's dataset](./resume.md#your-resume-as-a-dataset) and a
[recipe](./recipes.md) can be regenerated every day, every
Monday or the 1st of every month at a time of day (UTC). The worker queues the
due runs with its sweep of stale ones (`job_schedules`, one row per user, job
and resume or recipe): with the owner's own keys, under the same
quotas, never two runs of a job at once, and once after a worker was down
rather than once per missed time. A schedule whose job already has a run in
progress (two recipes at the same time, say) is tried again every five
minutes until that run is done; one that can't be queued for another reason
(a model the endpoint no longer serves, a quota reached, an owner no longer
admin) waits for its next time, and its page says why under the schedule until
a run starts or the schedule is saved again. The build of a
[vector collection](./collections.md) is a job too, one at a time per user.
How the worker is deployed is in [Production](./production.md).

## Reviewing a Q&A draft

A Q&A job's draft (a [resume's dataset](./resume.md#your-resume-as-a-dataset))
is reviewed on its run's page, with three lists:

- **New**: the pairs generated this run, all included; untick one to leave it
  out.
- **Held out**: pairs whose answer is far from its source, left out; tick one
  to take it in.
- **Removed**: pairs of the published dataset this draft no longer has.
  Publishing deletes them.

Filters narrow the lists by category, source, text, low grounding, or pairs
that fail your quality rules (Quality page). The page also lists possible
duplicates — same question, close answers — with a button to leave the second
one out. **Edit**
rewrites the question or answer of a pair that goes out; the rewritten pair
gets the id of its new content and loses its grounding score, computed for
the model's answer. Pairs carried over from the published version are not
shown and can't be edited here.

**Publish to Hugging Face** pushes exactly what you reviewed, in one commit
(data, held-out pairs, manifest and card), then opens the dataset page.

The commit goes on top of the version the draft was built on. If the dataset
changed on the Hub in between (another draft published into it, an edit made
there), nothing is written: the draft stays as it is and a new run builds on
the current version. Rows the job did not generate, such as pairs added from a
file with **Add data**, are not its to remove: they stay in `train.jsonl` as
they are, after the job's pairs, and the card mentions them. A line of
`train.jsonl` that is not a JSON object stops the run, since skipping it would
delete it at the next publication; fix it on the Hub, or use *Full Refresh*.

| Route                              | Returns                                                     |
| ---------------------------------- | ----------------------------------------------------------- |
| `GET /jobs/runs/{run_id}`          | A run: its state, progress, result and draft preview        |
| `POST /jobs/runs/{run_id}/publish` | Publishes the reviewed draft: `exclude`, `promote`, `edits` |
| `GET /jobs/runs/{run_id}/checks`   | Near-duplicates and quality-rule failures of the draft      |

See [Datasets on Hugging Face](./datasets.md) for what happens once a draft is
published.
