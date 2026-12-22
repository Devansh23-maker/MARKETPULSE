create schema if not exists core;
create schema if not exists analytics;
create schema if not exists reporting;

create or replace view core.dim_date as
 select day::date, jurisdiction,holiday::boolean,extract(isodow from day::date)>5 weekend from staging.calendar;
create or replace view core.dim_customer as
 select customer_id,customer_unique_id,lpad(customer_zip_code_prefix,5,'0') zip,customer_state state from staging.customers;
create or replace view core.dim_seller as
 select seller_id,lpad(seller_zip_code_prefix,5,'0') zip,seller_state from staging.sellers;
create or replace view core.dim_product as
 select product_id,coalesce(product_category_name_english,product_category_name,'Unknown') category,
 product_weight_g::numeric grams,product_length_cm::numeric*product_width_cm::numeric*product_height_cm::numeric volume
 from staging.products left join staging.translation using(product_category_name);
create or replace view core.fact_order_items as
 select order_id,order_item_id::int,product_id,seller_id,shipping_limit_date::timestamp,
 price::numeric(16,2),freight_value::numeric(16,2) from staging.order_items;
create or replace view core.fact_reviews as
 select review_id,order_id,review_score::int,review_answer_timestamp::timestamp from staging.order_reviews;
create or replace view core.fact_payments as
 select order_id,payment_sequential::int,payment_type,payment_installments::int,payment_value::numeric(16,2)
 from staging.order_payments;
create or replace view core.fact_leads as
 select mql_id,first_contact_date::date contact,origin,seller_id,won_date::timestamp won
 from staging.marketing_qualified_leads left join staging.closed_deals using(mql_id);
create or replace view core.seller_acquisition as
 select seller_id,count(*) mappings,case when count(*)=1 then min(origin) end origin,
 case when count(*)=1 then min(won) end won from core.fact_leads where seller_id is not null group by 1;

create or replace view analytics.geo_source as
 select distinct lpad(geolocation_zip_code_prefix,5,'0') zip,geolocation_lat::float8 lat,geolocation_lng::float8 lon
 from staging.geolocation where geolocation_lat::float8 between -34 and 6 and geolocation_lng::float8 between -74 and -34;
create materialized view if not exists core.dim_geo as
 select zip,percentile_cont(.5) within group(order by lat) lat,percentile_cont(.5) within group(order by lon) lon
 from analytics.geo_source group by zip with no data;
refresh materialized view core.dim_geo;
create unique index if not exists geo_pk on core.dim_geo(zip);
create or replace view analytics.order_source as
with i as (
 select order_id,count(*) units,count(price) priced,sum(price) value,sum(freight_value) freight,
 count(distinct seller_id) sellers,case when count(distinct seller_id)=1 and count(seller_id)=count(*) then min(seller_id) end seller_id,
 case when count(distinct category)=1 then min(category) else 'Mixed' end category,sum(grams) grams,sum(volume) volume
 from core.fact_order_items left join core.dim_product using(product_id) group by 1
),p as (
 select order_id,sum(payment_value) paid,max(payment_installments) installments from core.fact_payments group by 1
),r as (
 select order_id,count(*) reviews,avg(review_score) score,
 (array_agg(review_score order by review_answer_timestamp desc,review_id))[1] latest from core.fact_reviews group by 1
),x as (
 select order_id,customer_unique_id buyer,c.state,order_status status,order_purchase_timestamp::timestamp purchased,
 order_approved_at::timestamp approved,order_delivered_carrier_date::timestamp shipped,
 order_delivered_customer_date::timestamp arrived,order_estimated_delivery_date::date promised,
 units,priced,value,freight,sellers,i.seller_id,category,grams,volume,paid,installments,reviews,score,latest,s.seller_state,
 12742*asin(sqrt(power(sin(radians(g.lat-h.lat)/2),2)+cos(radians(g.lat))*cos(radians(h.lat))*power(sin(radians(g.lon-h.lon)/2),2))) km
 from staging.orders left join i using(order_id) left join p using(order_id) left join r using(order_id)
 left join core.dim_customer c using(customer_id) left join core.dim_seller s on i.seller_id=s.seller_id
 left join core.dim_geo g on g.zip=c.zip left join core.dim_geo h on h.zip=s.zip
)
select *,date_trunc('month',purchased)::date as month,
 case when status='delivered' then arrived::date-promised end delay,
 case when status='delivered' then value end gmv,
 case when status='delivered' and arrived::date>promised then value end exposure
 from x;
create materialized view if not exists core.fact_orders as select * from analytics.order_source with no data;
refresh materialized view core.fact_orders;
create unique index if not exists order_pk on core.fact_orders(order_id);
analyze core.fact_orders;
create or replace view core.fact_seller_orders as
 select order_id,seller_id,sum(price) value,count(*) units from core.fact_order_items where seller_id is not null group by 1,2;
