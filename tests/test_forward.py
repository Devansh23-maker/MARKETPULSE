import pandas as pd
import numpy as np
import pytest
from src.history import snapshot, EVIDENCE
from src.analysis import population, table
from src.decisions import seller_metrics
from src.profile import OUT

def test_only_known_delivery_and_rating():
    cut=pd.Timestamp('2018-01-01')
    before=cut-pd.Timedelta(days=2)
    d=pd.DataFrame(dict(order_id=list('abcde'),purchased=[before,before,before,cut,cut-pd.DateOffset(months=7)],
                        arrived=[before,cut,cut+pd.Timedelta(days=1),cut,before],score=[5]*5))
    reviews=pd.DataFrame(dict(order_id=['a','a','a'],review_answer_timestamp=[before,cut,cut+pd.Timedelta(days=1)],review_score=[2,5,5]))
    first=snapshot(d,reviews,cut)
    assert first.order_id.tolist()==['a'] and first.score.tolist()==[2]
    reviews.loc[reviews.review_answer_timestamp>=cut,'review_score']=1
    pd.testing.assert_frame_equal(first,snapshot(d,reviews,cut))
    assert snapshot(d,reviews.iloc[1:],cut).score.isna().all()

def test_preserved_ranking_inputs():
    if not (OUT/'queue.csv').exists():
        pytest.skip('Requires private exports')
    old=table('queue').set_index('seller_id')
    new=seller_metrics(population(table('orders'))).loc[old.index]
    for c in new:
        np.testing.assert_allclose(new[c].astype(float),old[c],atol=1e-9,equal_nan=True)

def test_contiguous_evaluations():
    if not (EVIDENCE/'forward.csv').exists():
        pytest.skip('Run python -m src.history first')
    d=pd.read_csv(EVIDENCE/'forward.csv')
    assert len(d)==21
    for k,g in d.groupby('k'):
        assert len(g)==7 and g.start.tolist()[1:]==g.end_exclusive.tolist()[:-1]
        assert (g.candidates>=k).all() and g.overlap.between(0,k).all()
        for policy in ['weighted','volume']:
            for metric in ['incidents','cents']:
                assert (g[policy+'_'+metric]<=g[metric]).all()
