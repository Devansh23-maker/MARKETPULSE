"""Retrospective seller queue stress test. No training or prediction."""
import json
import pandas as pd
from src.analysis import table, population, amounts
from src.profile import Path, files, read, RUN
from src.decisions import seller_metrics, eligible, rank

EVIDENCE=RUN.parent/'resume'

def snapshot(d:pd.DataFrame, reviews:pd.DataFrame, cut:pd.Timestamp):
    start=cut-pd.DateOffset(months=6)
    known=d.loc[(d.purchased>=start)&(d.purchased<cut)&(d.arrived<cut)].copy()
    scores=reviews.loc[reviews.review_answer_timestamp<cut].groupby('order_id').review_score.mean()
    known['score']=known.order_id.map(scores)
    return known

def compare():
    d=population(table('orders'))
    for col in ['purchased','arrived']:
        d[col]=pd.to_datetime(d[col])
    d['cents']=amounts(d.value.astype(str)).where(d.delay.gt(0),0)
    assert d.cents.notna().all()
    reviews=read(files()['order_reviews'])
    reviews.review_answer_timestamp=pd.to_datetime(reviews.review_answer_timestamp)
    reviews.review_score=reviews.review_score.astype(int)
    weights=json.loads(Path('config/priority_weights.json').read_text())
    weights.pop('cancellation')
    results=[]
    lists=[]
    seen=set()
    for start in pd.date_range('2017-07-01','2018-07-01',freq='2MS'):
        stop=start+pd.DateOffset(months=2)
        ref=snapshot(d,reviews,start)
        s=seller_metrics(ref)
        q=rank(s.loc[eligible(s,30)],weights)
        v=q.sort_values(['late','seller_id'],ascending=[False,True])
        assert len(q)>=50
        future=d.loc[(d.purchased>=start)&(d.purchased<stop)]
        assert not seen.intersection(future.order_id)
        seen.update(future.order_id)
        logs=q[['priority','eligible','late','reviewed','gap','severity','dissatisfied','exposure']].copy()
        logs['weighted_position']=range(1,len(q)+1)
        logs['volume_position']=v.index.get_indexer(q.index)+1
        logs['cutoff']=start
        lists.append(logs.reset_index())
        for k in [10,25,50]:
            row=dict(start=start.date(),end_exclusive=stop.date(),k=k,candidates=len(q),orders=len(future),
                     incidents=int(future.delay.gt(0).sum()),cents=int(future.cents.sum()),
                     overlap=len(q.index[:k].intersection(v.index[:k])))
            for key,order in [('weighted',q),('volume',v)]:
                subset=future[future.seller_id.isin(order.index[:k])]
                row[key+'_active']=subset.seller_id.nunique()
                row[key+'_incidents']=int(subset.delay.gt(0).sum())
                row[key+'_cents']=int(subset.cents.sum())
            results.append(row)
    EVIDENCE.mkdir(exist_ok=True,parents=True)
    pd.concat(lists).to_csv(EVIDENCE/'frozen-ranks.csv',index=False)
    r=pd.DataFrame(results)
    r.to_csv(EVIDENCE/'forward.csv',index=False)
    print(r[r.k==25].to_string(index=False))
    for k,x in r.groupby('k'):
        for metric in ['incidents','cents']:
            a=x['volume_'+metric]
            b=x['weighted_'+metric]
            print(k,metric,'volume, weighted, wins, ties',a.sum()/x[metric].sum(),b.sum()/x[metric].sum(),(a>b).sum(),(a==b).sum())
    return r

if __name__=='__main__':
    compare()
