from decimal import Decimal
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from src.profile import OUT,files,read

def table(name):
    return pd.read_csv(OUT/f'{name}.csv',keep_default_na=False,na_values=[''])

def save(frame,name):
    frame.to_csv(OUT/f'{name}.csv',index=False)

def amounts(s):
    return s.map(lambda v:int(Decimal(v)*100) if pd.notna(v) else pd.NA).astype('Int64')

def build(o,i,p,r):
    for k in ['price','freight_value']:
        i[k]=amounts(i[k])
    p['payment_value']=amounts(p.payment_value)
    r['review_score']=r.review_score.astype(int)
    for frame in [i.groupby('order_id')[['price','freight_value']].sum(min_count=1),
                  p.groupby('order_id').payment_value.sum(min_count=1),r.groupby('order_id').review_score.mean()]:
        o=o.join(frame,on='order_id',validate='1:1')
    delivered=o.order_status.eq('delivered')
    actual=pd.to_datetime(o.order_delivered_customer_date,errors='raise').dt.normalize()
    promised=pd.to_datetime(o.order_estimated_delivery_date,errors='raise').dt.normalize()
    o['delay']=(actual-promised).dt.days.where(delivered)
    o['gmv']=o.price.where(delivered)
    o['exposure']=o.gmv.where(o.delay>0)
    return o

def reconcile():
    f=files()
    a=build(*(read(f[k]) for k in ['orders','order_items','order_payments','order_reviews'])).set_index('order_id').sort_index()
    b=read(OUT/'orders.csv').set_index('order_id').sort_index()
    pd.testing.assert_index_equal(a.index,b.index)
    rows=[]
    for x,y in zip(['price','freight_value','payment_value','gmv','exposure','delay','review_score'],
                   ['value','freight','paid','gmv','exposure','delay','score']):
        c=amounts(b[y]) if y not in ('delay','score') else pd.to_numeric(b[y])
        if y=='score':
            np.testing.assert_allclose(a[x],c,equal_nan=True)
        else:
            pd.testing.assert_series_equal(a[x],c,check_names=False,check_dtype=False,check_exact=True)
        rows.append([y,len(c),c.count(),a[x].sum(),c.sum(),0])
    save(pd.DataFrame(rows,columns=['metric','rows','known','source','sql','differences']),'reconciliation')
    o=table('orders')
    save(o[['grams','volume','installments','units','km','freight','value','delay']].describe(percentiles=[.5,.75,.9,.95,.99]).T.rename_axis('measure').reset_index(),'distribution')
    save(o.dropna(subset=['seller_state','delay']).groupby(['seller_state','state']).agg(orders=('delay','size'),late=('delay',lambda x:(x>0).sum()),km=('km','median'),exposure=('exposure',lambda x:x.sum(min_count=1))).reset_index(),'corridors')
    leads=table('acquisition')
    for k in ['converted','matched']:
        leads[k]=leads[k].map({'t':1,'f':0})
    leads['cohort']=leads.contact.str[:7]
    leads['activation']=leads.orders90.gt(0).where(leads.orders90.notna())
    save(leads.groupby(['cohort','origin'],dropna=False).agg(leads=('mql_id','size'),deals=('won','count'),mature=('converted','count'),conversion=('converted','mean'),matched=('matched','sum'),observed=('orders90','count'),activation=('activation','mean'),gmv=('gmv90',lambda x:x.sum(min_count=1)),mean_rate=('late90','mean')).reset_index(),'channels')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    m=table('monthly').query("complete=='t'")
    fig,ax=plt.subplots(2,1,figsize=(11,6),sharex=True,layout='constrained')
    for axis,y,label,color in zip(ax,[m.late_rate*100,m.exposure/1000],['Late deliveries (%)','Late product value (BRL thousands)'],['#563BA5','#087A88']):
        axis.bar(m.month.str[:7],y,color=color)
        axis.set_title(label,loc='left')
        axis.spines[['top','right']].set_visible(False)
    ax[1].tick_params(axis='x',rotation=50)
    fig.suptitle('Delivery outcomes by purchase month  |  Olist')
    fig.savefig(OUT/'trend.png',dpi=150)
    plt.close(fig)

def population(o):
    return o[o.month.between('2017-01-01','2018-08-01') & o.seller_id.notna() & o.delay.notna()].copy()

def inference():
    o=table('orders')
    d=population(o).sort_values('order_id')
    late=d.delay.gt(0)
    out=[]
    def compare(name,y,flag):
        a,b=[y[m].dropna().astype(float) for m in (flag,~flag)]
        res=stats.ttest_ind(a,b,equal_var=False)
        lo,hi=res.confidence_interval()
        out.append([name,len(a),len(b),a.mean(),b.mean(),a.mean()-b.mean(),lo,hi,res.pvalue])
    compare('Review stars',d.score,late)
    compare('Interstate',late,d.state!=d.seller_state)
    compare('Largest category '+d.category.mode()[0],late,d.category==d.category.mode()[0])
    compare('Holiday',late.where(d.holidays.notna()),d.holidays>0)
    w=table('windows').query('n==90').dropna(subset=['repeat_after'])
    first=o[o.status=='delivered'].sort_values(['purchased','order_id']).drop_duplicates('buyer')
    x=population(first).merge(w,on='buyer',validate='1:1')
    compare('Repeat after delivery',x.repeat_after.eq('t'),x.delay>0)
    z=d[['km','freight']].dropna()
    rho,p=stats.spearmanr(z.km,z.freight)
    rng=np.random.default_rng(2601)
    a=z.to_numpy()
    lo,hi=np.quantile([stats.spearmanr(a[rng.integers(len(a),size=len(a))]).statistic for _ in range(399)],[.025,.975])
    out.append(['Distance rho',len(z),None,None,None,rho,lo,hi,p])
    results=pd.DataFrame(out,columns='contrast group_a group_b mean_a mean_b effect lower upper p'.split())
    results['holm']=multipletests(results.p,method='holm')[1]
    save(results,'statistics')
    save(d.groupby(late).agg(total=('order_id','size'),reviewed=('score','count'),mean=('score','mean'),latest=('latest','mean')).reset_index(),'review_sensitivity')
    print(results.to_string(index=False))

if __name__=='__main__':
    reconcile()
    inference()
