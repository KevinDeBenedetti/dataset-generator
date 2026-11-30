"""The dataset job catalogue (server/jobs/registry.py) and the background run
service (server/services/jobs.py)."""

import asyncio
from contextlib import contextmanager
from unittest.mock import AsyncMock, patch

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from types import SimpleNamespace
from typing import Optional

from pydantic import BaseModel, Field

from server.jobs import qa_build
from server.jobs import registry
from server.jobs.qa_build import (
    Draft,
    QADataset,
    QAPair,
)
from server.jobs.registry import (
    JOBS,
    JobOutcome,
    JobResult,
    JobSpec,
)
from server.core.config import config
from server.services import jobs as jobs_service
from server.services import queue
from server.tests.creds import FULL, NONE
from server.services.jobs import (
    RunConflictError,
    UnknownJobError,
    UnknownRunError,
    cancel_run,
    get_run,
    list_jobs,
    publish_run,
    start_run,
)

OWNER = "owner-1"
OTHER = "owner-2"  # a second user, who must never see OWNER's runs


def noop(done, total, label):
    pass


@pytest.fixture(autouse=True)
def jobs_model(monkeypatch):
    """Your LLM, without a DB."""
    monkeypatch.setattr(
        "server.services.jobs.resolve_model",
        lambda override=None, user_id=None: override or "openai:chat-default",
    )
    monkeypatch.setattr("server.services.jobs.validate_ref", lambda ref, creds: ref)


def _job(jobs, job_id):
    return next(j for j in jobs if j["id"] == job_id)


def _draft():
    kept = QAPair("Kept question?", "Kept.", "overview", repo="r", id="k1")
    new1 = QAPair("New question one?", "One.", "docs", repo="r", id="n1")
    new2 = QAPair("New question two?", "Two.", "docs", repo="r", id="n2")
    held = QAPair("Held question?", "Far.", "docs", repo="r", id="h1", grounding=0.2)
    dataset = QADataset(
        [kept, new1, new2], 0, [], kept=1, new=2, review=[held], new_ids=["n1", "n2"]
    )
    return Draft(dataset, "kevin", "ns/qa", False, "openai:chat-default")


# Two jobs of the catalogue's shapes, for the run machinery: one that stops at a
# draft (publish = FAKE.publish, replaced by the tests), one that publishes
# directly. The real jobs are started from their own pages.
FAKE = SimpleNamespace(publish=AsyncMock(return_value={"url": "https://hf.co/d"}))
DRAFT_JOB = "draft-job"
DIRECT_JOB = "direct-job"


class DraftJobOptions(BaseModel):
    max_repos: Optional[int] = Field(None, ge=1)
    full_refresh: bool = False


class DirectJobOptions(BaseModel):
    dry_run: bool = True


async def _never_ran(creds, options, model_ref, progress):  # pragma: no cover
    raise AssertionError("each test patches the runner it starts")


async def _publish_draft(creds, data, exclude, promote, edits):
    draft = registry._draft_from_dict(data)
    draft.dataset = draft.dataset.with_selection(exclude, promote, edits)
    result = await FAKE.publish(creds, draft)
    return JobResult(dry_run=False, url=result["url"])


@pytest.fixture(autouse=True)
def fake_jobs(monkeypatch):
    monkeypatch.setitem(
        JOBS,
        DRAFT_JOB,
        JobSpec(
            id=DRAFT_JOB,
            title="Draft job",
            description="Stops at a draft",
            requires=(),
            uses_model=True,
            options=DraftJobOptions,
            runner=_never_ran,
            publisher=_publish_draft,
            preview=registry._preview_qa_draft,
        ),
    )
    monkeypatch.setitem(
        JOBS,
        DIRECT_JOB,
        JobSpec(
            id=DIRECT_JOB,
            title="Direct job",
            description="Publishes directly",
            requires=(),
            uses_model=False,
            options=DirectJobOptions,
            runner=_never_ran,
        ),
    )


# --- catalogue ------------------------------------------------------------------


def test_only_listed_jobs_are_in_the_catalogue():
    listed = {j["id"] for j in list_jobs(OWNER, FULL)}
    assert listed == {DRAFT_JOB, DIRECT_JOB}
    assert not {"resume-qa", "recipe", "generation-draft"} & listed


def test_list_jobs_reports_what_to_add_in_settings_per_user():
    """The default model's provider credentials count; one user's settings
    never make a job look configured for another."""
    missing = _job(list_jobs(OTHER, NONE), DRAFT_JOB)
    assert missing["configured"] is False
    assert missing["missing"] == ["your API key (and endpoint)"]
    assert _job(list_jobs(OWNER, FULL), DRAFT_JOB)["configured"] is True
    assert _job(list_jobs(OWNER, FULL), DRAFT_JOB)["options_schema"]["properties"]


# --- queued runs and the worker ---------------------------------------------


@pytest.fixture
def db(monkeypatch, test_engine):
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    @contextmanager
    def scoped():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    monkeypatch.setattr(jobs_service, "get_scoped_db", scoped)
    monkeypatch.setattr(queue, "get_scoped_db", scoped)
    # Fast heart-beats so progress and cancellation show up quickly.
    monkeypatch.setattr(config, "worker_heartbeat_seconds", 0.02)
    monkeypatch.setattr(config, "worker_poll_seconds", 0.01)
    monkeypatch.setattr(config, "quota_active_runs", 0)
    monkeypatch.setattr(config, "quota_runs_per_day", 0)
    # The worker resolves the owner's credentials itself; record whose.
    resolved = []

    def resolve(owner_id):
        resolved.append(owner_id)
        return FULL

    monkeypatch.setattr("server.services.credentials.resolve_credentials", resolve)

    from server.models.user import User

    with scoped() as session:
        session.add(User(id=OWNER, email="owner1@test.local", role="user"))
        session.add(User(id=OTHER, email="owner2@test.local", role="user"))
        session.commit()
    return resolved


def _patch_runner(monkeypatch, job_id, runner):
    spec = JOBS[job_id]
    monkeypatch.setitem(JOBS, job_id, type(spec)(**{**spec.__dict__, "runner": runner}))


async def _wait(run_id, owner=OWNER):
    """Let a worker take queued runs until ``run_id`` is done."""
    while get_run(owner, run_id)["status"] in ("queued", "running"):
        if await queue.run_once() is None:
            await asyncio.sleep(0.01)
    return get_run(owner, run_id)


async def _until(predicate, timeout=2.0):  # noqa: ASYNC109 — a test helper's deadline
    loop = asyncio.get_running_loop()
    end = loop.time() + timeout
    while not predicate():
        assert loop.time() < end, "condition not reached"
        await asyncio.sleep(0.01)


async def test_a_worker_leaves_the_runs_of_a_job_it_does_not_know(db, monkeypatch):
    """A worker started before a job existed (a dev worker the code changed
    under, an old pod mid-deploy) leaves its runs queued for one that knows it,
    rather than failing them with "Unknown job" — and still runs the others."""

    async def runner(creds, options, model_ref, progress):
        return JobOutcome(JobResult(dry_run=True))

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    newer = await start_run(OWNER, FULL, DIRECT_JOB, {})
    known = await start_run(OWNER, FULL, DRAFT_JOB, {}, "openai:gpt-x")
    monkeypatch.delitem(JOBS, DIRECT_JOB)  # this worker predates it

    assert await queue.run_once("old-worker") == known["id"]  # the older run skipped
    assert get_run(OWNER, known["id"])["status"] == "succeeded"
    assert await queue.run_once("old-worker") is None
    left = get_run(OWNER, newer["id"])
    assert (left["status"], left["error"]) == ("queued", None)


async def test_unknown_job_and_bad_options(db):
    with pytest.raises(UnknownJobError):
        await start_run(OWNER, FULL, "nope", {})
    with pytest.raises(ValidationError):
        await start_run(OWNER, FULL, DRAFT_JOB, {"max_repos": 0})
    with pytest.raises(UnknownRunError):
        get_run(OWNER, "missing")


async def test_the_api_only_queues_a_worker_runs_it(db, monkeypatch):
    release = asyncio.Event()

    async def runner(creds, options, model_ref, progress):
        assert creds is FULL
        progress(1, 3, "repo-a")
        await release.wait()
        draft = _draft()
        return JobOutcome(
            JobResult(dry_run=True, metrics=[("New", 2)]),
            {
                "dataset": draft.dataset.to_dict(),
                "username": "kevin",
                "repo_id": "ns/qa",
            },
        )

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {"max_repos": 1}, "openai:gpt-x")
    assert run["status"] == "queued" and run["model_ref"] == "openai:gpt-x"
    # Nothing runs until a worker claims it.
    await asyncio.sleep(0.05)
    assert get_run(OWNER, run["id"])["status"] == "queued"
    # One run per job at a time — queued counts.
    with pytest.raises(RunConflictError):
        await start_run(OWNER, FULL, DRAFT_JOB, {})

    worker = asyncio.create_task(queue.run_once("w1"))
    await _until(
        lambda: (get_run(OWNER, run["id"])["progress"] or {}).get("label") == "repo-a"
    )
    live = get_run(OWNER, run["id"])
    assert live["status"] == "running"
    assert live["progress"] == {"done": 1, "total": 3, "label": "repo-a"}
    release.set()
    await worker

    done = get_run(OWNER, run["id"])
    assert done["status"] == "succeeded" and done["progress"] is None
    assert [p["id"] for p in done["preview"]["new"]] == ["n1", "n2"]
    assert db == [OWNER]  # the owner's credentials, resolved by the worker
    assert list_jobs(OWNER, FULL)[0]["latest_run"] == {
        "id": run["id"],
        "status": "succeeded",
    }

    with patch.object(
        FAKE,
        "publish",
        new=AsyncMock(return_value={"url": "https://huggingface.co/datasets/ns/qa"}),
    ):
        published = await publish_run(OWNER, FULL, run["id"], exclude=["n1"])
    assert published["status"] == "published"
    with pytest.raises(RunConflictError):
        await publish_run(OWNER, FULL, run["id"])  # already published


async def test_two_publishes_of_one_draft_only_publish_once(db, monkeypatch):
    run = await _finished_draft_run(monkeypatch, OWNER)
    gate = asyncio.Event()

    async def slow_publish(creds, draft):
        await gate.wait()
        return {"url": "https://huggingface.co/datasets/ns/qa"}

    with patch.object(FAKE, "publish", new=slow_publish):
        first = asyncio.create_task(publish_run(OWNER, FULL, run["id"]))
        await _until(lambda: get_run(OWNER, run["id"])["status"] == "publishing")
        with pytest.raises(RunConflictError):
            await publish_run(OWNER, FULL, run["id"])
        gate.set()
        assert (await first)["status"] == "published"


async def test_a_failed_publish_can_be_retried(db, monkeypatch):
    run = await _finished_draft_run(monkeypatch, OWNER)
    with patch.object(
        FAKE,
        "publish",
        new=AsyncMock(side_effect=RuntimeError("hub down")),
    ):
        with pytest.raises(RuntimeError):
            await publish_run(OWNER, FULL, run["id"])
    assert get_run(OWNER, run["id"])["status"] == "succeeded"


async def test_a_publish_cancelled_after_its_claim_can_be_retried(db, monkeypatch):
    # The request is cancelled (client gone, shutdown) as soon as the draft is
    # claimed: the cancellation lands at publish_run's next await, which must
    # already be inside the try that hands the run back.
    run = await _finished_draft_run(monkeypatch, OWNER)
    loop = asyncio.get_running_loop()
    publishing = []
    take_draft = jobs_service._take_draft

    def claim_then_cancel(owner_id, run_id):
        claimed = take_draft(owner_id, run_id)
        loop.call_soon_threadsafe(publishing[0].cancel)
        return claimed

    monkeypatch.setattr(jobs_service, "_take_draft", claim_then_cancel)

    async def never(creds, draft):
        await asyncio.Event().wait()

    with patch.object(FAKE, "publish", new=never):
        publishing.append(asyncio.create_task(publish_run(OWNER, FULL, run["id"])))
        with pytest.raises(asyncio.CancelledError):
            await publishing[0]
    assert get_run(OWNER, run["id"])["status"] == "succeeded"


async def test_failed_run_records_the_error(db, monkeypatch):
    async def runner(creds, options, model_ref, progress):
        raise qa_build.JobError("HF_TOKEN is required")

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    done = await _wait(run["id"])
    assert done["status"] == "failed" and done["error"] == "HF_TOKEN is required"
    with pytest.raises(RunConflictError):
        await publish_run(OWNER, FULL, run["id"])


async def test_direct_run_records_its_url(db, monkeypatch):
    async def runner(creds, options, model_ref, progress):
        return JobOutcome(JobResult(dry_run=False, url="https://hf.co/datasets/c"))

    _patch_runner(monkeypatch, DIRECT_JOB, runner)
    run = await start_run(OWNER, FULL, DIRECT_JOB, {"dry_run": False})
    done = await _wait(run["id"])
    assert done["status"] == "succeeded" and done["has_draft"] is False
    assert done["published_url"] == "https://hf.co/datasets/c"


async def test_a_queued_run_is_cancelled_at_once(db, monkeypatch):
    _patch_runner(monkeypatch, DRAFT_JOB, AsyncMock(side_effect=AssertionError("ran")))
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})

    assert cancel_run(OWNER, run["id"])["status"] == "cancelled"
    assert await queue.run_once() is None  # nothing left to claim
    with pytest.raises(RunConflictError):
        cancel_run(OWNER, run["id"])


async def test_a_running_run_is_stopped_by_its_worker(db, monkeypatch):
    stopped = asyncio.Event()

    async def runner(creds, options, model_ref, progress):
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            stopped.set()
            raise

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    worker = asyncio.create_task(queue.run_once())
    await _until(lambda: get_run(OWNER, run["id"])["status"] == "running")

    assert cancel_run(OWNER, run["id"])["cancel_requested"] is True
    await asyncio.wait_for(worker, 2)
    assert stopped.is_set()
    assert get_run(OWNER, run["id"])["status"] == "cancelled"


def _row(job_id=DRAFT_JOB, owner=OWNER, status="running", **fields):
    from server.models.job_run import JobRun

    with jobs_service.get_scoped_db() as db:
        row = JobRun(owner_id=owner, job_id=job_id, status=status, options={}, **fields)
        db.add(row)
        db.commit()
        return row.id


def test_a_run_whose_worker_died_is_interrupted_not_rerun(db):
    from datetime import datetime, timedelta, timezone

    old = datetime.now(timezone.utc) - timedelta(minutes=10)
    dead = _row(heartbeat_at=old, claimed_by="gone")
    alive = _row(DIRECT_JOB, heartbeat_at=datetime.now(timezone.utc), claimed_by="w")

    assert queue.reap_stale(stale_after=120) == 1
    interrupted = get_run(OWNER, dead)
    assert interrupted["status"] == "interrupted" and "stopped" in interrupted["error"]
    assert get_run(OWNER, alive)["status"] == "running"
    assert queue.claim_next("w2") is None  # interrupted is never claimed again


def test_a_publication_that_died_is_handed_back(db):
    from datetime import datetime, timedelta, timezone

    old = datetime.now(timezone.utc) - timedelta(minutes=10)
    died = _row(status="publishing", heartbeat_at=old, draft={})
    legacy = _row(status="publishing", heartbeat_at=None, draft={})
    alive = _row(status="publishing", heartbeat_at=datetime.now(timezone.utc), draft={})

    assert queue.reap_stale(stale_after=120) == 2
    assert get_run(OWNER, died)["status"] == "succeeded"
    assert get_run(OWNER, legacy)["status"] == "succeeded"
    assert get_run(OWNER, alive)["status"] == "publishing"


async def test_publishing_keeps_a_heartbeat(db, monkeypatch):
    from server.models.job_run import JobRun

    monkeypatch.setattr(config, "worker_heartbeat_seconds", 0.01)
    run = await _finished_draft_run(monkeypatch, OWNER)
    gate = asyncio.Event()

    async def slow_publish(creds, draft):
        await gate.wait()
        return {"url": "https://huggingface.co/datasets/ns/qa"}

    def heartbeat():
        with jobs_service.get_scoped_db() as db:
            row = db.get(JobRun, run["id"])
            assert row is not None
            return row.heartbeat_at

    with patch.object(FAKE, "publish", new=slow_publish):
        task = asyncio.create_task(publish_run(OWNER, FULL, run["id"]))
        await _until(lambda: get_run(OWNER, run["id"])["status"] == "publishing")
        first = heartbeat()
        await _until(lambda: heartbeat() != first)  # refreshed while publishing
        gate.set()
        assert (await task)["status"] == "published"


async def test_an_interrupted_run_frees_the_slot(db, monkeypatch):
    _row(status="interrupted")
    _patch_runner(
        monkeypatch,
        DRAFT_JOB,
        AsyncMock(return_value=JobOutcome(JobResult(dry_run=True))),
    )
    assert (await start_run(OWNER, FULL, DRAFT_JOB, {}))["status"] == "queued"


def test_two_workers_never_claim_the_same_run(db):
    first = _row(status="queued")
    second = _row(DIRECT_JOB, status="queued")

    claims = [queue.claim_next("w1"), queue.claim_next("w2"), queue.claim_next("w3")]

    assert sorted(c for c in claims if c) == sorted([first, second])
    assert claims[2] is None
    assert get_run(OWNER, first)["status"] == "running"


async def test_a_worker_only_finishes_runs_it_still_owns(db, monkeypatch):
    """Reaped while it hung: the late result must not resurrect the run."""
    release = asyncio.Event()

    async def runner(creds, options, model_ref, progress):
        await release.wait()
        return JobOutcome(JobResult(dry_run=True))

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    worker = asyncio.create_task(queue.run_once("slow"))
    await _until(lambda: get_run(OWNER, run["id"])["status"] == "running")
    with jobs_service.get_scoped_db() as session:
        from server.models.job_run import JobRun

        session.get(JobRun, run["id"]).status = "interrupted"
        session.commit()
    release.set()
    await asyncio.wait_for(worker, 2)
    assert get_run(OWNER, run["id"])["status"] == "interrupted"


async def test_stopping_a_worker_drains_its_current_run(db, monkeypatch):
    release = asyncio.Event()

    async def runner(creds, options, model_ref, progress):
        await release.wait()
        return JobOutcome(JobResult(dry_run=True))

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    monkeypatch.setattr(config, "worker_drain_seconds", 2)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    stop = asyncio.Event()
    loop = asyncio.create_task(queue.run_forever(stop))
    await _until(lambda: get_run(OWNER, run["id"])["status"] == "running")

    stop.set()  # SIGTERM
    await asyncio.sleep(0.05)
    assert not loop.done()  # still draining
    release.set()
    await asyncio.wait_for(loop, 2)
    assert get_run(OWNER, run["id"])["status"] == "succeeded"


async def test_quotas_on_active_and_daily_runs(db, monkeypatch):
    from server.services.jobs import QuotaExceededError

    _patch_runner(
        monkeypatch,
        DRAFT_JOB,
        AsyncMock(return_value=JobOutcome(JobResult(dry_run=True))),
    )
    _patch_runner(
        monkeypatch,
        DIRECT_JOB,
        AsyncMock(return_value=JobOutcome(JobResult(dry_run=True))),
    )
    monkeypatch.setattr(config, "quota_active_runs", 1)
    await start_run(OWNER, FULL, DRAFT_JOB, {})
    with pytest.raises(QuotaExceededError, match="in progress"):
        await start_run(OWNER, FULL, DIRECT_JOB, {})
    # Someone else's runs don't count against you.
    await start_run(OTHER, FULL, DIRECT_JOB, {})

    monkeypatch.setattr(config, "quota_active_runs", 0)
    monkeypatch.setattr(config, "quota_runs_per_day", 2)
    corpus = await start_run(OWNER, FULL, DIRECT_JOB, {})
    await _wait(corpus["id"])  # finished, but still counts for the day
    with pytest.raises(QuotaExceededError, match="Daily limit"):
        await start_run(OWNER, FULL, DIRECT_JOB, {})


def test_the_database_refuses_a_second_active_run(db):
    from sqlalchemy.exc import IntegrityError

    _row(DRAFT_JOB)
    with pytest.raises(IntegrityError):
        _row(DRAFT_JOB, status="queued")  # queued counts as active
    _row(DIRECT_JOB, status="queued")
    _row(DRAFT_JOB, status="succeeded")


async def test_losing_the_insert_race_is_a_conflict_not_a_crash(db, monkeypatch):
    """Two requests pass the in-memory check together: the unique index lets one
    insert win and the loser must surface as a clean conflict."""
    from server.models.job_run import JobRun

    _row(DRAFT_JOB)  # the winner, from "another process"
    real_scope = jobs_service.get_scoped_db

    class RacySession:
        """Its first look for an active run comes back empty (the stale check)."""

        def __init__(self, real):
            self._real, self._blind = real, True

        def query(self, *entities):
            if self._blind and entities and entities[0] is JobRun:
                self._blind = False

                class Nothing:
                    def filter(self, *_):
                        return self

                    def first(self):
                        return None

                return Nothing()
            return self._real.query(*entities)

        def __getattr__(self, name):
            return getattr(self._real, name)

    @contextmanager
    def racy():
        with real_scope() as session:
            yield RacySession(session)

    monkeypatch.setattr(jobs_service, "get_scoped_db", racy)
    with pytest.raises(RunConflictError):
        await start_run(OWNER, FULL, DRAFT_JOB, {})


# --- isolation between users --------------------------------------------------


async def _finished_draft_run(monkeypatch, owner):
    async def runner(creds, options, model_ref, progress):
        draft = _draft()
        return JobOutcome(
            JobResult(dry_run=True),
            {
                "dataset": draft.dataset.to_dict(),
                "username": "kevin",
                "repo_id": "ns/qa",
            },
        )

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(owner, FULL, DRAFT_JOB, {})
    await _wait(run["id"], owner)
    return run


async def test_a_run_of_another_user_looks_like_it_does_not_exist(db, monkeypatch):
    run = await _finished_draft_run(monkeypatch, OWNER)

    assert get_run(OWNER, run["id"])["status"] == "succeeded"
    for action in (
        lambda: get_run(OTHER, run["id"]),
        lambda: cancel_run(OTHER, run["id"]),
    ):
        with pytest.raises(UnknownRunError):
            action()
    with pytest.raises(UnknownRunError):
        await publish_run(OTHER, FULL, run["id"])


async def test_a_stranger_cannot_publish_your_draft(db, monkeypatch):
    run = await _finished_draft_run(monkeypatch, OWNER)

    with (
        patch.object(FAKE, "publish", new=AsyncMock()) as publish,
        pytest.raises(UnknownRunError),
    ):
        await publish_run(OTHER, FULL, run["id"])
    publish.assert_not_called()
    assert get_run(OWNER, run["id"])["status"] == "succeeded"


async def test_the_latest_run_shown_in_the_catalogue_is_your_own(db, monkeypatch):
    mine = await _finished_draft_run(monkeypatch, OWNER)

    assert list_jobs(OWNER, FULL)[0]["latest_run"] == {
        "id": mine["id"],
        "status": "succeeded",
    }
    assert list_jobs(OTHER, FULL)[0]["latest_run"] is None


async def test_each_run_executes_with_its_owners_credentials(db, monkeypatch):
    _patch_runner(
        monkeypatch,
        DRAFT_JOB,
        AsyncMock(return_value=JobOutcome(JobResult(dry_run=True))),
    )
    mine = await start_run(OWNER, FULL, DRAFT_JOB, {})
    theirs = await start_run(OTHER, FULL, DRAFT_JOB, {})  # not the same user
    await _wait(mine["id"])
    await _wait(theirs["id"], OTHER)
    assert sorted(db) == sorted([OWNER, OTHER])


def test_the_database_allows_one_active_run_per_user_and_job_only(db):
    from sqlalchemy.exc import IntegrityError

    _row(DRAFT_JOB, OWNER)
    _row(DRAFT_JOB, OTHER)  # another owner: fine
    with pytest.raises(IntegrityError):
        _row(DRAFT_JOB, OWNER)


async def test_a_key_echoed_in_an_error_is_not_stored_on_the_run(db, monkeypatch):
    leaked = "sk-canary-0123456789abcdefABCDEF"

    async def runner(creds, options, model_ref, progress):
        raise RuntimeError(f"401 Incorrect API key provided: {leaked}")

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    done = await _wait(run["id"])

    assert done["status"] == "failed"
    assert leaked not in done["error"]
    assert "Incorrect API key provided" in done["error"]


async def test_a_heartbeat_that_fails_once_leaves_the_run_supervised(db, monkeypatch):
    """A database blip on one heartbeat: the worker keeps watching the run and
    records how it ends, instead of abandoning it to the stale-run sweep."""
    release = asyncio.Event()

    async def runner(creds, options, model_ref, progress):
        await release.wait()
        return JobOutcome(JobResult(dry_run=True, metrics=[("Pairs", 3)]))

    _patch_runner(monkeypatch, DRAFT_JOB, runner)
    real_beat = queue._beat
    failures = []

    def beat(run_id, worker, progress):
        if not failures:
            failures.append(run_id)
            raise OperationalError("UPDATE job_runs", {}, Exception("connection reset"))
        return real_beat(run_id, worker, progress)

    monkeypatch.setattr(queue, "_beat", beat)
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    execute = asyncio.create_task(queue.run_once("worker-1"))
    await _until(lambda: bool(failures))
    await asyncio.sleep(0.1)  # a few more heartbeats
    assert not execute.done()  # still supervising

    release.set()
    await asyncio.wait_for(execute, 2)
    done = get_run(OWNER, run["id"])
    assert done["status"] == "succeeded"
    assert done["result"]["metrics"] == [["Pairs", 3]]


async def test_a_stale_run_sweep_that_fails_once_keeps_the_worker_running(
    db, monkeypatch
):
    """The sweep of stale runs fails on a database blip like the other sweeps
    do: logged, tried again next time, and the loop goes on claiming."""
    real_reap = queue.reap_stale
    failures = []

    def reap():
        if not failures:
            failures.append(True)
            raise OperationalError("UPDATE job_runs", {}, Exception("connection reset"))
        return real_reap()

    monkeypatch.setattr(queue, "reap_stale", reap)
    _patch_runner(
        monkeypatch,
        DRAFT_JOB,
        AsyncMock(return_value=JobOutcome(JobResult(dry_run=True))),
    )
    run = await start_run(OWNER, FULL, DRAFT_JOB, {})
    stop = asyncio.Event()
    loop = asyncio.create_task(queue.run_forever(stop))
    await _until(lambda: get_run(OWNER, run["id"])["status"] == "succeeded")

    assert failures and not loop.done()
    stop.set()
    await asyncio.wait_for(loop, 2)
