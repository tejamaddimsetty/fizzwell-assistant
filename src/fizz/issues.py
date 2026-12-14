"""Known data problems, attached to results automatically.

Each Issue says which slice of data it affects. Any metric or SQL result whose slice overlaps gets the
caveat, so the model can't forget it. To register a new problem, add one Issue to ISSUES.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import db

DATA_START, DATA_END = "2026-07-01", "2026-09-30"


@dataclass(frozen=True)
class Scope:
    """The slice of data a result covers."""
    sources: frozenset[str]                 # {"orders", "ad_spend", "affiliate", "platform_revenue"}
    markets: frozenset[str] = frozenset({"UK", "US"})
    platforms: frozenset[str] = frozenset({"meta", "google", "tiktok"})
    start: str = DATA_START
    end: str = DATA_END


@dataclass(frozen=True)
class Issue:
    id: str
    caveat: str
    note: str | None
    source: str
    markets: frozenset[str] = frozenset({"UK", "US"})
    platforms: frozenset[str] | None = None
    start: str = DATA_START
    end: str = DATA_END

    def applies(self, s: Scope) -> bool:
        return (
            self.source in s.sources
            and bool(self.markets & s.markets)
            and (self.platforms is None or bool(self.platforms & s.platforms))
            and s.start <= self.end and self.start <= s.end
        )


def _mislabelled_us_orders() -> Issue:
    r = db.query("SELECT count(*) n, min(order_date) a, max(order_date) b FROM v_orders WHERE currency_mislabelled = 1")[0]
    return Issue(
        "us_orders_labelled_gbp",
        f"{r['n']} US orders ({r['a']} to {r['b']}) are recorded with currency GBP but priced at USD list prices; "
        "they are treated as USD and converted. Growth Analytics should correct the currency at source.",
        None, "orders", markets=frozenset({"US"}), start=r["a"], end=r["b"],
    )


ISSUES: list[Issue] = [
    Issue("uk_spend_loaded_twice",
          "UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), "
          "keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.",
          "data-notes.md", "ad_spend", markets=frozenset({"UK"}), start="2026-09-08", end="2026-09-08"),
    Issue("us_meta_spend_missing",
          "US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; "
          "any US Meta or US total spend figure covering these days is understated. Not estimated.",
          "data-notes.md", "ad_spend", markets=frozenset({"US"}), platforms=frozenset({"meta"}),
          start="2026-09-14", end="2026-09-16"),
    Issue("summer20_dates",
          "SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. "
          "UK paid media budgets were also raised by about a third during the promotion.",
          "promotions-calendar.md", "orders", markets=frozenset({"UK"}), start="2026-08-14", end="2026-08-22"),
    Issue("platform_overcount",
          "Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. "
          "Use it to compare within a platform, not as store revenue.",
          "metric-definitions.md", "platform_revenue"),
]

_dynamic: list[Issue] | None = None


def all_issues() -> list[Issue]:
    global _dynamic
    if _dynamic is None:
        _dynamic = [_mislabelled_us_orders()]
    return ISSUES + _dynamic


def caveats_for(scope: Scope) -> tuple[list[str], list[str]]:
    """Return (caveats, notes) for every issue that touches this scope."""
    caveats, notes = [], []
    if scope.start < DATA_START or scope.end > DATA_END:
        caveats.append(f"The data only covers {DATA_START} to {DATA_END}; anything outside that is not in the data.")
    for issue in all_issues():
        if issue.applies(scope):
            caveats.append(issue.caveat)
            if issue.note:
                notes.append(issue.note)
    return caveats, notes


# --- scope inference for free-form SQL ------------------------------------------------------------
_SOURCE_PATTERNS = {
    "orders": r"\b(v_orders|orders|v_order_lines|order_lines|v_new_customers|v_customer_first_order)\b",
    "ad_spend": r"\b(v_ad_spend|ad_spend_daily)\b",
    "platform_revenue": r"\bplatform_(revenue|purchases)",
    "affiliate": r"\b(v_affiliate|affiliate_commissions)\b",
}


def scope_from_sql(sql: str) -> Scope:
    """Best-effort: which sources, markets, platforms and dates a query touches.

    Errs on the side of attaching a caveat: if no market/platform/date filter is visible, assume all.
    """
    low = sql.lower()
    sources = frozenset(k for k, pat in _SOURCE_PATTERNS.items() if re.search(pat, low))
    markets = frozenset(m for m in ("UK", "US") if re.search(rf"'{m}'", sql, re.I)) or frozenset({"UK", "US"})
    platforms = frozenset(p for p in ("meta", "google", "tiktok") if f"'{p}'" in low) or frozenset({"meta", "google", "tiktok"})
    dates = re.findall(r"'(\d{4}-\d{2}(?:-\d{2})?)", sql)
    if dates:
        lo = min(dates)
        hi = max(dates)
        start = lo if len(lo) == 10 else lo + "-01"
        end = hi if len(hi) == 10 else hi + "-31"   # a month literal ('2026-09%') means the whole month
        # bounds such as `< '2026-10-01'` sit outside the data; clamp rather than raise a false caveat
        start, end = max(start, DATA_START), min(end, DATA_END)
    else:
        start, end = DATA_START, DATA_END
    return Scope(sources or frozenset({"orders"}), markets, platforms, start, end)
