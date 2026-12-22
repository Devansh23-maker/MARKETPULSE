create or replace view audit.rejections as
select 'geolocation' source,geolocation_zip_code_prefix source_key,'outside bounding box' reason
from staging.geolocation where not (geolocation_lat::float8 between -34 and 6 and geolocation_lng::float8 between -74 and -34)
union all select 'deals',mql_id,'close before contact' from core.fact_leads where won::date<contact
union all select 'orders',order_id,'negative approval interval' from reporting.exceptions where approval_order
union all select 'orders',order_id,'negative pre-carrier interval' from reporting.exceptions where carrier_order
union all select 'orders',order_id,'negative transit interval' from reporting.exceptions where delivery_order
union all select 'orders',order_id,'missing delivered outcome' from reporting.exceptions where incomplete;

create or replace view audit.lineage as
select 'geo prefixes' object,count(*) input,(select count(*) from core.dim_geo) retained,
 (select count(*) from audit.rejections where source='geolocation') excluded,
 count(*)-(select count(*) from core.dim_geo)-(select count(*) from audit.rejections where source='geolocation') consolidated from staging.geolocation
union all select 'order values',count(*),count(distinct order_id),0,count(*)-count(distinct order_id) from staging.order_items
union all select 'seller orders',count(*),count(distinct(order_id,seller_id)) filter(where seller_id is not null),count(*) filter(where seller_id is null),
 count(seller_id)-count(distinct(order_id,seller_id)) filter(where seller_id is not null) from staging.order_items
union all select 'payment totals',count(*),count(distinct order_id),0,count(*)-count(distinct order_id) from staging.order_payments
union all select 'review averages',count(*),count(distinct order_id),0,count(*)-count(distinct order_id) from staging.order_reviews
union all select 'lead conversion',count(*),count(converted),count(*)-count(converted),0 from reporting.acquisition;
