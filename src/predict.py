"""Train and lock first. Scoring is a separate process."""
import os
for var in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[var]='2'
import sys,json,joblib,sklearn
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier,HistGradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import average_precision_score,precision_recall_curve,roc_auc_score,brier_score_loss,log_loss,confusion_matrix
from src.features import TEST,START,END,ASOF,BLOCKS,build,eligible
from src.checkpoint import require_core,mark,atomic,digest,now

DIR=Path('artifacts/models')
LOCK=DIR/'lock.json'
MODEL=DIR/'frozen.joblib'
SEED=2601
NAMES=['dummy','history','logistic','tree','forest','boost']
CAL=pd.Timestamp('2018-04-01')
SOURCES=[Path(p) for p in ['src/features.py','src/predict.py','requirements-ml.txt','docs/protocol.md']]

def estimator(name,cols):
    cat=[k for k in cols if k in ('state','channel')]
    num=[k for k in cols if k not in cat]
    prep=ColumnTransformer([('continuous',make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler()),num),
                           ('levels',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cat)],sparse_threshold=0)
    clf=dict(logistic=LogisticRegression(max_iter=500,random_state=SEED),
        tree=DecisionTreeClassifier(max_depth=5,min_samples_leaf=100,random_state=SEED),
        forest=RandomForestClassifier(n_estimators=70,max_depth=10,min_samples_leaf=30,n_jobs=1,random_state=SEED),
        boost=HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=12,min_samples_leaf=60,early_stopping=False,random_state=SEED))[name]
    return make_pipeline(prep,clf)

def fit(name,x,y):
    if name=='dummy':return float(y.mean())
    if name=='history':return None
    return estimator(name,list(x)).fit(x,y)

def prob(model,x):
    if model is None:return x.seller_rate.to_numpy()
    if isinstance(model,float):return np.full(len(x),model)
    return model.predict_proba(x)[:,1]

def sigmoid_input(p):
    p=np.clip(p,1e-6,1-1e-6)
    return np.log(p/(1-p))[:,None]

def metrics(y,p,t=.5):
    tn,fp,fn,tp=map(int,confusion_matrix(y,p>=t,labels=[0,1]).ravel())
    return dict(n=len(y),events=int(sum(y)),prevalence=float(np.mean(y)),mean_score=float(np.mean(p)),
        ap=float(average_precision_score(y,p)) if tp+fn else None,
        auc=float(roc_auc_score(y,p)) if 0<tp+fn<len(y) else None,
        brier=float(brier_score_loss(y,p)),loss=float(log_loss(y,p,labels=[0,1])),
        threshold=float(t),tn=tn,fp=fp,fn=fn,tp=tp,precision=tp/max(tp+fp,1),recall=tp/max(tp+fn,1),f1=2*tp/max(2*tp+fp+fn,1))

def training(d,cut):
    return eligible(d,cut)&d.approved.lt(cut-pd.Timedelta(days=45))

def train():
    require_core()
    DIR.mkdir(exist_ok=True,parents=True)
    if LOCK.exists():raise RuntimeError('Existing lock. Use score.')
    mark(8,'Expanding validation','IN_PROGRESS',r'.\.venv\Scripts\python.exe -m src.predict train','Core d6eaaa8, seed 2601')
    d,x=build(TEST)
    assert d.approved.max()<TEST
    y=d.delay.gt(0).astype(int)
    rows=[]
    for cut in pd.date_range('2018-01-01',periods=3,freq='MS'):
        a=training(d,cut)
        b=eligible(d,TEST)&d.approved.ge(cut)&d.approved.lt(cut+pd.DateOffset(months=1))
        assert d.arrived[a].max()<d.approved[b].min() and not (a&b).any()
        for name in NAMES+['block'+str(i) for i in range(1,len(BLOCKS))]:
            ab=name.startswith('block')
            cols=sum(BLOCKS[:int(name[-1])],[]) if ab else list(x)
            m=fit('logistic' if ab else name,x.loc[a,cols],y[a])
            p=prob(m,x.loc[b,cols])
            rows.append(dict(fold=str(cut.date()),model=name,train=int(a.sum()),last_label=str(d.arrived[a].max()),**metrics(y[b],p)))
        print(cut,a.sum(),b.sum(),flush=True)
        pd.DataFrame(rows).to_csv(DIR/'validation.csv',index=False)
    means=pd.DataFrame(rows).groupby('model').ap.mean()
    winner=max(NAMES,key=means.get)
    a=training(d,CAL)
    b=eligible(d,TEST)&d.approved.ge(CAL)&d.approved.lt('2018-06-01')
    models={name:fit(name,x[a],y[a]) for name in NAMES}
    raw=prob(models[winner],x[b])
    cal=LogisticRegression(random_state=SEED).fit(sigmoid_input(raw),y[b])
    calibrated=cal.predict_proba(sigmoid_input(raw))[:,1]
    use=cal.coef_[0,0]>0 and brier_score_loss(y[b],calibrated)<brier_score_loss(y[b],raw)
    pred=calibrated if use else raw
    pr,re,t=precision_recall_curve(y[b],pred)
    threshold=float(t[np.argmax((2*pr*re/np.maximum(pr+re,1e-12))[:-1])])
    joblib.dump((models,cal if use else None),MODEL,compress=3)
    lock=dict(time=now(),seed=SEED,winner=winner,mean_ap=means.to_dict(),threshold=threshold,columns=list(x),calibrated=bool(use),
        fit_n=int(a.sum()),last_label=str(d.arrived[a].max()),cal_last=str(d.arrived[b].max()),cal_raw=metrics(y[b],raw),cal_selected=metrics(y[b],pred,threshold),
        versions=dict(sklearn=sklearn.__version__,joblib=joblib.__version__,pandas=pd.__version__,numpy=np.__version__),
        params={k:m.steps[-1][1].get_params() for k,m in models.items() if hasattr(m,'steps')},
        hashes={str(f):digest(f) for f in SOURCES+[MODEL,DIR/'validation.csv']})
    atomic(LOCK,json.dumps(lock,indent=2))
    mark(8,'Model frozen','IN_PROGRESS',r'.\.venv\Scripts\python.exe -m src.predict score',str((winner,threshold,digest(LOCK))))
    print(means)

def frozen():
    require_core()
    info=json.loads(LOCK.read_text())
    assert all(digest(Path(k))==v for k,v in info['hashes'].items())
    assert pd.Timestamp(info['last_label'])<CAL and pd.Timestamp(info['cal_last'])<TEST
    return info,joblib.load(MODEL)

def score():
    info,(models,cal)=frozen()
    d,x=build(END)
    idx=d.approved.ge(TEST)
    assert list(x)==info['columns']
    X=x[idx]
    out=d.loc[idx,['order_id','approved','value']].copy()
    for k,m in models.items():out[k]=prob(m,X)
    p=out[info['winner']].to_numpy()
    out['risk']=cal.predict_proba(sigmoid_input(p))[:,1] if cal else p
    out['flag']=out.risk.ge(info['threshold'])
    out['new_seller']=X.seller_n.eq(0)&d.loc[idx,'seller_id'].notna()
    out['unattributed']=d.loc[idx,'seller_id'].isna()
    out['region']=X.state
    out.to_csv(DIR/'scores.csv',index=False)
    assert len(out)==12796 and out.order_id.is_unique
    from src.evaluation import evaluate
    evaluate(info,models,cal,d,x,out)

if __name__=='__main__':
    {'train':train,'score':score}[sys.argv[1]]()
