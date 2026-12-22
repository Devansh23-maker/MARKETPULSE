import csv,json,time
from src.database import connect
from src.profile import OUT,files,digest,Path
from psycopg import sql

def export(db,name,query):
    with (OUT/f'{name}.csv').open('wb') as stream, db.cursor().copy(f'copy ({query}) to stdout with csv header') as cp:
        for block in cp:
            stream.write(block)

def load(manifest,stage='validate'):
    with connect() as db:
        db.execute("select pg_advisory_xact_lock(55487)")
        db.execute("create schema if not exists audit; create table if not exists audit.runs(id bigint generated always as identity,started timestamptz default now(),manifest jsonb,checks jsonb,seconds numeric)")
        start=time.monotonic()
        checks={}
        db.execute("create schema if not exists staging")
        for name,p in files().items():
            assert digest(p)==manifest[name]['sha256']
            with p.open(encoding='utf-8-sig') as f:
                cols=next(csv.reader(f))
            db.execute(sql.SQL("create table if not exists staging.{} ({})").format(sql.Identifier(name),
                sql.SQL(',').join(sql.SQL('{} text').format(sql.Identifier(k)) for k in cols)))
            db.execute(f'truncate staging.{name}')
            with p.open('rb') as f, db.cursor().copy(sql.SQL('copy staging.{} ({}) from stdin with (format csv,header match)').format(sql.Identifier(name),sql.SQL(',').join(map(sql.Identifier,cols)))) as cp:
                if f.read(3)!=bytes.fromhex("efbbbf"):
                    f.seek(0)
                while block:=f.read(1024**2):
                    cp.write(block)
            checks[name]=db.execute(f'select count(*) from staging.{name}').fetchone()[0]
            assert checks[name]==manifest[name]['rows']
        db.execute('set local work_mem="64MB"')
        db.execute(Path('sql/core.sql').read_text())
        db.execute(Path('sql/marts.sql').read_text())
        db.execute(Path('sql/audit.sql').read_text())
        assert not db.execute('select * from audit.lineage where input<>retained+excluded+consolidated or consolidated<0').fetchall()
        for key,value in db.execute(Path('sql/check.sql').read_text()).fetchall():
            print(key,value,flush=True)
            checks[key]=value
            if key.startswith('fail_') and value:
                raise ValueError(key)
        db.execute('insert into audit.runs(manifest,checks,seconds) values(%s,%s,%s)',
                   (json.dumps(manifest),json.dumps(checks),time.monotonic()-start))
        (OUT/'checks.json').write_text(json.dumps(checks,indent=2))
    with connect() as db:
        export(db,'rejections','select * from audit.rejections')
        export(db,'lineage','select * from audit.lineage')
        export(db,'category_orders','select * from reporting.category_orders')
        export(db,'seller_chronology','select * from reporting.seller_chronology')
        for name in ['orders','monthly','categories','regions','acquisition','stages','cohorts','seller_orders','windows','reviews','exceptions']:
            export(db,name,'select * from reporting.'+name+(' order by order_id' if name=='orders' else ''))
        for which in ('before','after'):
            if which=='after':
                db.execute('create index if not exists mp_state on core.fact_orders(state); analyze core.fact_orders')
            plan=db.execute("explain(analyze,buffers) select sum(value) from core.fact_orders where state='AC'").fetchall()
            (OUT/f'{which}.txt').write_text('\n'.join(x[0] for x in plan))

if __name__=='__main__':
    load(json.loads((OUT/'profiles.json').read_text())['files'])
