"""Close verified phases and bind the release evidence to the local revision."""
import json,subprocess,sys
from pathlib import Path
from src.checkpoint import STATE,RUN,LOG,atomic,require_core,mark,digest,now
from src.predict import DIR,LOCK,frozen
from src.release_check import desktop,operations,ROOT

def close():
    require_core()
    frozen()
    release=json.loads((DIR/'release.json').read_text())
    assert release['pbix']==digest(ROOT/'MARKETPULSE Predictive.pbix')
    assert all(digest(Path(k))==v for k,v in release['files'].items())
    assert desktop()==release['desktop']
    operations()
    audit=json.loads((DIR/'audit.json').read_text())
    assert audit['lock']==digest(LOCK) and audit['prior_rows']==86484
    assert (ROOT/'gallery/14-Predictive.png').stat().st_size>20000
    results=subprocess.run([sys.executable,'-m','pytest','-q'],text=True,capture_output=True)
    atomic(RUN/'release-tests.log',results.stdout+results.stderr)
    results.check_returncode()
    assert 'skipped' not in results.stdout
    if json.loads(STATE.read_text())['phase']==7:
        mark(8,'Locked chronological evaluation','PASSED',r'.\.venv\Scripts\python.exe -m src.model_check','Revalidated serialized model, AP and strict prior features')
    state=json.loads(STATE.read_text())
    state['evidence']='artifacts/runs/build, artifacts/runs/resume, artifacts/models'
    state['versions'].update(json.loads(LOCK.read_text())['versions'])
    state['completed']=list(dict.fromkeys(state['completed']+['desktop','independent audit','frozen evaluation','capacity replay','five-page verification']))
    evidence=[LOCK,DIR/'frozen.joblib',DIR/'evaluation.json',ROOT/'MARKETPULSE Predictive.pbix',ROOT/'gallery/14-Predictive.png',Path('reports/model-card.md'),Path('reports/audit/core.md')]
    state['predictive_outputs']={**release['files'],**{str(p):digest(p) for p in evidence}}
    state['deployment']='REJECTED'
    state['published']=False
    atomic(STATE,json.dumps(state,indent=2))
    mark(9,'Five-page Desktop and repeat technical audit','PASSED',r'.\.venv\Scripts\python.exe -m src.pipeline --resume','Calibration, drift, rankings, 120 comparisons. '+results.stdout.strip().splitlines()[-1])
    print('Release verification complete',now())

if __name__=='__main__':close()
