"""Read-only comparison of Desktop exports against independent Python and SQL totals."""
import json, csv
from pathlib import Path
import numpy as np
import pandas as pd
from src.database import connect
from src.analysis import table
from src.history import EVIDENCE as PATH
from src.profile import files,read,digest,OUT
from src.pipeline import verify

def dax(name):
    return pd.read_csv(PATH/f'dax-{name}.csv',keep_default_na=False,na_values=[''])

def dataframe(cur):
    return pd.DataFrame(cur.fetchall(),columns=[c.name for c in cur.description])

def python_control():
    o=table('orders')
    o['cancel']=o.status.eq('canceled')
    o['delivered']=o.status.eq('delivered')
    o['severe']=o.delay.ge(5)
    o['holiday']=o.holidays.gt(0)
    o['late']=o.delay.gt(0)
    o['known']=o.gmv.where(o.delay.notna())
    frames=[]
    for cols in [[],['state'],['month'],['state','month']]:
        g=o.assign(**{c:'*' for c in ['state','month'] if c not in cols}).groupby(['state','month'])
        z=g.agg(orders=('order_id','size'),buyers=('buyer','nunique'),eligible=('delay','count'),
                late=('late','sum'),delivered=('delivered','sum'),cancel=('cancel','mean'),
                severe=('severe','sum'),holiday=('holiday','sum'),aov=('gmv','mean'))
        z[['gmv','exposure','known']]=g[['gmv','exposure','known']].sum(min_count=1)
        z['rate']=z.late/z.eligible.replace(0,np.nan)
        z['share']=z.exposure/z.known
        z['coverage']=z.eligible/z.delivered.replace(0,np.nan)
        frames.append(z)
    return pd.concat(frames).sort_index()

def forward_control(db):
    db.execute('create temporary table ranks(cut date,seller text,v int,w int) on commit drop')
    with db.cursor().copy('copy ranks from stdin') as cp:
        with (PATH/'frozen-ranks.csv').open() as f:
            for r in csv.DictReader(f):
                cp.write_row((r['cutoff'],r['seller_id'],r['volume_position'],r['weighted_position']))
    result=dataframe(db.execute("""
        select x.cut::text as start,k,count(*) orders,count(*) filter(where delay>0) incidents,
            sum(exposure)*100 cents,count(*) filter(where delay>0 and v<=k) volume_incidents,
            count(*) filter(where delay>0 and w<=k) weighted_incidents,
            sum(exposure) filter(where v<=k)*100 volume_cents,sum(exposure) filter(where w<=k)*100 weighted_cents
        from (select distinct cut from ranks) x cross join (values(10),(25),(50)) y(k)
        join core.fact_orders o on true left join ranks r on r.cut=x.cut and r.seller=o.seller_id
        where o.purchased>=x.cut and o.purchased<x.cut+interval '2 months'
        and o.delay is not null and o.seller_id is not null group by x.cut,k order by x.cut,k
    """))
    expected=pd.read_csv(PATH/'forward.csv')
    pd.testing.assert_frame_equal(result.astype(expected[result.columns].dtypes),expected[result.columns],check_exact=True)
    return len(result)

def audit():
    manifest=json.loads((OUT/'profiles.json').read_text())['files']
    assert all(digest(p)==manifest[n]['sha256'] for n,p in files().items())
    with connect() as db:
        checks=verify(db)
        sql=dataframe(db.execute(Path('sql/desktop_audit.sql').read_text())).set_index(['state','month']).sort_index().astype(float)
        history=forward_control(db)
        categories=db.execute("select count(distinct order_id),sum(gmv),sum(exposure) from reporting.category_orders where category in ('health_beauty','watches_gifts')").fetchone()
        conversion=db.execute('select avg(converted::int) from reporting.acquisition').fetchone()[0]
        growth=dataframe(db.execute('select month::text,growth from reporting.monthly order by month'))
    py=python_control()
    frames=[]
    for name in ['overall','months','states','cross']:
        d=dax(name)
        for c in ['state','month']:
            if c not in d:d[c]='*'
        frames.append(d[d.orders.notna()])
    bi=pd.concat(frames).set_index(['state','month']).sort_index()
    assert sql.index.equals(py.index) and sql.index.equals(bi.index)
    for c in sql:
        np.testing.assert_allclose(sql[c],py[c],atol=1e-7,rtol=0,equal_nan=True,err_msg=c)
        x=bi[c]
        if c in ['late','eligible','severe','holiday']:
            x=x.fillna(0)
        np.testing.assert_allclose(sql[c],x,atol=.000051 if c=='aov' else 1e-7,rtol=0,equal_nan=True,err_msg=c)
    np.testing.assert_allclose(growth.growth.astype(float),dax('months').sort_values('month').growth,atol=1e-8,equal_nan=True)
    np.testing.assert_allclose(dax('category').iloc[0],np.array(categories,dtype=float),atol=.001,rtol=0)
    extra=dax('other').iloc[0]
    assert abs(extra.conversion-float(conversion))<1e-12 and extra.ranked==len(table('queue'))
    assert abs(extra.queue_value-table('queue').exposure.sum())<.001
    assert dax('empty')[['aov','rate','coverage','cancel','share']].isna().all().all()
    summary=dict(sha_matches=len(manifest),sql_checks=sum(k.startswith('fail_') for k in checks),
                 groups=len(sql),metrics=list(sql),matched_values=sql.size,forward_groups=history,
                 category_union=int(categories[0]),empty_ratios='blank',national=sql.loc[('*','*')].to_dict())
    (PATH/'reconciliation.json').write_text(json.dumps(summary,indent=2))
    print(summary)

if __name__=='__main__':
    audit()
