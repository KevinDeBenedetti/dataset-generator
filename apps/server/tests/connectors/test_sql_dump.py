"""The SQL dump connector (connectors/sql_dump.py): Postgres and MySQL dumps
load into a sandboxed DuckDB; a dangerous statement is refused before anything
runs; the app's database is never touched."""

import asyncio
import gzip
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from server.connectors.base import ConnectorError, Limits
from server.services.credentials import Credentials
from server.connectors.sql_dump import (
    SqlDumpConnector,
    check,
    describe,
    detect_dialect,
    load_dump,
    statements,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "sql"
LIMITS = Limits(max_bytes=10 * 1024 * 1024, timeout_s=60)


def _rows(session, sql):
    return session.fetchall(sql)


def test_a_postgres_dump_loads_with_its_copy_data(tmp_path):
    path = FIXTURES / "communes_pg.sql"
    assert detect_dialect(path.read_text()) == "postgres"
    session, dialect, tables = load_dump(path, tmp_path / "w", LIMITS)
    try:
        assert {t.name: t.rows for t in tables} == {"communes": 4, "regions": 3}
        rows = _rows(
            session, "SELECT code, nom, population, maj FROM communes ORDER BY code"
        )
        assert rows[0][0] == "29019" and rows[0][2] == 139456
        quimper = [r for r in rows if r[0] == "29232"][0]
        assert quimper[3] is None  # \N
        escaped = [r for r in rows if r[0] == "29103"][0]
        assert escaped[1] == "C:\\dossier\ttab"
        assert [r for r in rows if r[0] == "56121"][0][1] == 'Lorient; "port"'
    finally:
        session.close()


def test_a_mysql_dump_loads(tmp_path):
    path = FIXTURES / "communes_mysql.sql"
    assert detect_dialect(path.read_text()) == "mysql"
    session, _, tables = load_dump(path, tmp_path / "w", LIMITS)
    try:
        assert [(t.name, t.rows) for t in tables] == [("communes", 3)]
        rows = _rows(
            session, "SELECT nom, population FROM communes WHERE code = '29232'"
        )
        assert rows == [("L'Île; Tudy", None)]
    finally:
        session.close()


def test_a_gzipped_dump_loads(tmp_path):
    path = tmp_path / "dump.sql.gz"
    path.write_bytes(gzip.compress((FIXTURES / "communes_mysql.sql").read_bytes()))
    config = describe(path, "dump.sql.gz", tmp_path / "w", LIMITS)
    assert config["dialect"] == "mysql" and config["table"] == "communes"


@pytest.mark.parametrize(
    "statement",
    [
        "DROP DATABASE prod;",
        "DROP SCHEMA public CASCADE;",
        "COPY public.communes TO PROGRAM 'curl example.com';",
        "COPY public.communes TO '/tmp/out.csv';",
        "COPY public.communes FROM PROGRAM 'cat /etc/passwd';",
        "COPY public.communes FROM '/etc/passwd';",
        "CREATE FUNCTION f() RETURNS int AS $$ SELECT 1 $$ LANGUAGE sql;",
        "CREATE EXTENSION postgis;",
        "ATTACH '/data/app.db' AS app;",
        "INSTALL httpfs;",
        "CREATE TABLE copy AS SELECT * FROM read_csv('/etc/passwd');",
        "INSERT INTO regions SELECT * FROM read_text('/etc/passwd');",
        "INSERT INTO regions VALUES (1, read_text('/etc/passwd'));",
        "\\! rm -rf /",
    ],
)
def test_a_dangerous_statement_is_refused_before_anything_runs(statement):
    dump = (FIXTURES / "communes_pg.sql").read_text() + "\n" + statement + "\n"
    with pytest.raises(ConnectorError):
        check(dump, "postgres")


def test_a_custom_format_archive_says_how_to_export(tmp_path):
    path = tmp_path / "dump.sql"
    path.write_bytes(b"PGDMP\x01\x0e\x00")
    with pytest.raises(ConnectorError, match="-Fp"):
        load_dump(path, tmp_path / "w", LIMITS)


def test_a_dump_too_large_once_decompressed_is_refused(tmp_path):
    path = tmp_path / "dump.sql.gz"
    path.write_bytes(gzip.compress(b"-- " + b"x" * 5000))
    with pytest.raises(ConnectorError, match="decompressed"):
        load_dump(path, tmp_path / "w", Limits(max_bytes=1000))


def test_the_run_never_connects_to_the_app_database(tmp_path, monkeypatch):
    """The whole fetch with every way to the app's database made to fail."""
    from server.core import database
    from server.services.draft_store import SOURCES_DIR, DraftStore

    def refuse(*args, **kwargs):
        raise AssertionError("the SQL dump connector opened the app's database")

    for name in ("get_db", "get_scoped_db", "SessionLocal"):
        if hasattr(database, name):
            monkeypatch.setattr(database, name, refuse)
    monkeypatch.setattr(database.engine, "connect", refuse)
    monkeypatch.setattr(database.engine, "raw_connection", refuse)

    store = DraftStore(tmp_path / "store")
    monkeypatch.setattr("server.services.draft_store.get_store", lambda: store)
    stored = store.path("alice", SOURCES_DIR, "s1", "communes_pg.sql")
    stored.parent.mkdir(parents=True, exist_ok=True)
    stored.write_bytes((FIXTURES / "communes_pg.sql").read_bytes())
    config = describe(stored, "communes_pg.sql", tmp_path / "describe", LIMITS)
    assert config["table"] is None  # two tables: the user picks one
    config["table"] = "regions"
    result = asyncio.run(
        SqlDumpConnector().fetch(
            "alice", "s1", config, Credentials(), tmp_path / "run", LIMITS
        )
    )
    table = pq.read_table(result.files[0])
    assert table.num_rows == 3 and table.column_names == ["id", "nom"]
    assert result.format == "parquet" and result.version == config["sha256"]


def test_no_table_picked_names_the_choices(tmp_path, monkeypatch):
    from server.services.draft_store import SOURCES_DIR, DraftStore

    store = DraftStore(tmp_path / "store")
    monkeypatch.setattr("server.services.draft_store.get_store", lambda: store)
    stored = store.path("alice", SOURCES_DIR, "s1", "communes_pg.sql")
    stored.parent.mkdir(parents=True, exist_ok=True)
    stored.write_bytes((FIXTURES / "communes_pg.sql").read_bytes())
    config = describe(stored, "communes_pg.sql", tmp_path / "describe", LIMITS)
    with pytest.raises(ConnectorError, match="communes, regions"):
        asyncio.run(
            SqlDumpConnector().fetch(
                "alice", "s1", config, Credentials(), tmp_path / "run", LIMITS
            )
        )


def test_uploading_a_dump_makes_a_sql_dump_source(test_db, client_for, turn_on):
    from server.services.users import create_user

    turn_on("sql_dump")

    alice = create_user(test_db, email="alice@test.local", password="pw12345")
    api = client_for(alice, real_credentials=True)
    resp = api.post(
        "/data-sources/upload",
        files={"file": ("communes.sql", (FIXTURES / "communes_pg.sql").read_bytes())},
        data={"name": "Communes"},
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["connector"] == "sql_dump" and body["config"]["dialect"] == "postgres"
    assert [t["name"] for t in body["config"]["tables"]] == ["communes", "regions"]
    picked = api.patch(
        f"/data-sources/{body['id']}",
        json={"config": {**body["config"], "table": "communes"}},
    )
    assert picked.status_code == 200 and picked.json()["config"]["table"] == "communes"
    refused = api.post(
        "/data-sources/upload",
        files={"file": ("bad.sql", b"DROP DATABASE prod;\n")},
        data={"name": "Bad"},
    )
    assert refused.status_code == 422, refused.text
    assert "DROP DATABASE" in refused.json()["detail"]
    recipe = api.post(
        "/recipes",
        json={
            "name": "Communes",
            "data_source_id": body["id"],
            "target_repo": "alice/communes",
        },
    ).json()
    preview = api.post(f"/recipes/{recipe['id']}/preview", json={}).json()
    assert preview["source_rows"] == 4, preview
    assert [c["name"] for c in preview["schema"]][:3] == ["code", "nom", "population"]


def test_pg_dump_meta_commands_are_skipped_and_others_refused():
    dump = (FIXTURES / "communes_pg.sql").read_text()
    restricted = "\\restrict abc123\n" + dump + "\n\\unrestrict abc123\n"
    assert check(restricted, "postgres")["copy"] == 1
    for line in ("\\! rm -rf /", "-- a comment\n\\o /tmp/out", "\\copy t to '/tmp/x'"):
        with pytest.raises(ConnectorError, match="psql command"):
            check(dump + "\n" + line + "\n", "postgres")


def test_an_unterminated_quote_or_comment_reads_in_linear_time():
    import time

    start = time.monotonic()
    # The comment runs to the end: only the CREATE TABLE is left.
    assert check("CREATE TABLE t (a int);\n" + "/* '" * 200_000, "mysql") == {
        "sql": 1,
        "copy": 0,
    }
    with pytest.raises(ConnectorError, match="not loaded"):
        check("CREATE TABLE t (a int);\n" + "'/*" * 200_000, "postgres")
    assert time.monotonic() - start < 5


def _split(text, size):
    return (text[i : i + size] for i in range(0, len(text), size))


@pytest.mark.parametrize("size", [1, 2, 3, 7, 64])
def test_a_dump_read_in_small_chunks_reads_as_a_whole(size):
    """Chunk boundaries can fall inside a quote, a comment, a COPY row or a
    psql command: the statements and rows are the same."""
    dump = "\\restrict abc\n" + (FIXTURES / "communes_pg.sql").read_text()

    def read(source):
        return [
            (stmt, copy and (copy.table, copy.columns, list(copy.rows)))
            for stmt, copy in statements(source, "postgres")
        ]

    assert read(_split(dump, size)) == read(dump)
    assert check(_split(dump, size), "postgres") == check(dump, "postgres")


def test_statements_come_before_the_dump_is_read_whole():
    """A dump is read as it is used: the first statement and the first COPY
    rows come before the rest of the file is read."""
    pulled = []

    def chunks():
        yield "CREATE TABLE t (a text);\nCOPY t (a) FROM stdin;\n"
        for i in range(1_000_000):
            pulled.append(i)
            yield f"row{i}\n"
        yield "\\.\n"

    stream = statements(chunks(), "postgres")
    assert next(stream) == ("CREATE TABLE t (a text)", None)
    _, copy = next(stream)
    assert copy is not None
    assert next(copy.rows) == ["row0"]
    assert len(pulled) < 1000


def test_an_extended_insert_is_read_tuple_by_tuple():
    """mysqldump's INSERT … VALUES (…),(…),… is read one row at a time
    (#356): its first row comes before the rest of the statement is read."""
    pulled = []

    def chunks():
        yield "CREATE TABLE `t` (`a` int, `b` text);\nINSERT INTO `t` VALUES "
        for i in range(1_000_000):
            pulled.append(i)
            yield f"({i},'r{i}'),"
        yield "(-1,'end');\n"

    stream = statements(chunks(), "mysql")
    assert next(stream)[1] is None
    _, values = next(stream)
    assert values is not None and values.table == "t"
    assert next(values.rows) == "(0,'r0')"
    assert len(pulled) < 1000


@pytest.mark.parametrize("size", [1, 2, 5, 64])
def test_an_extended_insert_read_in_small_chunks_reads_as_a_whole(size):
    dump = (FIXTURES / "communes_mysql.sql").read_text()

    def read(source):
        return [
            (stmt, part and (part.table, part.columns, list(part.rows)))
            for stmt, part in statements(source, "mysql")
        ]

    whole = read(dump)
    assert (
        "INSERT INTO `communes` VALUES",
        (
            "communes",
            [],
            [
                "('29019','Brest',139456)",
                "('29232','L\\'Île; Tudy',NULL)",
                "('56121','Lorient',57149)",
            ],
        ),
    ) in whole
    assert read(_split(dump, size)) == whole


def test_an_extended_insert_loads_in_batches(tmp_path, monkeypatch):
    monkeypatch.setattr("server.connectors.sql_dump.INSERT_BATCH", 3)
    monkeypatch.setattr("server.connectors.sql_dump.CHUNK", 16)
    path = tmp_path / "dump.sql"
    rows = ",".join(f"({i},'name {i}')" for i in range(9))
    path.write_text(
        "CREATE TABLE `t` (`id` int, `nom` text);\n"
        f"INSERT INTO `t` (`id`, `nom`) VALUES {rows},(9,'a,(b); \\'c\\'');\n"
    )
    session, _, tables = load_dump(path, tmp_path / "w", LIMITS)
    try:
        assert [(t.name, t.rows) for t in tables] == [("t", 10)]
        assert session.fetchone("SELECT sum(id) FROM t")[0] == 45
        assert session.fetchone("SELECT nom FROM t WHERE id = 9")[0] == "a,(b); 'c'"
    finally:
        session.close()


@pytest.mark.parametrize(
    "dump, error",
    [
        (
            "CREATE TABLE t (a int, b text);\n"
            "INSERT INTO t VALUES (1, 'x'), (2, read_text('/etc/passwd'));\n",
            "computes its values",
        ),
        (
            "CREATE TABLE t (a int, b text);\nINSERT INTO t VALUES (1, 'x'), (2);\n",
            "does not have 2 values",
        ),
        (
            "CREATE TABLE t (a int);\nINSERT INTO other VALUES (1);\n",
            "never creates",
        ),
        (
            "CREATE TABLE t (a int);\n"
            "INSERT INTO t VALUES (1) ON DUPLICATE KEY UPDATE a = 2;\n",
            "after its values",
        ),
    ],
)
def test_a_bad_extended_insert_is_refused_by_the_check(dump, error):
    with pytest.raises(ConnectorError, match=error):
        check(dump, "mysql")


@pytest.mark.parametrize(
    "dialect, rows",
    [
        (
            "mysql",
            "(1,'a\\'\\'b',NULL),(2,'x''y',-1.5e3),(3,'tab\\there',TRUE),"
            "(4,'back\\\\slash; (p)',0),(5,'pct\\%',.5),(6,'\\'''',+7)",
        ),
        ("postgres", "(1,'it''s',NULL),(2,'back\\slash',-2.25),(3,'(a, b)',false)"),
    ],
)
def test_plain_rows_load_as_sqlglot_reads_them(tmp_path, monkeypatch, dialect, rows):
    """Rows of plain literals skip sqlglot (#356): they load the same values."""
    from server.connectors import sql_dump

    path = tmp_path / "dump.sql"
    path.write_text(
        f"CREATE TABLE t (id int, s text, v text);\nINSERT INTO t VALUES {rows};\n"
    )

    def loaded(work):
        session, _, _ = load_dump(path, tmp_path / work, LIMITS, dialect)
        try:
            return session.fetchall("SELECT id, s, v FROM t ORDER BY id")
        finally:
            session.close()

    fast = loaded("fast")
    monkeypatch.setattr(sql_dump, "_plain_row", lambda row, dialect: None)
    assert fast == loaded("sqlglot")
    assert fast[0][1] == ("a''b" if dialect == "mysql" else "it's")


def test_a_large_copy_block_loads_in_batches(tmp_path, monkeypatch):
    monkeypatch.setattr("server.connectors.sql_dump.COPY_BATCH", 3)
    monkeypatch.setattr("server.connectors.sql_dump.CHUNK", 16)
    path = tmp_path / "dump.sql"
    rows = "".join(f"{i}\tname {i}\n" for i in range(10))
    path.write_text(
        "CREATE TABLE t (id integer, nom text);\n"
        f"COPY t (id, nom) FROM stdin;\n{rows}\\.\n"
    )
    session, _, tables = load_dump(path, tmp_path / "w", LIMITS)
    try:
        assert [(t.name, t.rows) for t in tables] == [("t", 10)]
        assert session.fetchone("SELECT sum(id) FROM t")[0] == 45
    finally:
        session.close()


def test_a_refused_statement_after_the_data_runs_nothing(tmp_path, monkeypatch):
    """The whole dump is checked before its first statement runs."""
    from server.connectors import sql_dump

    ran = []
    monkeypatch.setattr(sql_dump, "load", lambda *a, **k: ran.append(a))
    path = tmp_path / "dump.sql"
    path.write_text(
        (FIXTURES / "communes_pg.sql").read_text() + "\nDROP DATABASE prod;\n"
    )
    with pytest.raises(ConnectorError, match="DROP DATABASE"):
        load_dump(path, tmp_path / "w", LIMITS)
    assert ran == []


@pytest.mark.parametrize(
    "dump, error",
    [
        (
            "CREATE TABLE t (a int, b text);\nCOPY t (a, b) FROM stdin;\n1\tx\n2\n\\.\n",
            "does not have 2 values",
        ),
        (
            "CREATE TABLE t (a int, b text);\nCOPY t FROM stdin;\n1\tx\ty\n\\.\n",
            "does not have 2 values",
        ),
        (
            "CREATE TABLE t (a int);\nCOPY other (a) FROM stdin;\n1\n\\.\n",
            "never creates",
        ),
    ],
)
def test_a_bad_copy_block_is_refused_by_the_check(dump, error):
    """The first pass refuses what the load would fail on, before anything runs."""
    with pytest.raises(ConnectorError, match=error):
        check(dump, "postgres")
