"""Metric definitions from docs/metric-definitions.md (v2, effective 1 July 2026), as code.

Every metric returns the same shape:
    {metric, definition, market, period, breakdown, rows, sql, notes_used, caveats}
Rows carry the value plus its numerator and denominator so the working can be shown.
All money is GBP (reporting-conventions.md). The cleaned views in views.sql already exclude test,
cancelled and internal orders, de-duplicate spend and convert currency.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from . import db
from .issues import DATA_END, DATA_START, Scope, caveats_for

PLATFORMS = ("meta", "google", "tiktok")
DEFS = "metric-definitions.md"
CONV = "reporting-conventions.md"


@dataclass(frozen=True)
class Metric:
    name: str
    definition: str
    breakdowns: tuple[str, ...]
    notes: tuple[str, ...]
    sources: tuple[str, ...]


METRICS: dict[str, Metric] = {m.name: m for m in [
    Metric("orders", "Count of reportable orders (paid, refunded, partially_refunded; excludes test, cancelled, internal).",
           ("market", "month", "week", "discount_code", "is_subscription", "channel"), (DEFS,), ("orders",)),
    Metric("net_revenue", "Sum of gross - discount - refund over reportable orders, in GBP.",
           ("market", "month", "week", "discount_code", "is_subscription", "channel"), (DEFS, CONV), ("orders",)),
    Metric("aov", "Net revenue / reportable orders, in GBP.",
           ("market", "month", "week", "discount_code", "is_subscription", "channel"), (DEFS, CONV), ("orders",)),
    Metric("subscription_share", "Reportable orders with is_subscription = 1 / all reportable orders.",
           ("market", "month", "week", "discount_code", "channel"), (DEFS,), ("orders",)),
    Metric("new_customers", "Customers whose first reportable order falls in the period. Customers created before "
           "1 Jul 2026 are never new; internal staff accounts are never customers.",
           ("market", "month", "week"), (DEFS,), ("orders",)),
    Metric("paid_spend", "Spend on meta, google and tiktok from ad_spend_daily, in GBP. Affiliate commission is not paid media.",
           ("market", "month", "week", "platform", "campaign"), (DEFS, CONV), ("ad_spend",)),
    Metric("affiliate_commission", "Monthly affiliate commission, in GBP. Not paid media; not part of CAC (v2).",
           ("market", "month"), (DEFS, "channel-glossary.md"), ("affiliate",)),
    Metric("cac", "Paid media spend / new customers, same market and period (v2: affiliate excluded).",
           ("market", "month", "week"), (DEFS,), ("orders", "ad_spend")),
    Metric("platform_roas", "platform_revenue / spend as reported by each ad platform. Never summed across platforms.",
           ("platform", "campaign", "month", "week"), (DEFS, "faq-internal-analytics.md"), ("ad_spend", "platform_revenue")),
    Metric("blended_roas", "Net revenue (store) / paid media spend, same market and period, in GBP.",
           ("market", "month", "week"), (DEFS,), ("orders", "ad_spend")),
    Metric("repeat_rate_60d", "Of new customers in the period, the share with a second reportable order within 60 days of their first.",
           ("market", "month"), (DEFS,), ("orders",)),
]}

# dimension -> column, per source view
_ORDER_DIMS = {"market": "market", "month": "month", "week": "week_start", "discount_code": "coalesce(discount_code, '(none)')",
               "is_subscription": "is_subscription", "channel": "attributed_channel"}
_SPEND_DIMS = {"market": "market", "month": "month", "week": "week_start", "platform": "platform",
               "campaign": "platform || ':' || campaign_name"}
_NEWC_DIMS = {"market": "market", "month": "first_order_month", "week": "date(first_order_date, 'weekday 0', '-6 days')"}


class MetricError(ValueError):
    pass


def _norm_period(start: str, end: str) -> tuple[str, str]:
    """Accept YYYY-MM or YYYY-MM-DD; end is inclusive."""
    if len(start) == 7:
        start += "-01"
    if len(end) == 7:
        y, m = map(int, end.split("-"))
        nxt = date(y + (m == 12), m % 12 + 1, 1)
        end = date.fromordinal(nxt.toordinal() - 1).isoformat()
    date.fromisoformat(start), date.fromisoformat(end)
    if start > end:
        raise MetricError(f"start {start} is after end {end}")
    return start, end


def _markets(market: str) -> list[str]:
    m = (market or "ALL").upper()
    if m in ("ALL", "BOTH", "TOTAL"):
        return ["UK", "US"]
    if m not in ("UK", "US"):
        raise MetricError(f"Unknown market {market!r}. Markets are UK and US.")
    return [m]


def _group(dims: dict, breakdown: list[str]) -> tuple[str, str]:
    cols = [f"{dims[b]} AS {b}" for b in breakdown]
    return (", ".join(cols) + ", ") if cols else "", (" GROUP BY " + ", ".join(dims[b] for b in breakdown)) if breakdown else ""


def compute(metric: str, market: str = "ALL", start: str = DATA_START, end: str = DATA_END,
            breakdown: list[str] | str | None = None, platform: str | None = None,
            discount_code: str | None = None, is_subscription: bool | None = None) -> dict:
    if metric not in METRICS:
        raise MetricError(f"Unknown metric {metric!r}. Available: {', '.join(METRICS)}.")
    m = METRICS[metric]
    start, end = _norm_period(start, end)
    mk = _markets(market)
    bd = [breakdown] if isinstance(breakdown, str) else list(breakdown or [])
    bad = [b for b in bd if b not in m.breakdowns]
    if bad:
        raise MetricError(f"{metric} cannot be broken down by {bad}; allowed: {list(m.breakdowns)}")
    if platform and platform not in PLATFORMS:
        raise MetricError(f"Unknown platform {platform!r}; platforms are {PLATFORMS}.")
    if metric == "platform_roas" and not platform and "platform" not in bd:
        bd = ["platform"] + bd          # never add platform revenue across platforms
    if metric == "platform_roas" and len(mk) == 2 and "market" not in bd:
        bd = ["market"] + bd             # one ad account per market per platform

    mk_sql = ", ".join(f"'{x}'" for x in mk)
    sql = _build_sql(metric, mk_sql, start, end, bd, platform, discount_code, is_subscription)
    rows = db.query(sql)

    scope = Scope(frozenset(m.sources), frozenset(mk),
                  frozenset([platform]) if platform else frozenset(PLATFORMS), start, end)
    caveats, issue_notes = caveats_for(scope)
    if metric == "repeat_rate_60d":
        last_full = date.fromordinal(date.fromisoformat(DATA_END).toordinal() - 60).isoformat()
        if end > last_full:
            caveats.append(f"Customers first ordering after {last_full} have less than 60 days of data, so their "
                           "repeat rate is understated (the data ends 30 Sep 2026).")
    if not rows or all(r.get("value") is None for r in rows):
        caveats.append("No data matched this slice.")
    return {
        "metric": metric,
        "definition": m.definition,
        "market": "+".join(mk),
        "period": f"{start} to {end}",
        "breakdown": bd,
        "filters": {k: v for k, v in {"platform": platform, "discount_code": discount_code,
                                      "is_subscription": is_subscription}.items() if v is not None},
        "currency": "GBP",
        "rows": rows,
        "sql": sql,
        "notes_used": sorted(set(m.notes) | set(issue_notes)),
        "caveats": caveats,
    }


def _order_filters(mk_sql, start, end, discount_code, is_subscription, alias=""):
    a = f"{alias}." if alias else ""
    f = [f"{a}market IN ({mk_sql})", f"{a}order_date BETWEEN '{start}' AND '{end}'"]
    if discount_code:
        f.append(f"{a}discount_code = '{discount_code.replace(chr(39), '')}'" if discount_code != "(none)"
                 else f"{a}discount_code IS NULL")
    if is_subscription is not None:
        f.append(f"{a}is_subscription = {int(bool(is_subscription))}")
    return " AND ".join(f)


def _build_sql(metric, mk_sql, start, end, bd, platform, discount_code, is_subscription) -> str:
    if metric in ("orders", "net_revenue", "aov", "subscription_share"):
        sel, grp = _group(_ORDER_DIMS, bd)
        where = _order_filters(mk_sql, start, end, discount_code, is_subscription)
        expr = {
            "orders": "count(*) AS value",
            "net_revenue": "round(sum(net_gbp), 2) AS value, round(sum(gross_gbp), 2) AS gross_gbp, "
                           "round(sum(discount_gbp), 2) AS discount_gbp, round(sum(refund_gbp), 2) AS refund_gbp",
            "aov": "round(sum(net_gbp) / count(*), 2) AS value, round(sum(net_gbp), 2) AS net_revenue_gbp, "
                   "count(*) AS orders, round(sum(gross_gbp) / count(*), 2) AS gross_aov_gbp",
            "subscription_share": "round(100.0 * sum(is_subscription) / count(*), 1) AS value, "
                                  "sum(is_subscription) AS subscription_orders, count(*) AS orders",
        }[metric]
        return f"SELECT {sel}{expr} FROM v_orders WHERE {where}{grp} ORDER BY 1"

    if metric == "new_customers":
        sel, grp = _group(_NEWC_DIMS, bd)
        return (f"SELECT {sel}count(*) AS value FROM v_new_customers "
                f"WHERE market IN ({mk_sql}) AND first_order_date BETWEEN '{start}' AND '{end}'{grp} ORDER BY 1")

    if metric in ("paid_spend", "platform_roas"):
        sel, grp = _group(_SPEND_DIMS, bd)
        pf = f" AND platform = '{platform}'" if platform else ""
        expr = ("round(sum(spend_gbp), 2) AS value, round(sum(spend_local), 2) AS spend_local, "
                "group_concat(DISTINCT currency) AS local_currency, count(DISTINCT date) AS days_with_data"
                if metric == "paid_spend" else
                "round(sum(platform_revenue_gbp) / sum(spend_gbp), 2) AS value, round(sum(platform_revenue_gbp), 2) "
                "AS platform_revenue_gbp, round(sum(spend_gbp), 2) AS spend_gbp, sum(platform_purchases) AS platform_purchases")
        return (f"SELECT {sel}{expr} FROM v_ad_spend WHERE market IN ({mk_sql}) "
                f"AND date BETWEEN '{start}' AND '{end}'{pf}{grp} ORDER BY 1")

    if metric == "affiliate_commission":
        sel, grp = _group({"market": "market", "month": "month"}, bd)
        return (f"SELECT {sel}round(sum(commission_gbp), 2) AS value FROM v_affiliate WHERE market IN ({mk_sql}) "
                f"AND month BETWEEN '{start[:7]}' AND '{end[:7]}'{grp} ORDER BY 1")

    if metric in ("cac", "blended_roas"):
        # numerator/denominator computed per group, then joined on the breakdown keys
        num_dims = _NEWC_DIMS if metric == "cac" else _ORDER_DIMS
        keys = bd or []
        k_sel = lambda dims: "".join(f"{dims[b]} AS {b}, " for b in keys)
        k_grp = lambda dims: (" GROUP BY " + ", ".join(dims[b] for b in keys)) if keys else ""
        spend = (f"SELECT {k_sel(_SPEND_DIMS)}sum(spend_gbp) AS spend_gbp FROM v_ad_spend WHERE market IN ({mk_sql}) "
                 f"AND date BETWEEN '{start}' AND '{end}'{k_grp(_SPEND_DIMS)}")
        if metric == "cac":
            other = (f"SELECT {k_sel(num_dims)}count(*) AS new_customers FROM v_new_customers WHERE market IN ({mk_sql}) "
                     f"AND first_order_date BETWEEN '{start}' AND '{end}'{k_grp(num_dims)}")
            value = "round(s.spend_gbp / o.new_customers, 2) AS value, round(s.spend_gbp, 2) AS paid_spend_gbp, o.new_customers"
        else:
            other = (f"SELECT {k_sel(num_dims)}sum(net_gbp) AS net_gbp FROM v_orders WHERE market IN ({mk_sql}) "
                     f"AND order_date BETWEEN '{start}' AND '{end}'{k_grp(num_dims)}")
            value = "round(o.net_gbp / s.spend_gbp, 2) AS value, round(o.net_gbp, 2) AS net_revenue_gbp, round(s.spend_gbp, 2) AS paid_spend_gbp"
        on = " AND ".join(f"s.{k} = o.{k}" for k in keys) or "1=1"
        ksel = "".join(f"s.{k}, " for k in keys)
        return f"SELECT {ksel}{value} FROM ({spend}) s JOIN ({other}) o ON {on} ORDER BY 1"

    if metric == "repeat_rate_60d":
        dims = {"market": "n.market", "month": "n.first_order_month"}
        sel, grp = _group(dims, bd)
        return (f"SELECT {sel}round(100.0 * sum(r.customer_id IS NOT NULL) / count(*), 1) AS value, "
                f"count(*) AS new_customers, sum(r.customer_id IS NOT NULL) AS repeaters "
                f"FROM v_new_customers n LEFT JOIN (SELECT DISTINCT n2.customer_id FROM v_new_customers n2 "
                f"JOIN v_orders o ON o.customer_id = n2.customer_id AND o.order_ts > n2.first_order_ts "
                f"AND julianday(o.order_ts) - julianday(n2.first_order_ts) <= 60) r ON r.customer_id = n.customer_id "
                f"WHERE n.market IN ({mk_sql}) AND n.first_order_date BETWEEN '{start}' AND '{end}'{grp} ORDER BY 1")

    raise MetricError(metric)


def catalogue() -> list[dict]:
    return [{"metric": m.name, "definition": m.definition, "breakdowns": list(m.breakdowns)} for m in METRICS.values()]
