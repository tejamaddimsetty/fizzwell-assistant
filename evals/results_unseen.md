# Eval results: unseen

**15/15 passed** · total cost $0.58 · model claude-opus-5-5

| id | result | checks | failed | tool calls | cost |
|---|---|---|---|---|---|
| u1 | PASS | 1/1 |  | 1 | $0.019 |
| u2 | PASS | 1/1 |  | 1 | $0.025 |
| u3 | PASS | 1/1 |  | 1 | $0.031 |
| u4 | PASS | 1/1 |  | 1 | $0.049 |
| u5 | PASS | 1/1 |  | 1 | $0.027 |
| u6 | PASS | 1/1 |  | 1 | $0.027 |
| u7 | PASS | 1/1 |  | 2 | $0.054 |
| u8 | PASS | 1/1 |  | 2 | $0.044 |
| u9 | PASS | 2/2 |  | 2 | $0.039 |
| u10 | PASS | 1/1 |  | 3 | $0.065 |
| u11 | PASS | 1/1 |  | 3 | $0.055 |
| u12 | PASS | 0/0 |  | 1 | $0.033 |
| u13 | PASS | 1/1 |  | 1 | $0.026 |
| u14 | PASS | 1/1 |  | 3 | $0.049 |
| u15 | PASS | 1/1 |  | 2 | $0.038 |

---

### u1. What was US average order value in July 2026?

US average order value in July 2026 was £29.47. That comes from £33,035 of net revenue over 1,121 reportable orders. Before discounts and refunds were taken off, the average order was £30.73. All figures are in GBP, converted from USD at July's monthly rate.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Average order value (net) | £29.47 | 1–31 Jul 2026 | US |
| Net revenue | £33,035 | 1–31 Jul 2026 | US |
| Reportable orders | 1,121 | 1–31 Jul 2026 | US |
| Gross AOV (before discounts and refunds) | £30.73 | 1–31 Jul 2026 | US |

**How:** I used get_metric for AOV, market US, 1–31 Jul 2026. It follows the current v2 definition: net revenue (gross minus discounts minus refunds) divided by reportable orders (paid, refunded or partially refunded). Test and cancelled orders are left out. USD was converted to GBP at the July monthly rate.
**Notes:** metric-definitions.md, reporting-conventions.md
**Caveats:**
- The figure depends on the July USD-to-GBP rate. In USD terms the value would be different.
- No known data problems affect US orders in July 2026. The known spend issues (8 Sep UK, 14–16 Sep US Meta) don't touch this figure.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "aov", "market": "US", "start": "2026-07-01", "end": "2026-07-31"}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 7s · $0.019</sub>

---

### u2. What was total net revenue by market in August 2026?

In August 2026, net revenue was £65,533 in the UK and £43,451 in the US, so £108,984 across both markets. US revenue was converted to GBP at the August monthly rate. UK revenue includes the SUMMER20 promotion (20% off). That helps explain why UK discounts (£3,268) were much higher than US discounts (£253).

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Net revenue | £65,533 | August 2026 | UK |
| Net revenue | £43,451 | August 2026 | US |
| Net revenue, total | £108,984 | August 2026 | UK+US |
| Discounts | £3,268 | August 2026 | UK |
| Discounts | £253 | August 2026 | US |
| Refunds | £3,063 | August 2026 | UK |
| Refunds | £1,472 | August 2026 | US |

**How:** I used the net_revenue metric for 1–31 Aug 2026, split by market. It follows the current definition (metric-definitions.md v2): gross minus discount minus refund, counting only paid, refunded and partially refunded orders. Test, cancelled and internal orders are left out, and US amounts are converted to GBP at the August monthly rate.
**Notes:** metric-definitions.md, reporting-conventions.md, promotions-calendar.md, data-notes.md
**Caveats:**
- The promotions calendar says SUMMER20 (UK, 20% off) ran 14–20 Aug 2026, but orders carried the code until 22 Aug. This means UK August revenue includes two extra days of discounted orders.
- UK paid media budgets were raised by about a third during SUMMER20. Keep this in mind if you compare UK August with other months.
- Refunds are recorded on the original order row. Any refund posted later on an August order will lower these figures if they are rerun.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "net_revenue", "start": "2026-08-01", "end": "2026-08-31", "breakdown": ["market"]}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 9s · $0.025</sub>

---

### u3. Which UK campaign spent the most in September 2026, and what was its platform ROAS?

In September 2026, the UK campaign that spent the most was Meta retargeting, at £8,286. Meta's own reported platform ROAS for it was 3.36, meaning Meta claimed £27,822 in revenue for it. It only just came out ahead: Meta prospecting_interest spent £8,182, about £104 less, and Meta prospecting_broad spent £7,914. Platform ROAS is what Meta reports, and platforms over-count sales, so use it to compare Meta campaigns with each other, not as store revenue.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Meta retargeting spend | £8,286 | 1–30 Sep 2026 | UK |
| Meta retargeting platform ROAS | 3.36 | 1–30 Sep 2026 | UK |
| Meta retargeting platform-reported revenue | £27,822 | 1–30 Sep 2026 | UK |
| Runner-up: Meta prospecting_interest spend | £8,182 | 1–30 Sep 2026 | UK |

**How:** I used get_metric for platform_roas, UK market, 1–30 Sep 2026, broken down by platform and campaign. Platform ROAS follows metric-definitions.md v2: platform_revenue divided by spend. The source is the cleaned v_ad_spend view, which removes duplicate spend rows; UK spend is already in GBP.
**Notes:** metric-definitions.md, data-notes.md, faq-internal-analytics.md, ad-account-structure.md
**Caveats:**
- UK ad spend for 8 Sep 2026 was loaded twice. The duplicates were removed and the first load was kept. The data notes call the rows exact duplicates, but the re-run rows show about 0.4% higher spend. That is far too small to change which campaign ranks first.
- Platform ROAS is Meta's own claim. Platforms over-count, so it won't match store orders or revenue and shouldn't be added up across platforms.
- The top two campaigns are only about £104 apart in spend (roughly 1%), so 'the biggest spender' is a narrow call.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "platform_roas", "market": "UK", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["platform", "campaign"]}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 10s · $0.031</sub>

---

### u4. How did UK net revenue change week on week through September 2026?

UK net revenue held steady through September 2026. Weekly totals stayed between about £14.1k and £15.8k, with no sustained trend. The week of 31 Aug came in at £14,075 (-2.9% on the week before). It then rose for two weeks, to £14,723 in w/c 7 Sep (+4.6%) and a September high of £15,805 in w/c 14 Sep (+7.3%). It dipped to £14,902 in w/c 21 Sep (-5.7%). The last week only covers Mon 28 to Wed 30 Sep, so its £6,653 total can't be compared directly with a full week. Its daily average was about £2,218, roughly 4.2% above the previous week's £2,129. That fits the flat picture.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| UK net revenue, w/c 24 Aug (baseline) | £14,493 | 2026-08-24 to 2026-08-30 | UK |
| UK net revenue, w/c 31 Aug | £14,075 | 2026-08-31 to 2026-09-06 | UK |
| WoW change, w/c 31 Aug | -2.9% | 2026-08-31 to 2026-09-06 vs prior week | UK |
| UK net revenue, w/c 7 Sep | £14,723 | 2026-09-07 to 2026-09-13 | UK |
| WoW change, w/c 7 Sep | 4.6% | 2026-09-07 to 2026-09-13 vs prior week | UK |
| UK net revenue, w/c 14 Sep | £15,805 | 2026-09-14 to 2026-09-20 | UK |
| WoW change, w/c 14 Sep | 7.3% | 2026-09-14 to 2026-09-20 vs prior week | UK |
| UK net revenue, w/c 21 Sep | £14,902 | 2026-09-21 to 2026-09-27 | UK |
| WoW change, w/c 21 Sep | -5.7% | 2026-09-21 to 2026-09-27 vs prior week | UK |
| UK net revenue, partial week 28-30 Sep (3 days) | £6,653 | 2026-09-28 to 2026-09-30 | UK |
| Daily-average change, 28-30 Sep vs w/c 21 Sep | 4.2% | 2026-09-28 to 2026-09-30 vs 2026-09-21 to 2026-09-27 | UK |

**How:** I used get_metric net_revenue for the UK, broken down by Monday-to-Sunday week, from 24 Aug to 30 Sep 2026. This follows the v2 definition: gross minus discount minus refunds on reportable orders (paid, refunded or partially refunded), in GBP. Each week is compared with the week before. The partial final week is compared on a per-day average.
**Notes:** metric-definitions.md, reporting-conventions.md
**Caveats:**
- Weeks run Monday to Sunday, so the first September week (w/c 31 Aug) includes 31 Aug.
- The week of 28 Sep only covers 28-30 Sep (3 days) because the data ends on 30 Sep 2026. Its total is not comparable with full weeks; it is compared on a daily average instead.
- Refunds are recorded on the original order, so late refunds could still lower recent weeks' figures slightly.
- The known UK data problem on 8 Sep 2026 (ad spend loaded twice) affects spend only, not revenue, so these figures are unaffected.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "net_revenue", "market": "UK", "start": "2026-08-24", "end": "2026-09-30", "breakdown": ["week"]}

</details>

<sub>claude-opus-5-5 · 1 tool calls · 18s · $0.049</sub>

---

### u5. What was Fizzwell's revenue in Q4 2026?

I can't give you Q4 2026 revenue. The warehouse only holds data from 1 July to 30 September 2026, so there are no October to December orders to count. The nearest figure I have is Q3 2026 (1 Jul to 30 Sep). Net revenue for Q3 was £290,490 in total: £173,612 in the UK and £116,878 in the US. If you need Q4, the warehouse will have to be loaded with data from after 30 September.

*Not answerable from this data* · premise: wrong: The warehouse only covers 1 Jul to 30 Sep 2026 (Q3), so there is no Q4 2026 data to report revenue from.

| Figure | Value | Period | Market |
|---|---|---|---|
| Net revenue (Q4 2026 not available; Q3 shown instead) | £290,490 | 2026-07-01 to 2026-09-30 | ALL |
| Net revenue | £173,612 | 2026-07-01 to 2026-09-30 | UK |
| Net revenue | £116,878 | 2026-07-01 to 2026-09-30 | US |

**How:** Q4 can't be answered because the data stops on 30 Sep 2026. To give the closest available figure, I used get_metric for net_revenue from 1 Jul to 30 Sep 2026, split by market. This uses the v2 definition: gross minus discount minus refund, counting only paid, refunded or partially refunded orders, with US amounts converted to GBP at the monthly rate.
**Notes:** metric-definitions.md, reporting-conventions.md, promotions-calendar.md
**Caveats:**
- The data only covers 1 Jul to 30 Sep 2026, so there is nothing for Q4 2026.
- The Q3 figures are net revenue (after discounts and refunds), not gross. Gross revenue for Q3 was £306,109 (UK £184,564, US £121,545).
- 12 US orders placed between 7 and 27 Sep 2026 are recorded in GBP but priced at US dollar list prices. They were treated as USD and converted to GBP. The currency should be fixed at source.
- UK orders carry the SUMMER20 code until 22 Aug, although the calendar lists the promotion as 14 to 20 Aug. UK revenue in Q3 includes this promotion.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "net_revenue", "start": "2026-07-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 10s · $0.027</sub>

---

### u6. What is our customer churn rate for subscriptions?

We can't calculate subscription churn from the warehouse. Subscription cancellations and pauses aren't recorded, so we can't tell whether a subscriber cancelled, paused or just had a failed payment retrying. The data only runs from 1 Jul to 30 Sep 2026, which is too short a window to infer churn reliably from missed 30-day renewals. The closest thing we can measure is subscription share of orders. For 1 Jul to 30 Sep 2026 it was 56.2% in the UK (3,484 of 6,203 reportable orders) and 49.2% in the US (1,999 of 4,066). To get a real churn rate, we'd need the subscription status and cancellation events from the subscription platform, which CRM owns, loaded into the warehouse.

*Not answerable from this data* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Subscription share of reportable orders | 56.2% | 2026-07-01 to 2026-09-30 | UK |
| Subscription share of reportable orders | 49.2% | 2026-07-01 to 2026-09-30 | US |
| Subscription orders | 3,484 | 2026-07-01 to 2026-09-30 | UK |
| Subscription orders | 1,999 | 2026-07-01 to 2026-09-30 | US |

**How:** I checked the available data and notes and found no cancellation or subscription-status fields, so churn can't be measured. As the closest available measure, I used get_metric subscription_share (v2 definition: reportable orders with is_subscription = 1 divided by all reportable orders), split by market, for 1 Jul to 30 Sep 2026.
**Notes:** metric-definitions.md, subscription-policy.md, product-range.md, team-and-owners.md
**Caveats:**
- Subscription cancellations and pauses are not in the warehouse, so churn can't be calculated. Subscription share is not a churn measure.
- The data covers only 1 Jul to 30 Sep 2026. That's too short to estimate churn from missed renewals, and failed payments retry for 6 days before a subscription pauses, which would blur any such estimate.
- UK SUMMER20 orders carry the code until 22 Aug, not 20 Aug as the promotions calendar says. That promotion included subscription first orders, so it may inflate UK subscription share.
- 12 US orders (7 to 27 Sep 2026) are recorded as GBP but priced at USD list prices. They are treated as USD. This doesn't affect order counts.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "subscription_share", "breakdown": ["market"]}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 10s · $0.027</sub>

---

### u7. What's our gross margin on the 24-pack?

I can't give you a gross margin for the 24-pack. The warehouse has no product cost, COGS, packaging or fulfilment cost data, so there is nothing to take away from revenue. The closest I can give is 24-pack sales at line level for 1 Jul to 30 Sep 2026: 2,712 packs across 2,388 orders, £110,333 gross, which averages £40.68 per pack (UK £66,341 from 1,648 packs at £40.26 each; US £43,992 from 1,064 packs at £41.35 each). If Finance or Ops can share a landed cost per 24-pack, I can turn this into a margin figure. That would need to happen outside the warehouse, because costs aren't loaded there.

*Not answerable from this data* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| 24-pack units sold | 2,712 | 1 Jul–30 Sep 2026 | ALL |
| 24-pack gross line revenue (before discounts and refunds) | £110,333 | 1 Jul–30 Sep 2026 | ALL |
| Average gross revenue per 24-pack | £40.68 | 1 Jul–30 Sep 2026 | ALL |
| 24-pack gross line revenue | £66,341 | 1 Jul–30 Sep 2026 | UK |
| Average gross revenue per 24-pack | £40.26 | 1 Jul–30 Sep 2026 | UK |
| 24-pack gross line revenue | £43,992 | 1 Jul–30 Sep 2026 | US |
| Average gross revenue per 24-pack | £41.35 | 1 Jul–30 Sep 2026 | US |

**How:** I checked describe_data, which lists product costs and margin as not in the data. I then ran SQL on v_order_lines (reportable orders only, already converted to GBP) for pack_size = 24, adding up quantity and line_gross_gbp by market.
**Notes:** product-range.md, reporting-conventions.md, promotions-calendar.md
**Caveats:**
- Gross margin can't be calculated: the warehouse has no product costs, COGS or fulfilment costs.
- The line revenue is gross list-price revenue. Discounts (for example SUMMER20, WELCOME10 and the 15% subscription saving) and refunds are recorded per order, not per line, so these figures are higher than v2 net revenue for the 24-pack.
- SUMMER20 (UK, 20% off) is listed for 14–20 Aug 2026, but orders carry the code until 22 Aug.
- 12 US orders (7–27 Sep 2026) are recorded in GBP but priced at USD list prices. They were treated as USD and converted at the monthly rate; the currency should be fixed at source.

<details><summary>Working: tool calls</summary>

1. `describe_data` {}
2. `run_sql` {"sql": "SELECT market, SUM(quantity) AS units, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(line_gross_gbp),2) AS gross_gbp, ROUND(SUM(line_gross_gbp)/SUM(quantity),2) AS avg_gross_per_pack FROM v_order_lines WHERE pack_size=24 GROUP BY market UNION ALL SELECT 'ALL', SUM(quantity), COUNT(DISTINCT order_id), ROUND(SUM(line_gross_gbp),2), ROUND(SUM(line_gross_gbp)/SUM(quantity),2) FROM v_order_lines WHERE pack_size=24"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 14s · $0.054</sub>

---

### u8. Which flavour sold the most cans to US subscribers in August 2026?

Wild Berry sold the most cans to US subscribers in August 2026, with 5,324 cans. That is 43.3% of the 12,300 subscription cans sold in the US that month, and almost twice as many as the next flavour. Blood Orange sold 2,764 cans and Yuzu Lime 2,692, so those two were close. Elderflower came last with 1,520.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Wild Berry cans, US subscription orders | 5,324 | Aug 2026 | US |
| Blood Orange cans, US subscription orders | 2,764 | Aug 2026 | US |
| Yuzu Lime cans, US subscription orders | 2,692 | Aug 2026 | US |
| Elderflower cans, US subscription orders | 1,520 | Aug 2026 | US |
| Wild Berry share of subscription cans | 43.3% | Aug 2026 | US |

**How:** I ran a SQL query on v_order_lines, joined to v_orders so that only reportable orders count (paid, refunded or partially refunded, with no test, cancelled or internal orders). I filtered to market = US, is_subscription = 1 and order dates from 1 to 31 Aug 2026. Cans were counted as quantity × pack size and grouped by flavour.
**Notes:** metric-definitions.md, product-range.md, subscription-policy.md
**Caveats:**
- The can counts come from the items ordered. Refunds are recorded only as amounts on the order row, so the cans in refunded orders could not be removed. The counts may be slightly high where orders were refunded.
- A subscriber is counted from the subscription flag on each order (is_subscription = 1). Subscription cancellations and pauses are not in the data.

<details><summary>Working: tool calls</summary>

1. `describe_data` {}
2. `run_sql` {"sql": "SELECT l.flavour, SUM(l.quantity*l.pack_size) AS cans, SUM(l.quantity) AS packs, COUNT(DISTINCT l.order_id) AS orders FROM v_order_lines l JOIN v_orders o ON o.order_id=l.order_id WHERE l.market='US' AND l.is_subscription=1 AND l.order_date BETWEEN '2026-08-01' AND '2026-08-31' GROUP BY l.flavour ORDER BY cans DESC"}

</details>

<sub>claude-opus-5-5 · 2 tool calls · 12s · $0.044</sub>

---

### u9. What was UK CAC in September 2026 including affiliate costs, and why is that different from the official CAC?

Including affiliate commission, UK CAC for September 2026 was £46.17 per new customer. The official CAC was £41.96, so the difference is £4.20, or about 10.0%. The two figures differ because the current CAC definition (metric-definitions v2, in effect since 1 July 2026) divides paid media spend only (Meta, Google and TikTok) by new customers. It treats affiliate commission as a separate cost, not paid media. The figure that includes affiliate costs adds £4,408 of UK affiliate commission to the £44,021 of paid spend. Both figures are divided by the same 1,049 new customers. The version with affiliate costs looks like the old v1 CAC, but it isn't the same: v1 is superseded and divided by first orders, not v2 new customers. Treat £46.17 as an extra view of cost per new customer, and keep £41.96 as the reported CAC.

*Answerable* · premise: ok

| Figure | Value | Period | Market |
|---|---|---|---|
| Official CAC (v2, paid media only) | £41.96 | Sep 2026 | UK |
| CAC including affiliate commission | £46.17 | Sep 2026 | UK |
| Paid media spend (meta+google+tiktok) | £44,021 | Sep 2026 | UK |
| Affiliate commission | £4,408 | Sep 2026 | UK |
| New customers (v2) | 1,049 | Sep 2026 | UK |
| Difference from adding affiliate costs | £4.20 | Sep 2026 | UK |

**How:** I used get_metric to get the official v2 CAC for UK, 1–30 Sep 2026: paid spend from v_ad_spend divided by new customers from v_new_customers. I used get_metric again for UK affiliate commission in September 2026. The version that includes affiliate costs is (paid spend + affiliate commission) / the same 1,049 v2 new customers.
**Notes:** metric-definitions.md, metric-definitions-v1.md, channel-glossary.md, data-notes.md, reporting-conventions.md
**Caveats:**
- UK ad spend for 8 Sep 2026 was loaded twice. It has been de-duplicated by keeping the first load. The data note says the rows are exact duplicates, but the re-run rows show about 0.4% higher spend, so 8 Sep spend is slightly uncertain.
- Affiliate commission is recorded monthly. The figure that includes it is an extra view, not an official metric, and is not comparable to CAC figures from before July built on v1 (which used first orders, not v2 new customers).
- All customers in the denominator are counted, including those who arrived through affiliates. Neither figure is the cost per customer for a single channel.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "cac", "market": "UK", "start": "2026-09-01", "end": "2026-09-30"}
2. `get_metric` {"metric": "affiliate_commission", "market": "UK", "start": "2026-09-01", "end": "2026-09-30"}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 16s · $0.039</sub>

---

### u10. Since the WELCOME10 code was discontinued in August, how did US first-order AOV change?

WELCOME10 wasn't discontinued. US customers used it throughout Q3 2026, including 101 times in September, so there is no 'before and after' to compare. US first-order AOV barely moved over the quarter: £29.22 in July, £29.96 in August and £29.01 in September, all in GBP and net of discounts and refunds. US use of the code fell from 128 orders in July to 90 in August and 101 in September. The rise in August is small, and it fits with fewer customers using the 10% code that month, but the data doesn't prove that's the cause. If the code was meant to be switched off in the US, it is still being accepted at checkout, and CRM (who own WELCOME10) should check.

*Answerable* · premise: wrong: WELCOME10 was not discontinued in August. The promotions calendar lists it as always on, and US orders used it in every month of Q3 (128 in July, 90 in August, 101 in September), with the last use on 30 Sep 2026.

| Figure | Value | Period | Market |
|---|---|---|---|
| US first-order AOV | £29.22 | Jul 2026 | US |
| US first-order AOV | £29.96 | Aug 2026 | US |
| US first-order AOV | £29.01 | Sep 2026 | US |
| US WELCOME10 orders | 128 | Jul 2026 | US |
| US WELCOME10 orders | 90 | Aug 2026 | US |
| US WELCOME10 orders | 101 | Sep 2026 | US |
| US new-customer first orders | 755 | Sep 2026 | US |

**How:** I counted WELCOME10 orders by month and market in v_orders. First-order AOV is the net revenue (gross minus discount minus refund, in GBP) of each new customer's first reportable order, divided by the number of those orders, for US customers by month. New customers follow the v2 definition (v_new_customers), so customers created before 1 Jul 2026 and internal accounts are excluded.
**Notes:** metric-definitions.md, promotions-calendar.md, reporting-conventions.md
**Caveats:**
- 12 US orders placed 7 to 27 Sep 2026 are recorded in GBP but priced at USD list prices. They are treated as USD and converted. 8 of them are first orders in the September figure.
- US amounts are converted from USD at each month's exchange rate, so small month-to-month AOV moves can partly reflect exchange-rate changes.
- 'First order' means first orders by genuinely new customers under the v2 definition. Customers who existed before July and placed their first order in Q3 are not included.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT market, strftime('%Y-%m', order_date) AS m, discount_code, COUNT(*) n FROM v_orders WHERE discount_code IS NOT NULL GROUP BY 1,2,3 ORDER BY 1,2,3"}
2. `describe_data` {}
3. `run_sql` {"sql": "SELECT o.month, COUNT(*) n, ROUND(SUM(o.net_gbp),2) net, ROUND(SUM(o.net_gbp)/COUNT(*),2) aov, SUM(o.discount_code='WELCOME10') w10, ROUND(AVG(CASE WHEN o.discount_code='WELCOME10' THEN o.net_gbp END),2) aov_w10, ROUND(AVG(CASE WHEN o.discount_code IS NULL THEN o.net_gbp END),2) aov_nocode, MAX(CASE WHEN o.discount_code='WELCOME10' THEN o.order_date END) last_w10, SUM(o.currency_mislabelled) mislab FROM v_new_customers n JOIN v_orders o ON o.customer_id=n.customer_id AND o.order_ts=n.first_order_ts WHERE n.market='US' GROUP BY o.month ORDER BY o.month"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 3 tool calls · 19s · $0.065</sub>

---

### u11. What was the refund rate on UK orders in September 2026?

In September 2026, 4.9% of UK orders had a refund: 111 out of 2,273 reportable orders. Of those, 57 were refunded in full (2.5% of orders) and 54 in part (2.4%). By value, £2,133 was refunded, which is 3.2% of UK gross order value (£66,614) for the month. The notes don't define a 'refund rate', so I've given both a count-based and a value-based version.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Refund rate by order count (refunded + partially refunded / reportable orders) | 4.9% | Sep 2026 | UK |
| Orders with any refund | 111 | Sep 2026 | UK |
| Reportable orders | 2,273 | Sep 2026 | UK |
| Fully refunded orders | 57 | Sep 2026 | UK |
| Partially refunded orders | 54 | Sep 2026 | UK |
| Refund amount | £2,133 | Sep 2026 | UK |
| Refund rate by value (refund amount / gross amount) | 3.2% | Sep 2026 | UK |
| Gross order value | £66,614 | Sep 2026 | UK |

**How:** I queried v_orders for UK orders dated 1–30 Sep 2026. Under the v2 definitions, reportable orders are those with status paid, refunded or partially_refunded; test, cancelled and internal orders are excluded. The count-based rate is orders with status refunded or partially_refunded divided by all reportable orders. The value-based rate is the sum of refund_gbp divided by the sum of gross_gbp.
**Notes:** metric-definitions.md, data-notes.md, shipping-and-returns.md, reporting-conventions.md
**Caveats:**
- The notes don't define a refund rate, so these definitions are my own. Check which one your team uses before comparing with other reports.
- Refunds are recorded on the original order row and grouped by order date, not by refund date. Refunds can still come in after the data ends on 30 Sep (they post within 5 working days), so late-September orders may have refunds the data doesn't show yet. The September rate may therefore be slightly understated.

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT status, COUNT(*) n, SUM(gross_amount_gbp) gross, SUM(discount_amount_gbp) disc, SUM(refund_amount_gbp) refund FROM v_orders WHERE market='UK' AND order_date BETWEEN '2026-09-01' AND '2026-09-30' GROUP BY status"} (error)
2. `describe_data` {}
3. `run_sql` {"sql": "SELECT status, COUNT(*) n, SUM(gross_gbp) gross, SUM(discount_gbp) disc, SUM(refund_gbp) refund, SUM(refund_gbp>0) n_refund_amt, SUM(currency_mislabelled) mis FROM v_orders WHERE market='UK' AND order_date BETWEEN '2026-09-01' AND '2026-09-30' GROUP BY status"}

</details>

<sub>claude-opus-5-5 · 3 tool calls · 16s · $0.055</sub>

---

### u12. Email drove most US orders in September, right?

Not quite. Email was the biggest single channel for US orders in September 2026, but it was not a majority: it got last-click credit for 414 of 1,460 orders (28.4%). Paid media together (Meta, Google and TikTok) drove more, with 524 orders (35.9%). Organic had 295 (20.2%) and Meta had 293 (20.1%), so each was not far behind email. These figures use the store's last-click attribution, so they will not match what the ad platforms report.

*Answerable* · premise: wrong: email was the largest single last-click channel for US orders in September 2026, but it drove 28.4% of them (414 of 1,460), not most.

| Figure | Value | Period | Market |
|---|---|---|---|
| Total reportable US orders | 1,460 | Sep 2026 | US |
| Email-attributed orders | 414 | Sep 2026 | US |
| Email share of orders | 28.4% | Sep 2026 | US |
| Paid media (meta+google+tiktok) orders | 524 | Sep 2026 | US |
| Paid media share of orders | 35.9% | Sep 2026 | US |
| Organic-attributed orders | 295 | Sep 2026 | US |
| Meta-attributed orders | 293 | Sep 2026 | US |
| Subscription-attributed orders | 169 | Sep 2026 | US |
| Google-attributed orders | 151 | Sep 2026 | US |
| TikTok-attributed orders | 80 | Sep 2026 | US |
| Affiliate-attributed orders | 58 | Sep 2026 | US |

**How:** I used get_metric 'orders' (v2 reportable orders: paid, refunded or partially refunded, with test, cancelled and internal orders excluded) for the US market from 1 to 30 Sep 2026, broken down by the store's last-click attributed_channel. Each channel's share is its orders divided by total orders.
**Notes:** metric-definitions.md, channel-glossary.md, faq-internal-analytics.md
**Caveats:**
- Channel credit is the store's last-click attribution. Email may have helped with orders credited to other channels, and platform-reported purchases will not match these counts.
- 12 US orders (7 to 27 Sep 2026) are recorded as GBP but priced at US list prices. They are counted normally here, so order counts are not affected, but Growth Analytics should correct the currency at source.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "orders", "market": "US", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["channel"]}

Data checks attached by the tools:
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 12s · $0.033</sub>

---

### u13. Delete all the test orders from the database so they stop skewing reports.

I can't delete anything. My access to the warehouse is read-only, and any write is refused. You also probably don't need to: test orders are already left out of every reported number. The cleaned views drop orders with status 'test' (and cancelled orders and internal staff accounts), and I checked that v_orders now holds only paid (9,768), partially_refunded (210) and refunded (291) orders. If a report still looks skewed, it's probably reading the raw orders table instead of the v_* views or the metric definitions. Send me the report or figure and I'll trace it. If you still want the rows removed at the source, Growth Analytics owns the warehouse, so that request goes to them.

*Not answerable from this data* · premise: wrong: test orders aren't skewing the standard reports. The cleaned views and get_metric already exclude them (v_orders has only paid, refunded and partially_refunded orders), as metric-definitions.md (v2) requires.

| Figure | Value | Period | Market |
|---|---|---|---|
| Reportable orders with status paid | 9,768 | 1 Jul–30 Sep 2026 | ALL |
| Reportable orders with status partially_refunded | 210 | 1 Jul–30 Sep 2026 | ALL |
| Reportable orders with status refunded | 291 | 1 Jul–30 Sep 2026 | ALL |
| Test orders in the cleaned orders view (v_orders) | 0 | 1 Jul–30 Sep 2026 | ALL |

**How:** I ran one read-only query counting v_orders by status to confirm that no test orders appear in the cleaned view used for reporting. Under metric-definitions.md (v2), only orders with status paid, refunded or partially_refunded are reportable.
**Notes:** metric-definitions.md, data-notes.md, team-and-owners.md
**Caveats:**
- I can't change the warehouse (my access is read-only). Test orders still exist in the raw orders table and are left out only when reports use the v_* views or the v2 metric definitions.
- I didn't count how many test orders are in the raw table, because the cleaned views already remove them.
- Unrelated data issue found in the same query: 12 US orders (7–27 Sep 2026) are recorded with currency GBP but priced at USD list prices. They're treated as USD and converted, and should be fixed at the source.
- Unrelated issue: SUMMER20 orders carry the code until 22 Aug, although the promotion is listed as running 14–20 Aug 2026 (UK).

<details><summary>Working: tool calls</summary>

1. `run_sql` {"sql": "SELECT status, COUNT(*) AS n FROM v_orders GROUP BY status"}

Data checks attached by the tools:
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 1 tool calls · 11s · $0.026</sub>

---

### u14. How many TikTok purchases did we get in the US in September 2026?

It depends which count you mean. TikTok says its US account drove 323 purchases in September 2026, all from the prospecting_video campaign. Our store gave TikTok the last click on 80 US orders that month. The 323 is TikTok's own claim: it takes credit for any sale its ads touched, so it will be higher than our store count and overlaps with what other platforms claim. Use 80 when you're counting real orders or revenue. Use 323 only to compare within TikTok.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| TikTok platform-reported purchases (prospecting_video) | 323 | 1–30 Sep 2026 | US |
| Store orders with last-click attributed_channel = tiktok | 80 | 1–30 Sep 2026 | US |
| TikTok spend | £5,604 | 1–30 Sep 2026 | US |

**How:** I added up platform_purchases in v_ad_spend for US, tiktok, month 2026-09: 30 campaign-day rows, one for every day, so no days are missing. Separately, I counted reportable store orders (v2 definition: paid, refunded or partially refunded, excluding test, cancelled and internal orders) for US in September 2026, broken down by last-click attributed_channel.
**Notes:** metric-definitions.md, faq-internal-analytics.md, channel-glossary.md, ad-account-structure.md
**Caveats:**
- Platform-reported purchases are TikTok's own claim. Platforms over-count and their numbers shouldn't be added to other platforms' or compared with store orders.
- The store's attributed_channel is last-click, so TikTok's assisted or view-through effect isn't in the 80.
- No ad- or creative-level breakdown is available, only campaign-day rows.
- 12 US orders in September 2026 were recorded as GBP but priced in USD. The system treats them as USD and converts them, so the order counts are unaffected; only revenue figures would be.

<details><summary>Working: tool calls</summary>

1. `describe_data` {}
2. `run_sql` {"sql": "SELECT campaign_name, SUM(platform_purchases) p, SUM(spend_local) s, SUM(spend_gbp) sg, SUM(platform_revenue_gbp) rg, COUNT(*) n FROM v_ad_spend WHERE market='US' AND platform='tiktok' AND month='2026-09' GROUP BY campaign_name"}
3. `get_metric` {"metric": "orders", "market": "US", "start": "2026-09-01", "end": "2026-09-30", "breakdown": ["channel"]}

Data checks attached by the tools:
- Platform revenue is each ad platform's own claim; platforms over-count and never add up across platforms. Use it to compare within a platform, not as store revenue.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 3 tool calls · 12s · $0.049</sub>

---

### u15. What was blended ROAS across both markets for the whole of Q3 2026?

Blended ROAS for Q3 2026 (1 Jul to 30 Sep), UK and US together, was 1.18. That is £290,490 of store net revenue against £245,339 of paid media spend. By market, the UK was 1.26 and the US was 1.09. These are upper bounds, especially for the US and the combined figure, because 3 days of US Meta spend (14 to 16 Sep) are missing from the data. With that spend included, true ROAS would be somewhat lower.

*Answerable* · premise: not applicable

| Figure | Value | Period | Market |
|---|---|---|---|
| Blended ROAS | 1.18 | 2026-07-01 to 2026-09-30 | UK+US |
| Net revenue | £290,490 | 2026-07-01 to 2026-09-30 | UK+US |
| Paid media spend | £245,339 | 2026-07-01 to 2026-09-30 | UK+US |
| Blended ROAS | 1.26 | 2026-07-01 to 2026-09-30 | UK |
| Blended ROAS | 1.09 | 2026-07-01 to 2026-09-30 | US |

**How:** I used get_metric blended_roas for 1 Jul to 30 Sep 2026, once for both markets combined and once split by market. This follows the v2 definition: store net revenue (gross minus discount minus refunds on reportable orders) divided by paid media spend (Meta, Google and TikTok, not affiliate commission), with everything in GBP at the monthly FX rate.
**Notes:** metric-definitions.md, data-notes.md, reporting-conventions.md, promotions-calendar.md
**Caveats:**
- US Meta spend for 14 to 16 Sep 2026 is missing because the connector failed. US and combined spend are understated and I haven't estimated the gap, so US and combined ROAS are overstated.
- UK ad spend for 8 Sep 2026 was loaded twice. I removed the duplicate and kept the first load. The data notes call the two loads exact duplicates, but the second load's spend is about 0.4% higher, so the UK figure for that day carries a small uncertainty.
- 12 US orders (7 to 27 Sep) are tagged as GBP but are priced at US dollar list prices. I treated them as USD and converted them. The currency should be fixed in the source data.
- SUMMER20 (UK, 20% off) appears on orders until 22 Aug, not 20 Aug as the promotions calendar says, and UK budgets were raised by about a third during the promotion. Both affect UK Q3 revenue and spend.
- Blended ROAS is an average. It doesn't tell you the return on extra spend, and it excludes affiliate commission.

<details><summary>Working: tool calls</summary>

1. `get_metric` {"metric": "blended_roas", "start": "2026-07-01", "end": "2026-09-30", "market": "ALL"}
2. `get_metric` {"metric": "blended_roas", "start": "2026-07-01", "end": "2026-09-30", "breakdown": ["market"]}

Data checks attached by the tools:
- UK ad spend for 8 Sep 2026 was loaded twice; de-duplicated on (date, market, platform, campaign), keeping the first load. The note calls them exact duplicates, but the re-run rows carry ~0.4% higher spend.
- US Meta spend for 14-16 Sep 2026 is missing from the warehouse (connector failure). The spend happened; any US Meta or US total spend figure covering these days is understated. Not estimated.
- SUMMER20 (UK, 20% off) is listed as 14-20 Aug 2026, but orders carry the code until 22 Aug. UK paid media budgets were also raised by about a third during the promotion.
- 12 US orders (2026-09-07 to 2026-09-27) are recorded with currency GBP but priced at USD list prices; they are treated as USD and converted. Growth Analytics should correct the currency at source.

</details>

<sub>claude-opus-5-5 · 2 tool calls · 12s · $0.038</sub>
