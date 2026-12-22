"""PBIR formatting and bindings. Each page is a 1280 by 720 canvas."""
def literal(x):
    if isinstance(x,bool):
        v=str(x).lower()
    elif isinstance(x,int):
        v=str(x)+'D'
    else:
        v="'"+x.replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':v}}}

def color(x):
    return {'solid':{'color':literal(x)}}

def props(**kv):
    return [{'properties':kv}]

def base(kind,title):
    obj={'title':props(show=literal(True),text=literal(title),fontSize=literal(12),
                       fontColor=color('#1B2544'),bold=literal(True)),
         'background':props(show=literal(True),color=color('#FFFFFF'),transparency=literal(0))}
    objects={}
    if kind=='slicer':
        objects={'data':props(mode=literal('Dropdown')),'header':props(show=literal(False))}
    if kind=='card':
        objects={'categoryLabels':props(show=literal(False)),
                 'labels':props(fontSize=literal(29),color=color('#472890'),labelDisplayUnits=literal(1))}
    if kind=='tableEx':
        objects={'columnHeaders':props(fontSize=literal(10),fontColor=color('#183968'),bold=literal(True)),
                 'values':props(fontSize=literal(10)),
                 'grid':props(rowPadding=literal(3))}
    if kind in ('lineChart','clusteredBarChart'):
        objects={'dataPoint':props(defaultColor=color('#057A87')),
                 'categoryAxis':props(showAxisTitle=literal(False)),
                 'valueAxis':props(showAxisTitle=literal(False))}
    return obj,objects

def drill(page,expr):
    page['pageBinding']=dict(name='investigateSeller',type='Drillthrough',acceptsFilterContext='None',
        parameters=[dict(name='sellerContext',boundFilter='sellerFilter',fieldExpr=expr)])
    page['filterConfig']={'filters':[dict(name='sellerFilter',field=expr,type='Categorical',howCreated='Drillthrough')]}

def heading(i,name,desc):
    def para(text,size,hexcode):
        return dict(textRuns=[dict(value=text,textStyle=dict(fontSize=f'{size}pt',color=hexcode,fontFamily='Segoe UI Semibold'))])
    return dict(visualType='textbox',objects={'general':props(paragraphs=[
        para(f'MARKETPULSE     /     0{i}     {name}',19,'#F4F7FF'),para(desc,11,'#6AE1DB')])},
        visualContainerObjects={'background':props(show=literal(False))})
