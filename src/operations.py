"""Day-end allocation with carried fractional capacity. No outcome-dependent operational sort."""
import json
import numpy as np
import pandas as pd
from src.predict import DIR,SEED,LOCK,digest,frozen,mark

def allocate(frame,capacity):
    d=frame[['order_id','approved','value','risk','history']].sort_values(['approved','order_id']).copy()
    d['batch']=pd.to_datetime(d.approved).dt.normalize()
    d['proxy']=d.risk*d.value
    d['random']=np.random.default_rng(SEED).random(len(d))
    totals=d.groupby('batch').size().cumsum()*capacity//100
    slots=totals-totals.shift(fill_value=0)
    for name in ['random','value','history','risk','proxy']:
        ordered=d.sort_values(['batch',name,'order_id'],ascending=[True,False,True])
        ranks=ordered.groupby('batch').cumcount()+1
        chosen=ordered.loc[ranks<=ordered.batch.map(slots)]
        assert len(chosen)==len(d)*capacity//100
        yield name,chosen.index

def main():
    frozen()
    assert json.loads((DIR/'audit.json').read_text())['lock']==digest(LOCK)
    approved=pd.read_csv(DIR/'scores.csv')
    observed=pd.read_csv(DIR/'observed.csv')
    assert approved.order_id.equals(observed.order_id)
    rows=[]
    for scope,x in [('all',approved),('delivered',observed.dropna(subset=['outcome']))]:
        for k in [1,5,10,20]:
            for method,ix in allocate(x,k):
                if scope=='all' and k==5 and method=='risk':
                    approved.loc[ix].to_csv(DIR/'shortlist.csv',index=False)
                for period in ['total','2018-07','2018-08']:
                    pool=observed.loc[x.index]
                    if period!='total':pool=pool[pool.approved.str.startswith(period)]
                    g=pool.loc[pool.index.intersection(ix)]
                    hits=int(g.outcome.sum())
                    precision=hits/len(g)
                    value=g.loc[g.outcome.eq(1),'value'].sum()
                    rows.append(dict(scope=scope,period=period,capacity=k,method=method,n=len(pool),slots=len(g),
                        unknown=int(g.outcome.isna().sum()),late=hits,confirmed_yield=precision,
                        precision=hits/max(1,g.outcome.count()),recall=hits/pool.outcome.sum(),
                        lift=precision/(pool.outcome.sum()/len(pool)),captured=round(value,2),
                        share=value/pool.loc[pool.outcome.eq(1),'value'].sum()))
    r=pd.DataFrame(rows)
    assert r.groupby(['scope','period','capacity']).slots.nunique().eq(1).all()
    r.to_csv(DIR/'operations.csv',index=False)
    print(r.query("period=='total' and capacity==5").to_string(index=False))
    mark(9,'Historical action comparison','IN_PROGRESS',r'.\.venv\Scripts\python.exe -m src.fifth','120 matched comparisons. Fifth page pending.')

if __name__=='__main__':main()
