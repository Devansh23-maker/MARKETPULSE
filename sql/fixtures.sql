-- Independent PostgreSQL edge cases. No writes to real data.
with locations(zip,lat) as (values ('00123',1),('00123',3),('00123',3)),
geo as (select zip,percentile_cont(.5) within group(order by lat) lat from (select distinct * from locations) v group by zip),
leads(k) as (values (1),(2),(3)), deals(k,seller) as (values(1,'A'),(2,'A')),
acq as (select seller,case when count(*)=1 then min(k) end first_lead from deals group by seller),
cal as (select d::date as day,extract(isodow from d)>5 weekend,d::date='2017-01-01' holiday
 from generate_series(date '2016-12-31',date '2017-01-02',interval '1 day') d),
items(k,c,price) as (values(1,'A',10.11),(1,'B',20.22),(1,'B',30.33)),
payments(k,pay) as (values (1,30.00),(1,30.66)),
reviews(k,stars) as (values(1,2),(1,4)),
safe as (select * from (select k,sum(price) value from items group by k) a
 join (select k,sum(pay) paid from payments group by k) b using(k)
 join (select k,avg(stars) score from reviews group by k) c using(k))
select (select count(*)=1 and max(lat)=2 from geo),
 (select first_lead is null from acq),
 (select count(*)=3 from leads left join deals using(k)),
 (select count(*)=1 from cal where day>'2016-12-31' and (weekend or holiday)),
 (select count(*)=12 from items join payments using(k) join reviews using(k)),
 (select count(*)=1 and sum(value)=60.66 and sum(paid)=60.66 and max(score)=3 from safe),
 (select sum(price)=50.55 from items where c='B'),
 (5/nullif(0,0) is null),
 (timestamp '2017-01-01 23:00'::date-date '2017-01-01'=0);
