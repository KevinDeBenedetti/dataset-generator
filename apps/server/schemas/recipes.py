"""What a recipe's schedule and a Hub target accept (api/data_sources.py)."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from server.schemas.jobs import JobRunRef, ScheduleSkip

# A Hugging Face repo id, with or without its namespace (completed at
# generation time with the one saved in Settings).
HF_REPO_PATTERN = (
    r"^(?:[A-Za-z0-9][A-Za-z0-9._-]{0,95}/)?[A-Za-z0-9][A-Za-z0-9._-]{0,95}$"
)


class RecipeScheduleIn(BaseModel):
    """When a recipe's dataset regenerates by itself, and what a scheduled
    run does with its result."""

    every: Optional[Literal["day", "week", "month"]] = Field(
        None,
        description="Regenerate every day, week or month; null = only when you "
        "start it",
    )
    at_hour: int = Field(3, ge=0, le=23, description="Hour of a scheduled run (UTC)")
    at_minute: int = Field(0, ge=0, le=59, description="Minute of a scheduled run")
    publish: bool = Field(
        True,
        description="A scheduled run publishes what passes the checks and keeps "
        "the rest for review; off: it stops at a draft",
    )


class RecipeScheduleOut(RecipeScheduleIn):
    recipe_id: str
    next_run_at: Optional[datetime] = Field(
        None, description="When the worker queues the next run"
    )
    latest_run: Optional[JobRunRef] = Field(
        None, description="The most recent scheduled run"
    )
    skipped: Optional[ScheduleSkip] = Field(
        None, description="Why the latest scheduled time started no run, if so"
    )
    updated_at: datetime
