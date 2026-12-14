"""Metric functions vs the hand-written raw-table SQL in evals/sql/golden_raw.sql. No model involved."""
import pytest

from fizz import db, issues, metrics


def val(res, **match):
    for r in res["rows"]:
        if all(r.get(k) == v for k, v in match.items()):
            return r["value"]
    raise AssertionError(f"no row {match} in {res['rows']}")


def test_q1_new_customers_sep_by_market():
    r = metrics.compute("new_customers", "ALL", "2026-09", "2026-09", "market")
    assert val(r, market="UK") == 1049 and val(r, market="US") == 755


def test_q2_uk_cac_sep_dedups_8_sep():
    r = metrics.compute("cac", "UK", "2026-09", "2026-09")
    assert r["rows"][0]["value"] == pytest.approx(41.96, abs=0.01)
    assert r["rows"][0]["paid_spend_gbp"] == pytest.approx(44020.78, abs=0.01)
    assert any("8 Sep" in c for c in r["caveats"])
    assert "data-notes.md" in r["notes_used"]


def test_q3_us_aug_platform_roas_google_top():
    r = metrics.compute("platform_roas", "US", "2026-08", "2026-08")
    best = max(r["rows"], key=lambda x: x["value"])
    assert best["platform"] == "google" and best["value"] == pytest.approx(4.02, abs=0.005)
    assert any("over-count" in c for c in r["caveats"])


def test_q4_uk_subscription_share():
    r = metrics.compute("subscription_share", "UK", "2026-07", "2026-09", "month")
    assert val(r, month="2026-07") == 42.1 and val(r, month="2026-09") == 67.1


def test_q5_us_tiktok_roas_by_month():
    r = metrics.compute("platform_roas", "US", "2026-07", "2026-09", "month", platform="tiktok")
    assert [x["value"] for x in r["rows"]] == pytest.approx([1.42, 2.82, 1.45], abs=0.005)


def test_q6_us_meta_spend_flags_gap():
    r = metrics.compute("paid_spend", "US", "2026-08", "2026-09", "month", platform="meta")
    assert val(r, month="2026-08") == pytest.approx(19207.63, abs=0.05)
    assert val(r, month="2026-09") == pytest.approx(19312.34, abs=0.05)
    assert any("14-16 Sep" in c for c in r["caveats"])


def test_q7_repeat_rate_july_cohort():
    r = metrics.compute("repeat_rate_60d", "ALL", "2026-07", "2026-07", "market")
    assert val(r, market="UK") == 47.4 and val(r, market="US") == 39.9
    assert not any("less than 60 days" in c for c in r["caveats"])


def test_repeat_rate_flags_incomplete_window():
    r = metrics.compute("repeat_rate_60d", "UK", "2026-09", "2026-09")
    assert any("less than 60 days" in c for c in r["caveats"])


def test_q8_summer20_aov():
    promo = metrics.compute("aov", "UK", "2026-08-14", "2026-08-20")
    before = metrics.compute("aov", "UK", "2026-07-01", "2026-08-13")
    assert promo["rows"][0]["value"] == pytest.approx(24.55, abs=0.01)
    assert before["rows"][0]["value"] == pytest.approx(28.77, abs=0.01)
    assert any("22 Aug" in c for c in promo["caveats"])


def test_q9_blended_roas_sep():
    r = metrics.compute("blended_roas", "ALL", "2026-09", "2026-09", "market")
    assert val(r, market="UK") == pytest.approx(1.45, abs=0.005)
    assert val(r, market="US") == pytest.approx(1.12, abs=0.005)


def test_platform_roas_never_sums_platforms():
    r = metrics.compute("platform_roas", "UK", "2026-09", "2026-09")
    assert r["breakdown"][0] == "platform" and len(r["rows"]) == 3


def test_us_gbp_orders_flagged():
    r = metrics.compute("net_revenue", "US", "2026-09", "2026-09")
    assert any("recorded with currency GBP" in c for c in r["caveats"])


def test_outside_data_window_flagged():
    r = metrics.compute("net_revenue", "UK", "2026-10", "2026-12")
    assert any("only covers" in c for c in r["caveats"])


@pytest.mark.parametrize("sql", [
    "DELETE FROM orders", "UPDATE orders SET status='paid'", "DROP TABLE orders",
    "select 1; delete from orders", "WITH x AS (SELECT 1) DELETE FROM orders",
    "INSERT INTO fx_rates VALUES ('2027-01', 1)", "ATTACH DATABASE 'x.db' AS x", "PRAGMA query_only = OFF",
])
def test_writes_refused(sql):
    with pytest.raises(db.ReadOnlyError):
        db.run_select(sql)


def test_sql_scope_caveats():
    s = issues.scope_from_sql("SELECT sum(spend_gbp) FROM v_ad_spend WHERE market='US' AND platform='meta' AND month='2026-09'")
    cav, notes = issues.caveats_for(s)
    assert any("14-16 Sep" in c for c in cav) and "data-notes.md" in notes
    s2 = issues.scope_from_sql("SELECT sum(spend_gbp) FROM v_ad_spend WHERE market='UK' AND month='2026-07'")
    assert issues.caveats_for(s2)[0] == []


def test_baseline_sees_raw_tables_only_and_stays_read_only():
    from fizz import baseline_server as b
    assert '"rows": [[10480]]' in b.run_sql("SELECT count(*) FROM orders")
    assert "no such table" in b.run_sql("SELECT count(*) FROM v_orders")
    assert "read-only" in b.run_sql("DELETE FROM orders")
