"""Validate private acceptance evidence without rebuilding or modifying source data."""
import json, subprocess, sys, zipfile, csv
from pathlib import Path
from src.pipeline import RUN, STATE, LOG, OUT, BOOK, now, atomic, fingerprints, digest
from src.desktop_audit import audit, PATH

def require_core():
    record=json.loads((RUN/'accepted-core.json').read_text())
    if record['phase']!=7 or record['status']!='PASSED' or not __debug__:
        raise RuntimeError('Core acceptance required')
    for k,v in (record['outputs']|record['fingerprints']).items():
        if not Path(k).is_file() or digest(Path(k))!=v:
            raise RuntimeError('Acceptance dependency changed: '+k)
    return record

def mark(phase,task,status,command,note):
    record=json.loads(STATE.read_text())
    record.update(time=now(),phase=phase,status=status,task=task,next_command=command,
        commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    gates=record['gate_status']
    if not all(g=='PASSED' for g in gates[:phase]):
        raise RuntimeError('Unverified prior phase')
    gates[phase]=status
    record['highest_passed_phase']=phase if status=='PASSED' else phase-1
    if status=='PASSED':
        record.update(last_verified=task,blockers=[],failed_tests=[])
    atomic(STATE,json.dumps(record,indent=2))
    atomic(RUN/('phase-'+str(phase)+'-'+status+'.json'),json.dumps(record,indent=2))
    with LOG.open('a',encoding='utf8') as f:
        print(now(),task,status,note,file=f)
    print(task,status,note)

def accept():
    if not __debug__:raise RuntimeError('Disable optimization')
    pbix=Path('artifacts/powerbi/MARKETPULSE.pbix')
    with zipfile.ZipFile(pbix) as z:
        assert z.testzip() is None and z.getinfo('DataModel').file_size>0
        assert sum(n.endswith('/page.json') for n in z.namelist())==4
    with (PATH/'pbir-validation.csv').open(encoding='utf-8-sig') as f:
        assert [r['Valid'] for r in csv.DictReader(f)]==['True']*47
    log=(PATH/'excel.log').read_text()
    assert all(k in log for k in ['Queries 3','RJ 12350','relationships 3','Measures 3','13221498.10','1759651.13'])
    loads=json.loads((RUN/'load-history.json').read_text())
    assert loads[-1][3:]==loads[-2][3:]==['99441','112650','99224','103886']
    matches=json.loads((RUN/'raw-audit.json').read_text())['matches']
    assert len(matches)==11 and all(matches.values())
    audit()
    for test in ['preview','walkthrough']:
        subprocess.run(['node',f'tests/{test}.cjs'],check=True)
    test=subprocess.run([sys.executable,'-m','pytest','-q'],capture_output=True,text=True)
    result=test.stdout+test.stderr
    atomic(PATH/'pytest.log',result)
    test.check_returncode()
    assert 'skipped' not in result
    prior=json.loads((PATH/'original.json').read_text())
    deps=fingerprints()
    for k,v in prior['fingerprints'].items():
        if k.startswith(('data','config','requirements')):assert deps[k]==v
    assert digest(BOOK)==prior['outputs'][str(BOOK)]
    files=[BOOK,*OUT.glob('*'),*Path('artifacts/powerbi').rglob('*'),*PATH.glob('*.csv'),PATH/'excel.log',PATH/'reconciliation.json',RUN/'raw-audit.json',RUN/'load-history.json']
    prior.update(run_id='resume-core',started=now(),fingerprints=deps,outputs={str(p):digest(p) for p in files if p.is_file() and '.pbi' not in p.parts})
    atomic(STATE,json.dumps(prior,indent=2))
    mark(6,'Excel and refreshed Desktop','PASSED',r'.\.venv\Scripts\python.exe -m src.checkpoint','Four rendered pages, native filters and 8034 values')
    mark(7,'Core audit','PASSED',r'.\.venv\Scripts\python.exe -m src.predict train',result.strip().splitlines()[-1])
    atomic(RUN/'accepted-core.json',STATE.read_text())

if __name__=='__main__':
    accept()
