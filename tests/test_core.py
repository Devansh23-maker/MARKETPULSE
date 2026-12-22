import zipfile
import pytest
import numpy as np
import pandas as pd
from src.analysis import build,table
from src.decisions import wilson,rank,reduction,eligible
from src.workbook import BOOK,SHEETS
from src.profile import OUT

def fixture(arrival='2018-02-01 23:15:00'):
    o=pd.DataFrame(dict(order_id=['A','B'],order_status=['delivered','canceled'],
        order_delivered_customer_date=[arrival,None],order_estimated_delivery_date=['2018-02-01']*2))
    i=pd.DataFrame(dict(order_id=['A']*3,price=['1.01','2.02','3.03'],freight_value=['1']*3,category=['a','a','b']))
    p=pd.DataFrame(dict(order_id=['A']*2,payment_value=['5','4.06']))
    r=pd.DataFrame(dict(order_id=['A']*2,review_score=['2','4']))
    return o,i,p,r

def test_no_fanout():
    o,i,p,r=fixture()
    assert len(i.merge(p).merge(r))==12
    a=build(o,i,p,r)
    assert len(a)==2 and a.order_id.is_unique
    assert [a[k][0] for k in ['price','payment_value','freight_value','review_score','delay']]==[606,906,300,3,0]
    assert pd.isna(a.gmv[1]) and pd.isna(a.delay[1])
    assert i.groupby('category').order_id.nunique().sum()==2

def test_invalid_date():
    with pytest.raises(ValueError):
        build(*fixture('2018-02-30'))

def test_late():
    assert build(*fixture('2018-02-02')).exposure[0]==606

@pytest.mark.parametrize('args,expected',[((0,.1,.05),0),((100,.1,.2),0),((100,.1,.05),5),((10,None,0),None)])
def test_target(args,expected):
    assert reduction(*args)==expected

@pytest.mark.parametrize('args',[(-1,0,0),(5,1.1,.1),(4,0,-1)])
def test_invalid(args):
    with pytest.raises(ValueError):
        reduction(*args)

def test_wilson():
    assert wilson(0,10)==pytest.approx((0,.2775328))
    assert wilson(10,10)==pytest.approx((.7224672,1))

def test_ties():
    s=pd.DataFrame({'gap':[1,1,2]},index=pd.Index(['b','a','c'],name='seller_id'))
    assert list(rank(s,{'gap':1}).priority)==pytest.approx([250/3,100/3,100/3])
    with pytest.raises(AssertionError):
        rank(s.assign(gap=None),{'gap':1})

def test_sparse():
    s=pd.DataFrame(dict(eligible=[29,30],coverage=[1,1],reviewed=[15,15],exposure=[0,1]))
    assert eligible(s,30).tolist()==[False,True]

@pytest.fixture(scope='module')
def real():
    if not (OUT/'orders.csv').exists():
        pytest.skip('Run python -m src.pipeline --all for private export integration tests')
    return table('orders')

def test_calendar(real):
    z=real.dropna(subset=['approved']).sample(300,random_state=2601)
    c=table('calendar')
    holidays=np.array(c.day[c.holiday],dtype='datetime64[D]')
    assert np.is_busday('2017-01-01',holidays=holidays)==False
    t=pd.to_datetime(z.approved).values.astype('datetime64[D]')+np.timedelta64(1,'D')
    u=pd.to_datetime(z.promised).values.astype('datetime64[D]')+np.timedelta64(1,'D')
    assert (np.busday_count(t,u,holidays=holidays)[t<=u]==z.working_days[t<=u]).all()

def test_missing_seller(real):
    assert real[real.sellers>1].seller_id.isna().all()
    assert real[real.units.isna()].seller_id.isna().all()

def test_totals(real):
    assert real.order_id.is_unique
    assert real.delay.count()==table('monthly').eligible.sum()
    assert table('categories').gmv.sum()==pytest.approx(real.gmv.sum(),abs=.001)
    assert table('categories').exposure.sum()==pytest.approx(real.exposure.sum(),abs=.001)
    assert table('reconciliation').differences.sum()==0

def test_leads(real):
    a=table('acquisition')
    assert a.mql_id.is_unique and a.won.isna().any()
    assert a.loc[a.mappings>1,'orders90'].isna().all()
    assert a.loc[a.won.str[:10]<a.contact,'converted'].isna().all()
    assert (a.orders90==0).any()

def test_followup(real):
    w=table('windows')
    assert w.loc[(w.n==180)&(w.first_buy>'2018-06-01'),'repeat_buy'].isna().all()
    assert w.repeat_after.isna().any()

def test_priority(real):
    q=table('queue')
    expected=100*(25*q.p_gap+25*q.p_exposure+15*q.p_late+15*q.p_severity+10*q.p_dissatisfied)/90
    np.testing.assert_allclose(q.priority,expected)
    assert q.priority.is_monotonic_decreasing and q.seller_id.is_unique
    assert not set(q.seller_id)&set(table('insufficient').seller_id)

def test_workbook():
    if not BOOK.exists():
        pytest.skip('Generate private Excel workbook first')
    with zipfile.ZipFile(BOOK) as f:
        assert f.testzip() is None
        for n in SHEETS:
            assert n in f.read('xl/workbook.xml').decode()
        for j in range(1,13):
            assert b't="e"' not in f.read(f'xl/worksheets/sheet{j}.xml')
