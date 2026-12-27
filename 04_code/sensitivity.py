"""Alternative baselines, error sensitivity and temporal-block resampling."""
from itertools import product
import numpy as np
import pandas as pd
from observations import ROOT,OUT,regress,scores
from hongkong import model

def season(b):
    dt=pd.to_datetime(b.date)
    angle=2*np.pi*(dt.dt.month-1)/12
    b['sin']=np.sin(angle);b['cos']=np.cos(angle);b['yr']=dt.dt.year
    return b

def run():
    d=season(pd.read_csv(OUT/'us_pairs.csv'))
    # regress() takes logs, so pass exp(sin), exp(cos).
    for col in ['sin','cos']: d[col]=np.exp(d[col])
    rows=[]
    for site,b in d.groupby('site'):
        tr=b[b.wy<=2018]
        for yr in [2019,2023]:
            t=b[b.wy.between(2019,2020) if yr==2019 else b.wy.eq(2023)]
            if t.empty:continue
            for trim in ['all','consistent_UF']:
                u=tr if trim=='all' else tr[tr.U>=tr.F]
                v=t if trim=='all' else t[t.U>=t.F]
                for cols in [['Q'],['SSC'],['Q','SSC'],['Q','sin','cos'],['Q','SSC','sin','cos']]:
                    y,_=regress(u,v,cols)
                    rows.append(dict(site=site,wy=yr,subset=trim,x='+'.join(cols),**scores(v.U,y)))
    pd.DataFrame(rows).to_csv(OUT/'us_sensitivity.csv',index=False)
    p=ROOT/'03_data/atlas/processed'
    data=season(pd.read_csv(p/'hk_river.csv'))
    sites=pd.read_csv(OUT/'hk_sites.csv')
    d=data[(data.q_m3s>0)&(data.ss_mgL>0)&((data.cu_ugL>0)|(data.cu_ugL_lt>0))].copy()
    d=d[d.station.isin(sites.loc[sites.included,'station'])].copy()
    d['lt']=d.cu_ugL_lt.notna()
    d['y']=np.log(d.cu_ugL.fillna(d.cu_ugL_lt))
    d['q']=np.log(d.q_m3s);d['s']=np.log(d.ss_mgL)
    out=[]
    for station,b in d.groupby('station'):
        tr=b[b.yr<=2020];te=b[b.yr>=2021]
        f=lambda cols:model(tr,te,cols)[0]
        out.append(dict(station=station,n=len(te),gain_seasonal=(f(['q','sin','cos'])-f(['q','s','sin','cos'])).mean()))
    pd.DataFrame(out).to_csv(OUT/'hk_season.csv',index=False)
    # Reweight synchronous years across all sites. Keep each fitted model fixed.
    h=pd.read_csv(OUT/'hk_holdout.csv')
    h['gain']=h.Q_nll-h.QS_nll
    t=h.groupby(['station',h.date.str[:4]]).gain.agg(['sum','size']).unstack(fill_value=0)
    choices=np.array(list(product(range(5),repeat=5)))
    sums=t['sum'].values[:,choices].sum(axis=2)
    sizes=t['size'].values[:,choices].sum(axis=2)
    g=np.divide(sums,sizes,out=np.full_like(sums,np.nan),where=sizes>0)
    dist=pd.DataFrame({'median_gain':np.nanmedian(g,axis=0),'contributing_sites':(sizes>0).sum(axis=0)})
    dist.to_csv(OUT/'hk_year_resampling.csv',index=False)
    rain=pd.read_csv(p/'hk_rain_pairs.csv')
    r=d.merge(rain[['station','date','sample_id','rain_3d_mm','gauge','distance_km']],on=['station','date','sample_id'],validate='1:1').dropna(subset=['rain_3d_mm'])
    r['rain']=np.log1p(r.rain_3d_mm)
    out=[]
    for station,b in r.groupby('station'):
        tr=b[b.yr<=2020];te=b[b.yr>=2021]
        assert len(tr)>40 and len(te)>12
        f=lambda cols:model(tr,te,cols)[0].mean()
        out.append(dict(station=station,gauge=b.gauge.iloc[0],km=b.distance_km.iloc[0],n_train=len(tr),n_test=len(te),
                        Q=f(['q']),QR=f(['q','rain']),QS=f(['q','s']),QSR=f(['q','s','rain'])))
    pd.DataFrame(out).to_csv(OUT/'hk_rain_check.csv',index=False)
if __name__=='__main__':run()

