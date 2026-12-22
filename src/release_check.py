"""Read-only repeat audit after predictive extension."""
import json,zipfile
import pandas as pd
import numpy as np
from src.fifth import frames,DIR,ROOT
from src.desktop_audit import audit,PATH
from src.model_check import check
from src.profile import digest,OUT
from src.predict import atomic,now

def equal(a,b):
    assert set(a)==set(b) and len(a)==len(b)
    for key in a:
        if a[key].dtype.kind not in 'fiu':
            assert a[key].fillna('').tolist()==b[key].fillna('').tolist(),key
        else:np.testing.assert_allclose(a[key],b[key],rtol=1e-10,atol=1e-9,equal_nan=True,err_msg=key)

def desktop():
    checks={}
    for name,d in frames().items():
        for target in [name,'scores'] if name=='Checkpoints' else [name]:
            data=pd.read_csv(DIR/f'desktop-{target}.csv')
            cols=list(d.columns)
            equal(d.sort_values(cols),data.sort_values(cols))
            checks[target]=len(d)
    for name in ['overall','months','states','cross','category','empty','other']:
        a=pd.read_csv(PATH/f'dax-{name}.csv')
        b=pd.read_csv(DIR/f'desktop-{name}.csv')
        keys=[k for k in ['state','month'] if k in a]
        if keys:a,b=a.sort_values(keys),b.sort_values(keys)
        equal(a,b)
        checks[name]=len(a)
    print(checks)
    return checks

def operations():
    r=pd.read_csv(DIR/'operations.csv')
    assert len(r)==120
    for _,g in r.groupby(['scope','capacity','method']):
        s=g.set_index('period')
        t=s.loc['total']
        assert t.slots==int(t.n*t.capacity//100)
        for key in ['late','unknown','captured','slots','n']:
            assert abs(t[key]-s.loc[['2018-07','2018-08'],key].sum())<1e-6
    z=pd.read_csv(DIR/'observed.csv')
    row=r.query("scope=='all' and capacity==5 and method=='risk' and period=='total'").iloc[0]
    g=z[z.order_id.isin(pd.read_csv(DIR/'shortlist.csv').order_id)]
    assert len(g)==row.slots and g.outcome.sum()==row.late
    assert abs(g.loc[g.outcome.eq(1),'value'].sum()-row.captured)<.001

if __name__=='__main__':
    counts=desktop()
    operations()
    check()
    audit()
    report=ROOT/'MARKETPULSE Predictive.pbix'
    with zipfile.ZipFile(report) as f:
        assert f.testzip() is None and f.getinfo('DataModel').file_size>0
        assert sum(k.endswith('/page.json') for k in f.namelist())==5
    data=dict(time=now(),desktop=counts,pbix=digest(report),files={str(p):digest(p) for p in [*DIR.glob('*.csv'),*OUT.glob('ml_*.csv')]})
    atomic(DIR/'release.json',json.dumps(data,indent=2))
    print('Repeat audit passed')
