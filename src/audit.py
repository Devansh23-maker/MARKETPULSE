"""Independent source reconstruction without warehouse or DataFrame aggregations."""
import csv,json,zipfile,hashlib
from collections import defaultdict,Counter
from datetime import date
from decimal import Decimal
from src.profile import OUT,RUN,Path,files,digest

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as stream:
        yield from csv.DictReader(stream)

def audit():
    f=files()
    matches={}
    for archive in ('original','marketing'):
        p=Path('artifacts')/(archive+'.zip')
        if p.exists():
            with zipfile.ZipFile(p) as z:
                for path in f.values():
                    if path.name in z.namelist():
                        matches[path.name]=hashlib.sha256(z.read(path.name)).hexdigest()==digest(path)
    assert all(matches.values())
    state={r['customer_id']:r['customer_state'] for r in rows(f['customers'])}
    values=defaultdict(Decimal)
    for r in rows(f['order_items']):
        if r['price']:
            values[r['order_id']]+=Decimal(r['price'])
    stats=defaultdict(Counter)
    for r in rows(f['orders']):
        oid=r['order_id']
        for key in ('All',state[r['customer_id']],r['order_purchase_timestamp'][:7]+'-01'):
            t=stats[key]
            t['orders']+=1
            if r['order_status']=='delivered':
                if oid in values:
                    t['gmv']+=values[oid]
                if r['order_delivered_customer_date'] and r['order_estimated_delivery_date']:
                    t['eligible']+=1
                    if date.fromisoformat(r['order_delivered_customer_date'][:10])>date.fromisoformat(r['order_estimated_delivery_date'][:10]):
                        t['late']+=1
                        if oid in values:
                            t['exposure']+=values[oid]
    for artifact,key in [('regions','state'),('monthly','month')]:
        for r in rows(OUT/(artifact+'.csv')):
            for k in ['orders','eligible','late','gmv','exposure']:
                assert stats[r[key]][k]==Decimal(r[k] or '0'),(artifact,r[key],k)
    (RUN/'raw-audit.json').write_text(json.dumps(dict(matches=matches,groups=stats),default=str,indent=2))
    print('Source audit',len(matches),len(stats),stats['All'])

if __name__=='__main__':
    audit()
