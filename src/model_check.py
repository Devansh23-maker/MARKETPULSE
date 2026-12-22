"""Independent observations, timestamp controls and serialized-model replay."""
import json
import numpy as np
import pandas as pd
from src.predict import frozen,TEST,END,ASOF,DIR,LOCK,digest,build,prob,sigmoid_input,atomic,now
from src.profile import read,files

def check():
    lock,(models,cal)=frozen()
    report=json.loads((DIR/'evaluation.json').read_text())
    assert report['lock']==digest(LOCK)
    z=pd.read_csv(DIR/'observed.csv').set_index('order_id')
    assert z.index.is_unique
    raw=read(files()['orders']).set_index('order_id')
    a=pd.to_datetime(raw.order_approved_at)
    arrival=pd.to_datetime(raw.order_delivered_customer_date)
    promise=pd.to_datetime(raw.order_estimated_delivery_date)
    target=raw.index[(a>=TEST)&(a<END)]
    assert set(target)==set(z.index)
    valid=raw.order_status.eq('delivered')&(arrival>a)&(arrival<ASOF)&promise.notna()
    label=(arrival.dt.normalize()>promise).astype(float).where(valid).reindex(z.index)
    np.testing.assert_equal(label.to_numpy(),z.outcome.to_numpy())
    d,x=build(END)
    old,X=build(TEST)
    pd.testing.assert_frame_equal(X,x.iloc[:len(X)])
    idx=d.approved>=TEST
    assert list(d.loc[idx,'order_id'])==list(z.index)
    for name,m in models.items():
        np.testing.assert_allclose(prob(m,x[idx]),z[name],rtol=0,atol=1e-12)
    p=prob(models[lock['winner']],x[idx])
    if cal:p=cal.predict_proba(sigmoid_input(p))[:,1]
    np.testing.assert_allclose(p,z.risk,rtol=0,atol=1e-12)
    assert np.array_equal(p>=lock['threshold'],z.flag)
    scored=z.dropna(subset=['outcome'])
    grouped=scored.groupby('risk',sort=True).outcome.agg(['sum','size']).iloc[::-1]
    ap=(grouped['sum'].cumsum()/grouped['size'].cumsum()*grouped['sum']).sum()/label.sum()
    assert abs(ap-report['test']['risk']['ap'])<1e-10
    for i in d[idx].iloc[::97].index:
        row=d.loc[i]
        known=d[(d.seller_id==row.seller_id)&(d.arrived<row.approved)&(d.arrived>d.approved)&d.promised.notna()]
        for field,h in [('seller',known),('lane',known[known.state==row.state])]:
            hits=(h.arrived.dt.normalize()>h.promised).sum()
            assert x.loc[i,field+'_n']==len(h)
            assert x.loc[i,field+'_rate']==(hits+1)/(len(h)+15)
    evidence=dict(lock=digest(LOCK),orders=len(z),labels=int(label.count()),ap=float(ap),prior_rows=len(X),sampled_histories=len(d[idx].iloc[::97]),checked=now())
    atomic(DIR/'audit.json',json.dumps(evidence,indent=2))
    print(evidence)
if __name__=='__main__':check()
