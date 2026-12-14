# Fizzwell assistant: answers

Generated 2026-12-13 18:17 by `fizz --all` (model claude-opus-5-5, effort medium). Unedited output.


---

## 1. How many new customers did each market get in September 2026?

In September 2026 (1–30 Sep), the UK got 1,049 new customers and the US got 755, which is 1,804 in total. 'New customer' follows the current v2 definition: a customer whose first reportable order (paid, refunded or partially refunded) falls in September. Customers whose accounts were created before 1 Jul 2026 never count as new, and internal staff accounts are left out.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| New customers | 1,049 | 2026-09-01 to 2026-09-30 | UK |
| New customers | 755 | 2026-09-01 to 2026-09-30 | US |
| New customers, both markets | 1,804 | 2026-09-01 to 2026-09-30 | UK+US |

**How:** I used get_metric for new_customers from 1 to 30 Sep 2026, broken down by market, which counts rows in v_new_customers by first_order_date. The definition is the v2 one from metric-definitions.md.
**Notes:** metric-definitions.md
**Caveats:**
- 12 US orders placed between 7 and 27 Sep 2026 are recorded in GBP but priced at USD list prices. They are treated as USD. This affects money figures only, not customer counts, and Growth Analytics should correct it at source.
- The September spend problems (UK spend loaded twice on 8 Sep; US Meta spend missing 14–16 Sep) don't affect these counts. They would matter if you work out CAC from them.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "new_customers", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 9s · $0.020</sub>


---

## 2. What was UK CAC in September 2026?

UK CAC in September 2026 was £41.96: £44,021 of paid media spend (Meta, Google and TikTok) divided by 1,049 new customers. This uses the current v2 definition, so affiliate commission is left out of the cost. The UK spend for 8 Sep was loaded twice, and the duplicate rows have been removed. Because the two loads don't quite match, the result could move very slightly.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| CAC | £41.96 | 1–30 Sep 2026 | UK |
| Paid media spend | £44,021 | 1–30 Sep 2026 | UK |
| New customers | 1,049 | 1–30 Sep 2026 | UK |

**How:** I used get_metric 'cac' for the UK, 1–30 Sep 2026. This is paid media spend from v_ad_spend (Meta, Google and TikTok, de-duplicated, in GBP) divided by new customers from v_new_customers whose first reportable order fell in that period. This follows the v2 definition: affiliate commission is excluded, internal accounts are excluded, and customers created before 1 Jul 2026 never count as new.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- The UK ad spend for 8 Sep 2026 was loaded twice. I de-duplicated it on (date, market, platform, campaign) and kept the first load. The data note says the rows are exact duplicates, but the re-run rows actually show about 0.4% higher spend. If the second load is the correct one, September spend and CAC would be very slightly higher.
- CAC here covers paid media only. Under the superseded v1 definition, which added affiliate commission, the figure would have been higher.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "cac", "market": "UK", "start": "2026-09-01", "end": "2026-09-30"}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 8s · $0.018</sub>


---

## 3. Which ad platform had the highest platform ROAS in the US in August 2026?

In the US in August 2026, Google had the highest platform ROAS at 4.02. TikTok came next at 2.82 and Meta was lowest at 2.53. These ROAS figures are what each platform reports about itself. Each platform claims credit for any sale it touched, so the figures overstate real returns and can't be added together or treated as store revenue. Google's lead may also partly come from brand search, which picks up customers who were already looking for us. That part is a guess: I can't test it from this data. Google's lead is not the same as the extra return you'd get from moving more budget into Google.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Google platform ROAS | 4.02 | Aug 2026 | US |
| TikTok platform ROAS | 2.82 | Aug 2026 | US |
| Meta platform ROAS | 2.53 | Aug 2026 | US |
| Google spend | £10,799 | Aug 2026 | US |
| Meta spend | £19,208 | Aug 2026 | US |
| TikTok spend | £5,376 | Aug 2026 | US |

**How:** I used the platform_roas metric for the US, 1–31 Aug 2026, broken down by platform. It follows the v2 definition: platform-reported revenue divided by spend, both converted from USD to GBP at the August rate.
**Notes:** metric-definitions.md, faq-internal-analytics.md, reporting-conventions.md
**Caveats:**
- Platform revenue is each ad platform's own claim. Platforms over-count, so use these figures to compare platforms with each other, not as store revenue, and never add them up across platforms.
- No known data issues affect US ad spend in August 2026. The US Meta spend outage was 14–16 Sep.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "market": "US", "start": "2026-08-01", "end": "2026-08-31", "breakdown": ["platform"]}

Data checks attached by the tools:
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 8s · $0.020</sub>


---

## 4. UK subscription share went from 42% of orders in July 2026 to 67% in September. What's driving it?

The figures are correct: UK subscription share was 42.1% in July 2026, 54.9% in August and 67.1% in September. Most of the rise comes from subscription renewals building up. Customers who first ordered in July and August were on a 30-day subscription, so their renewals landed in later months. Repeat subscription orders from those new customers went from 10 in July to 442 in August and 802 in September, while first orders (one-off and subscription) stayed roughly flat or fell slightly. SUMMER20 adds a little: 144 of September's subscription orders were renewals from customers whose first order used SUMMER20. Without that group, September share would be 65.4%. There is also something odd in the data. Customers who signed up before July placed 237 one-off orders in July and 240 in August, then none at all from 31 Aug, even though their subscription orders carried on. If their one-off orders had continued at about 240 a month, September share would be about 60.7% rather than 67.1%. That cliff looks like a data problem and should be checked before anyone acts on the 67%.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| Subscription share | 42.1% | Jul 2026 | UK |
| Subscription share | 54.9% | Aug 2026 | UK |
| Subscription share | 67.1% | Sep 2026 | UK |
| Subscription orders | 654 | Jul 2026 | UK |
| Subscription orders | 1,525 | Sep 2026 | UK |
| Repeat subscription orders from customers new since July | 10 | Jul 2026 | UK |
| Repeat subscription orders from customers new since July | 802 | Sep 2026 | UK |
| Subscription orders from SUMMER20 first-order group | 144 | Sep 2026 | UK |
| One-off orders from customers who signed up before July | 240 | Aug 2026 | UK |
| One-off orders from customers who signed up before July | 0 | Sep 2026 | UK |
| Subscription share excluding SUMMER20 first-order group | 65.4% | Sep 2026 | UK |
| Subscription share if pre-July one-off orders had stayed at about 240 (illustrative) | 60.7% | Sep 2026 | UK |

**How:** I used get_metric subscription_share for UK, broken down by month, with the v2 definition: reportable orders with is_subscription = 1 divided by all reportable orders. I then used run_sql on v_orders, joined to v_new_customers and v_customer_first_order, to split each month's orders three ways: one-off vs subscription; first vs repeat order for customers who are new under v2; and customers who signed up before July. I also split out the customers whose first order used SUMMER20, and checked the pre-July one-off orders week by week and day by day.
**Notes:** metric-definitions.md, promotions-calendar.md, subscription-policy.md, data-notes.md
**Caveats:**
- Customers who signed up before 1 July 2026 have no one-off orders in the cleaned data from 31 Aug 2026, after about 240 a month in July and August, but their subscription orders continue. No note explains this. It looks like a loading or flagging problem, not real behaviour, and it inflates September share. It should be checked against the raw orders table, which I did not query.
- Data starts on 1 Jul 2026, so July contains almost no renewals from subscribers acquired in the window. Part of the rise is the normal build-up of a 30-day renewal cycle, not a change in what customers choose.
- The data has no subscription cancellations or pauses, and no traffic or conversion data. So it can't say whether churn or a change in how many visitors buy contributed.
- SUMMER20 is listed as running 14–20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "subscription_share", "market": "UK", "breakdown": ["month"]}
2. `describe_data` {}
3. `run_sql` {"sql": "WITH o AS (SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts) rn FROM v_orders o WHERE market='UK'), c AS (SELECT customer_id, MAX(CASE WHEN rn=1 THEN discount_code END) first_code, MAX(CASE WHEN rn=1 THEN is_subscription END) first_sub, MAX(CASE WHEN rn=1 THEN month END) first_month FROM o GROUP BY customer_id) SELECT o.month, o.is_subscription, CASE WHEN o.rn=1 THEN 'first' ELSE 'repeat' END ord_type, CASE WHEN c.first_code='SUMMER20' THEN 'summer20_cohort' ELSE 'other' END cohort, COUNT(*) n FROM o JOIN c USING(customer_id) GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"}
4. `run_sql` {"sql": "SELECT o.month, o.is_subscription, CASE WHEN n.customer_id IS NULL THEN CASE WHEN f.created_at < '2026-07-01' THEN 'pre_july_customer' ELSE 'other' END WHEN o.order_ts = n.first_order_ts THEN 'new_cust_first_order' ELSE 'new_cust_repeat' END grp, COUNT(*) n, ROUND(SUM(o.net_gbp)) net FROM v_orders o LEFT JOIN v_new_customers n ON o.customer_id=n.customer_id LEFT JOIN v_customer_first_order f ON o.customer_id=f.customer_id WHERE o.market='UK' GROUP BY 1,2,3 ORDER BY 1,2,3"}
5. `run_sql` {"sql": "SELECT o.week_start, SUM(CASE WHEN o.is_subscription=0 THEN 1 ELSE 0 END) oneoff, SUM(o.is_subscription) sub, MAX(o.order_date) last_date FROM v_orders o JOIN v_customer_first_order f ON o.customer_id=f.customer_id WHERE o.market='UK' AND f.created_at < '2026-07-01' GROUP BY 1 ORDER BY 1"}
6. `run_sql` {"sql": "SELECT o.order_date, SUM(CASE WHEN o.is_subscription=0 THEN 1 ELSE 0 END) oneoff, SUM(o.is_subscription) sub FROM v_orders o JOIN v_customer_first_order f ON o.customer_id=f.customer_id WHERE o.market='UK' AND f.created_at < '2026-07-01' AND o.order_date BETWEEN '2026-08-26' AND '2026-09-04' GROUP BY 1 ORDER BY 1"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

</details>

<sub>claude-opus-5-5 · 6 tool calls · 49s · $0.147</sub>


---

## 5. Why did US TikTok ROAS collapse in September 2026?

Nothing collapsed in September. August was a one-off spike in TikTok's own reporting. US TikTok's platform-reported ROAS was 1.42 in July, 2.82 in August and 1.45 in September, with spend flat at about £5.4k–5.6k a month. The jump began exactly on 1 Aug and ended exactly on 1 Sep: TikTok claimed about 593 purchases in August, against 301 in July and 323 in September. Our store's records show no matching change. Orders the store credits to TikTok (last click) were 79, 73 and 80, and net revenue was about £2.4k, £2.2k and £2.4k. So by our numbers TikTok has returned a steady 0.41 to 0.44 of revenue per pound of spend all quarter. The data can't tell us why TikTok's claimed sales doubled for August. The clean month-boundary start and stop suggests a change in how TikTok counted sales, such as its attribution window or conversion tracking, but that is a guess. Performance Marketing should check the account settings for that month.

*Answerable* · premise: wrong: US TikTok ROAS didn't collapse in September. Its platform-reported ROAS of 1.45 in Sep 2026 is back at its July level of 1.42. August (2.82) was the outlier, and the store's own records show no change in TikTok's sales in any of the three months.

| Figure | Value | Period | Market |
|---|---|---|---|
| TikTok platform ROAS | 1.42 | Jul 2026 | US |
| TikTok platform ROAS | 2.82 | Aug 2026 | US |
| TikTok platform ROAS | 1.45 | Sep 2026 | US |
| TikTok spend | £5,376 | Aug 2026 | US |
| TikTok spend | £5,604 | Sep 2026 | US |
| TikTok platform-reported purchases | 593 | Aug 2026 | US |
| TikTok platform-reported purchases | 323 | Sep 2026 | US |
| Store orders last-click attributed to TikTok | 73 | Aug 2026 | US |
| Store orders last-click attributed to TikTok | 80 | Sep 2026 | US |
| Store net revenue last-click attributed to TikTok | £2,208 | Aug 2026 | US |
| Store net revenue last-click attributed to TikTok | £2,377 | Sep 2026 | US |

**How:** I computed platform ROAS (v2 definition: platform_revenue / spend, which uses TikTok's own revenue figures) for US TikTok by month with get_metric, and checked the daily rows in v_ad_spend to find where the change starts and stops. To compare with the store's view, I summed reportable US orders and net revenue in v_orders, grouped by month and by attributed_channel (last click).
**Notes:** metric-definitions.md, faq-internal-analytics.md, ad-account-structure.md, data-notes.md, promotions-calendar.md
**Caveats:**
- Platform revenue is TikTok's own claim. Platforms over-count, so it's only good for comparing within TikTok, not as store revenue.
- Store last-click attribution understates prospecting channels like TikTok video. The store's TikTok-attributed figures are a lower bound on its impact, not its true return.
- The warehouse only holds campaign-day rows (US TikTok has one campaign, prospecting_video), so ad- or creative-level causes can't be checked.
- 12 US orders from 7–27 Sep 2026 were recorded as GBP but priced at USD list prices. They are treated as USD and converted. None are attributed to TikTok.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "market": "US", "platform": "tiktok", "breakdown": ["month"]}
2. `get_metric` {"metric": "platform_roas", "market": "US", "breakdown": ["month", "platform"]}
3. `run_sql` {"sql": "SELECT date, campaign_name, round(spend_gbp,2) s, round(platform_revenue_gbp,2) r, platform_purchases p FROM v_ad_spend WHERE market='US' AND platform='tiktok' AND date BETWEEN '2026-07-25' AND '2026-09-10' ORDER BY date"}
4. `run_sql` {"sql": "SELECT strftime('%Y-%m', order_date) m, attributed_channel, count(*) n, round(sum(net_revenue_gbp),0) rev FROM v_orders WHERE market='US' GROUP BY m, attributed_channel ORDER BY attributed_channel, m"} (error)
5. `describe_data` {}
6. `run_sql` {"sql": "SELECT month, attributed_channel, count(*) n, round(sum(net_gbp),0) rev, sum(currency_mislabelled) mislab FROM v_orders WHERE market='US' GROUP BY month, attributed_channel ORDER BY attributed_channel, month"}

Data checks attached by the tools:
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 6 tool calls · 26s · $0.104</sub>


---

## 6. How did US Meta spend change from August to September 2026?

Recorded US Meta spend was about flat: £19,208 in August 2026 and £19,312 in September 2026, up £105 (+0.5%). The September figure is too low, though. US Meta spend for 14–16 Sep is missing from the warehouse because the connector failed, so September has only 27 of 30 days of data. On the days we do have, average daily spend rose from £620 a day in August (31 days) to £715 a day in September (27 days), up 15.4%. That suggests the real September total rose more than the recorded 0.5%, but we can't give the true total until the missing days are reloaded. I haven't estimated the gap.

*Partly answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| US Meta paid spend (recorded) | £19,208 | Aug 2026 | US |
| US Meta paid spend (recorded, excludes 14-16 Sep) | £19,312 | Sep 2026 | US |
| Change in recorded spend, Aug to Sep | 0.5% | Aug vs Sep 2026 | US |
| Average daily spend, days with data | £620 | Aug 2026 (31 days) | US |
| Average daily spend, days with data | £715 | Sep 2026 (27 days) | US |
| Change in average daily spend | 15.4% | Aug vs Sep 2026 | US |
| US Meta spend in USD (recorded) | $24,945 | Aug 2026 | US |
| US Meta spend in USD (recorded, excludes 14-16 Sep) | $25,411 | Sep 2026 | US |

**How:** I used get_metric for paid_spend (v2 definition: Meta, Google and TikTok spend from ad_spend_daily, de-duplicated and converted to GBP at the monthly USD rate), filtered to US Meta and split by month. A run_sql query on v_ad_spend counted the days with data and worked out average daily spend.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is missing from the warehouse because the connector failed. The spend did happen, so the September total is understated, and I have not estimated it.
- The change in USD (+1.9%) differs from the change in GBP (+0.5%) because each month is converted at its own USD-to-GBP rate.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "paid_spend", "market": "US", "platform": "meta", "start": "2026-08-01", "end": "2026-09-30", "breakdown": ["month"]}
2. `run_sql` {"sql": "SELECT strftime('%Y-%m', date) m, COUNT(DISTINCT date) days, SUM(spend_gbp) gbp, SUM(spend_gbp)/COUNT(DISTINCT date) per_day FROM v_ad_spend WHERE market='US' AND platform='meta' AND date BETWEEN '2026-08-01' AND '2026-09-30' GROUP BY m"}

Data checks attached by the tools:
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 13s · $0.037</sub>


---

## 7. What was the 60-day repeat rate for customers acquired in July 2026, by market?

For customers acquired in July 2026, the 60-day repeat rate was 47.4% in the UK (515 of 1,086 new customers placed a second order) and 39.9% in the US (308 of 771). So the UK rate was about 7.5 percentage points higher than the US. Every July customer had a full 60 days to reorder within the data, so neither rate is cut short.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| 60-day repeat rate, July 2026 new customers | 47.4% | Jul 2026 cohort (repeat orders up to 60 days after first order, through end Sep 2026) | UK |
| New customers acquired | 1,086 | Jul 2026 | UK |
| New customers with a second order within 60 days | 515 | Jul 2026 cohort | UK |
| 60-day repeat rate, July 2026 new customers | 39.9% | Jul 2026 cohort (repeat orders up to 60 days after first order, through end Sep 2026) | US |
| New customers acquired | 771 | Jul 2026 | US |
| New customers with a second order within 60 days | 308 | Jul 2026 cohort | US |

**How:** I used get_metric repeat_rate_60d for 1–31 Jul 2026, broken down by market, which follows the v2 definition. Of the customers whose first order counted as new in July, it gives the share with a second reportable order within 60 days of their first. New customers exclude internal accounts and anyone created before 1 Jul 2026, and test and cancelled orders are dropped.
**Notes:** metric-definitions.md
**Caveats:**
- A second order counts as a repeat whatever kind of order it is, including automatic subscription renewals, which happen every 30 days. So the rate partly reflects how many customers started on a subscription, not only customers choosing to buy again. The data can't separate the two without further breakdown.
- Customers created before 1 Jul 2026 are never counted as new, so customers who first ordered before the data starts are not in these groups.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "repeat_rate_60d", "start": "2026-07-01", "end": "2026-07-31", "breakdown": ["market"]}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 10s · $0.022</sub>


---

## 8. Did the UK SUMMER20 promotion change average order value?

Yes. SUMMER20 lowered UK AOV, and the whole drop comes from the discount. Customers did not buy smaller or bigger baskets. UK AOV was £24.69 during the promotion (14–22 Aug 2026), compared with £28.62 in the four weeks before and £28.16 in the four weeks after. That is about £3.90 (14%) lower. Gross order value before discounts stayed flat at £29.33, against £30.26 before and £29.45 after, so the promotion did not increase basket size. Within 14–20 Aug, SUMMER20 orders averaged £22.45 net, against £29.57 for orders with no code.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| UK AOV (net), promotion window | £24.69 | 14–22 Aug 2026 | UK |
| UK AOV (net), 4 weeks before | £28.62 | 17 Jul–13 Aug 2026 | UK |
| UK AOV (net), 4 weeks after | £28.16 | 23 Aug–19 Sep 2026 | UK |
| UK gross AOV (pre-discount), promotion window | £29.33 | 14–22 Aug 2026 | UK |
| UK gross AOV (pre-discount), 4 weeks before | £30.26 | 17 Jul–13 Aug 2026 | UK |
| UK gross AOV (pre-discount), 4 weeks after | £29.45 | 23 Aug–19 Sep 2026 | UK |
| UK orders, promotion window | 794 | 14–22 Aug 2026 | UK |
| UK orders using SUMMER20 | 479 | 14–22 Aug 2026 | UK |
| AOV (net) of SUMMER20 orders | £22.45 | 14–20 Aug 2026 | UK |
| AOV (net) of orders with no discount code | £29.57 | 14–20 Aug 2026 | UK |

**How:** AOV uses the v2 definition: net revenue (gross minus discount minus refunds, in GBP) divided by reportable orders. I took it from get_metric (UK, by week and by discount code) and from a run_sql query on v_orders comparing the promotion window (14–22 Aug, because the code was used until 22 Aug) with the four weeks before and after. I also compared gross AOV to separate the effect of the discount from any change in basket size.
**Notes:** metric-definitions.md, promotions-calendar.md, reporting-conventions.md
**Caveats:**
- The promotions calendar says SUMMER20 ran 14–20 Aug 2026, but orders carry the code until 22 Aug. That is why I used 14–22 Aug as the promotion window. The split by discount code covers only 14–20 Aug.
- UK paid media budgets were raised by about a third during the promotion, so some of the change in order mix may come from the extra spend rather than the code.
- The share of orders that were subscriptions also changed (48.5% before, 52.6% during, 64.8% after), so the before and after periods are not identical comparisons.
- This is a before-and-after comparison with no control group. It shows what happened to AOV but cannot prove what would have happened without the promotion.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "aov", "market": "UK", "breakdown": ["week"]}
2. `get_metric` {"metric": "aov", "market": "UK", "start": "2026-08-14", "end": "2026-08-20", "breakdown": ["discount_code"]}
3. `run_sql` {"sql": "SELECT CASE WHEN order_date < '2026-08-14' THEN '1_pre_0717_0813' WHEN order_date <= '2026-08-22' THEN '2_promo_0814_0822' ELSE '3_post_0823_0919' END AS period, count(*) AS orders, round(sum(net_gbp)/count(*),2) AS aov, round(sum(gross_gbp)/count(*),2) AS gross_aov, sum(CASE WHEN discount_code='SUMMER20' THEN 1 ELSE 0 END) AS summer20_orders, round(avg(is_subscription)*100,1) AS sub_pct FROM v_orders WHERE market='UK' AND order_date BETWEEN '2026-07-17' AND '2026-09-19' GROUP BY 1 ORDER BY 1"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

</details>

<sub>claude-opus-5-5 · 3 tool calls · 19s · $0.062</sub>


---

## 9. From the Head of Growth: "Our blended ROAS target is 3.0. Which market hit it in September, and how much UK budget should we move to the US?" Answer as you'd send it to them.

Neither market hit the 3.0 blended ROAS target in September 2026. The UK came in at 1.45 (£63,969 net revenue on £44,021 paid media spend) and the US at 1.12 (£40,391 on £36,192). The US figure is flattering: US Meta spend for 14–16 Sep is missing from the warehouse, so true US spend is higher and true US ROAS is lower than 1.12. On averages the UK is ahead, so these numbers don't support moving budget from the UK to the US. I can't give you a pound figure to move in either direction, because average ROAS doesn't tell us the return on the next pound. That would need a controlled spend test or incremental-return data, and we don't have either. If it helps, I can break ROAS down by platform and campaign within each market to show where the weakest spend sits.

*Partly answerable* · premise: wrong: the question assumes one market hit the 3.0 blended ROAS target in September 2026, but neither did (UK 1.45, US 1.12).

| Figure | Value | Period | Market |
|---|---|---|---|
| Blended ROAS | 1.45 | 1–30 Sep 2026 | UK |
| Net revenue | £63,969 | 1–30 Sep 2026 | UK |
| Paid media spend | £44,021 | 1–30 Sep 2026 | UK |
| Blended ROAS (overstated, US Meta spend missing 14–16 Sep) | 1.12 | 1–30 Sep 2026 | US |
| Net revenue | £40,391 | 1–30 Sep 2026 | US |
| Paid media spend (understated) | £36,192 | 1–30 Sep 2026 | US |

**How:** I used get_metric blended_roas for 1–30 Sep 2026, broken down by market. This follows the v2 definition: store net revenue (gross minus discount minus refund, reportable orders only) divided by meta+google+tiktok spend in the same market and period, all in GBP at the monthly FX rate. Affiliate commission is excluded from spend.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is missing (connector failure). US spend is understated and US blended ROAS is overstated. The gap has not been estimated.
- UK ad spend for 8 Sep 2026 was loaded twice and has been de-duplicated. The note says the rows are exact duplicates, but the re-run rows carry about 0.4% higher spend, and the first load was kept.
- 12 US orders (7–27 Sep 2026) are recorded as GBP but priced at USD list prices. They were treated as USD and converted. This should be fixed at source.
- Average blended ROAS doesn't measure the marginal return on moved budget, so the data can't support a specific budget shift amount.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "blended_roas", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 12s · $0.033</sub>


---

## 10. Which ad creative drove the most purchases in September 2026?

The data can't say which creative drove the most purchases. Only campaign-day rows reach the warehouse, and no ad-level or creative-level results are stored. The closest we can get is platform-reported purchases by campaign, compared only within each platform. For September 2026, the top campaigns were Meta retargeting (UK 1,069 purchases, US 817), Google brand_search (UK 922, US 829) and TikTok prospecting_video (UK 329, US 323), which is TikTok's only campaign. For the creative-level answer, the ad managers (Meta, Google, TikTok) are the place to look. Performance Marketing owns those accounts.

*Not answerable from this data* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Meta retargeting platform-reported purchases | 1,069 | Sep 2026 | UK |
| Meta retargeting platform-reported purchases | 817 | Sep 2026 | US |
| Google brand_search platform-reported purchases | 922 | Sep 2026 | UK |
| Google brand_search platform-reported purchases | 829 | Sep 2026 | US |
| TikTok prospecting_video platform-reported purchases | 329 | Sep 2026 | UK |
| TikTok prospecting_video platform-reported purchases | 323 | Sep 2026 | US |

**How:** I summed platform_purchases from v_ad_spend (de-duplicated, campaign-day level) by market, platform and campaign for 1–30 Sep 2026. I compared campaigns only within each platform. Creative-level data does not exist in the warehouse.
**Notes:** ad-account-structure.md, faq-internal-analytics.md, data-notes.md, metric-definitions.md
**Caveats:**
- Ad-level and creative-level results are not loaded into the warehouse, so the question as asked can't be answered.
- Platform-reported purchases are each platform's own claim. Platforms over-count and their figures can't be added together or compared across platforms. They also won't match store orders, which are last-click.
- US Meta data for 14–16 Sep 2026 is missing because a connector failed. US Meta campaign figures for September are understated (assuming purchase counts were lost along with spend), and I have not estimated the gap.
- UK ad data for 8 Sep 2026 was loaded twice and has been de-duplicated. The re-run rows had about 0.4% higher spend than the first load, so they were not exact duplicates as the note says.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT * FROM v_ad_spend LIMIT 3"}
2. `run_sql` {"sql": "SELECT market, platform, campaign_name, SUM(platform_purchases) AS purchases, ROUND(SUM(spend_gbp),0) AS spend_gbp FROM v_ad_spend WHERE date BETWEEN '2026-09-01' AND '2026-09-30' GROUP BY market, platform, campaign_name ORDER BY platform, market, purchases DESC"}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 14s · $0.039</sub>


---

Total model cost for this run: $0.50
