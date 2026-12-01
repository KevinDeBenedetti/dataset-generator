"""Fixtures of the connector tests."""

import pytest


@pytest.fixture
def turn_on(monkeypatch):
    """Offer a turned-off connector (connectors/__init__.py ``ENABLED``) for
    one test, so its API path stays covered while the server doesn't offer it."""
    from server.connectors import ALL, REGISTRY

    def _on(kind: str) -> None:
        monkeypatch.setitem(REGISTRY, kind, ALL[kind])

    return _on
