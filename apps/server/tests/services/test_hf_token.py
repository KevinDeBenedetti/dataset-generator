"""The Hugging Face token a user saves in Settings (auth/hf_token.py): what
``whoami`` says of it, and its re-checks.

The ``whoami`` answers are in tests/fixtures/hf_whoami. They follow the Hub's
documented shape and are written by hand: replace them with recorded answers
(a write, a read and a fine-grained token) when one is at hand.
"""

import json
from pathlib import Path

import pytest

from server.auth import hf_token
from server.models.identity import AuditLog
from server.models.user import AuthProvider, User
from server.services import user_secrets
from server.services.credentials import HF_TOKEN

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "hf_whoami"
TOKEN = "hf_" + "a" * 34
OTHER_TOKEN = "hf_" + "b" * 34


def whoami(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text())


@pytest.fixture
def hub(monkeypatch):
    """The Hub's answer per token: set ``hub[token] = whoami(...)``; an unknown
    token is one the Hub rejects."""
    answers: dict = {}

    def fetch(token: str) -> dict:
        if token not in answers:
            raise hf_token.TokenRejected()
        answer = answers[token]
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(hf_token, "whoami_fetcher", fetch)
    return answers


class TestTokenInfo:
    def test_write_token(self):
        info = hf_token.token_info(whoami("write"))
        assert info.can_write and info.role == "write"
        assert info.hf_id == "64f1c0ffee0000000000aaaa"
        assert info.orgs == ["open-data-lab"]

    def test_read_token(self):
        info = hf_token.token_info(whoami("read"))
        assert not info.can_write and info.role == "read"

    def test_fine_grained_token_writes_where_it_is_scoped(self):
        info = hf_token.token_info(whoami("fine_grained"))
        assert info.can_write and info.role == "fineGrained"
        assert info.orgs_without_write == ["other-org"]

    def test_fine_grained_token_without_repo_write(self):
        assert not hf_token.token_info(whoami("fine_grained_read_only")).can_write


def test_hf_tokens_are_redacted():
    from server.core.redact import redact

    assert TOKEN not in redact(f"token={TOKEN}")


class TestRecheck:
    """Stored tokens are re-checked before a publication and once a day."""

    @pytest.fixture
    def alice(self, hub, test_db, datasets_db):
        hub[TOKEN] = whoami("write")
        user = User(hf_id="64f1c0ffee0000000000aaaa", provider=AuthProvider.HF)
        test_db.add(user)
        test_db.commit()
        user_secrets.set_secret(user.id, HF_TOKEN, TOKEN)
        assert hf_token.check_stored_token(user.id) == "ok"
        return user

    def _status(self, user_id):
        return user_secrets.secret_statuses(user_id)[HF_TOKEN]

    def test_a_check_is_recorded_on_the_secret(self, alice):
        status = self._status(alice.id)
        assert status["last_state"] == "ok" and status["last_checked_at"]

    def test_a_revoked_token_ends_the_sessions(self, alice, hub, test_db):
        del hub[TOKEN]
        hf_token.clear_check_cache()
        assert hf_token.check_stored_token(alice.id) == "revoked"
        test_db.refresh(alice)
        assert alice.sessions_valid_after is not None
        assert self._status(alice.id)["last_state"] == "revoked"
        actions = [a.action for a in test_db.query(AuditLog)]
        assert actions.count("user.hf_token_invalid") == 1
        # Checked again: no second audit entry, sessions not bumped again.
        hf_token.clear_check_cache()
        hf_token.check_stored_token(alice.id)
        actions = [a.action for a in test_db.query(AuditLog)]
        assert actions.count("user.hf_token_invalid") == 1

    def test_a_hub_outage_changes_nothing(self, alice, hub, test_db):
        hub[TOKEN] = hf_token.HubUnavailable()
        hf_token.clear_check_cache()
        assert hf_token.check_stored_token(alice.id) == "hub_unavailable"
        test_db.refresh(alice)
        assert alice.sessions_valid_after is None
        assert self._status(alice.id)["last_state"] == "ok"

    def test_a_downgraded_token_refuses_a_publication(self, alice, hub):
        from server.services.credentials import resolve_credentials

        hub[TOKEN] = whoami("read")
        hf_token.clear_check_cache()
        with pytest.raises(hf_token.TokenUnusable) as exc:
            hf_token.ensure_can_publish(resolve_credentials(alice.id))
        assert "can no longer write" in str(exc.value)
        assert self._status(alice.id)["last_state"] == "read_only"

    def test_checks_are_cached_for_ten_minutes(self, hub, monkeypatch):
        calls = []
        answer = whoami("write")

        def counted(token):
            calls.append(token)
            return answer

        monkeypatch.setattr(hf_token, "whoami_fetcher", counted)
        hf_token.clear_check_cache()
        assert hf_token.token_state(TOKEN) == "ok"
        assert hf_token.token_state(TOKEN) == "ok"
        assert len(calls) == 1

    def test_the_sweep_checks_the_oldest_unchecked_tokens(
        self, alice, hub, test_db, monkeypatch
    ):
        from datetime import datetime, timedelta, timezone

        from server.models.user_secret import UserSecret

        row = test_db.get(UserSecret, {"user_id": alice.id, "kind": HF_TOKEN})
        row.last_checked_at = datetime.now(timezone.utc) - timedelta(days=2)
        test_db.commit()
        del hub[TOKEN]
        hf_token.clear_check_cache()
        assert hf_token.recheck_stale_tokens() == 1
        assert self._status(alice.id)["last_state"] == "revoked"
        # Checked just now: the next sweep leaves it alone.
        assert hf_token.recheck_stale_tokens() == 0

    def test_a_new_token_clears_the_bad_state(self, alice, hub, test_db):
        del hub[TOKEN]
        hf_token.clear_check_cache()
        hf_token.check_stored_token(alice.id)
        assert self._status(alice.id)["last_state"] == "revoked"
        # Replaced in Settings: the new token starts unchecked.
        user_secrets.set_secret(alice.id, HF_TOKEN, OTHER_TOKEN)
        assert self._status(alice.id)["last_state"] is None
