"""Produce a local PBIP with TMSL import model and PBIR report definitions."""
import json,uuid
from pathlib import Path
from src.layout import base, heading, drill
from src.analysis import table,save
from src.profile import OUT
ROOT=Path('artifacts/powerbi')
MODEL=ROOT/'MarketPulse.SemanticModel'
REPORT=ROOT/'MarketPulse.Report'
DEF=REPORT/'definition'
URL='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
def write(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,indent=2),encoding='utf-8')

def meta(k,v='2.0.0'):
    return {'$schema':URL+k+'/'+v+'/schema.json'}

def build(root=ROOT):
    MODEL=root/'MarketPulse.SemanticModel'
    REPORT=root/'MarketPulse.Report'
    DEF=REPORT/'definition'
    q=table('volume_queue').reset_index(drop=True)
    q['volume_rank']=q.index+1
    save(q,'bi_queue')
    o=table('orders')
    for k in ['month','state','seller_id']:
        save(o[[k]].dropna().drop_duplicates().sort_values(k),'dim_'+k)
    specs={'Orders':('orders','order_id buyer month state seller_id category status gmv delay exposure holidays score seller_state'),
           'CategoryOrders':('category_orders','order_id month state category gmv exposure delay'),
           'Queue':('bi_queue','seller_id volume_rank priority eligible late rate gap exposure lower upper action driver'),
           'Leads':('acquisition','mql_id origin converted orders90'),'Months':('dim_month','month'),
           'Regions':('dim_state','state'),'Sellers':('dim_seller_id','seller_id'),
           'Stages':('stages','stage median p90'),'Sensitivity':('sensitivity','scenario capacity exposure_share incident_share')}
    numeric='orders90 volume_rank gmv delay exposure holidays score priority eligible late rate gap lower upper median p90 exposure_share incident_share'.split()
    measures=dict(line.split(' = ',1) for line in Path('powerbi/dax/measures.dax').read_text().splitlines() if line)
    tables=[]
    for name,(source,names) in specs.items():
        cols=names.split()
        types={c:('decimal' if c in ['gmv','exposure'] else 'int64' if c in ['volume_rank','capacity','orders90','late','eligible'] else 'double' if c in numeric else 'string') for c in cols}
        pairs=', '.join('{"'+c+'", '+{'int64':'Int64.Type','string':'type text','double':'type number','decimal':'Currency.Type'}[kind]+'}' for c,kind in types.items())
        m=['let',f'  Raw = Csv.Document(File.Contents(ExportRoot & "\\{source}.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
           '  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),',
           '  Selected = Table.SelectColumns(Headers,'+json.dumps(cols).replace('[','{').replace(']','}')+'),',
           '  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),',
           '  Typed = Table.TransformColumnTypes(Clean,{'+pairs+'},"en-US")','in Typed']
        p=Path('powerbi/power_query')/(name+'.m')
        p.parent.mkdir(exist_ok=True)
        p.write_text('\n'.join(m)+'\n')
        t=dict(name=name,columns=[dict(name=c,dataType=v,sourceColumn=c,summarizeBy='none',**({'formatString':'0.00%'} if c.endswith('_share') else {'formatString':'#,0.00'} if c in ['median','p90','gmv','exposure'] else {})) for c,v in types.items()],
            partitions=[dict(name=name,mode='import',source=dict(type='m',expression=m))])
        if name=='Orders':
            t['measures']=[dict(name=k,expression=v,**({} if k in ['Selected period','Selection label'] else {'formatString':'0.00%' if k in ['Activity 90d','Fixed rate','Coverage','Growth','Cancellation','Late rate','Exposure share','Conversion','Peer gap','Lower bound','Upper bound'] else '#,0.00' if k in ['Category exposure','Category GMV','AOV','Delivered GMV','Late product value','Queue exposure','Mean review','Priority','P90 days late'] else '#,0'})) for k,v in measures.items()]
        tables.append(t)
    links=[dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL,f'{f}/{t}')),fromTable=f,fromColumn=c,toTable=t,toColumn=c,crossFilteringBehavior='oneDirection') for f,t,c in [('Orders','Months','month'),('Orders','Regions','state'),('Orders','Sellers','seller_id'),('Queue','Sellers','seller_id')]]
    for t,c in [('Months','month'),('Regions','state')]:
        links.append(dict(name=str(uuid.uuid5(uuid.NAMESPACE_URL,'CategoryOrders/'+t)),fromTable='CategoryOrders',fromColumn=c,toTable=t,toColumn=c,crossFilteringBehavior='oneDirection'))
    write(MODEL/'model.bim',dict(name='MarketPulse',compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=links,
        expressions=[dict(name='ExportRoot',kind='m',expression='"'+str(OUT.resolve())+'" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]')])))
    write(MODEL/'definition.pbism',{'version':'1.0','settings':{}})
    write(root/'MARKETPULSE.pbip',{'version':'1.0','artifacts':[{'report':{'path':REPORT.name}}],'settings':{'enableAutoRecovery':True}})
    write(REPORT/'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../'+MODEL.name}}})
    write(DEF/'version.json',meta('versionMetadata','1.0.0')|{'version':'2.0.0'})
    write(DEF/'report.json',meta('report')|dict(themeCollection={'baseTheme':dict(name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources')}))
    pages=[
    ('Executive',['Delivered GMV','AOV','Orders','Customers'],['Months.month','Orders','Delivered GMV','Late rate','Cancellation','Coverage','Growth'],['Leads.origin','Conversion','Activity 90d']),
    ('Delivery',['Eligible','Late rate','P90 days late','Severe'],['Orders.seller_state','Regions.state','Eligible','Late rate','Holiday orders','Mean review'],['Stages.stage','Stages.median','Stages.p90']),
    ('Sellers',['Ranked sellers','Queue exposure','Late','Late product value'],['Sellers.seller_id','Eligible','Late rate','Fixed rate','Peer gap','Lower bound','Upper bound'],['CategoryOrders.category','Category orders','Category exposure']),
    ('Action Centre',['Queue exposure','Ranked sellers','Late product value','Exposure share'],['Volume rank','Queue.seller_id','Queue incidents','Priority','Queue.action','Queue.exposure'],['Sensitivity.scenario','Sensitivity.capacity','Sensitivity.exposure_share','Sensitivity.incident_share'])]
    pageids=[]
    for i,(name,cards,left,right) in enumerate(pages,1):
        pid=f'{i:020x}'
        pageids.append(pid)
        folder=DEF/'pages'/pid
        def literal(v):
            return dict(expr=dict(Literal=dict(Value="'"+v+"'")))
        def color(v):
            return dict(solid=dict(color=literal(v)))
        page=meta('page')|dict(name=pid,displayName=name,displayOption='FitToPage',width=1280,height=720,
              objects={'background':[{'properties':{'color':color('#0B1220'),'transparency':{'expr':{'Literal':{'Value':'0D'}}}}}]})
        def projection(s):
            t,c=s.split('.') if '.' in s else ('Orders',s)
            assert c in (measures if '.' not in s else specs[t][1].split())
            return dict(field={('Column' if '.' in s else 'Measure'):dict(Expression={'SourceRef':{'Entity':t}},Property=c)},queryRef=t+'.'+c,nativeQueryRef=c)
        if i==4:
            drill(page,projection('Sellers.seller_id')['field'])
        write(folder/'page.json',page)
        vid=f'{100*i+10:020x}'
        desc=['Purchase cohorts   /   BRL   /   Edge months have limited coverage',
              'Delivered orders   /   Positive delay in days   /   Federal calendar',
              'Current selection and fixed peers   /   Right-click seller for details',
              'Jan 2017 to Aug 2018 queue   /   Slicers affect order KPIs only'][i-1]
        write(folder/'visuals'/vid/'visual.json',meta('visualContainer','2.1.0')|dict(name=vid,
             position=dict(x=20,y=17,width=620,height=80,z=10,tabOrder=0),visual=heading(i,name,desc)))
        def visual(j,kind,x,y,w,h,fields,title):
            vid=f'{100*i+j:020x}'
            role='Values' if kind in ('card','tableEx','slicer') else 'Y'
            vis=dict(visualType=kind,query={'queryState':{role:{'projections':[projection(a) for a in fields]}}},
              visualContainerObjects={'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':literal(title)}}]})
            if kind in ('lineChart','clusteredBarChart'):
                vis['query']['queryState']={role:{'projections':[projection(field)]} for role,field in zip(['Category','Y'],fields)}
            vis['visualContainerObjects'],vis['objects']=base(kind,title)
            sort=None
            if kind=='lineChart':sort=(fields[0],'Ascending')
            if kind=='clusteredBarChart':sort=(fields[1],'Descending')
            if j==7:sort=[('Months.month','Ascending'),('Eligible','Descending'),('Eligible','Descending'),('Volume rank','Ascending')][i-1]
            if j==8:sort=[('Conversion','Descending'),('Stages.p90','Descending'),('Category exposure','Descending'),('Sensitivity.capacity','Ascending')][i-1]
            if sort:
                vis['query']['sortDefinition']={'sort':[dict(field=projection(sort[0])['field'],direction=sort[1])]}
            write(folder/'visuals'/vid/'visual.json',meta('visualContainer','2.1.0')|dict(name=vid,position=dict(x=x,y=y,width=w,height=h,z=j,tabOrder=j),visual=vis))
        visual(1,'slicer',650,15,295,80,['Months.month'],'Purchase month')
        visual(2,'slicer',965,15,295,80,['Regions.state'],'Destination state')
        for j,c in enumerate(cards):
            visual(j+3,'card',20+j*315,110,295,112,[c],c+(' (BRL)' if c in ['AOV','Delivered GMV','Late product value','Queue exposure'] else ''))
        visual(7,'tableEx',20,238,760,462,left,['Monthly results','Seller and customer states, all approved windows','Seller performance and fixed 95% Wilson intervals','Ranked by late orders, fixed cohort'][i-1])
        visual(8,'tableEx',796,238,464,224,right,['90-day conversion, all leads','All stages in days, full history','Late item value (BRL) and distinct orders','Historical sensitivity, fixed cohort'][i-1])
        visual(9,'lineChart' if i<3 else 'clusteredBarChart',796,476,464,224,
               [['Months.month','Delivered GMV'],['Months.month','Late rate'],['CategoryOrders.category','Category exposure'],['Queue.driver','Queue exposure']][i-1],
               ['Delivered GMV by purchase month','Late rate by month, including sparse periods','Late item value by category','Fixed exposure by leading driver'][i-1])
    write(DEF/'pages'/'pages.json',meta('pagesMetadata','1.0.0')|dict(pageOrder=pageids,activePageName=pageids[0]))

if __name__=='__main__':
    build()
