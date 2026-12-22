from src.analysis import table
from src.profile import Path,OUT
import json,pandas as pd

def render():
    d=table('orders')
    d['late']=d.delay.gt(0)
    d['severe']=d.delay.ge(5)
    d['cancel']=d.status.eq('canceled')
    d['delivered']=d.status.eq('delivered')
    d['on_time']=d.score.where(d.delay.le(0))
    d['low']=d.score.where(d.late)
    d['holiday']=d.holidays.gt(0)&d.delay.notna()
    d['eligible_value']=d.gmv.where(d.delay.notna())
    d['days']=d.delay.clip(lower=0)
    d['month']=d.month.str[:7]
    grouped=d.groupby(['month','state']).agg(orders=('status','size'),eligible=('delay','count'),
        late=('late','sum'),severe=('severe','sum'),gmv=('gmv','sum'),valued=('gmv','count'),
        cancel=('cancel','sum'),delivered=('delivered','sum'),exposure=('exposure','sum'),
        evaluated=('eligible_value','sum'),positive=('days','sum'),on_time=('on_time','sum'),
        reviewed=('on_time','count'),low=('low','sum'),rated=('low','count'),holiday=('holiday','sum')).reset_index()
    payload={'groups':grouped}
    for key in ('queue','pareto','stages','sensitivity','categories'):
        payload[key]=table(key)
    j=json.dumps({k:json.loads(v.to_json(orient='records')) for k,v in payload.items()},ensure_ascii=True)
    template=Path('powerbi/preview.html').read_text(encoding='utf-8')
    target=Path('artifacts/powerbi/Operations.html')
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(template.replace('__PAYLOAD__',j.replace('<',r'\u003c')),encoding='utf-8')

if __name__=='__main__':
    render()
