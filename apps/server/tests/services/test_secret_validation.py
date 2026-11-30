"""Live key checks: what each provider's answer means, and that nothing leaks."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from server.services import secret_validation as sv
from server.services.secret_validation import check_secret
from server.tests.creds import make_creds

KEY = "sk-canary-0123456789abcdef"


@pytest.mark.parametrize(
    "who, namespace, ok",
    [
        ({"name": "alice", "auth": {"accessToken": {"role": "write"}}}, "", True),
        ({"name": "alice", "auth": {"accessToken": {"role": "read"}}}, "", False),
        ({"name": "alice", "auth": {"accessToken": {"role": "write"}}}, "alice", True),
        (
            {
                "name": "alice",
                "orgs": [{"name": "acme"}],
                "auth": {"accessToken": {"role": "fineGrained"}},
            },
            "acme",
            True,
        ),
        (
            {"name": "alice", "auth": {"accessToken": {"role": "write"}}},
            "someone-else",
            False,
        ),
    ],
)
async def test_hugging_face_token_needs_write_and_the_declared_namespace(
    who, namespace, ok
):
    with patch.object(sv, "_hf_whoami", return_value=who):
        result = await check_secret(
            "hf_token", "hf_x" * 8, make_creds(hf_namespace=namespace)
        )
    assert result.ok is ok


async def test_hugging_face_rejection_does_not_echo_the_provider_error():
    with patch.object(sv, "_hf_whoami", side_effect=RuntimeError(f"401 for {KEY}")):
        result = await check_secret("hf_token", KEY, make_creds())
    assert not result.ok and KEY not in result.message


async def test_openai_check_uses_the_candidate_key_and_a_guarded_client():
    seen = {}

    def build(self, creds):
        seen["key"] = creds.secret("openai_api_key")
        seen["trusted"] = creds.base_url_trusted
        client = MagicMock()
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=None)
        client.models.list = AsyncMock(return_value=MagicMock(data=[]))
        return client

    with patch.object(sv.OpenAIProvider, "build_client", build):
        result = await check_secret("openai_api_key", KEY, make_creds())
    assert result.ok
    assert seen == {"key": KEY, "trusted": False}


async def test_openai_auth_failure_and_bad_endpoint_are_reported():
    class Unauthorized(Exception):
        status_code = 401

    def build(self, creds):
        client = MagicMock()
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=None)
        client.models.list = AsyncMock(side_effect=Unauthorized(f"bad {KEY}"))
        return client

    with patch.object(sv.OpenAIProvider, "build_client", build):
        result = await check_secret("openai_api_key", KEY, make_creds())
    assert result.message == "OpenAI rejected this key"

    creds = make_creds(openai_base_url="https://169.254.169.254/v1")
    result = await check_secret("openai_api_key", KEY, creds)
    assert not result.ok and "not an allowed endpoint" in result.message
