"""c1d2e3f4a5b6: the resume Q&A is gone, and so are its schedules.

Needs a real Postgres: it runs with the rest of the suite via ``make test``.
"""

import datetime as dt

import pytest
from alembic import command
from sqlalchemy import create_engine, text

from server.tests.migrations.test_add_owners import _bound_waits, _cfg, _insert

BEFORE, AFTER = "b0c1d2e3f4a5", "c1d2e3f4a5b6"
WHEN = dt.datetime(2026, 1, 1)


@pytest.fixture
def before(make_database):
    """A database at the revision before the migration, with two admins: its
    URL and an engine on it."""
    url = make_database("migrations_retire_resume")
    _bound_waits(url)
    command.upgrade(_cfg(url), BEFORE)
    engine = create_engine(url)
    for user_id in ("u1", "u2"):
        _insert(
            engine,
            "users",
            id=user_id,
            email=f"{user_id}@x.io",
            role="admin",
            is_active=True,
            created_at=WHEN,
        )
    yield url, engine
    engine.dispose()


def _schedule(engine, job_id, scope):
    _insert(
        engine,
        "job_schedules",
        id=f"{job_id}-{scope}",
        owner_id="u1",
        job_id=job_id,
        scope=scope,
        options={},
        created_at=WHEN,
        updated_at=WHEN,
    )


def _rows(engine, query):
    with engine.connect() as conn:
        return sorted(tuple(row) for row in conn.execute(text(query)))


def test_the_resume_schedules_go_and_the_others_stay(before):
    url, engine = before
    _schedule(engine, "resume-qa", "r1")
    _schedule(engine, "resume-qa", "r2")
    _schedule(engine, "recipe", "rec-1")

    command.upgrade(_cfg(url), AFTER)

    assert _rows(engine, "SELECT job_id, scope FROM job_schedules") == [
        ("recipe", "rec-1")
    ]


def _run(engine, run_id, job_id, status, owner="u1"):
    _insert(
        engine,
        "job_runs",
        id=run_id,
        owner_id=owner,
        job_id=job_id,
        status=status,
        options={},
        started_at=WHEN,
    )


def test_an_unfinished_resume_run_is_cancelled_and_the_history_stays(before):
    """No worker claims a run of a job that is gone: left queued, it would
    hold one of its owner's active runs for good."""
    url, engine = before
    _run(engine, "queued", "resume-qa", "queued")
    # Another owner: one active run per owner and job (uq_job_runs_one_active).
    _run(engine, "running", "resume-qa", "running", owner="u2")
    _run(engine, "done", "resume-qa", "succeeded")
    _run(engine, "other", "recipe", "queued")

    command.upgrade(_cfg(url), AFTER)

    assert _rows(engine, "SELECT id, status FROM job_runs") == [
        ("done", "succeeded"),
        ("other", "queued"),
        ("queued", "cancelled"),
        ("running", "cancelled"),
    ]
    assert _rows(engine, "SELECT id FROM job_runs WHERE finished_at IS NOT NULL") == [
        ("queued",),
        ("running",),
    ]


def test_the_downgrade_brings_no_schedule_back(before):
    url, engine = before
    _schedule(engine, "resume-qa", "r1")
    command.upgrade(_cfg(url), AFTER)

    command.downgrade(_cfg(url), BEFORE)

    assert _rows(engine, "SELECT job_id FROM job_schedules") == []
