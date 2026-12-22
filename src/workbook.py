from datetime import datetime
import json
import pandas as pd
import xlsxwriter
from src.analysis import table
from src.profile import Path

BOOK=Path('artifacts/excel/MARKETPULSE_Operations_Intelligence.xlsx')
SHEETS='Control|Executive|Reconciliation|Seller Lookup|Regions|Delivery|Acquisition|Pareto|Scenarios|Actions|Statistics|Dictionary'.split('|')

def generate():
    BOOK.parent.mkdir(exist_ok=True)
    wb=xlsxwriter.Workbook(BOOK,{'strings_to_formulas':False,'strings_to_urls':False,'use_future_functions':True})
    tabs={s:wb.add_worksheet(s) for s in SHEETS}
    def fmt(**attrs):
        return wb.add_format(dict(font_name='Calibri',font_size=10,font_color='#132442',valign='vcenter')|attrs)
    title=fmt(font_size=14,bold=True,bottom=1,bottom_color='#0891A1')
    note=fmt(italic=True,font_color='#385570')
    label=fmt(bold=True,bg_color='#E4F5F8')
    pct='0.00%'
    money='#,##0.00'
    def start(n,t,desc):
        w=tabs[n]
        w.hide_gridlines(2)
        w.set_column('A:A',2)
        w.set_column('B:B',34)
        w.set_column('C:F',21)
        w.set_default_row(19)
        w.set_row(1,28)
        w.write('B2',t,title)
        w.write('B3',desc,note)
        w.set_tab_color('#653FC6' if n in ('Actions','Scenarios','Control') else '#027C8B')
        w.set_landscape()
        w.fit_to_pages(1,0)
        return w
    def grid(n,t,desc,key,cols=None):
        w=start(n,t,desc)
        d=table(key)
        if cols:
            d=d[cols.split()]
        if key=='queue':
            d.insert(0,'rank',range(1,len(d)+1))
            ordered=d.sort_values(['late','seller_id'],ascending=[False,True])
            d['volume_rank']=pd.Series(range(1,len(d)+1),index=ordered.index)
        headers=[]
        for i,c in enumerate(d,1):
            code={'holm':'0.00E+00','p':'0.00E+00'}.get(c,pct if c in 'late_rate rate gap coverage lower upper dissatisfied share conversion activation mean_rate growth'.split() and key!='statistics' else '#,##0' if d[c].dtype.kind in 'iu' else '0.0000' if key=='statistics' else money)
            headers.append({'header':c,'format':fmt(num_format=code)})
            w.set_column(i,i,43 if c in ['seller_id','contrast'] else 32 if c=='action' else 22 if i==1 or c in ['stage','driver','origin'] else max(15,len(c)+5))
        w.add_table(4,1,4+len(d),len(d),{'name':'MP_'+key,'style':'Table Style Medium 2','columns':headers,
            'data':d.astype(object).where(d.notna(),None).values.tolist()})
        w.freeze_panes(5,3)
        return w
    w=grid('Executive','Purchase cohorts','All orders by month. Amounts in BRL. Growth uses January 2017 through August 2018.','monthly','month orders eligible late late_rate gmv exposure valued aov canceled unresolved complete growth')
    w.conditional_format('F6:F100',{'type':'data_bar','bar_color':'#79DDE3'})
    grid('Regions','Destination states','All purchases. Late rate uses eligible deliveries. Amounts in BRL.','regions')
    grid('Delivery','Elapsed days by stage','Missing and negative durations are excluded from time statistics.','stages')
    grid('Reconciliation','Order checks','Money totals are in centavos. Delay totals use signed days. Scores use mean stars per order.','reconciliation')
    grid('Acquisition','Lead cohorts by origin','90 days from contact for conversion and 90 from close for activation. GMV in BRL.','channels')
    grid('Statistics','Exploratory comparisons','95% intervals. Holm within six tests. A displayed zero p-value can reflect numerical underflow.','statistics')
    grid('Pareto','Seller concentration','January 2017 to August 2018. Minimum sellers reaching each share of attributable incidents or value.','pareto')
    w=grid('Actions','Investigation queue','Fixed January 2017 to August 2018 cohort. Exposure in BRL. Lower and upper show 95% Wilson limits.','queue','seller_id priority driver action eligible late rate exposure lower upper gap coverage reviewed dissatisfied severity')
    w.conditional_format('D6:D10000',{'type':'data_bar','bar_color':'#B6A6EC'})
    q=table('queue')
    m=table('monthly')
    w=start('Control','MARKETPULSE operations','Olist purchase history from September 2016 through October 2018. Edit yellow cells on Scenarios and Seller Lookup.')
    def line(w,r,k,v,code='General',edit=False,cache=None):
        w.write('B'+str(r),k,label)
        f=fmt(num_format=code,**({'bg_color':'#FFF0B8','font_color':'#1046A2'} if edit else {}))
        if cache is None:
            w.write('C'+str(r),v,f)
        else:
            w.write_formula('C'+str(r),v,f,cache)
    for i,(name,col) in enumerate([('Orders','orders'),('Eligible deliveries','eligible'),('Late deliveries','late'),('Delivered GMV (BRL)','gmv'),('Late product value (BRL)','exposure')],5):
        line(w,i,name,f'=SUM(MP_monthly[{col}])',money if i>7 else '#,##0',cache=m[col].sum())
    rate=m.late.sum()/m.eligible.sum()
    line(w,10,'Late rate','=IF(C6=0,"",C7/C6)',pct,cache=rate)
    line(w,11,'Generated locally',datetime.now().strftime('%Y-%m-%d %H:%M'))
    w.write('B13','At 25 sellers, sorting by incident volume covered more historical late value than the weighted score.')
    w.write('B14','Use Actions for peer comparisons. Check Reconciliation after rebuilding from source.')
    w.write('B15','The queue covers January 2017 to August 2018. Volume and exposure describe past orders.')
    for i,n in enumerate(SHEETS[1:],16):
        w.write_url(i,1,f"internal:'{n}'!B2",string=n)
    w=start('Scenarios','Hypothetical capacity and late rate','The target applies to all eligible deliveries. Capacity selects sellers in the fixed historical queue.')
    line(w,5,'Target late rate',.05,pct,True)
    line(w,6,'Seller capacity',25,'0',True)
    w.data_validation('C5',dict(validate='decimal',criteria='between',minimum=0,maximum=1))
    w.data_validation('C6',dict(validate='integer',criteria='between',minimum=0,maximum=len(q)))
    line(w,7,'Required reduction in orders','=IF(OR(COUNT(C5)=0,C5<0,C5>1,Control!C6=0),"",MAX(0,Control!C6*(Control!C10-C5)))',money,cache=max(0,m.late.sum()-m.eligible.sum()*.05))
    ordered=q.sort_values(['late','seller_id'],ascending=[False,True])
    line(w,8,'Late value by volume rank (BRL)','=IF(OR(COUNT(C6)=0,C6<0,C6>ROWS(MP_queue[volume_rank]),IFERROR(INT(C6)<>C6,TRUE)),"",SUMIFS(MP_queue[exposure],MP_queue[volume_rank],"<="&C6))',money,cache=ordered.head(25).exposure.sum())
    line(w,9,'Sellers with 50+ deliveries','=COUNTIFS(MP_queue[eligible],">=50")','0',cache=int(q.eligible.ge(50).sum()))
    line(w,10,'Median seller late rate','=PERCENTILE(MP_queue[rate],0.5)',pct,cache=q.rate.median())
    line(w,11,'Queue late rate','=SUMPRODUCT(MP_queue[rate],MP_queue[eligible])/SUM(MP_queue[eligible])',pct,cache=q.late.sum()/q.eligible.sum())
    w.set_column('B:B',44)
    w.write('B24','Highest late volume at selected capacity',label)
    w.write_row('B25',['Seller','Late orders','Late value (BRL)'],label)
    w.set_column('D:D',22,fmt(num_format=money))
    for offset,(_,seller) in enumerate(ordered.iterrows()):
        row=26+offset
        for col,field in zip('BCD',['seller_id','late','exposure']):
            formula=f'=IF(OR(COUNT($C$6)=0,$C$6<ROWS($A$26:A{row}),$C$6>ROWS(MP_queue[volume_rank]),IFERROR(INT($C$6)<>$C$6,TRUE)),"",INDEX(MP_queue[{field}],MATCH(ROWS($A$26:A{row}),MP_queue[volume_rank],0)))'
            w.write_formula(f'{col}{row}',formula,None,seller[field] if offset<25 else '')
    w=start('Seller Lookup','Seller investigation','Paste a ranked seller ID from Actions. Wilson limits describe sampling uncertainty.')
    w.set_column('C:C',46)
    line(w,5,'Seller ID',q.seller_id.iloc[0],edit=True)
    wb.define_name('SellerIDs','=MP_queue[seller_id]')
    w.data_validation('C5',dict(validate='list',source='=SellerIDs'))
    for r,c in enumerate(['rank','priority','action','eligible','late','rate','lower','upper','exposure'],6):
        line(w,r,'Exposure (BRL)' if c=='exposure' else c.capitalize(),f'=IFERROR(XLOOKUP($C$5,MP_queue[seller_id],MP_queue[{c}],"Outside queue"),IF(COUNTIF(MP_queue[seller_id],$C$5)=0,"Outside queue",INDEX(MP_queue[{c}],MATCH($C$5,MP_queue[seller_id],0))))',
            pct if c in ('rate','lower','upper') else money if c in ('priority','exposure') else 'General',cache=1 if c=='rank' else q[c].iloc[0])
    w=start('Dictionary','Metric definitions and sources','Timestamps use source-local calendar days. A blank means unavailable or undefined.')
    for r,(k,v) in enumerate([('GMV','Known delivered item prices in BRL. Freight and payments are separate.'),
        ('Eligible','Delivered with both arrival and promise dates.'),('Late','Arrival after promise day. Same-day delivery is on time.'),
        ('Exposure','Known product value on late orders. This does not measure loss.'),
        ('Gap','Mean difference from other sellers in the same quarter, category and destination state.'),
        ('Priority','Weighted midranks of peer gap, exposure, incidents, positive delay and low ratings.'),
        ('Complete','January 2017 through August 2018. Later purchases have sparse outcomes.'),
        ('Dissatisfied','Share of reviewed eligible orders with mean rating at most two stars.'),
        ('Attribution','Olist, CC BY-NC-SA 4.0. Federal calendars exclude optional observances.')],5):
        line(w,r,k,v)
    source=json.loads(Path('config/sources.json').read_text())
    for i,url in enumerate(source['datasets']+list(source['federal'].values()),15):
        w.write_url(i,1,url,string=['Olist ecommerce','Olist marketing','Brazil 2016','Brazil 2017','Brazil 2018'][i-15])
    wb.close()

if __name__=='__main__':
    generate()
