"""Extend the accepted native project in a separate local folder."""
from pathlib import Path
import shutil,json
import pandas as pd
from src.bi import write,meta
from src.layout import heading,base
from src.profile import OUT,digest

DIR=Path('artifacts/models')
ROOT=Path('artifacts/predictive')

def frames():
    r=json.loads((DIR/'evaluation.json').read_text())
    assert r['lock']==digest(DIR/'lock.json')==json.loads((DIR/'audit.json').read_text())['lock']
    a=r['test']
    stats=pd.DataFrame([dict(Labelled=a['risk']['n'],Prevalence=a['risk']['prevalence'],ModelAP=a['risk']['ap'],HistoryAP=a['history']['ap'])])
    cases=pd.read_csv(DIR/'shortlist.csv').sort_values(['risk','order_id'],ascending=[False,True]).reset_index(drop=True)
    cases=pd.DataFrame(dict(Rank=cases.index+1,Case=cases.order_id.str[:8],State=cases.region,Risk=cases.risk,BRL=cases.value))
    assert cases.Case.is_unique
    cal=pd.read_csv(DIR/'calibration.csv')
    cal=pd.DataFrame(dict(Band=cal.index+1,Orders=cal.n,Forecast=cal.predicted,Actual=cal.observed))
    g=pd.read_csv(DIR/'groups.csv').query("segment=='month'")
    drift=pd.DataFrame(dict(Month=['07 July','08 August'],Orders=g.n,Forecast=g.mean_score,Actual=g.prevalence))
    pr=pd.read_csv(DIR/'pr.csv')
    pr=pr[pr.threshold.notna()].copy()
    pr['bin']=(pr.recall*20).round()
    curve=pr.groupby('bin').first()[['recall','precision']].rename(columns=str.title)
    ops=pd.read_csv(DIR/'operations.csv').query("scope=='all' and period=='total' and capacity==5")
    review=pd.DataFrame(dict(Strategy=ops.method,Late=ops.late,Lift=ops.lift,BRL=ops.captured))
    return dict(Checkpoints=stats,Calibration=cal,Drift=drift,Curve=curve,Cases=cases,Comparison=review)

def build():
    if ROOT.exists():raise FileExistsError('Preserve existing predictive workspace')
    src=Path('artifacts/accepted')
    shutil.copytree(src,ROOT,ignore=shutil.ignore_patterns('*.pbix','*.lock'))
    (ROOT/'MARKETPULSE.pbip').rename(ROOT/'MARKETPULSE Predictive.pbip')
    model=ROOT/'MarketPulse.SemanticModel/model.bim'
    obj=json.loads(model.read_text(encoding='utf-8-sig'))
    tables=frames()
    for ann in obj['model']['annotations']:
        if ann['name']=='PBI_QueryOrder':ann['value']=json.dumps(json.loads(ann['value'])+list(tables))
    for name,df in tables.items():
        df.to_csv(OUT/f'ml_{name}.csv',index=False)
        cols=[]
        pairs=[]
        for c in df:
            kind='string' if c in ['Case','State','Strategy','Month'] else 'int64' if c in ['Labelled','Rank','Orders','Band','Late'] else 'double'
            fmt='#,0' if kind=='int64' else '#,0.00' if c in ['BRL','Lift'] else '0.00%'
            cols.append(dict(name=c,dataType=kind,sourceColumn=c,summarizeBy='none',**({} if kind=='string' else {'formatString':fmt})))
            pairs.append('{"'+c+'",'+dict(string='type text',int64='Int64.Type',double='type number')[kind]+'}')
        m=['let',f' Raw = Csv.Document(File.Contents(ExportRoot & "\\ml_{name}.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),',
            ' Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),',
            ' Typed = Table.TransformColumnTypes(Headers,{'+','.join(pairs)+'},"en-US")','in Typed']
        t=dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=m))])
        if name=='Checkpoints':
            t['measures']=[dict(name='Test '+c,expression='MAX(Checkpoints['+c+'])',formatString='#,0' if c=='Labelled' else '0.00%') for c in df]
        obj['model']['tables'].append(t)
    write(model,obj)
    pages=ROOT/'MarketPulse.Report/definition/pages'
    p=pages/'pages.json'
    index=json.loads(p.read_text())
    pid=f'{5:020x}'
    index['pageOrder'].append(pid)
    index['activePageName']=pid
    write(p,index)
    page=json.loads((pages/index['pageOrder'][0]/'page.json').read_text())
    page.update(name=pid,displayName='Predictive review')
    write(pages/pid/'page.json',page)
    def add(j,x,y,w,h,vis):
        vid=f'{500+j:020x}'
        write(pages/pid/'visuals'/vid/'visual.json',meta('visualContainer','2.1.0')|dict(name=vid,position=dict(x=x,y=y,width=w,height=h,z=j+1,tabOrder=j),visual=vis))
    add(0,20,10,1240,88,heading(5,'Predictive review   /   Hold deployment','July and August 2018   /   Historical replay   /   Conditional on eligible delivery   /   Seller history leads on average precision'))
    def visual(j,name,title,x,y,w,h,card=None):
        kind='card' if card else 'tableEx'
        container,objects=base(kind,title)
        fields=['Test '+card] if card else list(tables[name])
        projections=[dict(field={('Measure' if card else 'Column'):dict(Expression={'SourceRef':{'Entity':name}},Property=c)},queryRef=name+'.'+c,nativeQueryRef=c) for c in fields]
        q={'queryState':{'Values':{'projections':projections}}}
        if not card:
            q['sortDefinition']={'sort':[dict(field=projections[1 if name=='Comparison' else 0]['field'],direction='Descending' if name=='Comparison' else 'Ascending')]}
        add(j,x,y,w,h,dict(visualType=kind,query=q,visualContainerObjects=container,objects=objects))
    for i,(c,title) in enumerate(zip(tables['Checkpoints'],['Labelled orders','Observed late rate','Model average precision','History average precision'])):
        visual(i+1,'Checkpoints',title,20+315*i,100,295,104,c)
    visual(5,'Cases','5% daily queue by model risk | all approvals',20,220,455,480)
    visual(6,'Calibration','Calibration by score decile',490,220,425,310)
    visual(7,'Drift','Monthly drift',490,545,425,155)
    visual(8,'Curve','Precision and recall samples',930,220,330,250)
    visual(9,'Comparison','5% capacity | confirmed late value',930,485,330,215)
    print({k:len(v) for k,v in tables.items()})

if __name__=='__main__':build()
