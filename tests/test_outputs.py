from pathlib import Path
import json
import pytest
import pandas as pd
from src.profile import OUT,RUN

@pytest.fixture
def outputs():
    if not (OUT/'lineage.csv').exists():
        pytest.skip('Private warehouse run required')
    return OUT

def test_lineage(outputs):
    df=pd.read_csv(outputs/'lineage.csv')
    assert (df.input==df.retained+df.excluded+df.consolidated).all()
    checks=json.loads((outputs/'checks.json').read_text())
    assert all(v==0 for k,v in checks.items() if k.startswith('fail_'))
    assert checks['geo_retained']==df.retained.iloc[0]

def test_bi_files():
    root=Path('artifacts/powerbi')
    if not (root/'MARKETPULSE.pbip').exists():
        pytest.skip('Generate private project with python -m src.bi')
    model=json.loads((root/'MarketPulse.SemanticModel/model.bim').read_text())['model']
    defs={t['name']:{c['name'] for c in t['columns']+t.get('measures',[])} for t in model['tables']}
    for link in model['relationships']:
        assert link['crossFilteringBehavior']=='oneDirection'
        for side in ['from','to']:
            assert link[side+'Column'] in defs[link[side+'Table']]
    assert len(list(root.rglob('page.json')))==4
    assert model['defaultPowerBIDataSourceVersion']=='powerBI_V3'
    headings=set()
    assert len(list(root.rglob('visual.json')))==40
    for file in root.rglob('visual.json'):
        obj=json.loads(file.read_text())
        assert obj['position']['width']+obj['position']['x']<=1280
        if obj['visual']['visualType']=='textbox':
            page=file.parents[2]
            assert page not in headings
            headings.add(page)
            title=json.loads((page/'page.json').read_text())['displayName']
            paragraphs=obj['visual']['objects']['general'][0]['properties']['paragraphs']
            assert title in paragraphs[0]['textRuns'][0]['value'] and len(paragraphs)==2
            continue
        for role in obj['visual']['query']['queryState'].values():
            for projection in role['projections']:
                entity,field=projection['queryRef'].split('.')
                assert field in defs[entity]
    assert len(headings)==4

def test_raw_controls(outputs):
    data=json.loads((RUN/'raw-audit.json').read_text())
    assert all(data['matches'].values())
    assert data['groups']['All']['orders']==sum(pd.read_csv(outputs/'monthly.csv').orders)

def test_holm(outputs):
    s=pd.read_csv(outputs/'statistics.csv')
    assert len(s)==6 and (s.holm>=s.p).all() and (s.lower<=s.effect).all() and (s.upper>=s.effect).all()

def test_calendars(outputs):
    d=pd.read_csv(outputs/'calendar.csv')
    assert d.day.is_unique and len(d)==1096 and d.holiday.sum()==27
    assert not d.loc[d.day=='2018-02-13','holiday'].item()
    assert d.loc[d.day=='2018-03-30','holiday'].item()

def test_category_selection(outputs):
    fact=pd.read_csv(outputs/'category_orders.csv')
    assert not fact.duplicated(['order_id','category']).any()
    sel=fact[fact.category.isin(['health_beauty','watches_gifts'])]
    assert sel.order_id.nunique()<len(sel)
    assert sel.exposure.sum()==pytest.approx(94273.39+91298.05,abs=.001)
    assert fact.gmv.sum()==pytest.approx(13221498.11,abs=.001)

def test_cohort_zeros(outputs):
    c=pd.read_csv(outputs/'cohorts.csv')
    assert c.retention.between(0,1).all() and c.active.eq(0).any()
    assert c.loc[c.cohort==c.month,'retention'].eq(1).all()
    assert c.month.max()=='2018-08-01'
