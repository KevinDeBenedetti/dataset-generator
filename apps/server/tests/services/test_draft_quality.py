"""Quality checks of a draft (services/draft_quality.py)."""

from contextlib import contextmanager

import pytest
from sqlalchemy.orm import sessionmaker

from server.models.job_run import JobRun
from server.services import draft_quality, jobs as jobs_service
from server.services.jobs import RunConflictError, UnknownRunError
from server.services.users import create_user


@pytest.fixture
def owner(test_db):
    return create_user(test_db, email="owner@test.local", password="pw12345")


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
    monkeypatch.setattr(draft_quality, "get_scoped_db", scoped)
    monkeypatch.setattr(
        draft_quality,
        "get_quality_rules",
        lambda user_id: {"min_answer_words": 3, "reject_below_confidence": 0.5},
    )
    return scoped


def _pair(id_, question, answer, confidence=0.9):
    return {"id": id_, "question": question, "answer": answer, "confidence": confidence}


def _add(test_db, owner, run_id, job_id, draft):
    test_db.add(
        JobRun(
            id=run_id,
            owner_id=owner.id,
            job_id=job_id,
            status="succeeded",
            options={},
            draft=draft,
        )
    )
    test_db.commit()


def test_a_generation_draft_is_checked(db, owner, test_db):
    _add(
        test_db,
        owner,
        "g1",
        "generation-draft",
        {
            "pairs": [
                _pair(
                    "a",
                    "What is the install command?",
                    "Run make install to set it up.",
                ),
                _pair(
                    "b",
                    "What is the install command ?",
                    "Run make install to set it up!",
                ),
                _pair("c", "Who wrote it?", "Kevin.", confidence=0.95),
                _pair(
                    "d", "Is it fast?", "Yes, it is very fast indeed.", confidence=0.2
                ),
            ]
        },
    )

    checks = draft_quality.check_draft(owner.id, "g1", 0.85)

    assert [(d["first"], d["second"]) for d in checks["duplicates"]] == [("a", "b")]
    assert checks["flagged"] == {
        "c": "answer shorter than 3 words",
        "d": "confidence 0.20 below 0.50",
    }
    assert (checks["checked"], checks["total"]) == (4, 4)


def test_a_recipe_draft_checks_new_and_held_out_pairs_only(db, owner, test_db):
    kept = _pair("k", "Old question?", "An old answer, carried over.")
    new = _pair("n", "New question?", "A new answer for it.")
    held = _pair("h", "Held question?", "Short.")
    _add(
        test_db,
        owner,
        "r1",
        "github-recipe",
        {"dataset": {"pairs": [kept, new], "new_ids": ["n"], "review": [held]}},
    )

    checks = draft_quality.check_draft(owner.id, "r1", 0.85)

    assert checks["total"] == 2
    assert checks["flagged"] == {"h": "answer shorter than 3 words"}


def test_the_rules_spare_the_exact_facts(db, owner, test_db):
    """The profile and repo facts of an older draft are short by design: not
    flagged."""
    fact = {**_pair("f", "Where is Kevin based?", "Lyon."), "category": "profile"}
    repo = {**_pair("r", "What language is alpha in?", "Go."), "category": "repo"}
    written = {
        **_pair("w", "What did Kevin build?", "Things."),
        "category": "experience",
    }
    _add(
        test_db,
        owner,
        "r2",
        "resume-qa",
        {"dataset": {"pairs": [fact, repo, written], "new_ids": ["f", "r", "w"]}},
    )

    checks = draft_quality.check_draft(owner.id, "r2", 0.85)

    assert checks["total"] == 3
    assert checks["flagged"] == {"w": "answer shorter than 3 words"}


def test_a_run_without_draft_or_of_someone_else(db, owner, test_db):
    _add(test_db, owner, "x1", "knowledge-corpus", None)
    with pytest.raises(RunConflictError):
        draft_quality.check_draft(owner.id, "x1", 0.85)
    with pytest.raises(UnknownRunError):
        draft_quality.check_draft("someone-else", "x1", 0.85)


def _two_alike():
    return {
        "pairs": [
            _pair(
                "a", "What is the install command?", "Run make install to set it up."
            ),
            _pair(
                "b", "What is the install command ?", "Run make install to set it up!"
            ),
            _pair(
                "c", "Something else entirely here?", "A different answer altogether."
            ),
        ]
    }


def test_the_duplicate_check_of_a_draft_is_made_once(db, owner, test_db, monkeypatch):
    """A draft's pairs never change: its review page loads many times, the
    comparison of every pair with every other runs once."""
    _add(test_db, owner, "g2", "generation-draft", _two_alike())
    calls = []
    real = draft_quality.similar_pairs

    def counting(texts, threshold):
        calls.append(threshold)
        return real(texts, threshold)

    monkeypatch.setattr(draft_quality, "similar_pairs", counting)

    first = draft_quality.check_draft(owner.id, "g2", 0.85)
    again = draft_quality.check_draft(owner.id, "g2", 0.85)
    assert again == first and calls == [0.85]
    assert [(d["first"], d["second"]) for d in again["duplicates"]] == [("a", "b")]

    # Another threshold is another question.
    draft_quality.check_draft(owner.id, "g2", 0.99)
    assert calls == [0.85, 0.99]


def test_the_rules_are_read_again_at_every_check(db, owner, test_db, monkeypatch):
    _add(test_db, owner, "g3", "generation-draft", _two_alike())
    assert draft_quality.check_draft(owner.id, "g3", 0.85)["flagged"] == {}
    # The owner tightens their rules: the kept duplicates don't freeze them.
    monkeypatch.setattr(
        draft_quality,
        "get_quality_rules",
        lambda owner_id: {"min_answer_words": 50, "min_confidence": 0.0},
    )
    assert set(draft_quality.check_draft(owner.id, "g3", 0.85)["flagged"]) == {
        "a",
        "b",
        "c",
    }


def test_a_kept_check_is_still_the_owners_only(db, owner, test_db):
    _add(test_db, owner, "g4", "generation-draft", _two_alike())
    draft_quality.check_draft(owner.id, "g4", 0.85)
    with pytest.raises(UnknownRunError):
        draft_quality.check_draft("someone-else", "g4", 0.85)
