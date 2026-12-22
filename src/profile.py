from pathlib import Path
import json, hashlib, re
import pandas as pd

RAW=Path('data/raw')
OUT=Path('artifacts/exports')
RUN=Path('artifacts/runs/build')
KEYS=dict(orders='order_id',order_items='order_id order_item_id',order_payments='order_id payment_sequential',
          order_reviews='review_id order_id',products='product_id',sellers='seller_id',customers='customer_id',
          geolocation='geolocation_zip_code_prefix',marketing_qualified_leads='mql_id',closed_deals='mql_id',
          translation='product_category_name',calendar='day')
def files():
    cfg=json.loads(Path('config/sources.json').read_text())
    OUT.mkdir(exist_ok=True,parents=True)
    cal=OUT/'calendar.csv'
    days=pd.date_range('2016-01-01','2018-12-31')
    pd.DataFrame(dict(day=days,jurisdiction='BR',holiday=days.strftime('%m-%d').isin(cfg['national']) |
                      days.strftime('%Y-%m-%d').isin(cfg['passion']))).to_csv(cal,index=False)
    return {k:cal if k=='calendar' else RAW/('product_category_name_translation.csv' if k=='translation'
              else f'olist_{k}_dataset.csv') for k in KEYS}

def digest(p:Path)->str:
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):
    return pd.read_csv(p,dtype='str',keep_default_na=False,na_values=[''])

def profile():
    results={}
    cols=[]
    for name,p in files().items():
        df=read(p)
        row=results[name]=dict(path=str(p),sha256=digest(p),bytes=p.stat().st_size,rows=len(df),
            columns=len(df.columns),duplicates=int(df.duplicated().sum()),key=KEYS[name],
            collisions=int(df.duplicated(KEYS[name].split()).sum()),
            patterns={'|'.join(df.columns[list(mask)]):int(n) for mask,n in df.isna().value_counts().items()})
        for k,s in df.items():
            kind='text'
            invalid=0
            bounds=[]
            if re.search('date|timestamp|_at$|^day$',k):
                z=pd.to_datetime(s,errors='coerce')
                kind='date'
                invalid=int((z.isna()&s.notna()).sum())
                bounds=[str(z.min()),str(z.max())]
            elif 'zip_code' in k:
                invalid=int((~s.dropna().str.fullmatch('[0-9]{1,5}')).sum())
            elif k in ['price','freight_value','payment_value','review_score','geolocation_lat','geolocation_lng'] or k.startswith(('product_weight','product_length','product_height','product_width','payment_install','declared_')):
                kind='numeric'
                z=pd.to_numeric(s,errors='coerce')
                invalid=int((s.notna() & (z.isna() | (~z.between(1,5) if k=='review_score' else z.lt(0) if 'geo' not in k else z.abs().gt(90 if k.endswith('lat') else 180)))).sum())
                bounds=[float(z.min()),float(z.max())]
            cols.append(dict(source=name,column=k,type=kind,missing=int(s.isna().sum()),pct=100*s.isna().mean(),
                  distinct=s.nunique(),invalid=invalid,bounds=bounds,distribution=s.value_counts().head(100).to_dict() if s.nunique()<500 else {},sha256=row['sha256']))
        print(name,len(df),row['duplicates'],row['collisions'],flush=True)
    pd.DataFrame(cols).to_csv(OUT/'columns.csv',index=False)
    (OUT/'profiles.json').write_text(json.dumps(dict(files=results,columns=cols),indent=2,default=int))
    return results

if __name__=='__main__':
    profile()
