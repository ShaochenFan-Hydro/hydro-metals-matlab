"""Matched sampling activities, holdouts and diagnostics. Python 3.10+."""
from pathlib import Path
import hashlib, json, argparse
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'03_data/clark'
RAW=DATA/'raw'
OUT=ROOT/'05_results'
OUT.mkdir(exist_ok=True)
SITES={'12323800':'Galen','12324200':'Deer Lodge','12324400':'Garrison','12340500':'Missoula'}
DL='12324200'
CFS=.028316846592
CODES={'00061':'Q','80154':'SSC','01040':'F','01042':'U'}
UNITS={'00061':'ft3/s','80154':'mg/l','01040':'ug/l','01042':'ug/l'}

def verify(refresh=None):
    for row in json.loads((DATA/'sources.json').read_text(encoding='utf8')):
        if row['file'].startswith('references/') and not refresh: continue  # optional publications
        f=DATA/row['file']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'],f
        if refresh:
            import requests
            r=requests.get(row['url'],timeout=90)
            r.raise_for_status()
            dest=Path(refresh)/row['file']
            if dest.resolve()==f.resolve(): raise ValueError('Preserve the frozen files')
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(r.content)
            print(dest,hashlib.sha256(r.content).hexdigest())

def historic(site,qcode='00061'):
    df=pd.read_csv(RAW/(site+'.zip'),dtype=str,low_memory=False)
    assert set(df.MonitoringLocationIdentifier)=={'USGS-'+site}
    a=df[df.ActivityStartDate.between('2015-10-01','2020-09-30') & df.USGSPCode.isin([qcode,'80154','01040','01042'])].copy()
    a.loc[a.USGSPCode.eq(qcode),'USGSPCode']='00061'  # internal pivot label only; retain the original flow code
    cu=a.USGSPCode.eq('01042')
    mask=a.ActivityMediaName.eq('Water') & a.ActivityTypeCode.eq('Sample-Routine')
    valid=(mask & a.ResultValueTypeName.eq('Actual') & a.ResultStatusIdentifier.eq('Accepted')
           & a.MeasureQualifierCode.isna() & a.ResultDetectionConditionText.isna()
           & a['ResultMeasure/MeasureUnitCode'].eq(a.USGSPCode.map(UNITS))
           & pd.to_numeric(a.ResultMeasureValue,errors='coerce').gt(0))
    b=a[valid].copy()
    for code,frac in [('01040','Dissolved'),('01042','Recoverable'),('80154','Suspended')]:
        assert b.loc[b.USGSPCode.eq(code),'ResultSampleFractionText'].eq(frac).all()
    assert not b.duplicated(['ActivityIdentifier','USGSPCode']).any()
    keys=['ActivityIdentifier','ActivityStartDate','ActivityStartTime/Time','ActivityStartTime/TimeZoneCode']
    v=b.pivot(index=keys,columns='USGSPCode',values='ResultMeasureValue').rename(columns=CODES).astype(float)
    v=v.dropna().reset_index().rename(columns=dict(zip(keys,['id','date','time','zone'])))
    v['site']=site
    v['source']='WQP2'
    v['flow_code']=qcode
    return v,dict(site=site,raw_rows=len(df),U_window=int(cu.sum()),U_routine=int((mask&cu).sum()),
                  U_valid=int((valid&cu).sum()),complete=len(v))

def release():
    df=pd.read_csv(RAW/'FY23_Clark_Fork_Water_Quality_Data.csv',dtype=str)
    df=df[df.Sample_Type.eq('Environmental') & df.Station_ID.isin(SITES)].copy()
    a=['Copper_wf','Copper_wu','Suspended_Sediment_Concentration']
    ok=df[['RC_'+k for k in a]].isna().all(axis=1)
    df=df[ok].rename(columns=dict(zip(a+['Discharge','Station_ID','Date','Time','Time_Zone'],
                                     ['F','U','SSC','Q','site','date','time','zone'])))
    df['id']='FY23_line_'+(df.index+2).astype(str)
    df['source']='FY23'
    df['flow_code']='FY23_Discharge'
    for k in CODES.values(): df[k]=pd.to_numeric(df[k],errors='coerce')
    df['date']=pd.to_datetime(df.date,format='%m/%d/%Y').dt.strftime('%Y-%m-%d')
    return df.loc[df[list(CODES.values())].gt(0).all(axis=1),
                  ['id','date','time','zone','Q','SSC','F','U','site','source','flow_code']]

def prepare():
    obs,audit=zip(*(historic(i) for i in SITES))
    df=pd.concat([*obs,release()],ignore_index=True).sort_values(['site','date','time'])
    df['Q']*=CFS
    d=pd.to_datetime(df.date)
    df['wy']=d.dt.year+(d.dt.month>=10).astype(int)
    df['name']=df.site.map(SITES)
    df['diff_ugL']=df.U-df.F
    df['frac_proxy']=df.diff_ugL/df.U
    df['Kd_app_Lkg']=(1e6*df.diff_ugL/(df.SSC*df.F)).where(df.diff_ugL>0)
    df['instant_g_s']=df.Q*df.U*.001
    assert not df.duplicated(['site','date','time']).any()
    pd.DataFrame(audit).to_csv(OUT/'us_qc.csv',index=False)
    df.to_csv(OUT/'us_pairs.csv',index=False)
    return df

def regress(train,test,cols,target='U'):
    # No smearing. Predictions target the log-scale conditional centre.
    def x(d):return np.column_stack([np.ones(len(d)),np.log(d[cols].to_numpy())])
    beta=np.linalg.lstsq(x(train),np.log(train[target].to_numpy()),rcond=None)[0]
    return np.exp(x(test)@beta),beta

def scores(a,b):
    err=np.asarray(b)-np.asarray(a)
    return dict(n=len(err),MAE=np.mean(abs(err)),RMSE=np.sqrt(np.mean(err**2)),bias=err.mean(),
                medAE=np.median(abs(err)),logRMSE=np.sqrt(np.mean(np.log(np.asarray(b)/np.asarray(a))**2)))

def fit(train,test):
    out=test.copy()
    params={}
    for m,cols in [('Q_only',['Q']),('S_only',['SSC']),('QS',['Q','SSC'])]:
        out[m],beta=regress(train,test,cols)
        params[m]=beta.tolist()
    # Load per suspended solid estimated from training samples only.
    y,b=regress(train,test,['Q'],'F')
    alpha=np.median(train.diff_ugL/train.SSC)
    out['phase']=y+alpha*test.SSC
    params['phase']=[*b,alpha]
    out['F_Q']=y
    out['F_QS'],_=regress(train,test,['Q','SSC'],'F')
    out['Q_extrap']=~test.Q.between(train.Q.min(),train.Q.max())
    out['S_extrap']=~test.SSC.between(train.SSC.min(),train.SSC.max())
    return out,params

def experiments(d):
    metrics=[];pred=[];coef={};influence=[]
    alternate=[]
    for site in ('12323800','12324400'):
        alt,_=historic(site,'00060')
        alt=alt[alt.date.between('2018-10-01','2020-09-30')].copy()
        assert not alt.id.isin(d.id).any()
        alt['Q']*=CFS
        v,_=fit(d[(d.site==site)&(d.wy<=2018)],alt)
        alternate.append(v)
    pd.concat(alternate).to_csv(OUT/'us_alt_00060.csv',index=False)
    for site in SITES:
        train=d[(d.wy<=2018)&(d.site==site)]
        for year in [2019,2023]:
            t=d[(d.site==site)&(d.wy.between(2019,2020) if year==2019 else d.wy.eq(2023))]
            if t.empty:continue
            for origin in ([site,DL] if site!=DL else [site]):
                tr=d[(d.site==origin)&(d.wy<=2018)]
                p,coef[origin]=fit(tr,t)
                p['training_site']=origin
                pred.append(p)
                for m in ['Q_only','S_only','QS','phase','F_Q','F_QS']:
                    target='F' if m.startswith('F_') else 'U'
                    metrics.append(dict(site=site,fit=origin,n_train=len(tr),start_wy=year,model=m,target=target,
                                        **scores(t[target],p[m])))
                if site==origin==DL:
                    for _,g in pd.concat([tr,t]).iterrows():
                        u=tr[tr.id!=g.id];v=t[t.id!=g.id]
                        z,_=fit(u,v)
                        influence.append(dict(start_wy=year,omitted=g.id,role='train' if g.wy<=2018 else 'test',
                                       dMAE=np.mean(abs(z.Q_only-z.U)-abs(z.QS-z.U))))
    pd.DataFrame(metrics).to_csv(OUT/'us_metrics.csv',index=False)
    pd.concat(pred).to_csv(OUT/'us_predictions.csv',index=False)
    pd.DataFrame(influence).to_csv(OUT/'us_leave_one_out.csv',index=False)
    (OUT/'us_fits.json').write_text(json.dumps(coef,indent=2),encoding='utf8')
    # Compare sampling with the distribution of daily mean flow, not instantaneous flow.
    q=pd.read_csv(RAW/'q.rdb',comment='#',sep='\t',dtype=str).iloc[1:]
    q=q[q.datetime.between('2015-10-01','2020-09-30')].set_index('datetime')
    assert q.iloc[:,-1].str.startswith('A').all() and len(q)==1827
    day=q.iloc[:,-2].astype(float)*CFS
    dates=d.loc[(d.site==DL)&d.wy.le(2020),'date']
    daydf=pd.DataFrame({'Q_day_m3s':day,'flag':q.iloc[:,-1],'sample_day':day.index.isin(dates),
                        'top_decile':day>=day.quantile(.9)})
    assert daydf.sample_day.sum()==len(dates)
    daydf.to_csv(OUT/'us_daily_coverage.csv')

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--refresh-to',help='Optional separate directory for current downloads')
    verify(arg.parse_args().refresh_to)
    experiments(prepare())

