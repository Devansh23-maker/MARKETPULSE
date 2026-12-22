"""Point-in-time feature construction. Never join the current label to its features."""
import numpy as np
import pandas as pd
from src.analysis import table

BLOCKS=[['hour','weekday','approval_hours','price','units','freight'],
        ['state'],['seller_n','seller_rate','lane_n','lane_rate'],
        ['holiday','past7'],['channel','since_close']]
START=pd.Timestamp('2017-01-01')
TEST=pd.Timestamp('2018-07-01')
END=pd.Timestamp('2018-09-01')
ASOF=pd.Timestamp('2018-10-18')

def prepare(stop):
    d=table('orders')
    for k in ['approved','purchased','arrived','promised']:
        d[k]=pd.to_datetime(d[k])
    d=d[d.approved.lt(stop)].sort_values(['approved','order_id']).reset_index(drop=True)
    assert d.order_id.is_unique
    return d

def prior(d,keys):
    valid=d.arrived.gt(d.approved)&d.promised.notna()&d[keys].notna().all(axis=1)
    h=d.loc[valid,keys+['arrived','promised']].sort_values('arrived')
    h['late']=h.arrived.dt.normalize().gt(h.promised).astype(int)
    g=h.groupby(keys)
    h['n']=g.cumcount()+1
    h['hits']=g.late.cumsum()
    u=pd.merge_asof(d[['approved']+keys],h[keys+['arrived','n','hits']],
                    left_on='approved',right_on='arrived',by=keys,allow_exact_matches=False)
    assert (u.arrived.isna()|u.arrived.lt(u.approved)).all()
    n=u.n.fillna(0)
    return n,(u.hits.fillna(0)+1)/(n+15)

def features(d,leads,calendar):
    assert d.approved.is_monotonic_increasing
    x=pd.DataFrame(index=d.index)
    x['hour']=d.approved.dt.hour
    x['weekday']=d.approved.dt.dayofweek
    x['approval_hours']=((d.approved-d.purchased).dt.total_seconds()/3600).clip(lower=0).where(d.approved>=d.purchased)
    x['price']=d.value
    x['units']=d.units
    x['freight']=d.freight
    x['state']=d.state.fillna('unknown')
    for key,cols in [('seller',['seller_id']),('lane',['seller_id','state'])]:
        x[key+'_n'],x[key+'_rate']=prior(d,cols)
    dates=pd.to_datetime(calendar.day)
    holidays=dates[calendar.holiday]
    day=d.approved.dt.normalize()
    x['holiday']=day.isin(holidays).astype(int)
    x['past7']=sum((day-pd.Timedelta(days=i)).isin(holidays).astype(int) for i in range(1,8))
    l=leads[['seller_id','contact','won','origin']].dropna(subset=['seller_id','won']).copy()
    l['won']=pd.to_datetime(l.won)
    l=l[pd.to_datetime(l.contact)<=l.won].sort_values('won')
    l['count']=l.groupby('seller_id').cumcount()+1
    j=pd.merge_asof(d[['seller_id','approved']],l,left_on='approved',right_on='won',
                    by='seller_id',allow_exact_matches=False)
    mask=j['count'].eq(1)
    assert j.loc[mask,'won'].lt(d.approved[mask]).all()
    x['channel']=j.origin.where(mask).fillna('unknown')
    x['since_close']=(j.approved-j.won).dt.days.where(mask)
    assert list(x)==sum(BLOCKS,[])
    return x

def eligible(d,cut):
    return d.arrived.lt(cut)&d.arrived.gt(d.approved)&d.delay.notna()&d.approved.ge(START)

def build(stop):
    d=prepare(stop)
    return d,features(d,table('acquisition'),table('calendar'))
