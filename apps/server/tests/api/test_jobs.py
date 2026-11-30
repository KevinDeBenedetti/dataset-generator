"""Tests for the /jobs API endpoints.

Thin wrappers over server.services.jobs, so these mock that service and
assert the HTTP contract (status + shape / error mapping).
"""

from server.tests.creds import FULL
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from server.jobs.qa_build import (
    JobError as QADatasetJobError,
)
from server.services.jobs import RunConflictError, UnknownJobError, UnknownRunError
from server.tests.services.test_jobs import (  # noqa: F401 — the fixture
    DIRECT_JOB,
    DRAFT_JOB,
    fake_jobs,
)

RUN = {
    "id": "run-1",
    "job": DRAFT_JOB,
    "status": "running",
    "options": {"max_repos": 2},
    "model_ref": "openai:gpt-x",
    "started_at": datetime(2026, 9, 30, tzinfo=timezone.utc),
    "progress": {"done": 1, "total": 4, "label": "repo-a"},
    "has_draft": False,
}


def test_get_jobs(client: TestClient):
    jobs = [
        {
            "id": DRAFT_JOB,
            "title": "Draft job",
            "description": "…",
            "uses_model": True,
            "default_model": "claude:claude-sonnet-5-5",
            "has_draft": True,
            "configured": False,
            "missing": ["your Hugging Face token"],
            "options_schema": {"type": "object", "properties": {}},
            "latest_run": {"id": "run-1", "status": "succeeded"},
        }
    ]
    with patch("server.api.jobs.list_jobs", return_value=jobs):
        response = client.get("/jobs")
    assert response.status_code == 200
    assert response.json() == {"jobs": jobs}


def test_start_run_is_accepted(client: TestClient, owner):
    with patch("server.api.jobs.start_run", new=AsyncMock(return_value=RUN)) as start:
        response = client.post(
            "/jobs/draft-job/run",
            json={"options": {"max_repos": 2}, "model_ref": "openai:gpt-x"},
        )
    assert response.status_code == 202
    body = response.json()
    assert body["id"] == "run-1" and body["progress"]["label"] == "repo-a"
    start.assert_awaited_once_with(
        owner.id, FULL, DRAFT_JOB, {"max_repos": 2}, "openai:gpt-x"
    )


def test_start_run_errors(client: TestClient):
    cases = [
        (UnknownJobError("nope"), 404),
        (RunConflictError("already running"), 409),
        (ValueError("Unknown model 'x:y'"), 400),
    ]
    for error, status in cases:
        with patch("server.api.jobs.start_run", new=AsyncMock(side_effect=error)):
            response = client.post("/jobs/draft-job/run", json={})
        assert response.status_code == status, error


def test_start_run_invalid_options_is_422(client: TestClient):
    response = client.post("/jobs/draft-job/run", json={"options": {"max_repos": 0}})
    assert response.status_code == 422


def test_get_run(client: TestClient):
    run = {
        **RUN,
        "status": "succeeded",
        "progress": None,
        "result": {"dry_run": True, "metrics": [["New", 2]], "errors": []},
        "has_draft": True,
        "preview": {
            "repo_id": "ns/qa",
            "kept": 5,
            "new": [{"id": "n1", "question": "Q?", "answer": "A.", "repo": "r"}],
            "review": [],
        },
    }
    with patch("server.api.jobs.get_run", return_value=run):
        response = client.get("/jobs/runs/run-1")
    assert response.status_code == 200
    body = response.json()
    assert body["preview"]["new"][0]["id"] == "n1"
    assert body["result"]["metrics"] == [["New", 2]]


def test_get_unknown_run_is_404(client: TestClient):
    with patch("server.api.jobs.get_run", side_effect=UnknownRunError("x")):
        assert client.get("/jobs/runs/x").status_code == 404


def test_publish_run(client: TestClient, owner):
    published = {
        **RUN,
        "status": "published",
        "published_url": "https://huggingface.co/datasets/ns/qa",
    }
    with patch(
        "server.api.jobs.publish_run", new=AsyncMock(return_value=published)
    ) as publish:
        response = client.post(
            "/jobs/runs/run-1/publish", json={"exclude": ["n2"], "promote": ["h1"]}
        )
    assert response.status_code == 200
    assert response.json()["published_url"] == "https://huggingface.co/datasets/ns/qa"
    publish.assert_awaited_once_with(owner.id, FULL, "run-1", ["n2"], ["h1"], edits={})


def test_publish_passes_the_edits(client: TestClient, owner):
    with patch(
        "server.api.jobs.publish_run", new=AsyncMock(return_value=RUN)
    ) as publish:
        response = client.post(
            "/jobs/runs/run-1/publish",
            json={"edits": {"n1": {"question": "Better?", "answer": "Yes."}}},
        )
    assert response.status_code == 200
    assert publish.call_args.kwargs["edits"] == {
        "n1": {"question": "Better?", "answer": "Yes."}
    }


def test_an_empty_edit_is_refused(client: TestClient):
    response = client.post(
        "/jobs/runs/run-1/publish",
        json={"edits": {"n1": {"question": "", "answer": "Yes."}}},
    )
    assert response.status_code == 422


def test_publish_errors(client: TestClient):
    cases = [
        (UnknownRunError("x"), 404),
        (RunConflictError("no draft"), 409),
        (QADatasetJobError("HF_TOKEN is required"), 400),
        (RuntimeError("hub down"), 502),
    ]
    for error, status in cases:
        with patch("server.api.jobs.publish_run", new=AsyncMock(side_effect=error)):
            response = client.post("/jobs/runs/run-1/publish", json={})
        assert response.status_code == status, error


def test_cancel_run(client: TestClient, owner):
    with patch(
        "server.api.jobs.cancel_run", return_value={**RUN, "status": "cancelled"}
    ) as cancel:
        response = client.post("/jobs/runs/run-1/cancel")
    assert response.status_code == 200 and response.json()["status"] == "cancelled"
    cancel.assert_called_once_with(owner.id, "run-1")


def test_a_used_up_quota_is_a_429(client: TestClient):
    from server.services.jobs import QuotaExceededError

    with patch(
        "server.api.jobs.start_run",
        new=AsyncMock(side_effect=QuotaExceededError("Daily limit reached")),
    ):
        response = client.post("/jobs/draft-job/run", json={"options": {}})
    assert response.status_code == 429
    assert response.json()["detail"] == "Daily limit reached"


# --- a whole-account job's schedule ----------------------------------------------


def test_a_job_can_be_scheduled_rescheduled_and_unscheduled(client: TestClient):
    url = "/jobs/draft-job/schedule"
    assert client.get(url).status_code == 404  # none yet

    saved = client.put(
        url, json={"options": {"max_repos": 2}, "every": "week", "at_hour": 6}
    )
    assert saved.status_code == 200, saved.text
    body = saved.json()
    assert (body["job"], body["every"], body["at_hour"], body["publish"]) == (
        DRAFT_JOB,
        "week",
        6,
        True,
    )
    # The schedule's own flag is not one of the job's options.
    assert body["options"] == {"max_repos": 2, "full_refresh": False}
    assert body["next_run_at"] is not None
    assert client.get(url).json()["options"]["max_repos"] == 2

    off = client.put(url, json={"every": None}).json()
    assert off["next_run_at"] is None

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404


def test_only_the_jobs_of_the_jobs_page_take_this_schedule(client: TestClient):
    # A recipe and a resume are scheduled from their own pages.
    for job in ("recipe", "resume-qa", "generation-draft", "nope"):
        assert (
            client.put(f"/jobs/{job}/schedule", json={"every": "day"}).status_code
            == 404
        )
        assert client.get(f"/jobs/{job}/schedule").status_code == 404


def test_a_schedule_checks_its_options_and_its_preset(client: TestClient):
    url = "/jobs/direct-job/schedule"
    assert client.put(url, json={"options": {"dry_run": "nope"}}).status_code == 422
    assert client.put(url, json={"every": "hourly"}).status_code == 422
    saved = client.put(url, json={"options": {"dry_run": False}, "every": "day"})
    assert saved.status_code == 200, saved.text
    assert saved.json()["options"]["dry_run"] is False


def test_the_job_cards_do_not_offer_the_scheduled_publish_option(client: TestClient):
    for job in client.get("/jobs").json()["jobs"]:
        assert "publish" not in job["options_schema"]["properties"]
