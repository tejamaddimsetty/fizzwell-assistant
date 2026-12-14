"""MCP server (stdio) exposing Fizzwell data and notes as read-only tools.

Run on its own:  fizz-server        (or: python -m fizz.server)
Used by agent.py over stdio, and works in any MCP client (Claude Desktop, MCP Inspector).
"""
from __future__ import annotations

import json
from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import db, issues, metrics, notes

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

server = MCPServer(
    "fizzwell",
    instructions=(
        "Fizzwell performance data (UK and US, 1 Jul to 30 Sep 2026) and the analytics team's notes. "
        "All tools are read-only. Prefer get_metric for defined metrics; use run_sql on the v_* views for anything else. "
        "Results carry caveats for known data problems: always pass them on."
    ),
)

MetricName = Literal[tuple(metrics.METRICS)]  # type: ignore[valid-type]
Breakdown = Literal["market", "month", "week", "platform", "campaign", "discount_code", "is_subscription", "channel"]


def _dump(obj) -> str:
    return json.dumps(obj, default=str, indent=1)


@server.tool(annotations=READ_ONLY)
def describe_data() -> str:
    """Describe what data exists: the cleaned views (use these), their columns, the date range, markets,
    platforms, the metric catalogue, and the list of notes. Call this first if unsure what is available."""
    conn = db.get_conn()
    views = {}
    for (name,) in conn.execute("SELECT name FROM sqlite_temp_master WHERE type='view' AND name LIKE 'v\\_%' ESCAPE '\\' ORDER BY name"):
        views[name] = [r[1] for r in conn.execute(f"PRAGMA temp.table_info({name})")]
    raw = {}
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        raw[name] = [r[1] for r in conn.execute(f"PRAGMA main.table_info({name})")]
    return _dump({
        "date_range": [issues.DATA_START, issues.DATA_END],
        "markets": {"UK": "GBP", "US": "USD (reported in GBP via monthly fx_rates)"},
        "platforms": {"meta": ["prospecting_broad", "prospecting_interest", "retargeting"],
                      "google": ["brand_search", "generic_search", "shopping"], "tiktok": ["prospecting_video"]},
        "views_use_these": views,
        "view_rules": "v_orders = reportable orders only (no test/cancelled/internal), money in *_gbp columns; "
                      "v_ad_spend = de-duplicated, spend_gbp; v_new_customers = one row per genuinely new customer; "
                      "v_order_lines joins products; v_affiliate = monthly commission in GBP.",
        "raw_tables_avoid": raw,
        "not_in_data": ["ad- or creative-level results (campaign-day rows only)", "product costs / margin",
                        "sessions, traffic or conversion rate", "anything before 2026-07-01 or after 2026-09-30",
                        "subscription cancellations or pauses"],
        "metrics": metrics.catalogue(),
        "notes": notes.listing(),
    })


@server.tool(annotations=READ_ONLY)
def search_notes(query: str) -> str:
    """Search the analytics team's notes (metric definitions, known data issues, promotions, conventions).
    Returns whole notes, best match first. Notes marked superseded are history only: do not report from them."""
    hits = notes.search(query)
    return _dump(hits or {"result": "No note matched. Call describe_data for the list of notes."})


@server.tool(annotations=READ_ONLY)
def get_metric(
    metric: MetricName,
    market: Literal["UK", "US", "ALL"] = "ALL",
    start: str = "2026-07-01",
    end: str = "2026-09-30",
    breakdown: list[Breakdown] | None = None,
    platform: Literal["meta", "google", "tiktok"] | None = None,
    discount_code: str | None = None,
    is_subscription: bool | None = None,
) -> str:
    """Compute a defined metric exactly as metric-definitions.md (v2) defines it, in GBP.
    start/end are inclusive, YYYY-MM or YYYY-MM-DD. Returns rows (value plus numerator/denominator),
    the SQL used, the notes relied on and caveats for any known data problem in the slice.
    Metrics: orders, net_revenue, aov, subscription_share, new_customers, paid_spend, affiliate_commission,
    cac, platform_roas, blended_roas, repeat_rate_60d."""
    try:
        return _dump(metrics.compute(metric, market, start, end, breakdown, platform, discount_code, is_subscription))
    except metrics.MetricError as e:
        return _dump({"error": str(e)})


@server.tool(annotations=READ_ONLY)
def run_sql(sql: str) -> str:
    """Run ONE read-only SELECT against the cleaned views (v_orders, v_order_lines, v_new_customers,
    v_customer_first_order, v_ad_spend, v_affiliate) for questions no metric covers. Max 200 rows.
    Money columns ending _gbp are already converted. Any write is refused. Results carry caveats for known
    data problems in the slice the query touches."""
    try:
        res = db.run_select(sql)
    except db.ReadOnlyError as e:
        return _dump({"error": f"Refused: {e}"})
    except Exception as e:  # SQL errors go back to the model so it can fix its query
        return _dump({"error": f"SQL error: {e}"})
    caveats, used = issues.caveats_for(issues.scope_from_sql(sql))
    if "FROM orders" in sql or "from orders" in sql or "ad_spend_daily" in sql.lower():
        caveats.append("Query reads a raw table: test/cancelled orders, duplicate spend rows and currency are NOT "
                       "handled there. Prefer the v_* views.")
    return _dump({**res, "caveats": caveats, "notes_used": sorted(set(used))})


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
