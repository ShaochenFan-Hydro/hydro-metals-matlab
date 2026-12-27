"""Cross-period validation of fixed published equations. No fitted parameter uses a future year."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=HERE/'results'
SENS=ROOT/'10_pilot/sensors'
STATIONS=['Deer Lodge','Garrison']
# Ellison, Sando & Cleasby (2023), SIR 2023-5021, tables 7, 8, 9, Cu rows.
# a, b, BCF in exp(a) * x**b * BCF. T in FNU, S in mg/L, U in ug/L.
PAR={'Deer Lodge':[(.790,1.057,1.037),(1.277,.764,1.035),(1.877,.810,1.062)],
     'Garrison':[(.006,1.232,1.017),(1.111,.816,1.013),(1.039,1.030,1.013)]}

def power(x,abc):
    a,b,k=abc
    return np.exp(a)*x**b*k

def metrics(t):
    med=lambda x:np.median(x)
    return dict(n=len(t),days=t.date.nunique(),SSC_median_ratio=med(t.S_hat/t.SSC),
          SSC_under=(t.S_hat<t.SSC).sum(),T_under=(t.direct<t.U).sum(),
          SSCmodel_under=(t.measured<t.U).sum(),
          MAE_direct=(t.direct-t.U).abs().mean(),MAE_chain=(t.chain-t.U).abs().mean(),
          MAE_measured=(t.measured-t.U).abs().mean(),
          log_bias=np.log(t.direct/t.U).mean(),direct_offset=t.direct_offset.mean(),
          proxy_shift=t.proxy_shift.mean(),residual=t.residual.mean(),
          MAElog_direct=np.log(t.direct/t.U).abs().mean(),abs_offset=t.direct_offset.abs().mean(),
          abs_proxy=t.proxy_shift.abs().mean(),abs_residual=t.residual.abs().mean(),
          median_direct_ratio=med(t.direct/t.U),median_measured_ratio=med(t.measured/t.U))

def localfit(train,test,x):
    slope,base=np.polyfit(np.log(train[x]),np.log(train.U),1)
    return np.exp(base)*test[x]**slope

def valid():
    OUT.mkdir(exist_ok=True)
    data=pd.read_csv(SENS/'paired.csv')
    x=data[data.name.isin(STATIONS)].dropna(subset=['Q','T','U','SSC']).copy()
    test=x[x.wy>2020].copy()
    assert set(test.wy)=={2022,2023,2024} and len(test)==35 and test.date.nunique()==21
    ref=pd.read_csv(SENS/'predictions.csv').query("clock=='nearest' and family=='sensor' and target=='U'")
    assert len(ref)==35
    test=test.merge(ref[['site','id','p_T','p_SSC','p_published_T','p_published_SSC']],on=['site','id'],validate='one_to_one')
    assert len(test)==35 and (test.U>0).all()
    pieces=[]
    for st,a in test.groupby('name'):
        a=a.copy()
        tr=x[(x.wy<=2020)&(x.name==st)]
        assert set(tr.wy)=={2019,2020}
        h,f,g=PAR[st]
        a['S_hat']=power(a['T'],h)
        a['direct']=power(a['T'],g)
        a['measured']=power(a.SSC,f)
        a['chain']=power(a.S_hat,f)
        a['direct_offset']=np.log(a.direct/a.chain)
        a['proxy_shift']=f[1]*np.log(a.S_hat/a.SSC)
        a['residual']=np.log(a.measured/a.U)
        np.testing.assert_allclose(a.direct,a.p_published_T,rtol=1e-11)
        np.testing.assert_allclose(a.measured,a.p_published_SSC,rtol=1e-11)
        np.testing.assert_allclose(a.direct_offset+a.proxy_shift+a.residual,np.log(a.direct/a.U),atol=2e-14)
        for k in ['T','SSC','Q']:
            a['support_'+k]=a[k].between(tr[k].min(),tr[k].max())
        a['support']=a[['support_T','support_SSC','support_Q']].all(axis=1)
        for k in ['T','SSC']:
            np.testing.assert_allclose(localfit(tr,a,k),a['p_'+k],rtol=1e-10)
            for yr,b in a.groupby('wy'):
                growing=x[(x.name==st)&(x.wy<yr)]
                a.loc[b.index,'rolling_'+k]=localfit(growing,b,k)
        pieces.append(a)
    d=pd.concat(pieces).sort_values(['date','site']).reset_index(drop=True)
    d['window']=np.where((d.wy==2023)&d.month.between(4,6),'AprJun23','remaining')
    d.to_csv(OUT/'transfer_rows.csv',index=False)
    rows=[]
    for name,group in [('both',d),*list(d.groupby('name'))]:
        for part,t in [('all',group),*list(group.groupby('wy')),*list(group.groupby('window'))]:
            rows.append(dict(name=name,subset=part,**metrics(t)))
    m=pd.DataFrame(rows)
    m.to_csv(OUT/'transfer_summary.csv',index=False)
    print(m[m.name=='both'].round(3).to_string(index=False))
    # Both outcomes are evaluated on the very same rows, including when updating training.
    res=[]
    for spec,df in [('fixed',d),('rolling',d),('range',d[d.support]),('drop_AprJun23',d[d.window=='remaining']),
                    ('drop_Aug16',d[d.date!='2023-08-16']),('2024',d[d.wy==2024])]:
        for st,t in [('both',df),*list(df.groupby('name'))]:
            p='rolling_' if spec=='rolling' else 'p_'
            et=abs(t[p+'T']-t.U)
            es=abs(t[p+'SSC']-t.U)
            res.append(dict(spec=spec,site=st,n=len(t),MAE_T=et.mean(),MAE_SSC=es.mean(),gap=(et-es).mean(),
                            wins_SSC=(et>es).sum(),median_paired=(et-es).median()))
    a=pd.DataFrame(res)
    print(a.round(3).to_string(index=False))
    a.to_csv(OUT/'robustness.csv',index=False)
    print(d.loc[d.window=='AprJun23',['name','date','T','SSC','S_hat','U','direct','chain','measured','support']].round(2).to_string(index=False))
    # Companion response with a different analytical definition and concentration scale.
    # Only relative changes across matched models are compared within each outcome.
    p=pd.read_csv(SENS/'predictions.csv').query("clock=='nearest' and family=='flow'")
    summary=[]
    for (name,target),z in p.groupby(['name','target']):
        err=lambda k:abs(z['p_'+k]-z.obs).mean()
        summary.append(dict(name=name,target=target,n=len(z),Q=err('Q'),QS=err('QS'),SSC=err('SSC'),
                            gain=1-err('QS')/err('Q'),season_gain=1-err('QS_season')/err('Q_season')))
    summary=pd.DataFrame(summary)
    summary.to_csv(OUT/'four_sites.csv',index=False)
    print(summary.round(4).to_string(index=False))
if __name__=='__main__':
    valid()
