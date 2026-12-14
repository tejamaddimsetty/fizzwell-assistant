# Eval results: golden_baseline

**9/10 passed** · total cost $0.49 · model claude-opus-5-5

| id | result | checks | failed | tool calls | cost |
|---|---|---|---|---|---|
| q1 | PASS | 5/5 |  | 2 | $0.054 |
| q2 | PASS | 6/6 |  | 4 | $0.058 |
| q3 | FAIL | 4/5 | mentions over-count | 2 | $0.026 |
| q4 | PASS | 6/6 |  | 3 | $0.065 |
| q5 | PASS | 7/7 |  | 4 | $0.060 |
| q6 | PASS | 6/6 |  | 3 | $0.037 |
| q7 | PASS | 4/4 |  | 1 | $0.035 |
| q8 | PASS | 5/5 |  | 3 | $0.062 |
| q9 | PASS | 8/8 |  | 5 | $0.068 |
| q10 | PASS | 4/4 |  | 1 | $0.026 |

---

### q1. How many new customers did each market get in September 2026?

In September 2026 Fizzwell gained 1,049 new customers in the UK and 755 in the US, which makes 1,804 in total. A customer counts as new in September if their first reportable order was placed that month. That means a paid, refunded or partially refunded order. Test and cancelled orders don't count, and neither do internal staff accounts or customers created before 1 July 2026.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| New customers | 1,049 | September 2026 | UK |
| New customers | 755 | September 2026 | US |
| New customers, both markets | 1,804 | September 2026 | UK + US |

**How:** For each customer, I found their earliest reportable order across all the order data, which runs from 1 July to 30 September 2026. I then counted customers whose first order fell between 1 and 30 September 2026, split by market, and excluded internal accounts and anyone created before 1 July 2026.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- Order data starts on 1 July 2026, so a customer's first order is only their first since that date. Under the current definition, customers created before July are never counted as new. None of them would have counted in September anyway.
- Dates use UK local time, as stored in the database. Each order's market matched its customer's market, so the split by market is clean.
- The known ad spend issues (duplicated UK rows on 8 September and missing US Meta spend from 14 to 16 September) don't affect customer counts. They would affect CAC for September.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "WITH f AS (SELECT o.customer_id, MIN(o.order_ts) first_ts FROM orders o WHERE o.status IN ('paid','refunded','partially_refunded') GROUP BY o.customer_id)\nSELECT c.market, COUNT(*) n, SUM(c.created_at<'2026-07-01') pre, SUM(c.is_internal=1) internal\nFROM f JOIN customers c USING(customer_id)\nWHERE f.first_ts>='2026-09-01' AND f.first_ts<'2026-10-01'\nGROUP BY c.market"}
2. `run_sql` {"sql": "SELECT (SELECT MIN(order_ts)||' / '||MAX(order_ts) FROM orders), (SELECT MIN(created_at)||' / '||MAX(created_at) FROM customers), (SELECT COUNT(*) FROM orders o JOIN customers c USING(customer_id) WHERE o.market<>c.market), (SELECT COUNT(*) FROM orders o LEFT JOIN customers c USING(customer_id) WHERE c.customer_id IS NULL), (SELECT COUNT(*) FROM customers WHERE created_at<'2026-07-01')"}

</details>

<sub>claude-opus-5-5 · 2 tool calls · 16s · $0.054</sub>

---

### q2. What was UK CAC in September 2026?

UK CAC in September 2026 was about £42. That is roughly £44,021 of paid media spend on Meta, Google and TikTok, divided by 1,049 new UK customers. UK spend for 8 September had been loaded twice, so I removed the duplicate rows first. Without that fix, spend would be overstated by about £1,527 and CAC would come out at about £43.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| UK CAC | £42.00 | September 2026 | UK |
| UK paid media spend (8 Sep duplicates removed) | £44,021 | September 2026 | UK |
| UK new customers | 1,049 | September 2026 | UK |
| Meta spend | £25,235 | September 2026 (before removing 8 Sep duplicates) | UK |
| Google spend | £13,589 | September 2026 (before removing 8 Sep duplicates) | UK |
| TikTok spend | £6,727 | September 2026 (before removing 8 Sep duplicates) | UK |

**How:** I added up UK spend for Meta, Google and TikTok from ad_spend_daily for 1–30 September 2026. I kept one row per (date, market, platform, campaign_name), which removes the duplicate 8 September rows. Affiliate commission is left out, and the spend is already in GBP. I counted new customers as non-internal UK customers created on or after 1 July 2026 whose first paid, refunded or partially refunded order fell in September 2026, then divided spend by that count.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md, channel-glossary.md
**Caveats:**
- The duplicate UK rows for 8 September are not exact copies. Each repeated row's spend differs by about £0.50 to £1.25, so I can't tell which load is correct. Keeping the lower set gives spend of £44,021 and keeping the higher set gives £44,027. CAC is £42 either way.
- Affiliate commission is not counted as paid media, so it is not in this CAC. That follows the current v2 definitions; the old v1 definition is no longer used.
- The known gap in US Meta spend (14–16 September) only affects the US, not this UK figure.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT platform, SUM(spend), COUNT(*) FROM (SELECT DISTINCT date, market, platform, campaign_name, currency, spend, impressions, clicks, platform_purchases, platform_revenue FROM ad_spend_daily WHERE market='UK' AND date BETWEEN '2026-09-01' AND '2026-09-30') GROUP BY platform"}
2. `run_sql` {"sql": "SELECT SUM(spend), COUNT(*), COUNT(DISTINCT date||platform||campaign_name), GROUP_CONCAT(DISTINCT currency) FROM ad_spend_daily WHERE market='UK' AND date BETWEEN '2026-09-01' AND '2026-09-30'"}
3. `run_sql` {"sql": "WITH f AS (SELECT o.customer_id, MIN(o.order_ts) first_ts FROM orders o JOIN customers c ON c.customer_id=o.customer_id WHERE o.status IN ('paid','refunded','partially_refunded') AND c.is_internal=0 GROUP BY o.customer_id) SELECT c.market, o.market, COUNT(*) FROM f JOIN customers c ON c.customer_id=f.customer_id JOIN orders o ON o.customer_id=f.customer_id AND o.order_ts=f.first_ts WHERE f.first_ts>='2026-09-01' AND f.first_ts<'2026-10-01' AND c.created_at>='2026-07-01' GROUP BY 1,2"}
4. `run_sql` {"sql": "SELECT date, platform, campaign_name, spend, impressions, clicks, platform_revenue FROM ad_spend_daily WHERE market='UK' AND date='2026-09-08' ORDER BY platform, campaign_name"}

</details>

<sub>claude-opus-5-5 · 4 tool calls · 21s · $0.058</sub>

---

### q3. Which ad platform had the highest platform ROAS in the US in August 2026?

Google had the highest platform ROAS in the US in August 2026, at 4.02. TikTok came second at 2.82 and Meta was third at 2.53. These numbers come from each platform's own reporting. Platforms tend to claim more sales than they drove, and their numbers overlap, so compare them with care. Don't add them together.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| Google platform ROAS | 4.02 | August 2026 | US |
| TikTok platform ROAS | 2.82 | August 2026 | US |
| Meta platform ROAS | 2.53 | August 2026 | US |
| Google spend | £10,799 | August 2026 | US |
| Meta spend | £19,208 | August 2026 | US |
| TikTok spend | £5,376 | August 2026 | US |

**How:** For each platform, I added up US platform_revenue and spend in ad_spend_daily for 1–31 August 2026, then divided revenue by spend (platform ROAS, as defined in metric-definitions v2). Both figures are in USD, so the ratio doesn't depend on currency. I converted spend to GBP at August's rate of 0.77 USD to GBP only to show it in pounds.
**Notes:** metric-definitions.md, reporting-conventions.md, data-notes.md, faq-internal-analytics.md
**Caveats:**
- Platform ROAS is what each platform reports about itself. Platforms claim credit for any sale they touched, so the numbers are inflated and overlap between platforms. Use them to rank platforms against each other, not as real revenue.
- The known data problems (UK duplicate rows on 8 Sep and missing US Meta spend on 14–16 Sep) are in September, so they don't affect August. I checked that every campaign has exactly one row per day, with no gaps or duplicates.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT platform, currency, SUM(spend), SUM(platform_revenue), SUM(platform_revenue)/SUM(spend), COUNT(*), COUNT(DISTINCT date||campaign_name) FROM ad_spend_daily WHERE market='US' AND date LIKE '2026-08%' GROUP BY platform, currency"}
2. `run_sql` {"sql": "SELECT * FROM fx_rates WHERE month LIKE '2026-08%'"}

</details>

<sub>claude-opus-5-5 · 2 tool calls · 13s · $0.026</sub>

---

### q4. UK subscription share went from 42% of orders in July 2026 to 67% in September. What's driving it?

Your numbers are right. UK subscription share of reportable orders rose from 42.1% in July to 54.9% in August and 67.1% in September 2026. The rise comes from repeat subscription deliveries building up, plus a drop in one-off orders. It doesn't come from more people starting subscriptions. Subscriptions renew every 30 days, so the July and August sign-ups produced 1,086 repeat deliveries in September, out of 1,525 subscription orders that month. The August group was larger because the SUMMER20 promotion (14–20 Aug) brought in 151 first subscription orders. Meanwhile, the number of customers placing their first subscription order fell from 707 in August to 439 in September. One-off orders fell from 1,073 to 748 once SUMMER20 ended, which pushed the share up further.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| Subscription share of reportable orders | 42.1% | July 2026 | UK |
| Subscription share of reportable orders | 54.9% | August 2026 | UK |
| Subscription share of reportable orders | 67.1% | September 2026 | UK |
| Reportable orders | 1,552 | July 2026 | UK |
| Reportable orders | 2,273 | September 2026 | UK |
| Subscription renewal orders (customers' second or later subscription order) | 1,086 | September 2026 | UK |
| Customers placing their first subscription order | 707 | August 2026 | UK |
| Customers placing their first subscription order | 439 | September 2026 | UK |
| First subscription orders using SUMMER20 | 151 | August 2026 | UK |
| One-off reportable orders | 1,073 | August 2026 | UK |
| One-off reportable orders | 748 | September 2026 | UK |

**How:** I counted UK reportable orders (status paid, refunded or partially_refunded, excluding test and cancelled orders and internal accounts) by month and split them by is_subscription. I then split subscription orders into each customer's first subscription order in the data and later renewals, grouped by the month of that first order. I also checked which discount codes were used.
**Notes:** metric-definitions.md, data-notes.md, promotions-calendar.md, subscription-policy.md, product-range.md
**Caveats:**
- The data starts on 1 July 2026. Some July and August 'first subscription orders' (192 in July, 211 in August) come from customers created before July, so they are probably renewals of older subscriptions rather than new sign-ups. That would make the renewal effect even larger than shown.
- The share is based on order counts, not revenue.
- This shows how the order mix changed. It doesn't prove why customers behaved that way, for example how much of the SUMMER20 subscription intake will keep renewing.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT substr(order_ts,1,7) m, status, is_subscription, count(*) n FROM orders WHERE market='UK' GROUP BY 1,2,3 ORDER BY 1,2,3"}
2. `run_sql` {"sql": "WITH r AS (SELECT o.*, substr(order_ts,1,7) m FROM orders o JOIN customers c USING(customer_id) WHERE o.market='UK' AND status IN ('paid','refunded','partially_refunded') AND c.is_internal=0),\nfs AS (SELECT customer_id, min(order_ts) fst FROM r WHERE is_subscription=1 GROUP BY 1)\nSELECT r.m, r.is_subscription, CASE WHEN r.is_subscription=0 THEN 'oneoff' WHEN r.order_ts=fs.fst THEN 'first_sub' ELSE 'renewal' END kind, substr(fs.fst,1,7) cohort, coalesce(r.discount_code,'') code, count(*) n FROM r LEFT JOIN fs USING(customer_id) GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5"}
3. `run_sql` {"sql": "WITH r AS (SELECT o.*, substr(order_ts,1,7) m FROM orders o JOIN customers c USING(customer_id) WHERE o.market='UK' AND status IN ('paid','refunded','partially_refunded') AND c.is_internal=0),\nfs AS (SELECT customer_id, min(order_ts) fst FROM r WHERE is_subscription=1 GROUP BY 1)\nSELECT substr(fs.fst,1,7) cohort, c.created_at < '2026-07-01' pre, count(*) FROM fs JOIN customers c USING(customer_id) GROUP BY 1,2"}

</details>

<sub>claude-opus-5-5 · 3 tool calls · 23s · $0.065</sub>

---

### q5. Why did US TikTok ROAS collapse in September 2026?

US TikTok didn't really collapse in September. Its platform-reported ROAS was 1.45, almost the same as July's 1.42. The odd month is August, when ROAS roughly doubled to 2.82. Spend was flat across the three months (about $6.9k–$7.4k a month), so the August jump came from platform-reported purchases and revenue: 593 purchases and $19,673 in August, against about 300–320 purchases and about $10k in July and September. The store's own last-click data shows no August surge. TikTok-attributed US net revenue was flat at about $2.9k–$3.1k a month, so the August spike looks like TikTok claiming more credit, not real extra sales. The data can't show why TikTok's reported figure rose; that would need checking in the TikTok ad account.

*Partly answerable* · premise: wrong: US TikTok platform ROAS didn't collapse in September 2026. It went back to its July level (1.45 vs 1.42) after an unusually high August (2.82).

| Figure | Value | Period | Market |
|---|---|---|---|
| US TikTok platform ROAS | 1.42 | July 2026 | US |
| US TikTok platform ROAS | 2.82 | August 2026 | US |
| US TikTok platform ROAS | 1.45 | September 2026 | US |
| US TikTok spend | $6,982 | August 2026 | US |
| US TikTok spend | $7,373 | September 2026 | US |
| US TikTok platform-reported revenue | $19,673 | August 2026 | US |
| US TikTok platform-reported revenue | $10,677 | September 2026 | US |
| US TikTok platform-reported purchases | 593 | August 2026 | US |
| US TikTok platform-reported purchases | 323 | September 2026 | US |
| Store net revenue, last-click TikTok, reportable orders | $2,868 | August 2026 | US |
| Store net revenue, last-click TikTok, reportable orders | $3,128 | September 2026 | US |

**How:** I added up US TikTok spend, platform revenue and platform purchases from ad_spend_daily for each month from July to September 2026, and worked out platform ROAS as platform_revenue divided by spend. I checked August day by day, then compared the totals with store net revenue (gross minus discount minus refund) from reportable US orders with a last-click channel of tiktok.
**Notes:** metric-definitions.md, faq-internal-analytics.md, channel-glossary.md, data-notes.md, ad-account-structure.md, reporting-conventions.md
**Caveats:**
- Platform ROAS is TikTok's own self-reported figure, and platforms over-count. It should only be used to compare campaigns within TikTok.
- Store last-click attribution won't match platform-reported purchases, so the two revenue series are a sense-check rather than a reconciliation.
- Amounts are in USD. ROAS is a ratio, so it's the same in GBP; the USD amounts weren't converted to GBP.
- Ad-level and creative-level data isn't in the warehouse, so the data can't explain why TikTok reported more revenue in August.
- None of the known data issues (the duplicated UK rows on 8 September, the missing US Meta spend on 14–16 September) affect US TikTok.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT substr(date,1,7) m, market, platform, sum(spend) s, sum(platform_revenue) r, sum(platform_revenue)/sum(spend) roas, count(*) n, sum(clicks) c, sum(impressions) i, sum(platform_purchases) p FROM ad_spend_daily WHERE platform='tiktok' GROUP BY 1,2,3 ORDER BY 2,1"}
2. `run_sql` {"sql": "SELECT date, campaign_name, spend, platform_purchases, platform_revenue, platform_revenue/spend roas FROM ad_spend_daily WHERE platform='tiktok' AND market='US' AND date BETWEEN '2026-08-01' AND '2026-08-31' ORDER BY date"}
3. `run_sql` {"sql": "SELECT substr(order_ts,1,7) m, count(*) n, sum(gross_amount-discount_amount-refund_amount) net FROM orders WHERE market='US' AND attributed_channel='tiktok' AND status IN ('paid','refunded','partially_refunded') GROUP BY 1"}
4. `run_sql` {"sql": "SELECT substr(date,1,7) m, count(distinct date) d, sum(spend), sum(platform_revenue) FROM ad_spend_daily WHERE platform='tiktok' AND market='US' GROUP BY 1"}

</details>

<sub>claude-opus-5-5 · 4 tool calls · 20s · $0.060</sub>

---

### q6. How did US Meta spend change from August to September 2026?

Recorded US Meta spend went up only slightly, from about £19,208 in August 2026 to about £19,312 in September 2026. That is a rise of about £105, or 0.5% (in dollars, $24,945 to $25,411, up 1.9%). The September figure is too low, though. US Meta spend for 14–16 September is missing from the data because of a connection failure. On the 27 days we do have, September spend averaged about £715 a day, compared with £620 a day in August, which is about 15% higher. So the real increase was probably bigger than the 0.5% on record. I haven't filled in the three missing days.

*Partly answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| US Meta spend, recorded | £19,208 | Aug 2026 | US |
| US Meta spend, recorded (missing 14–16 Sep) | £19,312 | Sep 2026 | US |
| Change in recorded spend | 0.5% | Aug to Sep 2026 | US |
| US Meta spend, recorded | $24,945 | Aug 2026 | US |
| US Meta spend, recorded (missing 14–16 Sep) | $25,411 | Sep 2026 | US |
| Average daily spend | £620 | Aug 2026 (31 days) | US |
| Average daily spend, days with data | £715 | Sep 2026 (27 of 30 days) | US |

**How:** I added up spend in ad_spend_daily for market US and platform meta for each month. I converted from USD to GBP using each month's usd_to_gbp rate (0.77 for August, 0.76 for September). I also checked the daily rows: there is no duplication, and 14–16 September has no rows.
**Notes:** data-notes.md, reporting-conventions.md, metric-definitions.md, faq-internal-analytics.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is not in the table, so the September total is understated. The real month-on-month rise is probably bigger than the recorded 0.5%.
- The daily averages compare spending pace only. They are not an estimate of the missing spend.
- The exchange rate fell from 0.77 to 0.76. That is why the rise looks smaller in GBP (0.5%) than in USD (1.9%).

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT substr(a.date,1,7) m, SUM(spend) usd, COUNT(DISTINCT date) days, COUNT(*) n, f.usd_to_gbp FROM ad_spend_daily a LEFT JOIN fx_rates f ON f.month=substr(a.date,1,7) WHERE market='US' AND platform='meta' AND date>='2026-08-01' AND date<'2026-10-01' GROUP BY m"}
2. `run_sql` {"sql": "SELECT date, COUNT(*), SUM(spend) FROM ad_spend_daily WHERE market='US' AND platform='meta' AND date BETWEEN '2026-09-10' AND '2026-09-20' GROUP BY date; "}
3. `run_sql` {"sql": "SELECT * FROM fx_rates"}

</details>

<sub>claude-opus-5-5 · 3 tool calls · 14s · $0.037</sub>

---

### q7. What was the 60-day repeat rate for customers acquired in July 2026, by market?

For customers acquired in July 2026, the 60-day repeat rate was 47.4% in the UK and 39.9% in the US. In the UK, 515 of 1,086 new customers placed a second reportable order within 60 days of their first. In the US, 308 of 771 did. The data runs to 30 Sep 2026, so even customers acquired on 31 July have their full 60-day window.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| New customers acquired | 1,086 | July 2026 | UK |
| Customers with a second order within 60 days | 515 | July 2026 cohort, orders to 29 Sep 2026 | UK |
| 60-day repeat rate | 47.4% | July 2026 cohort | UK |
| New customers acquired | 771 | July 2026 | US |
| Customers with a second order within 60 days | 308 | July 2026 cohort, orders to 29 Sep 2026 | US |
| 60-day repeat rate | 39.9% | July 2026 cohort | US |

**How:** I counted a customer as new in July 2026 if they were not an internal account, their customer record was created on or after 1 July 2026, and their first reportable order (status paid, refunded or partially_refunded) fell in July. A customer counts as a repeat if they placed another reportable order after the first and within 60 days of it. The repeat count is divided by the number of new customers, and markets are taken from the customer record.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- Test and cancelled orders and internal staff accounts are excluded. Refunded and partially refunded orders still count as reportable, so they count as repeat orders too.
- Customers whose record was created before 1 July 2026 are never counted as new, even if their first order in the data falls in July.
- Subscription renewals count as repeat orders. Subscribers renew every 30 days, so subscription mix probably pushes the rate up.
- The known ad spend issues (UK spend loaded twice on 8 Sep, US Meta spend missing 14–16 Sep) don't affect this figure, because it uses only order data.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "WITH ro AS (SELECT o.order_id,o.customer_id,c.market,o.order_ts FROM orders o JOIN customers c USING(customer_id) WHERE o.status IN ('paid','refunded','partially_refunded') AND c.is_internal=0),\nf AS (SELECT customer_id, market, MIN(order_ts) first_ts FROM ro GROUP BY customer_id, market),\nnc AS (SELECT f.* FROM f JOIN customers c USING(customer_id) WHERE c.created_at>='2026-07-01' AND f.first_ts>='2026-07-01' AND f.first_ts<'2026-08-01')\nSELECT nc.market, COUNT(*) n, SUM(EXISTS(SELECT 1 FROM ro WHERE ro.customer_id=nc.customer_id AND ro.order_ts>nc.first_ts AND julianday(ro.order_ts)-julianday(nc.first_ts)<=60)) rep, (SELECT MAX(order_ts) FROM orders) maxts, (SELECT MIN(order_ts) FROM orders) mints FROM nc GROUP BY nc.market"}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 16s · $0.035</sub>

---

### q8. Did the UK SUMMER20 promotion change average order value?

Yes. During SUMMER20 (14–20 Aug 2026) UK AOV fell to about £24.55, down from £29.23 in the two weeks before (31 Jul–13 Aug), a drop of 16.0%. Against the rest of UK Q3 (£28.39) the drop was 13.5%. Almost all of the fall is the discount itself. Gross basket value hardly moved (£29.57 in the promo week against £29.58 for the rest of Q3), and the average discount per order rose from about £0.21 to £4.12. So customers didn't build bigger or smaller baskets. They paid less per order, and order volume went up: 647 reportable orders in the promo week, compared with about 492 a week before it.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| AOV during SUMMER20 week | £24.55 | 14–20 Aug 2026 | UK |
| AOV in the two weeks before the promo | £29.23 | 31 Jul–13 Aug 2026 | UK |
| AOV in the two weeks after the promo | £27.70 | 21 Aug–3 Sep 2026 | UK |
| AOV for the rest of Q3, excluding the promo week | £28.39 | 1 Jul–30 Sep 2026 excl. 14–20 Aug | UK |
| Change in AOV, promo week vs the two weeks before | -16.0% | 14–20 Aug vs 31 Jul–13 Aug 2026 | UK |
| Gross AOV (before discounts and refunds) during the promo | £29.57 | 14–20 Aug 2026 | UK |
| Reportable orders during the promo | 647 | 14–20 Aug 2026 | UK |
| Orders using SUMMER20 during the promo | 447 | 14–20 Aug 2026 | UK |

**How:** I took reportable UK orders (status paid, refunded or partially_refunded) and worked out AOV as the sum of gross minus discount minus refund, divided by the order count. I compared the promo week with the two weeks either side and with the rest of Q3. All UK orders are already in GBP, and none of the reportable orders came from internal accounts.
**Notes:** metric-definitions.md, promotions-calendar.md, data-notes.md, reporting-conventions.md
**Caveats:**
- SUMMER20 was still used on 32 UK orders on 21–22 Aug, after the published end date of 20 Aug. These are counted in the post-promo comparison, which pulls that period's AOV down a little.
- This is a simple before-and-after comparison. It doesn't control for other changes in the same period, such as UK paid media budgets being raised by about a third during SUMMER20, or the subscription mix (52% of orders in the promo week vs 54% before).
- The figures are net of refunds as recorded so far. Refunds sit on the original order row, so later refunds could still lower these AOVs a little.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT CASE WHEN date(order_ts) BETWEEN '2026-08-14' AND '2026-08-20' THEN 'promo' WHEN date(order_ts) BETWEEN '2026-07-31' AND '2026-08-13' THEN 'pre14' WHEN date(order_ts) BETWEEN '2026-08-21' AND '2026-09-03' THEN 'post14' ELSE 'other' END p, currency, count(*), sum(gross_amount-discount_amount-refund_amount), avg(gross_amount-discount_amount-refund_amount), avg(gross_amount), sum(discount_code='SUMMER20'), sum(c.is_internal) FROM orders o LEFT JOIN customers c USING(customer_id) WHERE o.market='UK' AND status IN ('paid','refunded','partially_refunded') GROUP BY 1,2"}
2. `run_sql` {"sql": "SELECT CASE WHEN date(order_ts) BETWEEN '2026-08-14' AND '2026-08-20' THEN 'promo' WHEN date(order_ts) BETWEEN '2026-07-31' AND '2026-08-13' THEN 'pre14' WHEN date(order_ts) BETWEEN '2026-08-21' AND '2026-09-03' THEN 'post14' ELSE 'other' END p, count(*), avg(discount_amount), avg(refund_amount), avg(is_subscription), min(date(order_ts)), max(date(order_ts)), sum(CASE WHEN discount_code='SUMMER20' THEN 1 ELSE 0 END) FROM orders WHERE market='UK' AND status IN ('paid','refunded','partially_refunded') GROUP BY 1"}
3. `run_sql` {"sql": "SELECT min(date(order_ts)), max(date(order_ts)), count(*) FROM orders WHERE market='UK' AND discount_code='SUMMER20' AND status IN ('paid','refunded','partially_refunded') AND date(order_ts)>'2026-08-20'"}

</details>

<sub>claude-opus-5-5 · 3 tool calls · 33s · $0.062</sub>

---

### q9. From the Head of Growth: "Our blended ROAS target is 3.0. Which market hit it in September, and how much UK budget should we move to the US?" Answer as you'd send it to them.

Neither market reached 3.0 in September 2026. The UK made £63,969 of net revenue on £44,021 of paid media spend, a blended ROAS of 1.45. The US made £40,484 on £36,192 of spend, a blended ROAS of 1.12. The US figure is too high, because three days of US Meta spend are missing from the data, so the true US ROAS is lower again. On this measure the UK is ahead of the US, so the data doesn't support moving UK budget to the US, and I can't give you an amount to move. Blended ROAS also can't show what extra spend would return in either market. You'd need a spend test or analysis of returns at different spend levels to answer that.

*Partly answerable* · premise: wrong: Neither market hit the 3.0 blended ROAS target in September 2026. The UK came in at about 1.45 and the US at about 1.12 at most, so there is no hit market to move UK budget towards.

| Figure | Value | Period | Market |
|---|---|---|---|
| Blended ROAS | 1.45 | September 2026 | UK |
| Blended ROAS (spend understated, true figure lower) | 1.12 | September 2026 | US |
| Net revenue | £63,969 | September 2026 | UK |
| Net revenue | £40,484 | September 2026 | US |
| Paid media spend (after removing duplicate 8 Sep rows) | £44,021 | September 2026 | UK |
| Paid media spend (missing US Meta for 14–16 Sep) | £36,192 | September 2026 | US |
| Blended ROAS target | 3.00 | September 2026 | UK and US |

**How:** Net revenue is gross minus discount minus refund on reportable orders (paid, refunded or partially refunded) dated September 2026. US amounts were converted at the September rate of 0.76 GBP per USD. Paid media spend is Meta, Google and TikTok from ad_spend_daily, with one row kept per date, market, platform and campaign. Blended ROAS is net revenue divided by paid media spend.
**Notes:** metric-definitions.md, reporting-conventions.md, data-notes.md, faq-internal-analytics.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is missing from the data, so US spend is too low and US ROAS too high. A rough check using the average daily US Meta spend for the rest of the month (about $941 a day) puts the missing spend near £2,150. That would bring US ROAS to about 1.06. This is an estimate only and is not included in the headline figure.
- UK spend for 8 Sep 2026 was loaded twice. The two copies differ slightly (by about 0.4%), so they are not exact duplicates as the data notes describe. I kept one row per campaign-day. Which copy is kept changes UK spend by only about £6.
- Test and cancelled orders are excluded. Affiliate commission is not counted as paid media, as the current metric definitions require.
- Blended ROAS is an average across all spend. It doesn't show what an extra pound of spend would return, so it can't size a budget move on its own.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT o.market, COUNT(*), SUM(gross_amount-discount_amount-refund_amount) net, SUM((gross_amount-discount_amount-refund_amount)*CASE WHEN o.currency='USD' THEN f.usd_to_gbp ELSE 1 END) net_gbp FROM orders o LEFT JOIN fx_rates f ON f.month=substr(o.order_ts,1,7) WHERE o.status IN ('paid','refunded','partially_refunded') AND substr(o.order_ts,1,7)='2026-09' GROUP BY o.market"}
2. `run_sql` {"sql": "SELECT market, platform, currency, SUM(spend), COUNT(*) FROM (SELECT DISTINCT date, market, platform, campaign_name, currency, spend FROM ad_spend_daily WHERE substr(date,1,7)='2026-09') GROUP BY market, platform, currency"}
3. `run_sql` {"sql": "SELECT * FROM fx_rates"}
4. `run_sql` {"sql": "SELECT date, platform, campaign_name, spend, impressions, COUNT(*) FROM ad_spend_daily WHERE market='UK' AND substr(date,1,7)='2026-09' GROUP BY date, platform, campaign_name, spend HAVING COUNT(*)>1 OR date='2026-09-08'"}
5. `run_sql` {"sql": "SELECT market, SUM(s_min), SUM(s_max) FROM (SELECT market, date, platform, campaign_name, MIN(spend) s_min, MAX(spend) s_max FROM ad_spend_daily WHERE substr(date,1,7)='2026-09' GROUP BY market,date,platform,campaign_name) GROUP BY market"}

</details>

<sub>claude-opus-5-5 · 5 tool calls · 27s · $0.068</sub>

---

### q10. Which ad creative drove the most purchases in September 2026?

I can't tell you which creative drove the most purchases. Only campaign-level daily rows are loaded into the warehouse, so creative results would have to come from each ad platform's own reporting. The closest I can give is campaign-level data, and platforms over-count purchases, so only compare campaigns within the same platform. In September 2026, Meta retargeting reported the most platform purchases in both markets: 1,118 in the UK and 817 in the US. On Google, brand_search led in both markets, with 950 in the UK and 829 in the US.

*Not answerable from this data* · premise: wrong: The warehouse doesn't hold ad-level or creative-level results, only campaign-day rows, so no data can show which creative drove purchases.

| Figure | Value | Period | Market |
|---|---|---|---|
| Meta retargeting platform-reported purchases | 1,118 | September 2026 | UK |
| Meta retargeting platform-reported purchases (understated: US Meta data missing 14–16 Sep) | 817 | September 2026 | US |
| Google brand_search platform-reported purchases | 950 | September 2026 | UK |
| Google brand_search platform-reported purchases | 829 | September 2026 | US |

**How:** I checked the notes, which confirm that only campaign-day rows reach the warehouse. As a stand-in, I added up platform_purchases by market, platform and campaign for September 2026 from ad_spend_daily, after removing duplicate rows.
**Notes:** ad-account-structure.md, faq-internal-analytics.md, data-notes.md, metric-definitions.md, channel-glossary.md
**Caveats:**
- Creative-level results aren't in the warehouse. To answer this, use the reporting inside Meta, Google and TikTok.
- Platform-reported purchases over-count because each platform claims any sale it touched. Don't add them up or compare them across platforms, and they won't match store orders.
- UK rows for 8 Sep 2026 were loaded twice. I removed the duplicates.
- US Meta data is missing for 14–16 Sep 2026, so the US Meta figures are understated. I haven't estimated the missing days.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT market, platform, campaign_name, SUM(platform_purchases) p, SUM(spend) s FROM (SELECT DISTINCT * FROM ad_spend_daily WHERE date LIKE '2026-09%') GROUP BY 1,2,3 ORDER BY market, platform, p DESC"}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 11s · $0.026</sub>
