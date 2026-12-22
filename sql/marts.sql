create or replace view reporting.orders as
with d as (
 select day,sum(holiday::int) over w holidays,sum(weekend::int) over w weekends,
 sum((weekend or holiday)::int) over w closed from core.dim_date window w as(order by day))
select o.*,case when promised>=approved::date then b.holidays-a.holidays end holidays,
 case when promised>=approved::date then b.weekends-a.weekends end weekends,
 case when promised>=approved::date then promised-approved::date-(b.closed-a.closed) end working_days
 from core.fact_orders o left join d a on a.day=approved::date left join d b on b.day=promised;
create or replace view reporting.monthly as
with m as (
select month,count(*) orders,count(distinct buyer) customers,sum(gmv) gmv,count(gmv) valued,
 sum(gmv)/nullif(count(gmv),0) aov,sum(freight) filter(where status='delivered') freight,sum(paid) payments,
 count(*) filter(where status='delivered') delivered,count(*) filter(where status='canceled') canceled,
 count(*) filter(where status not in ('delivered','canceled','unavailable')) unresolved,
 count(delay) eligible,count(*) filter(where delay<0) early,count(*) filter(where delay=0) same_day,
 count(*) filter(where delay>0) late,avg((delay>0)::int) late_rate,sum(exposure) exposure,
 sum(gmv) filter(where delay is not null) eligible_value,sum(gmv) filter(where delay>=5) severe,
 sum(value) filter(where status='canceled') canceled_value,
 month between date '2017-01-01' and date '2018-08-01' complete
 from core.fact_orders group by 1)
select *,canceled::numeric/orders cancellation, exposure/nullif(eligible_value,0) exposure_share,
 case when complete and lag(complete) over w and month=lag(month) over w+interval '1 month'
 then gmv/nullif(lag(gmv) over w,0)-1 end growth from m window w as (order by month) order by month;
create or replace view reporting.categories as
 select p.category,count(distinct order_id) orders,count(distinct order_id) filter(where delay is not null) eligible,
 count(distinct order_id) filter(where delay>0) late,sum(price) filter(where status='delivered') gmv,
 sum(price) filter(where delay>0) exposure from core.fact_order_items i join core.fact_orders using(order_id)
 left join core.dim_product p using(product_id) group by 1;
create or replace view reporting.regions as
 select state,count(*) orders,count(delay) eligible,count(*) filter(where delay>0) late,avg((delay>0)::int) late_rate,
 sum(gmv) gmv,sum(exposure) exposure from core.fact_orders group by 1 order by exposure desc nulls last;
create or replace view reporting.seller_orders as
 select s.*,o.purchased,o.status,o.delay,o.sellers=1 single_seller from core.fact_seller_orders s join core.fact_orders o using(order_id);
create or replace view reporting.acquisition as
with x as (
 select l.*,s.seller_id is not null matched,mappings,
 contact+90<=date '2018-11-14' mature,l.won+interval '90 days'<=timestamp '2018-09-01' active_window
 from core.fact_leads l left join core.dim_seller s using(seller_id) left join core.seller_acquisition using(seller_id))
select mql_id,contact,origin,x.seller_id,won,matched,mappings,mature,
 case when mature and (won is null or won::date>=contact) then coalesce(won::date<=contact+90,false) end converted,
 case when active_window and matched and mappings=1 and won::date>=contact then count(o.order_id) end orders90,
 sum(o.value) filter(where o.status='delivered' and mappings=1 and active_window and matched and won::date>=contact) gmv90,
 avg((delay>0)::int) filter(where single_seller and mappings=1 and active_window and matched and won::date>=contact) late90
 from x left join reporting.seller_orders o on x.seller_id=o.seller_id and purchased>=won and purchased<won+interval '90 days'
 group by mql_id,contact,origin,x.seller_id,won,matched,mappings,mature,active_window;
create or replace view reporting.stages as
 select stage,count(*) total,count(*)-count(span) missing,count(*) filter(where span<0) invalid,
 avg(span) filter(where span>=0) mean_days,
 percentile_cont(.5) within group(order by span) filter(where span>=0) median,
 percentile_cont(.75) within group(order by span) filter(where span>=0) p75,
 percentile_cont(.9) within group(order by span) filter(where span>=0) p90,
 percentile_cont(.95) within group(order by span) filter(where span>=0) p95
 from core.fact_orders cross join lateral (values ('Approval',approved-purchased),('Pre-carrier',shipped-approved),
 ('Transit',arrived-shipped),('End to end',arrived-purchased)) v(stage,duration)
 cross join lateral (select extract(epoch from duration)/86400 span) z group by stage;
create or replace view reporting.cohorts as
with x as (select distinct buyer,month,min(month) over(partition by buyer) cohort from core.fact_orders
 where status='delivered' and month<'2018-09-01'),y as (select cohort,month,count(*) active from x group by 1,2),
 grid as (select distinct cohort,d::date as month from (select distinct cohort from x) c
 cross join lateral generate_series(c.cohort,date '2018-08-01',interval '1 month') d),
 observed as (select cohort,month,coalesce(active,0) active from grid left join y using(cohort,month))
select *,active::numeric/first_value(active) over(partition by cohort order by month) retention from observed;
create or replace view reporting.windows as
with x as (select buyer,min(purchased) first_buy,(array_agg(arrived order by purchased,order_id))[1] first_delivery
 from core.fact_orders where status='delivered' group by 1)
select x.buyer,first_buy,first_delivery,n,
 case when first_buy+n*interval '1 day' < timestamp '2018-09-01' then bool_or(purchased>first_buy and purchased<=first_buy+n*interval '1 day') end repeat_buy,
 case when first_delivery+n*interval '1 day'<timestamp '2018-09-01' then bool_or(purchased>first_delivery and purchased<=first_delivery+n*interval '1 day') end repeat_after
 from x join core.fact_orders using(buyer) cross join (values(30),(60),(90),(180)) t(n)
 where status='delivered' group by 1,2,3,4;
create or replace view reporting.reviews as
 select case when delay<=0 then 'On time' when delay<=2 then '1-2' when delay<=5 then '3-5' when delay<=10 then '6-10' else '11+' end band,
 count(*) orders,count(score) reviewed,avg(score) mean_score,avg(latest) latest_score,sum(exposure) exposure
 from core.fact_orders where delay is not null group by 1;
create or replace view reporting.exceptions as
 select order_id,approved<purchased approval_order,shipped<approved carrier_order,arrived<shipped delivery_order,
 status='delivered' and delay is null incomplete from core.fact_orders
 where approved<purchased or shipped<approved or arrived<shipped or status='delivered' and delay is null;

create or replace view reporting.category_orders as
select i.order_id,o.month,o.state,p.category,sum(i.price) filter(where o.status='delivered') gmv,
 sum(i.price) filter(where o.delay>0) exposure,o.delay
from core.fact_order_items i join core.fact_orders o using(order_id)
left join core.dim_product p using(product_id) group by 1,2,3,4,o.delay;

create or replace view reporting.seller_chronology as
select a.seller_id,a.mappings,a.won,min(s.purchased) first_order,
 count(s.order_id) filter(where s.purchased<a.won) before_close,
 count(s.order_id) filter(where s.purchased>=a.won) after_close
from core.seller_acquisition a left join reporting.seller_orders s using(seller_id)
group by 1,2,3;
