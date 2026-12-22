import pandas as pd
import pytest

def test_label_blind_slots():
    pytest.importorskip('sklearn',reason='Optional Phase 8 environment')
    from src.operations import allocate
    d=pd.DataFrame(dict(order_id=range(173),approved=pd.date_range('2018-07-01',periods=173,freq='h'),
        risk=.2,history=.1,value=range(173),outcome=0))
    for k in [1,5,10,20]:
        a=dict(allocate(d,k))
        b=dict(allocate(d.assign(outcome=1),k))
        assert len(a)==5
        for name,ix in a.items():
            assert ix.is_unique and len(ix)==173*k//100 and ix.equals(b[name])
            for n in range(24,173,24):assert (ix<n).sum()==n*k//100
