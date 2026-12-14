"""Read-only access to fizzwell.db.

Three independent locks stop anything from changing the data:
  1. the file is opened with SQLite's `mode=ro` URI flag;
  2. `PRAGMA query_only = ON` after the views are built;
  3. `run_select` accepts one SELECT/WITH statement and an authorizer denies every write action.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "fizzwell.db"
VIEWS_SQL = Path(__file__).with_name("views.sql")
MAX_ROWS = 200

_READ_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_RECURSIVE,
}


class ReadOnlyError(ValueError):
    """Raised when a query tries to do anything but read."""


def _authorizer(action, *_args):
    return sqlite3.SQLITE_OK if action in _READ_ACTIONS else sqlite3.SQLITE_DENY


def connect(views: bool = True) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    if views:
        conn.executescript(VIEWS_SQL.read_text())  # TEMP views only: the database file is untouched
    conn.execute("PRAGMA query_only = ON")
    return conn


_conn: sqlite3.Connection | None = None


def get_conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = connect()
    return _conn


def _strip_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"--[^\n]*", " ", sql)


def check_select(sql: str) -> str:
    """Return the cleaned statement, or raise ReadOnlyError."""
    body = _strip_comments(sql).strip().rstrip(";").strip()
    if not body:
        raise ReadOnlyError("Empty query.")
    if ";" in body:
        raise ReadOnlyError("Only one statement per query.")
    if not re.match(r"(?is)^(select|with)\b", body):
        raise ReadOnlyError("Only SELECT (or WITH ... SELECT) queries are allowed; the data is read-only.")
    return body


def run_select(sql: str, params: tuple | dict = (), max_rows: int = MAX_ROWS,
               conn: sqlite3.Connection | None = None) -> dict:
    body = check_select(sql)
    conn = conn or get_conn()
    conn.set_authorizer(_authorizer)
    try:
        cur = conn.execute(body, params)
        cols = [d[0] for d in cur.description or []]
        rows = cur.fetchmany(max_rows + 1)
    except sqlite3.DatabaseError as e:
        if "not authorized" in str(e):
            raise ReadOnlyError("Query refused: it tries to change data or schema.") from e
        raise
    finally:
        conn.set_authorizer(None)
    truncated = len(rows) > max_rows
    return {
        "columns": cols,
        "rows": [list(r) for r in rows[:max_rows]],
        "row_count": min(len(rows), max_rows),
        "truncated": truncated,
    }


def query(sql: str, params: tuple | dict = ()) -> list[dict]:
    """Internal helper for metrics.py: same guards, rows as dicts, no row cap."""
    res = run_select(sql, params, max_rows=100_000)
    return [dict(zip(res["columns"], r)) for r in res["rows"]]
