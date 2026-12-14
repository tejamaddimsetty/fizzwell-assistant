"""Baseline for comparison: plain text-to-SQL over the raw tables.

What a typical first attempt looks like: one read-only SQL tool on the raw tables, the notes in the prompt,
and nothing else: no cleaned views, no metric code, no automatic caveats. Same model, loop and answer schema
as the real assistant, so the score difference measures the design, not the prompt format.
Run: ./run.sh eval golden baseline
"""
from __future__ import annotations

import json

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import db

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
server = MCPServer("fizzwell-baseline", instructions="Fizzwell SQLite warehouse, read-only.")
_conn = db.connect(views=False)


def schema() -> str:
    out = []
    for (name, sql) in _conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name"):
        out.append(sql)
    return "\n\n".join(out)


@server.tool(annotations=READ_ONLY)
def run_sql(sql: str) -> str:
    """Run one read-only SELECT against the Fizzwell SQLite database and return up to 200 rows."""
    try:
        return json.dumps(db.run_select(sql, conn=_conn), default=str)
    except Exception as e:
        return json.dumps({"error": str(e)})


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
