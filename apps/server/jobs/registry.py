"""Catalogue of dataset jobs — one entry per job, shared by the API and the UI.

Each job is defined in code (a :class:`JobSpec`): what it needs from the
environment, the options it accepts (a pydantic model, served as JSON schema),
whether it calls a model, and how to run it. A run is queued by the API and executed by a worker, on demand only.
Adding a job = adding an entry to :data:`JOBS`.

A job either publishes directly (``publisher`` is None), or produces a
*draft*: the run generates and stops, the user reviews the result, and
``publisher`` pushes that exact draft — nothing is regenerated.
"""

from dataclasses import dataclass
from typing import (
    Any,
    Awaitable,
    Callable,
    Dict,
    List,
    Literal,
    Optional,
    Sequence,
    Tuple,
    Type,
)

from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from server.services.credentials import HF_TOKEN, Credentials
from server.jobs import qa_build
from server.jobs import resume_qa as resume_qa_job
from server.schemas.recipes import HF_REPO_PATTERN
from server.services import collections as vector_collections
from server.services.collections import COLLECTION_JOB_ID
from server.services.drafts import GENERATION_JOB_ID

# The jobs raise qa_build.JobError for anything the caller can act on.
JOB_ERRORS: Tuple[Type[Exception], ...] = (qa_build.JobError,)

# (done, total, label) — e.g. repos generated so far.
ProgressFn = Callable[[int, int, str], None]


class JobResult(BaseModel):
    """What every job reports back, whatever it does."""

    dry_run: bool
    url: Optional[str] = Field(None, description="Published dataset URL, if any")
    metrics: List[Tuple[str, Any]] = Field(
        default_factory=list, description="(label, value) pairs, in display order"
    )
    errors: List[str] = Field(default_factory=list)


@dataclass
class JobOutcome:
    result: JobResult
    # JSON-safe unpublished output, for jobs with a publisher.
    draft: Optional[Dict[str, Any]] = None
    # The run's final status when not "succeeded" (a run that published itself).
    status: Optional[str] = None


# --- shared --------------------------------------------------------------------


# The option a schedule sets on its runs (services/schedules.py): the Jobs page
# never offers it, a run started by hand stops at a draft.
SCHEDULED_PUBLISH = Field(
    False,
    description="Publish what passes the checks at once and keep the doubtful "
    "pairs as a draft (a scheduled run); off: stop at a draft",
)


def _qa_metrics(stats: Dict[str, Any]) -> List[Tuple[str, Any]]:
    metrics: List[Tuple[str, Any]] = [
        ("Pairs", stats["records"]),
        ("Kept", stats["kept"]),
        ("New", stats["new"]),
        ("Dropped", stats["dropped"]),
        ("Rephrasings rejected", stats["semantic_duplicates"]),
        ("To review", stats["review"]),
        ("Removed", stats.get("removed", 0)),
        ("Model", stats["model"]),
    ]
    # What the embedding checks did — absent from drafts made before they were
    # recorded (qa_build.embedding_summary).
    if stats.get("embedding_checks") is not None:
        metrics += [
            ("Embedding model", stats.get("embedding_model") or "none"),
            ("Embedding checks", stats["embedding_checks"]),
        ]
    return metrics


def _draft_to_dict(draft: qa_build.Draft) -> Dict[str, Any]:
    return {
        "dataset": draft.dataset.to_dict(),
        "username": draft.username,
        "repo_id": draft.repo_id,
        "full_refresh": draft.full_refresh,
        "model_ref": draft.model_ref,
        "base_commit": draft.base_commit,
    }


def _draft_from_dict(data: Dict[str, Any]) -> qa_build.Draft:
    return qa_build.Draft(
        dataset=qa_build.QADataset.from_dict(data["dataset"]),
        username=data["username"],
        repo_id=data["repo_id"],
        full_refresh=data.get("full_refresh", False),
        model_ref=data.get("model_ref", ""),
        base_commit=data.get("base_commit"),
    )


def _preview_qa_draft(data: Dict[str, Any]) -> Dict[str, Any]:
    dataset = data["dataset"]
    new_ids = set(dataset.get("new_ids", []))
    return {
        "repo_id": data.get("repo_id"),
        "kept": dataset.get("kept", 0),
        "new": [p for p in dataset.get("pairs", []) if p.get("id") in new_ids],
        "review": list(dataset.get("review", [])),
        "removed": list(dataset.get("removed", [])),
    }


# --- resume-qa -----------------------------------------------------------------
# Q&A pairs from one resume on Reactive Resume (jobs/resume_qa.py): started and
# scheduled from the Resume page (api/resumes.py, services/schedules.py), never
# by POST /jobs/{id}/run. Admins only: the resume is read with the server's key.


class ResumeQAOptions(BaseModel):
    """What a resume's dataset is generated from and into — saved per resume
    by the Resume page (services/schedules.py), copied into each run."""

    resume_id: str = Field(..., max_length=64, pattern=r"^[A-Za-z0-9_-]{1,64}$")
    title: str = Field(
        "", max_length=200, description="The resume's name, for the drafts list"
    )
    target_repo: str = Field(
        ...,
        max_length=193,
        pattern=HF_REPO_PATTERN,
        description="Hugging Face dataset it publishes to ('namespace/name' or 'name')",
    )
    language: Literal["auto", "en", "fr"] = Field(
        "auto", description="The pairs' language; auto: the resume's own"
    )
    full_refresh: bool = Field(
        False, description="Ignore the published version and regenerate every item"
    )
    publish: bool = Field(
        False,
        description="Publish what passes the checks at once and keep the rest "
        "for review (what a scheduled run does); off: stop at a draft",
    )


async def _run_resume_qa(
    creds: Credentials,
    options: BaseModel,
    model_ref: Optional[str],
    progress: ProgressFn,
) -> JobOutcome:
    if not isinstance(options, ResumeQAOptions):
        raise TypeError(f"Expected ResumeQAOptions, got {type(options).__name__}")
    draft = await resume_qa_job.generate(
        creds,
        options.resume_id,
        options.target_repo,
        language=options.language,
        full_refresh=options.full_refresh,
        model_ref=model_ref,
        on_progress=progress,
    )
    metrics = _qa_metrics(draft.stats())
    errors = draft.dataset.errors
    if resume_qa_job.unchanged(draft):
        # Nothing moved since the published version: no model call was made,
        # and there is nothing to review or publish.
        return JobOutcome(
            result=JobResult(
                dry_run=True,
                metrics=[("Unchanged", "the resume hasn't changed"), *metrics],
                errors=errors,
            )
        )
    if not options.publish:
        return JobOutcome(
            result=JobResult(dry_run=True, metrics=metrics, errors=errors),
            draft=_draft_to_dict(draft),
        )
    # A scheduled run: what passed the checks is published now; the pairs held
    # out for review stay a draft, published on top once reviewed.
    result = await resume_qa_job.publish(creds, draft)
    return JobOutcome(
        result=JobResult(
            dry_run=False, url=result["url"], metrics=metrics, errors=errors
        ),
        draft=_draft_to_dict(draft) if draft.dataset.review else None,
    )


async def _publish_resume_qa(
    creds: Credentials,
    data: Dict[str, Any],
    exclude: Sequence[str],
    promote: Sequence[str],
    edits: Dict[str, Dict[str, str]],
) -> JobResult:
    draft = _draft_from_dict(data)
    draft.dataset = draft.dataset.with_selection(exclude, promote, edits)
    result = await resume_qa_job.publish(creds, draft)
    return JobResult(
        dry_run=False,
        url=result["url"],
        metrics=_qa_metrics(draft.stats()),
        errors=draft.dataset.errors,
    )


# --- generation-draft ---------------------------------------------------------
# A file or URL generation kept as a draft (services/drafts.py): inserted
# finished by the generate routes, never queued — only reviewed and published.


class GenerationDraftOptions(BaseModel):
    title: str = ""
    target_repo: str = ""
    source: str = ""


async def _run_generation_draft(
    creds: Credentials,
    options: BaseModel,
    model_ref: Optional[str],
    progress: ProgressFn,
) -> JobOutcome:  # pragma: no cover — these runs are created finished
    raise qa_build.JobError("A generation draft is created by the generate routes")


def _preview_generation(data: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "repo_id": data.get("repo_id"),
        "kept": data.get("kept", 0),
        "new": list(data.get("pairs") or []),
        "review": [],
        "removed": [],
    }


async def _publish_generation(
    creds: Credentials,
    data: Dict[str, Any],
    exclude: Sequence[str],
    promote: Sequence[str],
    edits: Dict[str, Dict[str, str]],
) -> JobResult:
    from server.services.drafts import publish_generation_draft
    from server.services.hub_repo import HubRepoError

    try:
        result = await run_in_threadpool(
            publish_generation_draft, creds, data, list(exclude), edits
        )
    except (ValueError, HubRepoError) as exc:
        raise qa_build.JobError(str(exc)) from exc
    return JobResult(
        dry_run=False,
        url=result["url"],
        metrics=[("Published", result["pairs"]), ("New", result["new"])],
    )


# --- vector-collection --------------------------------------------------------
# Embeds a split of a Hub dataset into Qdrant (services/collections.py): queued
# by POST /collections and /collections/{id}/build, never by POST /jobs/{id}/run.


class VectorCollectionOptions(BaseModel):
    collection_id: str = Field(..., max_length=64)


async def _run_vector_collection(
    creds: Credentials,
    options: BaseModel,
    model_ref: Optional[str],
    progress: ProgressFn,
) -> JobOutcome:
    if not isinstance(options, VectorCollectionOptions):
        raise TypeError(
            f"Expected VectorCollectionOptions, got {type(options).__name__}"
        )
    built = await vector_collections.build(creds, options.collection_id, progress)
    return JobOutcome(
        JobResult(
            dry_run=False,
            metrics=[
                ("Points", built["points"]),
                ("Empty rows skipped", built["skipped"]),
                ("Dimensions", built["vector_size"]),
                ("Model", built["model"]),
                ("Commit", built["sha"][:7]),
            ],
        )
    )


# --- catalogue ----------------------------------------------------------------

_HF_TOKEN = ("your Hugging Face token", lambda c: c.has(HF_TOKEN))


@dataclass(frozen=True)
class JobSpec:
    id: str
    title: str
    description: str
    # What the job needs from the user's settings: (label, predicate) — shown as
    # "add X in Settings" when the predicate is false for the user's credentials.
    requires: Tuple[Tuple[str, Callable[[Credentials], bool]], ...]
    uses_model: bool
    options: Type[BaseModel]
    runner: Callable[
        [Credentials, BaseModel, Optional[str], ProgressFn], Awaitable[JobOutcome]
    ]
    # Set for draft jobs: publishes a reviewed draft (exclude/promote pair ids,
    # edits of pairs by id).
    publisher: Optional[
        Callable[
            [
                Credentials,
                Dict[str, Any],
                Sequence[str],
                Sequence[str],
                Dict[str, Dict[str, str]],
            ],
            Awaitable[JobResult],
        ]
    ] = None
    # Set for draft jobs: what the review shows (new pairs, pairs to review).
    preview: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    # A listed job is offered by GET /jobs and POST /jobs/{id}/run; the others
    # are started from their own routes.
    listed: bool = True
    # Runs on the server's own keys (the Reactive Resume one): only an admin
    # may start or schedule it (services/schedules.py checks the role again).
    admin_only: bool = False

    def missing(self, creds: Credentials) -> List[str]:
        """Labels only, never values — safe to serve to the dashboard."""
        return [label for label, present in self.requires if not present(creds)]


# --- recipe (a data source's rows, through the engine) -------------------------


class TabularRecipeOptions(BaseModel):
    recipe_id: str = Field(..., min_length=1, max_length=64)
    publish: bool = SCHEDULED_PUBLISH
    # Set by the schedule sweep: the run was queued by itself.
    scheduled: bool = False


async def _run_tabular_recipe(
    creds: Credentials,
    options: BaseModel,
    model_ref: Optional[str],
    progress: ProgressFn,
) -> JobOutcome:
    from server.services.queue import current_run_id
    from server.services.recipe_runs import run_recipe

    from server.services.recipe_runs import publish_scheduled

    opts = TabularRecipeOptions.model_validate(options.model_dump())
    run_id = current_run_id() or ""
    draft = await run_recipe(
        creds, opts.recipe_id, run_id, progress, skip_unchanged=opts.scheduled
    )
    if draft.get("unchanged"):
        # Fetched, and the same data and recipe as the last draft (a data
        # source with no cheap check): nothing to review, nothing to publish.
        return JobOutcome(
            result=JobResult(
                dry_run=True,
                metrics=[("Unchanged", "the data source has not changed")],
            )
        )
    waiting: List[str] = []
    if opts.scheduled and opts.publish and draft.get("kind") in ("table", "corpus"):
        published, why = await publish_scheduled(creds, run_id, draft)
        if why:
            # Not published (a refusal, or the Hub's error): the draft waits
            # for a review, and the run says why (#361).
            waiting.append(why)
        if published:
            return JobOutcome(
                result=JobResult(
                    dry_run=False,
                    url=published["url"],
                    metrics=[
                        ("Rows", draft["rows"]),
                        ("Published", published["commit"][:7]),
                    ],
                ),
                draft=draft,
                status="published",
            )
    return JobOutcome(
        result=JobResult(
            dry_run=True,
            metrics=[
                ("Rows", draft["rows"]),
                ("Source rows", draft["source_rows"]),
                ("Columns", len(draft["schema"])),
                *([("New", len(draft["pairs"]))] if draft.get("kind") == "qa" else []),
                *(
                    [("Model calls", draft["model_calls"]), ("Groups", draft["groups"])]
                    if draft.get("kind") == "qa_llm"
                    else []
                ),
            ],
            errors=waiting,
        ),
        draft=draft,
    )


def _preview_recipe_draft(data: Dict[str, Any]) -> Dict[str, Any]:
    """A recipe's Q&A draft reviews like a file draft (facts) or a resume Q&A
    draft (LLM); a table has its own page."""
    if data.get("kind") == "qa_llm":
        return _preview_qa_draft(data)
    return _preview_generation(data)


async def _publish_recipe_draft(
    creds: Credentials,
    data: Dict[str, Any],
    exclude: Sequence[str],
    promote: Sequence[str],
    edits: Dict[str, Dict[str, str]],
) -> JobResult:
    if data.get("kind") == "qa_llm":
        from server.generators.qa_llm import dataset_card, own_recipe_pair

        draft = _draft_from_dict(data)
        draft.dataset = draft.dataset.with_selection(exclude, promote, edits)
        result = await run_in_threadpool(
            qa_build.publish_dataset,
            creds,
            draft.dataset,
            draft.repo_id,
            own=own_recipe_pair(str(data.get("recipe_id"))),
            card=lambda foreign: dataset_card(
                draft.dataset,
                str(data.get("title") or draft.repo_id),
                data.get("provenance") or {},
                foreign,
            ),
            commit_message=f"Publish {len(draft.dataset.pairs)} Q&A pairs from rows",
            base_commit=draft.base_commit,
        )
        return JobResult(
            dry_run=False, url=result["url"], metrics=_qa_metrics(draft.stats())
        )
    if data.get("kind") != "qa":
        raise qa_build.JobError(
            "A table is approved on its review page (/runs/{id}/review)"
        )
    return await _publish_generation(creds, data, exclude, promote, edits)


JOBS: Dict[str, JobSpec] = {
    spec.id: spec
    for spec in (
        JobSpec(
            id=resume_qa_job.RESUME_JOB_ID,
            title="Resume Q&A",
            description="Q&A pairs from one of your resumes on Reactive Resume — "
            "the facts it states and its sections — published to a private "
            "Hugging Face dataset of its own. Started and scheduled from the "
            "Resume page; a run you start stops at a draft to review.",
            requires=(_HF_TOKEN,),
            uses_model=True,
            options=ResumeQAOptions,
            runner=_run_resume_qa,
            publisher=_publish_resume_qa,
            preview=_preview_qa_draft,
            listed=False,
            admin_only=True,
        ),
        JobSpec(
            id=GENERATION_JOB_ID,
            title="File or web page draft",
            description="Q&A pairs generated from an uploaded file or a web page, "
            "kept for review, then merged into a private Hugging Face dataset.",
            requires=(_HF_TOKEN,),
            uses_model=False,
            options=GenerationDraftOptions,
            runner=_run_generation_draft,
            publisher=_publish_generation,
            preview=_preview_generation,
            listed=False,
        ),
        JobSpec(
            id="recipe",
            title="Recipe",
            description="A data source's rows, through the recipe's steps, into a "
            "table to review. Started from the recipe's page.",
            requires=(),
            uses_model=False,
            options=TabularRecipeOptions,
            runner=_run_tabular_recipe,
            publisher=_publish_recipe_draft,
            preview=_preview_recipe_draft,
            listed=False,
        ),
        JobSpec(
            id=COLLECTION_JOB_ID,
            title="Vector collection",
            description="Embeds a split of one of your Hugging Face datasets into "
            "Qdrant with an embedding model of your endpoint, so the Collections "
            "page can search and "
            "test it. Started from the Collections page.",
            requires=(_HF_TOKEN,),
            uses_model=False,
            options=VectorCollectionOptions,
            runner=_run_vector_collection,
            listed=False,
        ),
    )
}
