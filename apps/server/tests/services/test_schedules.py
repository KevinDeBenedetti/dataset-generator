"""Job schedules (services/schedules.py): the presets' arithmetic, saving
the settings, and the worker's sweep that queues the due runs."""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import BaseModel, Field
from sqlalchemy.orm import sessionmaker

from server.jobs.registry import _HF_TOKEN, JOBS, JobSpec
from server.models.job_run import JobRun
from server.models.job_schedule import JobSchedule
from server.models.user import User
from server.services import jobs as jobs_service
from server.services import queue, schedules
from server.services.schedules import (
    ScheduleInputError,
    ScheduleNotFoundError,
    next_run,
    queue_due,
    upsert_schedule,
)
from server.tests.creds import FULL

OWNER = "owner-1"
OTHER = "owner-2"
OPTIONS = {"item_id": "r1", "target_repo": "kevin/item-qa"}

# The schedules' own job: scoped to one item of an account, on the server's
# keys (admin only), with an HF token and a model, like a draft job.
JOB_ID = "scheduled-item"


class ItemOptions(BaseModel):
    item_id: str = Field(..., max_length=64)
    target_repo: str = Field(..., pattern=r"^[\w.-]+/[\w.-]+$")
    publish: bool = False


async def _never_run(creds, options, model_ref, progress):  # pragma: no cover
    raise AssertionError("the sweep queues runs, it never runs them")


@pytest.fixture(autouse=True)
def scheduled_job(monkeypatch):
    monkeypatch.setitem(
        JOBS,
        JOB_ID,
        JobSpec(
            id=JOB_ID,
            title="Scheduled item",
            description="A job only the schedule tests run.",
            requires=(_HF_TOKEN,),
            uses_model=True,
            options=ItemOptions,
            runner=_never_run,
            listed=False,
            admin_only=True,
        ),
    )


def _utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


def _as_utc(value):
    # The database hands naive timestamps back (UTC by construction).
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


# --- when ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("every", "after", "expected"),
    [
        # Later today, else tomorrow.
        ("day", _utc(2026, 11, 10, 2, 0), _utc(2026, 11, 10, 3, 0)),
        ("day", _utc(2026, 11, 10, 3, 0), _utc(2026, 11, 11, 3, 0)),
        # 2026-11-10 is a Tuesday: the next Monday; on a Monday, later that day.
        ("week", _utc(2026, 11, 10, 2, 0), _utc(2026, 11, 16, 3, 0)),
        ("week", _utc(2026, 11, 16, 2, 0), _utc(2026, 11, 16, 3, 0)),
        ("week", _utc(2026, 11, 16, 3, 0), _utc(2026, 11, 23, 3, 0)),
        # The next 1st of a month, across the year too.
        ("month", _utc(2026, 11, 10, 2, 0), _utc(2026, 12, 1, 3, 0)),
        ("month", _utc(2026, 12, 1, 2, 0), _utc(2026, 12, 1, 3, 0)),
        ("month", _utc(2026, 12, 31, 23, 0), _utc(2027, 1, 1, 3, 0)),
    ],
)
def test_the_next_run_follows_the_calendar(every, after, expected):
    assert next_run(every, 3, 0, after) == expected


def test_a_naive_date_reads_as_utc():
    assert next_run("day", 3, 0, datetime(2026, 11, 10, 4, 0)) == _utc(
        2026, 11, 11, 3, 0
    )


def test_an_unknown_preset_is_refused():
    with pytest.raises(ScheduleInputError, match="Unknown preset"):
        next_run("hour", 3, 0, _utc(2026, 1, 1))


# --- saving ----------------------------------------------------------------------------


@pytest.fixture
def db(monkeypatch, test_engine):
    """One test database for the schedules, the jobs and the worker."""
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    @contextmanager
    def scoped():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    for module in (jobs_service, queue, schedules):
        monkeypatch.setattr(module, "get_scoped_db", scoped)
    monkeypatch.setattr(
        "server.services.credentials.resolve_credentials", lambda owner_id: FULL
    )
    # Your LLM, without the model defaults table.
    monkeypatch.setattr(
        "server.services.jobs.resolve_model",
        lambda override=None, user_id=None: override or "openai:chat-default",
    )
    monkeypatch.setattr("server.services.jobs.validate_ref", lambda ref, creds: ref)
    session = TestingSession()
    session.add(User(id=OWNER, email="owner1@test.local", role="admin"))
    session.add(User(id=OTHER, email="owner2@test.local", role="user"))
    session.commit()
    yield session
    session.close()


def test_saving_checks_the_options_and_sets_the_first_run(db):
    before = datetime.now(timezone.utc)
    saved = upsert_schedule(
        db, OWNER, JOB_ID, "r1", options=OPTIONS, every="day", at_hour=4
    )

    assert saved["options"] == {
        "item_id": "r1",
        "target_repo": "kevin/item-qa",
        "publish": False,
    }
    assert (saved["every"], saved["at_hour"], saved["at_minute"]) == ("day", 4, 0)
    assert saved["next_run_at"] > before and saved["next_run_at"].hour == 4
    assert saved["last_run"] is None
    assert schedules.get_schedule(db, OWNER, JOB_ID, "r1")["id"] == saved["id"]

    with pytest.raises(ScheduleInputError, match="preset"):
        upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS, every="hour")
    with pytest.raises(ScheduleInputError, match="hour"):
        upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS, at_hour=24)
    with pytest.raises(ScheduleInputError, match="pattern"):
        upsert_schedule(
            db,
            OWNER,
            JOB_ID,
            "r1",
            options={**OPTIONS, "target_repo": "no way"},
        )
    with pytest.raises(ScheduleInputError, match="Unknown job"):
        upsert_schedule(db, OWNER, "nope", "r1", options={})


def test_the_next_run_moves_only_with_the_timing(db):
    first = upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS, every="week")
    same = upsert_schedule(
        db, OWNER, JOB_ID, "r1", options=OPTIONS, every="week", publish=True
    )
    assert same["next_run_at"] == first["next_run_at"] and same["publish"] is True

    moved = upsert_schedule(
        db, OWNER, JOB_ID, "r1", options=OPTIONS, every="week", at_hour=5
    )
    assert moved["next_run_at"].hour == 5

    off = upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS, every=None)
    assert off["next_run_at"] is None and off["every"] is None
    assert db.query(JobSchedule).count() == 1  # one row per owner, job and scope


def test_schedules_belong_to_their_owner(db):
    upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS)
    with pytest.raises(ScheduleNotFoundError):
        schedules.get_schedule(db, OTHER, JOB_ID, "r1")
    with pytest.raises(ScheduleNotFoundError):
        schedules.delete_schedule(db, OTHER, JOB_ID, "r1")
    assert [s["scope"] for s in schedules.list_schedules(db, OWNER)] == ["r1"]
    assert schedules.list_schedules(db, OTHER) == []
    schedules.delete_schedule(db, OWNER, JOB_ID, "r1")
    assert db.query(JobSchedule).count() == 0


# --- the sweep ---------------------------------------------------------------------------


def _due(db, owner=OWNER, scope="r1", **values):
    saved = upsert_schedule(
        db, owner, JOB_ID, scope, options=OPTIONS, every="day", **values
    )
    row = db.get(JobSchedule, saved["id"])
    row.next_run_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()
    return row


def test_the_sweep_queues_a_due_run_once(db):
    row = _due(db, publish=True)
    now = datetime.now(timezone.utc)

    queued = queue_due(now)

    assert len(queued) == 1
    run = db.get(JobRun, queued[0])
    assert (run.owner_id, run.job_id, run.status) == (OWNER, JOB_ID, "queued")
    assert run.options["publish"] is True and run.options["item_id"] == "r1"
    assert run.model_ref == "openai:chat-default"
    db.refresh(row)
    assert row.last_run_id == run.id
    assert _as_utc(row.next_run_at) > now
    assert schedules.get_schedule(db, OWNER, JOB_ID, "r1")["last_run"] == {
        "id": run.id,
        "status": "queued",
    }
    # The tick is spent: the next sweep finds nothing.
    assert queue_due(now) == []


def test_the_sweep_skips_what_it_can_not_run_and_moves_on(db):
    busy = _due(db, scope="r1")
    other = _due(db, owner=OTHER, scope="r2")  # not an admin: never queued
    upsert_schedule(db, OWNER, JOB_ID, "manual", options=OPTIONS, every=None)
    now = datetime.now(timezone.utc)

    assert len(queue_due(now)) == 1  # OWNER's; the manual one is never due

    # A run of the job still in progress: not queued twice, tried again soon.
    busy.next_run_at = now - timedelta(minutes=1)
    db.commit()
    assert queue_due(now) == []
    db.refresh(busy)
    assert _as_utc(busy.next_run_at) == now + schedules.RETRY_BUSY
    db.refresh(other)
    assert other.last_run_id is None
    assert _as_utc(other.next_run_at) > now
    assert db.query(JobRun).count() == 1


def test_a_schedule_whose_job_is_busy_runs_once_the_other_run_is_done(db):
    """Two schedules of one job at the same time: the second waits a few
    minutes for the first run, not a whole day."""
    busy = _due(db, scope="r1")
    now = datetime.now(timezone.utc)
    [first] = queue_due(now)
    busy.next_run_at = now - timedelta(minutes=1)  # another tick, same minute
    db.commit()

    assert queue_due(now) == []
    db.refresh(busy)
    retry = _as_utc(busy.next_run_at)
    assert retry == now + schedules.RETRY_BUSY

    db.get(JobRun, first).status = "succeeded"
    db.commit()
    [second] = queue_due(retry)
    assert second != first
    db.refresh(busy)
    # Queued: back on the calendar, at its next regular time.
    assert _as_utc(busy.next_run_at) == schedules.next_run(
        "day", busy.at_hour, busy.at_minute, retry
    )


def test_a_retry_never_goes_past_the_next_regular_time(db):
    busy = _due(db, scope="r1")
    now = datetime.now(timezone.utc)
    queue_due(now)
    regular = schedules.next_run("day", busy.at_hour, busy.at_minute, now)
    late = regular - timedelta(minutes=1)
    busy.next_run_at = late
    db.commit()

    assert queue_due(late) == []
    db.refresh(busy)
    assert _as_utc(busy.next_run_at) <= schedules.next_run(
        "day", busy.at_hour, busy.at_minute, late
    )


def test_a_schedule_whose_time_has_not_come_waits(db):
    upsert_schedule(db, OWNER, JOB_ID, "r1", options=OPTIONS, every="day")
    assert queue_due(datetime.now(timezone.utc)) == []
    assert db.query(JobRun).count() == 0


# --- a tick that queued no run says why ------------------------------------------


def test_a_skipped_schedule_keeps_the_reason_until_it_runs_or_is_saved(db, monkeypatch):
    """A model the endpoint stopped serving: the schedule would be skipped
    every day with only a log line. Its reason stays on the schedule."""
    row = _due(db)
    now = datetime.now(timezone.utc)

    def gone(ref, creds):
        raise ValueError(f"Unknown model '{ref}'. Available: openai:other")

    monkeypatch.setattr("server.services.jobs.validate_ref", gone)
    assert queue_due(now) == []

    skipped = schedules.get_schedule(db, OWNER, JOB_ID, "r1")["skipped"]
    assert skipped["reason"].startswith("Unknown model 'openai:chat-default'")
    assert skipped["at"] == now.isoformat()

    # Stored in English, shown in the reader's language.
    from server.core.i18n import reset_locale, set_locale

    token = set_locale("fr")
    try:
        french = schedules.get_schedule(db, OWNER, JOB_ID, "r1")["skipped"]
    finally:
        reset_locale(token)
    assert french["reason"].startswith("Modèle inconnu")

    # The model is back: the next tick queues, and the reason goes.
    monkeypatch.setattr("server.services.jobs.validate_ref", lambda ref, creds: ref)
    row.next_run_at = now - timedelta(minutes=1)
    db.commit()
    assert len(queue_due(now)) == 1
    db.expire_all()
    assert schedules.get_schedule(db, OWNER, JOB_ID, "r1")["skipped"] is None


def test_saving_a_schedule_again_clears_what_stopped_it(db, monkeypatch):
    _due(db, owner=OTHER, scope="r2")  # not an admin: never queued
    queue_due(datetime.now(timezone.utc))
    db.expire_all()
    assert (
        "no longer an admin"
        in (schedules.get_schedule(db, OTHER, JOB_ID, "r2")["skipped"]["reason"])
    )

    saved = upsert_schedule(db, OTHER, JOB_ID, "r2", options=OPTIONS, every="day")
    assert saved["skipped"] is None


def test_a_schedule_waiting_for_a_run_in_progress_is_not_reported_as_skipped(db):
    busy = _due(db, scope="r1")
    now = datetime.now(timezone.utc)
    queue_due(now)
    busy.next_run_at = now - timedelta(minutes=1)
    db.commit()
    queue_due(now)  # its job is busy: tried again shortly
    db.expire_all()
    assert schedules.get_schedule(db, OWNER, JOB_ID, "r1")["skipped"] is None


def test_a_long_reason_is_cut(db, monkeypatch):
    _due(db)

    def gone(ref, creds):
        raise ValueError("Unknown model. Available: " + ", ".join(["m"] * 500))

    monkeypatch.setattr("server.services.jobs.validate_ref", gone)
    queue_due(datetime.now(timezone.utc))
    db.expire_all()
    reason = schedules.get_schedule(db, OWNER, JOB_ID, "r1")["skipped"]["reason"]
    assert len(reason) == schedules.MAX_SKIP_REASON_CHARS


def test_a_schedule_waits_while_its_owners_hf_token_does_not_work(db):
    from server.models.user_secret import UserSecret

    row = _due(db, scope="r1")
    db.add(
        UserSecret(
            user_id=OWNER,
            kind="hf_token",
            ciphertext="x",
            key_id="k",
            last_state="revoked",
        )
    )
    db.commit()
    assert queue_due(datetime.now(timezone.utc)) == []
    db.refresh(row)
    assert row.skipped["reason"] == "its owner's Hugging Face token no longer works"
    assert db.query(JobRun).count() == 0
