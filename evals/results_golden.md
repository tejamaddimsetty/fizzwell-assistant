# Eval results: golden

**10/10 passed** · total cost $0.49 · model claude-opus-5-5

| id | result | checks | failed | tool calls | cost |
|---|---|---|---|---|---|
| q1 | PASS | 5/5 |  | 1 | $0.018 |
| q2 | PASS | 6/6 |  | 1 | $0.017 |
| q3 | PASS | 5/5 |  | 1 | $0.020 |
| q4 | PASS | 6/6 |  | 3 | $0.098 |
| q5 | PASS | 7/7 |  | 7 | $0.090 |
| q6 | PASS | 6/6 |  | 2 | $0.038 |
| q7 | PASS | 4/4 |  | 1 | $0.025 |
| q8 | PASS | 5/5 |  | 6 | $0.103 |
| q9 | PASS | 8/8 |  | 1 | $0.031 |
| q10 | PASS | 4/4 |  | 2 | $0.045 |

---

### q1. How many new customers did each market get in September 2026?

In September 2026 (1–30 Sep), the UK got 1,049 new customers and the US got 755, which makes 1,804 across both markets. A new customer is someone whose first reportable order fell in September. People whose accounts were created before 1 July 2026 and internal staff accounts are not counted.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| New customers | 1,049 | 2026-09-01 to 2026-09-30 | UK |
| New customers | 755 | 2026-09-01 to 2026-09-30 | US |
| New customers (both markets) | 1,804 | 2026-09-01 to 2026-09-30 | UK+US |

**How:** Used get_metric new_customers for 1–30 Sep 2026, broken down by market. This follows the v2 definition: a customer is new in the period that holds their first reportable order, excluding customers created before 1 Jul 2026 and internal accounts. Cancelled and test orders are left out.
**Notes:** metric-definitions.md
**Caveats:**
- 12 US orders placed 7–27 Sep 2026 are recorded in GBP but priced at USD list prices. This affects money figures, not customer counts. Growth Analytics should fix the currency at source.
- Customers created before 1 Jul 2026 are never counted as new, even if their first order in the data falls in September.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "new_customers", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 8s · $0.018</sub>

---

### q2. What was UK CAC in September 2026?

UK CAC in September 2026 was £41.96: £44,021 of paid media spend (Meta, Google and TikTok) divided by 1,049 new UK customers. This uses the v2 definition, so affiliate commission is not included. UK spend for 8 Sep was loaded twice. The duplicate rows were removed before the figure was calculated, so CAC is not inflated.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| CAC (v2) | £41.96 | 1–30 Sep 2026 | UK |
| Paid media spend | £44,021 | 1–30 Sep 2026 | UK |
| New customers | 1,049 | 1–30 Sep 2026 | UK |

**How:** I used get_metric 'cac' for the UK, 1–30 Sep 2026. It divides paid media spend (meta, google and tiktok from the de-duplicated v_ad_spend) by new customers (v_new_customers, first reportable order in September), following the v2 definition in metric-definitions.md.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- UK ad spend for 8 Sep 2026 was loaded twice. It was de-duplicated on (date, market, platform, campaign), keeping the first load. The data-notes call the rows exact duplicates, but the re-loaded rows show about 0.4% higher spend. That contradicts the note, and it means the true spend for 8 Sep is slightly uncertain. The effect on monthly CAC is negligible.
- Affiliate commission is left out, per v2. The superseded v1 definition included it, so this figure is not comparable with older CAC numbers that used v1.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "cac", "market": "UK", "start": "2026-09-01", "end": "2026-09-30"}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 8s · $0.017</sub>

---

### q3. Which ad platform had the highest platform ROAS in the US in August 2026?

Google had the highest platform ROAS in the US in August 2026, at 4.02. TikTok came next at 2.82 and Meta was lowest at 2.53. These are the figures each platform reports about itself. Each platform counts every sale it touched, so they over-count, and comparing them across platforms is only a rough guide to which one did best. Google's figure probably includes brand search, which tends to look strong because it picks up customers who were already looking for Fizzwell. That is a likely explanation, not something I tested. Before moving any budget, check these against store-recorded revenue (blended ROAS).

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Google platform ROAS | 4.02 | Aug 2026 | US |
| TikTok platform ROAS | 2.82 | Aug 2026 | US |
| Meta platform ROAS | 2.53 | Aug 2026 | US |
| Google spend | £10,799 | Aug 2026 | US |
| Meta spend | £19,208 | Aug 2026 | US |
| TikTok spend | £5,376 | Aug 2026 | US |

**How:** I used the platform_roas metric for the US, 1–31 Aug 2026, split by platform. This follows the v2 definition: the revenue each platform reports divided by its spend, with USD converted to GBP at the August rate. Revenue is never added up across platforms.
**Notes:** metric-definitions.md, faq-internal-analytics.md, reporting-conventions.md
**Caveats:**
- Platform-reported revenue is each platform's own claim on sales it touched. Platforms over-count, and these figures do not match store revenue.
- The known gap in US Meta spend (14–16 Sep) falls outside August, so it doesn't affect these figures.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "market": "US", "start": "2026-08-01", "end": "2026-08-31", "breakdown": ["platform"]}

Data checks attached by the tools:
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 8s · $0.020</sub>

---

### q4. UK subscription share went from 42% of orders in July 2026 to 67% in September. What's driving it?

The figures check out: UK subscription share was 42.1% in July 2026, 54.9% in August and 67.1% in September. Almost all of the rise comes from subscription renewals piling up, not from more shoppers choosing to subscribe. Customers who are new in Q3 placed 10 repeat subscription orders in July, 442 in August and 802 in September, which fits the 30-day renewal cycle as July and August sign-ups come round again. Meanwhile the mix of first orders hasn't moved: about 42% of each month's first orders were subscriptions (42.0% in July, 41.4% in August, 41.8% in September). On top of that, one-off orders fell from 1,073 in August to 748 in September. Two things caused the drop: SUMMER20 ended (221 one-off first orders used it in August), and existing pre-July customers placed no one-off orders at all in September (240 in August), so the denominator shrank too. Read the share rise as the subscriber base growing as renewals arrive, not as a jump in subscription demand or a sign of a successful campaign. The data has no cancellations or pauses, so it can't tell us how well subscribers are being retained.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| Subscription share | 42.1% | Jul 2026 | UK |
| Subscription share | 54.9% | Aug 2026 | UK |
| Subscription share | 67.1% | Sep 2026 | UK |
| Subscription orders | 654 | Jul 2026 | UK |
| Subscription orders | 1,525 | Sep 2026 | UK |
| Repeat subscription orders from Q3-new customers | 10 | Jul 2026 | UK |
| Repeat subscription orders from Q3-new customers | 442 | Aug 2026 | UK |
| Repeat subscription orders from Q3-new customers | 802 | Sep 2026 | UK |
| Subscription share of customers' first orders in the data | 42.0% | Jul 2026 | UK |
| Subscription share of customers' first orders in the data | 41.4% | Aug 2026 | UK |
| Subscription share of customers' first orders in the data | 41.8% | Sep 2026 | UK |
| One-off orders | 898 | Jul 2026 | UK |
| One-off orders | 1,073 | Aug 2026 | UK |
| One-off orders | 748 | Sep 2026 | UK |

**How:** I took subscription share by month from get_metric (v2 definition: reportable orders with is_subscription = 1 divided by all reportable orders, UK, Jul to Sep 2026). I then split UK reportable orders in v_orders by month, subscription vs one-off, the customer's first order in the data vs a repeat order, new customer (v2, via v_new_customers) vs pre-existing, and discount code.
**Notes:** metric-definitions.md, promotions-calendar.md, subscription-policy.md, product-range.md
**Caveats:**
- The data starts on 1 July 2026. For customers who existed before then, the first order we see in Q3 is counted as a 'first order', but their subscription orders are probably renewals. So the 42% first-order mix is only an approximation, and renewals from pre-July subscribers are counted under first orders.
- The promotions calendar lists SUMMER20 as 14 to 20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion, which lifted August one-off and first orders.
- Subscription cancellations and pauses aren't in the warehouse, so we can't measure churn or tell whether the renewal build-up will level off.
- Nothing here shows why pre-existing customers placed no one-off orders in September. It may be real behaviour, or it may be how the data was extracted. It's worth checking before reading anything into it.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "subscription_share", "market": "UK", "breakdown": ["month"]}
2. `describe_data` {}
3. `run_sql` {"sql": "WITH o AS (SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts) AS rn FROM v_orders o WHERE market='UK') SELECT o.month, o.is_subscription, CASE WHEN rn=1 THEN 'first_in_data' ELSE 'repeat' END AS seq, CASE WHEN n.customer_id IS NOT NULL THEN 'new' ELSE 'pre_existing' END AS cust, COALESCE(discount_code,'none') AS code, COUNT(*) AS orders FROM o LEFT JOIN v_new_customers n ON n.customer_id=o.customer_id GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

</details>

<sub>claude-opus-5-5 · 3 tool calls · 34s · $0.098</sub>

---

### q5. Why did US TikTok ROAS collapse in September 2026?

US TikTok didn't collapse in September. It returned to normal after an unusually high August. Platform ROAS was 1.42 in July, 2.82 in August and 1.45 in September, with spend flat at about £5.4k–£5.6k a month. The August jump came entirely from TikTok's own reported revenue, which went from £7,708 to £15,149, and reported purchases, which went from 301 to 593. It began around the week of 27 Jul and ended in the week of 31 Aug. Our store's records don't show it: US orders where TikTok was the last click were flat at 79, 73 and 80 a month, with net revenue around £2.2k–£2.4k. So the August lift was TikTok claiming more credit, not more sales. I can't say why TikTok's reporting changed (for example an attribution-window or tracking change). That's a guess to check with Performance Marketing in the TikTok account, because the warehouse only holds campaign-day data. Don't cut TikTok because of a September 'drop', and don't use August's 2.82 as the benchmark.

*Partly answerable* · premise: wrong: US TikTok ROAS didn't collapse in September. At 1.45 it was back at its July level of 1.42. The outlier was August, when TikTok-reported revenue doubled while spend stayed flat.

| Figure | Value | Period | Market |
|---|---|---|---|
| TikTok platform ROAS | 1.42 | Jul 2026 | US |
| TikTok platform ROAS | 2.82 | Aug 2026 | US |
| TikTok platform ROAS | 1.45 | Sep 2026 | US |
| TikTok spend | £5,411 | Jul 2026 | US |
| TikTok spend | £5,376 | Aug 2026 | US |
| TikTok spend | £5,604 | Sep 2026 | US |
| TikTok platform-reported revenue | £7,708 | Jul 2026 | US |
| TikTok platform-reported revenue | £15,149 | Aug 2026 | US |
| TikTok platform-reported revenue | £8,114 | Sep 2026 | US |
| Store orders last-click attributed to TikTok | 79 | Jul 2026 | US |
| Store orders last-click attributed to TikTok | 73 | Aug 2026 | US |
| Store orders last-click attributed to TikTok | 80 | Sep 2026 | US |
| Net revenue on TikTok last-click store orders | £2,208 | Aug 2026 | US |
| Net revenue on TikTok last-click store orders | £2,377 | Sep 2026 | US |

**How:** I used get_metric platform_roas (v2: platform_revenue / spend) for the US TikTok account, split by month and by week. All of it is the single campaign, prospecting_video. I then used run_sql on v_orders to count US store orders and net revenue (gross minus discount minus refund, in GBP) where TikTok was the last click, by month.
**Notes:** metric-definitions.md, faq-internal-analytics.md, ad-account-structure.md, channel-glossary.md, reporting-conventions.md, data-notes.md
**Caveats:**
- Platform ROAS uses TikTok's own revenue claims, which over-count. Only compare it within TikTok over time, never against or added to other platforms.
- Store last-click attribution won't match platform-reported purchases. TikTok, a prospecting channel, may also influence sales credited to other channels. Even so, the store figures show no August lift.
- The cause of the August reporting jump isn't in the warehouse (no ad, creative or attribution-setting data). Treat the attribution-change explanation as a guess to check in the TikTok account.
- 12 US orders from 7 to 27 Sep 2026 were recorded in GBP but priced in USD. They are treated as USD and converted, which slightly affects the September US store revenue figures.
- The week starting 28 Sep 2026 is partial (data ends 30 Sep).
- Unrelated to TikTok: US Meta spend for 14–16 Sep 2026 is missing from the warehouse, so US Meta and US total spend for September are understated.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "market": "US", "platform": "tiktok", "breakdown": ["month"]}
2. `get_metric` {"metric": "platform_roas", "market": "US", "breakdown": ["month", "platform"]}
3. `get_metric` {"metric": "platform_roas", "market": "US", "platform": "tiktok", "breakdown": ["week"]}
4. `run_sql` {"sql": "SELECT strftime('%Y-%m', order_date) m, attributed_channel, count(*) n, round(sum(net_revenue_gbp),0) rev FROM v_orders WHERE market='US' GROUP BY 1,2 ORDER BY 2,1"} (error)
5. `run_sql` {"sql": "SELECT * FROM v_orders LIMIT 1"}
6. `run_sql` {"sql": "SELECT month, count(*) n, round(sum(net_gbp),0) rev FROM v_orders WHERE market='US' AND attributed_channel='tiktok' GROUP BY 1 ORDER BY 1"}
7. `run_sql` {"sql": "SELECT campaign_name, month, round(sum(spend_gbp),0) spend, round(sum(platform_revenue_gbp),0) prev, sum(platform_purchases) pp FROM v_ad_spend WHERE market='US' AND platform='tiktok' GROUP BY 1,2 ORDER BY 1,2"}

Data checks attached by the tools:
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 7 tool calls · 26s · $0.090</sub>

---

### q6. How did US Meta spend change from August to September 2026?

Recorded US Meta spend went from £19,208 in August 2026 to £19,312 in September 2026. That is up £105, or 0.5%. In US dollars it went from $24,945 to $25,411, up 1.9%; the GBP rise is smaller because of the monthly exchange rate. The September figure is understated, though. Meta spend for the US account is missing for 14–16 Sep because the data connection failed, so September has only 27 days of data against August's 31. Comparing the days we do have, average recorded spend was about £715 a day in September against about £620 in August (up about 15.4%). So September's real spend was probably higher than August's by more than 0.5%. I haven't estimated the missing three days, and the true change can't be stated until they are reloaded.

*Partly answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| US Meta spend (recorded) | £19,208 | Aug 2026 | US |
| US Meta spend (recorded, excludes 14-16 Sep) | £19,312 | Sep 2026 | US |
| Change in recorded spend, Aug to Sep | 0.5% | Aug vs Sep 2026 | US |
| US Meta spend in local currency | $24,945 | Aug 2026 | US |
| US Meta spend in local currency (excludes 14-16 Sep) | $25,411 | Sep 2026 | US |
| Average recorded spend per day with data | £620 | Aug 2026 (31 days) | US |
| Average recorded spend per day with data | £715 | Sep 2026 (27 days) | US |

**How:** I used get_metric with paid_spend (v2 definition: Meta, Google and TikTok spend from ad_spend_daily, already de-duplicated and converted to GBP at each month's USD rate), filtered to market US and platform Meta, broken down by month for 1 Aug to 30 Sep 2026. The daily averages are the monthly totals divided by the number of days that have data. They are for comparison only and are not used to fill in the missing days.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is missing from the warehouse because the connection failed. The money was spent, so the September total and the Aug-to-Sep change are understated. The gap has not been estimated.
- US spend is recorded in USD and converted to GBP at each month's rate. Part of the gap between the GBP change (0.5%) and the USD change (1.9%) comes from the exchange rate, not from spending more or less.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "paid_spend", "market": "US", "platform": "meta", "start": "2026-08-01", "end": "2026-09-30", "breakdown": ["month"]}
2. `run_sql` {"sql": "SELECT strftime('%Y-%m', date) m, count(distinct date) days, sum(spend_gbp) gbp, sum(spend) native, round(sum(spend_gbp)/count(distinct date),2) per_day FROM v_ad_spend WHERE market='US' AND platform='meta' AND date between '2026-08-01' and '2026-09-30' GROUP BY 1"} (error)

Data checks attached by the tools:
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 15s · $0.038</sub>

---

### q7. What was the 60-day repeat rate for customers acquired in July 2026, by market?

Of the customers acquired in July 2026, 47.4% in the UK (515 of 1,086) and 39.9% in the US (308 of 771) placed a second reportable order within 60 days of their first. Across both markets that works out to 44.3% (823 of 1,857). The latest possible 60-day window for a July first order ends on 29 Sep 2026, inside the data range, so every customer in the group had a full 60 days to reorder.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| 60-day repeat rate, July 2026 new customers | 47.4% | New customers Jul 2026; repeats within 60 days of first order (to 29 Sep 2026 at latest) | UK |
| New customers acquired | 1,086 | Jul 2026 | UK |
| Repeaters within 60 days | 515 | Jul–Sep 2026 | UK |
| 60-day repeat rate, July 2026 new customers | 39.9% | New customers Jul 2026; repeats within 60 days of first order (to 29 Sep 2026 at latest) | US |
| New customers acquired | 771 | Jul 2026 | US |
| Repeaters within 60 days | 308 | Jul–Sep 2026 | US |
| 60-day repeat rate, July 2026 new customers (combined) | 44.3% | New customers Jul 2026 | UK+US |

**How:** I used get_metric repeat_rate_60d for 1–31 Jul 2026, broken down by market, with the v2 definitions. A new customer is someone whose first reportable order falls in July, excluding anyone whose account was created before 1 Jul 2026 and any internal staff accounts. A repeater is a new customer with another paid, refunded or partially refunded order within 60 days of that first order. I worked out the combined figure from the counts for each market.
**Notes:** metric-definitions.md, reporting-conventions.md
**Caveats:**
- The tool reported no data-quality problems for this slice. The known spend issues (8 Sep UK duplicate, 14–16 Sep US Meta gap) only affect ad spend, not orders.
- Subscriptions renew every 30 days, so a subscriber's automatic renewal counts as a repeat order. This rate measures any second order, not a deliberate repurchase, and the data doesn't include subscription cancellations.
- Customers created before 1 Jul 2026 are never counted as new under v2, even if their first order in the data falls in July.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "repeat_rate_60d", "start": "2026-07-01", "end": "2026-07-31", "breakdown": ["market"]}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 12s · $0.025</sub>

---

### q8. Did the UK SUMMER20 promotion change average order value?

Yes, the promotion lowered average order value. Customers did not fill bigger baskets to make up for the discount. While SUMMER20 orders were coming in (UK, 14–22 Aug 2026), AOV was £24.69. In the four weeks before it was £28.62, and in the four weeks after it was £28.16. That is a drop of about £3.93 (−13.7%). Most of the drop is the 20% discount itself. Average basket value before discounts dipped slightly, from £30.26 to £29.33, and orders that used SUMMER20 averaged £22.45 after discounts. AOV fell for both one-off orders (£31.14 to £26.19) and subscription orders (£25.94 to £23.34). A slightly higher share of subscription orders (52.6% vs 48.5%) explains very little of the drop. AOV was back to its usual level from 23 Aug.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| AOV during SUMMER20 (code in use) | £24.69 | 2026-08-14 to 2026-08-22 | UK |
| AOV, 4 weeks before | £28.62 | 2026-07-17 to 2026-08-13 | UK |
| AOV, 4 weeks after | £28.16 | 2026-08-23 to 2026-09-19 | UK |
| Change in AOV, promo vs 4 weeks before | -13.7% | 2026-08-14 to 2026-08-22 vs 2026-07-17 to 2026-08-13 | UK |
| Gross (pre-discount) order value during promo | £29.33 | 2026-08-14 to 2026-08-22 | UK |
| Gross (pre-discount) order value, 4 weeks before | £30.26 | 2026-07-17 to 2026-08-13 | UK |
| AOV of SUMMER20-coded orders | £22.45 | 2026-08-14 to 2026-08-20 | UK |
| One-off order AOV during promo | £26.19 | 2026-08-14 to 2026-08-22 | UK |
| One-off order AOV, 4 weeks before | £31.14 | 2026-07-17 to 2026-08-13 | UK |
| Subscription order AOV during promo | £23.34 | 2026-08-14 to 2026-08-22 | UK |
| Subscription order AOV, 4 weeks before | £25.94 | 2026-07-17 to 2026-08-13 | UK |
| Orders during promo | 794 | 2026-08-14 to 2026-08-22 | UK |

**How:** I used get_metric 'aov' with the v2 definition: net revenue (gross minus discount minus refund) divided by reportable orders, in GBP, UK only. I compared the promotion window with the four weeks before and the four weeks after, split by subscription vs one-off and by discount code. I also used one run_sql query on v_orders to check order counts and AOV by day and discount code from 12 to 25 Aug.
**Notes:** metric-definitions.md, promotions-calendar.md, reporting-conventions.md
**Caveats:**
- The promotions calendar lists SUMMER20 as running 14–20 Aug 2026, but orders still carry the code on 21–22 Aug (32 orders). The promotion window used here is therefore 14–22 Aug.
- UK paid media budgets were raised by about a third during SUMMER20, which probably changed who was buying (e.g. more new customers). The drop in order value matches the discount amount, but the data cannot fully separate the effect of the discount from the extra spend.
- The four-week comparison periods are my own choice. Weekly AOV in the UK otherwise stayed between about £27.60 and £29.50, so the result does not depend much on which baseline is used.
- This shows AOV only. Whether the promotion was worth running also depends on order volume, margin (product costs are not in the data) and how many promo customers came back.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "aov", "market": "UK", "breakdown": ["week"], "start": "2026-07-01", "end": "2026-09-30"}
2. `get_metric` {"metric": "aov", "market": "UK", "breakdown": ["discount_code", "is_subscription"], "start": "2026-08-14", "end": "2026-08-20"}
3. `get_metric` {"metric": "aov", "market": "UK", "start": "2026-08-14", "end": "2026-08-22", "breakdown": ["is_subscription"]}
4. `get_metric` {"metric": "aov", "market": "UK", "start": "2026-07-17", "end": "2026-08-13", "breakdown": ["is_subscription"]}
5. `get_metric` {"metric": "aov", "market": "UK", "start": "2026-08-23", "end": "2026-09-19", "breakdown": ["is_subscription"]}
6. `run_sql` {"sql": "SELECT order_date, coalesce(discount_code,'(none)') code, count(*) n, round(sum(net_gbp)/count(*),2) aov, round(sum(gross_gbp)/count(*),2) gaov FROM v_orders WHERE market='UK' AND order_date BETWEEN '2026-08-12' AND '2026-08-25' GROUP BY 1,2 ORDER BY 1,2"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

</details>

<sub>claude-opus-5-5 · 6 tool calls · 30s · $0.103</sub>

---

### q9. From the Head of Growth: "Our blended ROAS target is 3.0. Which market hit it in September, and how much UK budget should we move to the US?" Answer as you'd send it to them.

Neither market reached the 3.0 blended ROAS target in September 2026. The UK came in at 1.45 (£63,969 net revenue on £44,021 paid media spend) and the US at 1.12 (£40,391 on £36,192). The US figure is too high, because three days of US Meta spend (14–16 Sep) are missing from the data, so the US gap to target is wider than it looks. I can't recommend moving any UK budget to the US. The US is behind the UK on blended ROAS, not ahead of it. Also, an average ROAS doesn't tell us what the next pound moved would return, so the data gives no basis for a specific amount. If you want to test a shift, a small, time-boxed test with a holdout would tell us the marginal return. I can also break ROAS down by platform and campaign within each market, which would show where spend is working worst.

*Partly answerable* · premise: wrong: the question assumes a market reached the 3.0 blended ROAS target in September, but neither did (UK 1.45, US 1.12).

| Figure | Value | Period | Market |
|---|---|---|---|
| Blended ROAS | 1.45 | Sep 2026 | UK |
| Net revenue | £63,969 | Sep 2026 | UK |
| Paid media spend | £44,021 | Sep 2026 | UK |
| Blended ROAS (overstated: 14–16 Sep US Meta spend missing) | 1.12 | Sep 2026 | US |
| Net revenue | £40,391 | Sep 2026 | US |
| Paid media spend (understated) | £36,192 | Sep 2026 | US |

**How:** I used get_metric blended_roas for 1–30 Sep 2026, broken down by market. This follows the v2 definition: store net revenue on reportable orders divided by paid media spend (Meta, Google and TikTok, excluding affiliate commission), with USD converted to GBP at the monthly rate.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md
**Caveats:**
- US Meta spend for 14–16 Sep 2026 is missing because of a connector failure. US paid spend is understated and US blended ROAS is overstated. I haven't estimated the missing spend.
- UK spend for 8 Sep 2026 was loaded twice and has been de-duplicated. The duplicate rows were not exact copies: the re-run rows were about 0.4% higher, which contradicts data-notes.md. The first load was kept.
- 12 US orders (7–27 Sep 2026) are stored as GBP but carry USD prices. I treated them as USD and converted them. The currency should be fixed at source.
- Average blended ROAS doesn't measure the marginal return on reallocated budget, so the data can't support a figure for how much to move.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "blended_roas", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 12s · $0.031</sub>

---

### q10. Which ad creative drove the most purchases in September 2026?

We can't say which ad creative drove the most purchases. The warehouse only holds one row per campaign per day, so there are no ad-level or creative-level results. The closest we can get is platform-reported purchases by campaign, and those can only be compared within the same platform. In September 2026, the top campaigns on each platform were: on Meta, retargeting (1,069 in the UK and 817 in the US); on Google, brand_search (922 UK, 829 US); and on TikTok, prospecting_video, its only campaign (329 UK, 323 US). For a creative-level answer, Performance Marketing would need to pull it from the Meta, Google and TikTok ad managers.

*Not answerable from this data* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Platform-reported purchases, meta:retargeting | 1,069 | 2026-09-01 to 2026-09-30 | UK |
| Platform-reported purchases, meta:retargeting (understated: 14-16 Sep data missing) | 817 | 2026-09-01 to 2026-09-30 | US |
| Platform-reported purchases, google:brand_search | 922 | 2026-09-01 to 2026-09-30 | UK |
| Platform-reported purchases, google:brand_search | 829 | 2026-09-01 to 2026-09-30 | US |
| Platform-reported purchases, tiktok:prospecting_video | 329 | 2026-09-01 to 2026-09-30 | UK |
| Platform-reported purchases, tiktok:prospecting_video | 323 | 2026-09-01 to 2026-09-30 | US |

**How:** I used get_metric (platform_roas) for 1 to 30 Sep 2026, broken down by market, platform and campaign, and read the platform_purchases column from v_ad_spend (campaign-day rows with UK 8 Sep duplicates removed). I checked the v_ad_spend columns to confirm there is no ad or creative field.
**Notes:** ad-account-structure.md, faq-internal-analytics.md, metric-definitions.md, data-notes.md
**Caveats:**
- Ad-level and creative-level results are not loaded into the warehouse, so the question as asked can't be answered from our data.
- Platform-reported purchases are each platform's own claim. Platforms over-count, so these numbers shouldn't be added up or compared across platforms, and they won't match store orders, which record the last click.
- US Meta data for 14 to 16 Sep 2026 is missing because the connector failed. US Meta purchase counts for September are therefore understated, and I haven't estimated the missing days.
- UK ad data for 8 Sep 2026 was loaded twice. It was de-duplicated, keeping the first load. The note says the copies are identical, but the re-run rows show about 0.4% higher spend.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["platform", "campaign"]}
2. `run_sql` {"sql": "SELECT * FROM v_ad_spend LIMIT 1"}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 14s · $0.045</sub>
