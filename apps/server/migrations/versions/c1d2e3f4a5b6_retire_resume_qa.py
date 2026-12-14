"""retire the resume Q&A: delete its schedules, cancel its unfinished runs

Revision ID: c1d2e3f4a5b6
Revises: b0c1d2e3f4a5
Create Date: 2026-12-13

The Resume page is gone, with the Reactive Resume reader and the job it ran
(``resume-qa``). Its schedules are deleted, or the worker would keep trying
to queue runs of a job that no longer exists; a run still queued or running
is cancelled, and its past runs stay in the history. Nothing was stored per
user for it: the Reactive Resume URL and key were server settings.

The downgrade brings no schedule back and leaves the cancelled runs cancelled.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c1d2e3f4a5b6"
down_revision: Union[str, Sequence[str], None] = "b0c1d2e3f4a5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

RETIRED_JOB = "resume-qa"


def upgrade() -> None:
    schedules = sa.table("job_schedules", sa.column("job_id", sa.String()))
    op.execute(schedules.delete().where(schedules.c.job_id == RETIRED_JOB))
    # No worker claims a run of a job that is gone: one left queued or running
    # would hold one of its owner's active runs for good.
    runs = sa.table(
        "job_runs",
        sa.column("job_id", sa.String()),
        sa.column("status", sa.String()),
        sa.column("finished_at", sa.DateTime()),
        sa.column("progress", sa.JSON()),
    )
    op.execute(
        runs.update()
        .where(runs.c.job_id == RETIRED_JOB)
        .where(runs.c.status.in_(("queued", "running")))
        .values(status="cancelled", finished_at=sa.func.now(), progress=None)
    )


def downgrade() -> None:
    pass
