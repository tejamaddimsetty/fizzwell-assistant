-- Cleaned views. Every rule here comes from a note in data/docs; the note is named next to the rule.
-- These are TEMP views: they live only on this read-only connection and never touch fizzwell.db.

-- Reportable orders, in GBP.
--   metric-definitions.md : reportable = paid / refunded / partially_refunded (drops cancelled, test)
--   metric-definitions.md : internal staff accounts are never customers
--   reporting-conventions.md : convert USD with the monthly usd_to_gbp rate for the order month
--   (data finding) 12 US orders are labelled GBP but priced at USD list prices: treated as USD, flagged
CREATE TEMP VIEW _orders_base AS
SELECT
    o.order_id,
    o.customer_id,
    o.market,
    o.order_ts,
    substr(o.order_ts, 1, 10)                                   AS order_date,
    substr(o.order_ts, 1, 7)                                    AS month,
    date(substr(o.order_ts, 1, 10), 'weekday 0', '-6 days')     AS week_start,   -- weeks run Monday-Sunday
    o.status,
    o.is_subscription,
    o.discount_code,
    o.attributed_channel,
    o.currency                                                  AS currency_recorded,
    CASE WHEN o.market = 'US' THEN 'USD' ELSE o.currency END    AS currency,
    (o.market = 'US' AND o.currency = 'GBP')                    AS currency_mislabelled,
    CASE WHEN (CASE WHEN o.market = 'US' THEN 'USD' ELSE o.currency END) = 'USD'
         THEN fx.usd_to_gbp ELSE 1.0 END                        AS fx_to_gbp,
    o.gross_amount, o.discount_amount, o.refund_amount,
    o.gross_amount - o.discount_amount - o.refund_amount        AS net_local
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
LEFT JOIN fx_rates fx ON fx.month = substr(o.order_ts, 1, 7)
WHERE o.status IN ('paid', 'refunded', 'partially_refunded')
  AND c.is_internal = 0;

CREATE TEMP VIEW v_orders AS
SELECT *,
    round(gross_amount    * fx_to_gbp, 4) AS gross_gbp,
    round(discount_amount * fx_to_gbp, 4) AS discount_gbp,
    round(refund_amount   * fx_to_gbp, 4) AS refund_gbp,
    round(net_local       * fx_to_gbp, 4) AS net_gbp
FROM _orders_base;

-- Order lines joined to products, for reportable orders only.
CREATE TEMP VIEW v_order_lines AS
SELECT l.order_id, o.market, o.month, o.order_date, o.is_subscription, o.discount_code,
       l.sku, p.flavour, p.pack_size, l.quantity, l.unit_price,
       round(l.quantity * l.unit_price * o.fx_to_gbp, 4) AS line_gross_gbp
FROM order_lines l
JOIN v_orders o ON o.order_id = l.order_id
JOIN products p ON p.sku = l.sku;

-- One row per customer: their first reportable order.
--   metric-definitions.md : new in the period holding the first reportable order;
--   created_at before 2026-07-01 => never new
CREATE TEMP VIEW v_customer_first_order AS
SELECT c.customer_id, c.market, c.created_at,
       (c.created_at >= '2026-07-01')       AS eligible_new,
       f.first_order_ts,
       substr(f.first_order_ts, 1, 10)      AS first_order_date,
       substr(f.first_order_ts, 1, 7)       AS first_order_month
FROM customers c
JOIN (SELECT customer_id, min(order_ts) AS first_order_ts FROM v_orders GROUP BY customer_id) f
  ON f.customer_id = c.customer_id
WHERE c.is_internal = 0;

CREATE TEMP VIEW v_new_customers AS
SELECT customer_id, market, created_at, first_order_ts, first_order_date, first_order_month
FROM v_customer_first_order
WHERE eligible_new = 1;

-- Paid media, one row per (date, market, platform, campaign), in GBP.
--   data-notes.md : UK rows for 2026-09-08 loaded twice; de-duplicate on (date, market, platform, campaign_name)
--     NB the note says "exact duplicates" but they are not: the re-run rows carry ~0.4% higher spend and
--     +1 impression, so SELECT DISTINCT would keep both. We keep the first-loaded row (lowest rowid).
--   data-notes.md : US Meta 2026-09-14..16 missing; NOT filled in here (flagged by issues.py)
CREATE TEMP VIEW v_ad_spend AS
WITH ranked AS (
    SELECT a.*, row_number() OVER (
               PARTITION BY a.date, a.market, a.platform, a.campaign_name ORDER BY a.rowid) AS load_order
    FROM ad_spend_daily a
)
SELECT a.date,
       substr(a.date, 1, 7)                                  AS month,
       date(a.date, 'weekday 0', '-6 days')                  AS week_start,
       a.market, a.platform, a.campaign_name, a.currency,
       a.spend AS spend_local, a.impressions, a.clicks, a.platform_purchases,
       a.platform_revenue                                    AS platform_revenue_local,
       round(a.spend * CASE WHEN a.currency = 'USD' THEN fx.usd_to_gbp ELSE 1.0 END, 4) AS spend_gbp,
       round(a.platform_revenue * CASE WHEN a.currency = 'USD' THEN fx.usd_to_gbp ELSE 1.0 END, 4)
                                                             AS platform_revenue_gbp
FROM ranked a
LEFT JOIN fx_rates fx ON fx.month = substr(a.date, 1, 7)
WHERE a.load_order = 1;

-- Affiliate commission, monthly, in GBP. Not paid media (metric-definitions.md).
CREATE TEMP VIEW v_affiliate AS
SELECT a.month, a.market, a.currency, a.commission AS commission_local,
       round(a.commission * CASE WHEN a.currency = 'USD' THEN fx.usd_to_gbp ELSE 1.0 END, 4) AS commission_gbp
FROM affiliate_commissions a
LEFT JOIN fx_rates fx ON fx.month = a.month;
