"""Run from the repository root. All entry points exclude ML."""
import argparse,json,platform,subprocess,sys,os,shutil
from datetime import datetime,timezone
from importlib.metadata import version
from src.profile import RUN,OUT,Path,digest,files,profile
from src.warehouse import load
from src.database import connect
from src.analysis import reconcile,inference,table,save
from src.decisions import decisions
from src.workbook import generate,BOOK
from src.audit import audit
from src.bi import build as powerbi
from src.preview import render

STAGES='profile ingest transform validate analytics statistics decisions excel report'.split()
STATE=RUN/'execution_state.json'
LOG=RUN/'OVERNIGHT_EXECUTION_REPORT.md'

def now():
    return datetime.now(timezone.utc).isoformat()

def atomic(p,data):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(data,encoding='utf-8')
    os.replace(tmp,p)

def fingerprints():
    paths=list(files().values())+[p for folder in ('src','sql','config','tests','excel','powerbi') for p in Path(folder).rglob('*') if p.suffix in ('.py','.sql','.json','.ps1','.m','.dax')]
    return {str(p):digest(p) for p in paths+[Path('requirements.lock'),Path('powerbi/preview.html'),Path('tests/preview.cjs')] if p.is_file()}

def verify(db):
    assert all(db.execute(Path('sql/fixtures.sql').read_text()).fetchone())
    checks=dict(db.execute(Path('sql/check.sql').read_text()).fetchall())
    assert not {k:v for k,v in checks.items() if k.startswith('fail_') and v}
    db_manifest=db.execute('select manifest from audit.runs order by id desc limit 1').fetchone()[0]
    assert db_manifest==json.loads((OUT/'profiles.json').read_text())['files']
    assert all(db_manifest[k]['sha256']==digest(p) for k,p in files().items())
    return checks

def main():
    parser=argparse.ArgumentParser()
    choice=parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--stage',choices=STAGES)
    choice.add_argument('--all',action='store_true')
    choice.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    if args.resume and (RUN/'accepted-core.json').exists():
        from src.checkpoint import require_core
        from src.desktop_audit import audit as check_desktop
        require_core()
        check_desktop()
        subprocess.run([sys.executable,'-m','pytest','-q'],check=True)
        print('Verified preserved core. Current task:',json.loads(STATE.read_text())['task'])
        return
    RUN.mkdir(exist_ok=True,parents=True)
    previous=json.loads(STATE.read_text()) if STATE.exists() else {}
    stamp=now()
    run_id=stamp.replace(':','-')
    state=dict(run_id=run_id,started=stamp,seed=2601,completed=[],blockers=[],failed_tests=[],
               phase=0,next_command=r'.\.venv\Scripts\python.exe -m src.pipeline --resume',
               last_verified=None,task='environment',evidence=str(OUT),versions={'python':platform.python_version()})
    def checkpoint(status,note):
        state.update(status=status,time=now())
        atomic(STATE,json.dumps(state,indent=2))
        with LOG.open('a',encoding='utf-8') as f:
            f.write(f"\n- {now()} {state['task']} {status} {note}\n")
        print(state['task'],status,note,flush=True)
    try:
        checkpoint('IN_PROGRESS',' '.join(sys.argv[1:]))
        state['commit']=subprocess.run(['git','rev-parse','--verify','HEAD'],capture_output=True,text=True).stdout.strip() or 'unborn'
        state['versions'].update({k:version(k) for k in Path('requirements.txt').read_text().split()})
        state['fingerprints']=fingerprints()
        for output in [BOOK,*Path('artifacts/powerbi').rglob('*')]:
            if not output.is_file() or '.pbi' in output.parts:
                continue
            expected=previous.get('outputs',{}).get(str(output))
            if not expected or digest(output)!=expected:
                backup=RUN/'preserved'/run_id/output.relative_to('artifacts')
                backup.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(output,backup)
        if not __debug__:
            raise RuntimeError('Assertions must be enabled')
        resume=args.resume and state['fingerprints']==previous.get('fingerprints') and state['versions']==previous.get('versions') and previous.get('status')!='FAILED'
        with connect() as db:
            state['database']=db.execute('select current_user,current_database(),version()').fetchone()
            if resume:
                try:
                    verify(db)
                    evidence=previous['outputs']
                    resume=bool(evidence) and all(Path(k).exists() and digest(Path(k))==v for k,v in evidence.items())
                except Exception:
                    resume=False
        state['last_verified']='environment'
        checkpoint('PASSED','Local database connection and installed versions')
        end=STAGES.index(args.stage or 'report')
        for i,step in enumerate(STAGES[:end+1]):
            state.update(task=step,phase=[1,2,2,3,4,4,5,6,7][i])
            checkpoint('IN_PROGRESS','')
            if resume and step in previous['completed'] and step not in ['validate','report']:
                note='Reused after hash and database checks'
            else:
                note='Executed'
                if step=='profile':
                    profile()
                elif step=='ingest':
                    load(json.loads((OUT/'profiles.json').read_text())['files'])
                    note='Atomic ingestion, transformation and SQL validation'
                elif step=='transform':
                    with connect() as db:
                        verify(db)
                elif step=='validate':
                    with connect() as db:
                        verify(db)
                    reconcile()
                    audit()
                elif step=='analytics':
                    assert (OUT/'trend.png').exists()
                    note='Reconciled source, SQL and pandas totals'
                elif step=='statistics':
                    inference()
                elif step=='decisions':
                    decisions()
                elif step=='excel':
                    generate()
                    powerbi()
                    render()
                    for script in ['native','model','verify']:
                        try:
                            r=subprocess.run(['pwsh','-NoProfile','-File',f'excel/{script}.ps1'],capture_output=True,text=True,timeout=180)
                            (RUN/f'{script}.log').write_text(r.stdout+r.stderr)
                            r.check_returncode()
                        except (OSError,subprocess.SubprocessError) as exc:
                            state['blockers'].append(script+' '+type(exc).__name__)
                    if not state['blockers']:
                        state['last_verified']='Native Excel refresh, DAX and scenario checks'
                elif step=='report':
                    with connect() as db:
                        history=db.execute("select id,started,seconds,checks->>'orders',checks->>'order_items',checks->>'order_reviews',checks->>'order_payments' from audit.runs order by id").fetchall()
                        atomic(RUN/'load-history.json',json.dumps(history,default=str,indent=2))
                    result=subprocess.run([sys.executable,'-m','pytest','-q'],capture_output=True,text=True)
                    (RUN/'pytest.log').write_text(result.stdout+result.stderr)
                    if result.returncode:
                        state['failed_tests']=[str(RUN/'pytest.log')]
                        raise RuntimeError('Regression suite')
                    note=result.stdout.strip().splitlines()[-1]
                    state['last_verified']='Independent reconstruction and '+note
                    state['blockers'].extend(['Power BI Desktop acceptance and walkthrough pending','ML deferred pending independent audit'])
                    if resume:
                        state['blockers']=list(dict.fromkeys(previous.get('blockers',[])+state['blockers']))
            state['outputs']={str(p):digest(p) for p in [*OUT.glob('*'),BOOK,*Path('artifacts/powerbi').rglob('*')] if p.is_file() and '.pbi' not in p.parts}
            state['completed'].append(step)
            if not state['blockers'] and step!='excel':
                state['last_verified']=step
            checkpoint('PARTIALLY_VERIFIED' if state['blockers'] or step=='excel' else 'IMPLEMENTED',note)
    except BaseException as exc:
        checkpoint('FAILED',type(exc).__name__)
        raise
    finally:
        atomic(RUN/(run_id+'.json'),json.dumps(state,indent=2))

if __name__=='__main__':
    main()
