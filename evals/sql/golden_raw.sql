-- Independent hand-written checks against the RAW tables (not src/fizz/views.sql).
.headers on
.mode column
create temp view r as select o.*, substr(order_ts,1,7) m,
  (gross_amount-discount_amount-refund_amount) * (case when o.market='US' then (select usd_to_gbp from fx_rates where month=substr(order_ts,1,7)) else 1 end) net_gbp
  from orders o join customers c using(customer_id) where status in ('paid','refunded','partially_refunded') and c.is_internal=0;
-- NOT 'select distinct': the 8 Sep UK duplicates differ slightly. Keep the first-loaded row per key.
create temp view sp as select * from ad_spend_daily a where rowid = (select min(rowid) from ad_spend_daily b where b.date=a.date and b.market=a.market and b.platform=a.platform and b.campaign_name=a.campaign_name);
create temp view sp_gbp as select sp.*, spend*(case when currency='USD' then (select usd_to_gbp from fx_rates where month=substr(date,1,7)) else 1 end) spend_gbp from sp;
create temp view nc as select c.customer_id, c.market, min(r.order_ts) f from customers c join r using(customer_id) where c.created_at>='2026-07-01' and c.is_internal=0 group by 1,2;
.print Q1 new customers Sep
select market, count(*) n from nc where substr(f,1,7)='2026-09' group by 1;
.print Q2 UK CAC Sep
select (select round(sum(spend),2) from sp where market='UK' and date like '2026-09%') spend_dedup,
       (select round(sum(spend),2) from ad_spend_daily where market='UK' and date like '2026-09%') spend_raw,
       (select count(*) from nc where market='UK' and f like '2026-09%') newc,
       round((select sum(spend) from sp where market='UK' and date like '2026-09%')/(select count(*) from nc where market='UK' and f like '2026-09%'),2) cac;
.print Q3 US Aug platform ROAS
select platform, round(sum(platform_revenue)/sum(spend),3) roas from sp where market='US' and date like '2026-08%' group by 1 order by 2 desc;
.print Q4 UK sub share
select m, round(100.0*sum(is_subscription)/count(*),1) share, sum(is_subscription) subs, count(*)-sum(is_subscription) oneoff from r where market='UK' group by 1;
.print Q5 US tiktok by month
select substr(date,1,7) m, round(sum(spend),2) spend, round(sum(platform_revenue),2) rev, round(sum(platform_revenue)/sum(spend),3) roas, sum(platform_purchases) purch from sp where market='US' and platform='tiktok' group by 1;
.print Q6 US meta
select substr(date,1,7) m, round(sum(spend),2) usd, round(sum(spend_gbp),2) gbp, count(distinct date) days from sp_gbp where market='US' and platform='meta' and date>='2026-08-01' group by 1;
.print Q7 60d repeat July cohort
select n.market, count(*) cohort, sum(exists(select 1 from r r2 where r2.customer_id=n.customer_id and r2.order_ts>n.f and julianday(r2.order_ts)-julianday(n.f)<=60)) rep,
  round(100.0*sum(exists(select 1 from r r2 where r2.customer_id=n.customer_id and r2.order_ts>n.f and julianday(r2.order_ts)-julianday(n.f)<=60))/count(*),1) pct
  from nc n where f like '2026-07%' group by 1;
.print Q8 UK AOV by window
select case when order_ts < '2026-08-14' then '1 before' when order_ts < '2026-08-21' then '2 promo 14-20' when order_ts < '2026-08-23' then '3 21-22 Aug' else '4 after' end w,
  count(*) n, round(sum(net_gbp)/count(*),2) aov, round(sum(gross_amount)/count(*),2) gross_aov, sum(discount_code='SUMMER20') s20
  from r where market='UK' group by 1;
select coalesce(discount_code,'none') code, count(*) n, round(avg(gross_amount),2) gross_aov, round(sum(net_gbp)/count(*),2) aov from r where market='UK' and order_ts between '2026-08-14' and '2026-08-23' group by 1;
.print Q9 blended ROAS Sep
select r.market, round(sum(net_gbp),2) net, (select round(sum(spend_gbp),2) from sp_gbp s where s.market=r.market and date like '2026-09%') spend,
  round(sum(net_gbp)/(select sum(spend_gbp) from sp_gbp s where s.market=r.market and date like '2026-09%'),3) blended from r where m='2026-09' group by 1;
