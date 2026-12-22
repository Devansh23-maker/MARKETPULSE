"""Locked holdout reporting. Never used by training."""
import json
import pandas as pd
import numpy as np
from sklearn.metrics import precision_recall_curve,average_precision_score
from src.predict import DIR,TEST,END,ASOF,eligible,metrics,prob,sigmoid_input,SEED,LOCK,digest,atomic

def evaluate(info,models,cal,d,x,out):
    idx=out.index
    ok=eligible(d,ASOF).loc[idx]
    joined=out.assign(outcome=d.loc[idx,'delay'].gt(0).astype(float).where(ok))
    joined.to_csv(DIR/'observed.csv',index=False)
    z=joined[ok].copy()
    y=z.outcome.astype(int)
    t=info['threshold']
    results={name:metrics(y,z[name],t if name=='risk' else .5) for name in [*models,'risk']}
    groups=[]
    for name,key in [('month',z.approved.dt.month),('new',z.new_seller),('region',z.region),('missing_seller',z.unattributed)]:
        for k,g in z.groupby(key):
            groups.append(dict(segment=name,level=str(k),**metrics(g.outcome,g.risk,t)))
    pd.DataFrame(groups).to_csv(DIR/'groups.csv',index=False)
    prec,rec,thr=precision_recall_curve(y,z.risk)
    pd.DataFrame(dict(precision=prec,recall=rec,threshold=np.r_[thr,np.nan])).to_csv(DIR/'pr.csv',index=False)
    bins=z.groupby(pd.qcut(z.risk,10,duplicates='drop'),observed=True).agg(n=('risk','size'),predicted=('risk','mean'),observed=('outcome','mean'))
    bins.to_csv(DIR/'calibration.csv')
    rng=np.random.default_rng(SEED)
    weeks=[g.index for _,g in z.groupby(z.approved.dt.to_period('W'))]
    samples=[]
    for _ in range(300):
        u=z.loc[np.concatenate([weeks[i] for i in rng.integers(0,len(weeks),len(weeks))])]
        a=average_precision_score(u.outcome,u.risk)
        samples.append([a,a-average_precision_score(u.outcome,u.history)])
    delta={}
    X=x.loc[z.index].copy()
    for c in X:
        v=X.copy()
        v[c]=rng.permutation(v[c])
        p=prob(models[info['winner']],v)
        if cal:p=cal.predict_proba(sigmoid_input(p))[:,1]
        delta[c]=results['risk']['ap']-average_precision_score(y,p)
    missed=d.loc[idx[~ok]]
    data=dict(test=results,lock=digest(LOCK),approvals=len(out),excluded=missed.status.value_counts().to_dict(),
        missing_value=int(out.value.isna().sum()),missing_seller=int(out.unattributed.sum()),
        known_channel=int(x.loc[idx,'since_close'].notna().sum()),positive_window=int(d.loc[idx,'promised'].gt(d.loc[idx,'approved']).sum()),
        week_intervals=np.quantile(samples,[.025,.975],axis=0).T.tolist(),importance=delta,
        ece=float(((bins.predicted-bins.observed).abs()*bins.n).sum()/len(z)))
    assert len(z)+sum(data['excluded'].values())==len(out)
    atomic(DIR/'evaluation.json',json.dumps(data,indent=2))
    print(results['risk'],data['excluded'],data['week_intervals'])
