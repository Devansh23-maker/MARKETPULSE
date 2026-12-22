with o as (select * from core.fact_orders)
select 'fail_orders',abs(count(*)-(select count(*) from staging.orders)) from o
union all select 'fail_items',count(*)-count(distinct(order_id,order_item_id)) from core.fact_order_items
union all select 'fail_payments',count(*)-count(distinct(order_id,payment_sequential)) from core.fact_payments
union all select 'fail_reviews',count(*)-count(distinct(review_id,order_id)) from core.fact_reviews
union all select 'fail_price',((select sum(price::numeric) from staging.order_items) is distinct from sum(value))::int from o
union all select 'fail_freight',((select sum(freight_value::numeric) from staging.order_items) is distinct from sum(freight))::int from o
union all select 'fail_paid',((select sum(payment_value::numeric) from staging.order_payments) is distinct from sum(paid))::int from o
union all select 'fail_partition',sum(abs(eligible-early-late-same_day))::bigint from reporting.monthly
union all select 'fail_calendar',count(*) from reporting.orders where approved::date<=promised and working_days is null
union all select 'fail_leads',abs(count(*)-count(distinct mql_id)) from core.fact_leads
union all select 'fail_deals',count(*) from staging.closed_deals left join staging.marketing_qualified_leads using(mql_id) where first_contact_date is null
union all select 'fail_seller',count(*) from staging.order_items left join staging.sellers using(seller_id) where seller_state is null
union all select 'fail_product',count(*) from staging.order_items left join staging.products using(product_id) where product_name_lenght is null and products.product_id is null
union all select 'fail_customer',count(*) from o where buyer is null
union all select 'fail_review_rows',abs(sum(reviews)- (select count(*) from staging.order_reviews))::bigint from o
union all select 'ambiguous',count(*) from core.seller_acquisition where mappings>1
union all select 'matched',count(*) from core.seller_acquisition join core.dim_seller using(seller_id)
union all select 'pre_contact',count(*) from core.fact_leads where won::date<contact
union all select 'geo_retained',count(*) from core.dim_geo
union all select 'geo_invalid',count(*) from staging.geolocation where not (geolocation_lat::float8 between -34 and 6 and geolocation_lng::float8 between -74 and -34)
union all select 'missing_seller_cancel',count(*) from o where seller_id is null and status='canceled'
union all select 'timing_exceptions',count(*) from reporting.exceptions
union all select 'fail_item_rows',abs(coalesce(sum(units),0)-(select count(*) from staging.order_items))::bigint from o
union all select 'fail_precision',count(*) from staging.order_items where price::numeric<>round(price::numeric,2) or freight_value::numeric<>round(freight_value::numeric,2)
union all select 'fail_pay_precision',count(*) from staging.order_payments where payment_value::numeric<>round(payment_value::numeric,2)
union all select 'fail_orphan_payment',count(*) from core.fact_payments p where not exists (select from o where o.order_id=p.order_id)
union all select 'fail_seller_order_rows',abs(sum(units)-(select count(*) from staging.order_items where seller_id is not null))::bigint from core.fact_seller_orders
union all select 'fail_geo',count(*)-count(distinct zip) from core.dim_geo
union all select 'fail_dates',abs(1096-count(distinct day))+abs(27-sum(holiday::int)) from core.dim_date
union all select 'fail_rating',count(*) from core.fact_reviews where review_score not between 1 and 5
union all select 'fail_promise_time',count(*) from staging.orders where order_estimated_delivery_date::timestamp::time <> time '00:00'
union all select 'fail_lead_population',abs(count(*)-(select count(*) from staging.marketing_qualified_leads)) from reporting.acquisition
union all select 'fail_category_value',(sum(gmv) is distinct from (select sum(gmv) from o))::int from reporting.categories
union all select 'fail_category_exposure',(sum(exposure) is distinct from (select sum(exposure) from o))::int from reporting.categories
union all select 'fail_region_value',(sum(gmv) is distinct from (select sum(gmv) from o))::int from reporting.regions
union all select 'fail_order_fanout',abs(count(*)-(select count(*) from o)) from reporting.orders;
