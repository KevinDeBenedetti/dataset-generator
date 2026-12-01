"""Connectors: the code that fetches a data source and reports its provenance.

``REGISTRY`` maps a data source's ``connector`` to its connector (base.py holds
the contract). Only the kinds in ``ENABLED`` are offered: the others keep their
code and tests but are turned off — not listed, refused at creation and at run.
"""

from typing import Dict, Optional, Tuple, cast

from server.connectors.base import SourceConnector
from server.connectors.datagouv import DatagouvConnector
from server.connectors.rest import RestConnector
from server.connectors.sql_dump import SqlDumpConnector
from server.connectors.sql_remote import SqlRemoteConnector
from server.connectors.upload import UploadConnector
from server.connectors.url import UrlConnector

# The connectors offered. File at a URL (``url``), SQL dump (``sql_dump``) and
# PostgreSQL database (``sql_remote``) are turned off: add a kind back here to
# offer it again.
ENABLED: Tuple[str, ...] = ("upload", "datagouv", "rest")

ALL: Dict[str, SourceConnector] = {
    c.kind: c
    for c in (
        cast(SourceConnector, UploadConnector()),
        cast(SourceConnector, DatagouvConnector()),
        cast(SourceConnector, UrlConnector()),
        cast(SourceConnector, RestConnector()),
        cast(SourceConnector, SqlDumpConnector()),
        cast(SourceConnector, SqlRemoteConnector()),
    )
}


REGISTRY: Dict[str, SourceConnector] = {
    kind: c for kind, c in ALL.items() if kind in ENABLED
}


def is_turned_off(kind: str) -> bool:
    """A connector that exists but is not offered (see ``ENABLED``)."""
    return kind in ALL and kind not in REGISTRY


def turned_off_message(kind: str) -> str:
    return f"The '{kind}' connector is turned off on this server"


def get_connector(kind: str) -> Optional[SourceConnector]:
    return REGISTRY.get(kind)
