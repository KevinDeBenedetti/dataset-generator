"""retire the GitHub datasets: drop dataset_recipes and their schedules

Revision ID: b0c1d2e3f4a5
Revises: f7a8b9c0d1e2
Create Date: 2026-11-30

The GitHub page is gone, with what it ran: the GitHub Q&A
(``github-personal``), its recipes (``github-recipe``, the ``dataset_recipes``
table) and the knowledge corpus (``knowledge-corpus``). Their schedules are
deleted, or the worker would queue runs of jobs that no longer exist; their
past runs stay in the history. The GitHub tokens users saved are deleted too:
nothing reads them any more.

The downgrade recreates an empty ``dataset_recipes`` table; the schedules and
tokens it deleted are not brought back.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b0c1d2e3f4a5"
down_revision: Union[str, Sequence[str], None] = "f7a8b9c0d1e2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

RETIRED_JOBS = ("github-personal", "github-recipe", "knowledge-corpus")


def upgrade() -> None:
    schedules = sa.table("job_schedules", sa.column("job_id", sa.String()))
    op.execute(schedules.delete().where(schedules.c.job_id.in_(RETIRED_JOBS)))
    secrets = sa.table("user_secrets", sa.column("kind", sa.String()))
    op.execute(secrets.delete().where(secrets.c.kind == "github_token"))
    op.drop_index("ix_dataset_recipes_owner_id", table_name="dataset_recipes")
    op.drop_table("dataset_recipes")


def downgrade() -> None:
    op.create_table(
        "dataset_recipes",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("owner_id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("target_repo", sa.String(), nullable=False),
        sa.Column(
            "include_profile",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column("sources", sa.JSON(), nullable=False),
        sa.Column("model_ref", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("owner_id", "name", name="uq_dataset_recipes_owner_name"),
    )
    op.create_index(
        "ix_dataset_recipes_owner_id", "dataset_recipes", ["owner_id"], unique=False
    )
