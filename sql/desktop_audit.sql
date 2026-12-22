select coalesce(state,'*') state,coalesce(month::text,'*') as month,
count(*) orders,count(distinct buyer) buyers,sum(gmv) gmv,avg(gmv) aov,
count(delay) eligible,count(*) filter(where delay>0) late,
avg((delay>0)::int) rate,count(delay)::numeric/nullif(count(*) filter(where status='delivered'),0) coverage,
avg((status='canceled')::int) cancel,sum(exposure) exposure,
sum(exposure)/nullif(sum(gmv) filter(where delay is not null),0) share,
count(*) filter(where delay>=5) severe,count(*) filter(where holidays>0) holiday
from reporting.orders group by cube(state,month)
