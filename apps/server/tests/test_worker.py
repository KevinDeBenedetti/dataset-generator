"""``python -m server.worker``: what it checks before claiming any job."""

import pytest

from server import worker
from server.core.config import config


def test_a_draft_store_it_cannot_write_stops_the_worker(monkeypatch, tmp_path):
    blocker = tmp_path / "not-a-folder"
    blocker.write_bytes(b"")
    monkeypatch.setattr(config, "draft_store_url", f"file://{blocker}/drafts")
    claimed = []
    monkeypatch.setattr(worker, "run_forever", lambda stop: claimed.append(stop))

    with pytest.raises(SystemExit) as caught:
        worker.main()

    assert caught.value.code not in (0, None)
    assert claimed == []
