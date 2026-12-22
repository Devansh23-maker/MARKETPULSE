import json
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint
from src.analysis import population,table,save
from src.profile import Path

def reduction(n,current,target):
    if n is None or current is None or target is None:
        return None
    if not (n>=0 and 0<=current<=1 and 0<=target<=1):
        raise ValueError('Outside domain')
    return max(0,n*(current-target))

def wilson(k,n,confidence=.95):
    return proportion_confint(k,n,alpha=1-confidence,method='wilson')

def eligible(s,n):
    return (s.eligible>=n)&(s.coverage>=.5)&(s.reviewed>=10)&s.exposure.notna()

def rank(s,weights):
    x=s.copy()
    w=pd.Series(weights,dtype=float)
    assert (w>=0).all() and w.sum()>0 and not x[w.index].isna().any().any()
    parts=(x[w.index].rank(method='average')-.5)/len(x)
    x['priority']=100*parts.dot(w/w.sum())
    x['driver']=parts.mul(w).idxmax(axis=1)
    x['action']=x.driver.map(dict(gap='Compare matched lanes',late='Review dispatch volumes',
        exposure='Inspect high-value delays',severity='Trace longest journeys',dissatisfied='Review low scores'))
    return x.join(parts.add_prefix('p_')).sort_values(['priority','seller_id'],ascending=[False,True])

def seller_metrics(d):
    d=d.copy()
    d['late']=(d.delay>0).astype(int)
    d['quarter']=pd.to_datetime(d.month).dt.to_period('Q')
    keys=['quarter','state','category']
    def totals(keys):
        return d.groupby(keys).late.transform('sum'),d.groupby(keys).late.transform('size')
    a,b=totals(keys)
    c,e=totals(keys+['seller_id'])
    d['gap']=d.late-((a-c)/(b-e)).where(b-e>=5)
    d['bad']=(d.score<=2).where(d.score.notna())
    d['positive']=d.delay.where(d.delay>0)
    d['risk_value']=d.value.where(d.delay>0,0)
    g=d.groupby('seller_id')
    s=g.agg(eligible=('delay','size'),late=('late','sum'),rate=('late','mean'),gap=('gap','mean'),
        peers=('gap','count'),severity=('positive','mean'),exposure=('risk_value','sum'),
        reviewed=('bad','count'),dissatisfied=('bad','mean'))
    s.loc[s.late==0,'severity']=0
    s.loc[g.risk_value.count()<s.eligible,'exposure']=np.nan
    s['coverage']=s.peers/s.eligible
    s['lower'],s['upper']=wilson(s.late,s.eligible)
    s['width']=s.upper-s.lower
    for threshold in [3,5,7]:
        s[f'severe{threshold}']=d.delay.ge(threshold).groupby(d.seller_id).sum()
    return s

def decisions():
    o=table('orders')
    d=population(o)
    s=seller_metrics(d)
    base=o[o.month.between('2017-01-01','2018-08-01')]
    s['cancel_identified']=base.status.eq('canceled').groupby(base.seller_id).mean()
    weights=json.loads(Path('config/priority_weights.json').read_text())
    del weights['cancellation']
    q=rank(s[eligible(s,30)],weights)
    save(q.reset_index(),'queue')
    save(q.sort_values(['late','seller_id'],ascending=[False,True]).reset_index(),'volume_queue')
    save(s[~eligible(s,30)].reset_index(),'insufficient')
    save(q[list(weights)].corr(method='spearman').reset_index(),'correlation')
    tests={'volume':q.sort_values(['late','seller_id'],ascending=[False,True]),
           'equal':rank(q[s.columns],dict.fromkeys(weights,1)),
           'value':rank(q[s.columns],dict(weights,exposure=.5))}
    for t in [20,30,50,100]:
        tests[f'min {t}']=rank(s[eligible(s,t)],weights)
    for t in [3,5,7]:
        tests[f'severe {t}']=rank(q[s.columns].assign(severity=q[f'severe{t}']),weights)
    results=[]
    for name,v in tests.items():
        common=q.index.intersection(v.index)
        rho=pd.Series(q.index.get_indexer(common)).corr(pd.Series(v.index.get_indexer(common)),method='spearman')
        for k in [10,25,50,100]:
            top=v.head(k)
            results.append([name,k,len(v),len(top),rho,len(top.index.intersection(q.head(k).index))/k,
                top.exposure.sum()/s.exposure.sum(),top.late.sum()/s.late.sum()])
    save(pd.DataFrame(results,columns='scenario capacity pool selected rho overlap exposure_share incident_share'.split()),'sensitivity')
    pareto=[]
    for k in ['exposure','late']:
        curve=s[k].sort_values(ascending=False).cumsum()/s[k].sum()
        for t in [.5,.8,.9]:
            pareto.append([k,t,int((curve<t).sum()+1),len(s)])
    save(pd.DataFrame(pareto,columns=['metric','share','sellers','pool']),'pareto')
    for confidence in [.90,.95,.99]:
        l,h=wilson(q.late,q.eligible,confidence)
        print(confidence,len(q),(h-l).median())
    print(q[['eligible','late','rate','priority','exposure']].head())

if __name__=='__main__':
    decisions()
