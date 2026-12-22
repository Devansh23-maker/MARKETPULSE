import pandas as pd
from src.features import features,BLOCKS

def test_time_barrier():
    days=pd.date_range('2018-01-01',periods=4)
    d=pd.DataFrame(dict(approved=days,purchased=days,arrived=days+pd.Timedelta(days=1),promised=days,
        seller_id='s',state='RJ',price=10,value=10,freight=2,units=1))
    l=pd.DataFrame(dict(contact=days[:2],won=days[[0,3]],seller_id='s',origin='web'))
    c=pd.DataFrame(dict(day=days,holiday=[True,False,False,False]))
    x=features(d,l,c)
    assert list(x.seller_n)==[0,0,1,2] and x.channel.tolist()==['unknown','web','web','web']
    assert x.lane_rate.iloc[2]==2/16
    d.loc[3,'value']=9000
    d.loc[2:,'arrived']=pd.NaT
    d['status']='canceled'
    d['score']=1
    l.loc[1,'origin']='other'
    pd.testing.assert_frame_equal(x.iloc[:3],features(d,l,c).iloc[:3])
    assert set(sum(BLOCKS,[])).isdisjoint({'arrived','status','score','promised','delay','shipped','gmv','exposure'})

def test_ambiguous_prior():
    days=pd.date_range('2018-02-01',periods=3)
    d=pd.DataFrame(dict(approved=days,purchased=days,arrived=days,promised=days,
        seller_id='s',state='SP',value=15,freight=2,units=1))
    l=pd.DataFrame(dict(contact=days[:2],won=days[:2],seller_id='s',origin='web'))
    c=pd.DataFrame(dict(day=days,holiday=False))
    x=features(d,l,c)
    assert x.channel.tolist()==['unknown','web','unknown']
    assert x.seller_n.sum()==0
