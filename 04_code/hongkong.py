"""Station-specific, left-censored log-normal models. No substitution at the limit."""
import numpy as np
import pandas as pd
from scipy.special import log_ndtr
from scipy.optimize import minimize
from observations import ROOT,OUT

def model(tr,ts,cols):
    mu=tr[cols].mean().values
    scale=tr[cols].std().values
    def design(d):
        return np.column_stack((np.ones(len(d)),(d[cols].values-mu)/scale))
    def loss(theta,x,y,lt):
        sig=np.exp(theta[-1])
        z=(y-x@theta[:-1])/sig
        return np.where(lt,-log_ndtr(z),0.5*z*z+theta[-1]+0.5*np.log(2*np.pi))
    x=design(tr)
    f=lambda p:loss(p,x,tr.y.values,tr['lt'].values).mean()
    start=np.zeros(x.shape[1]+1)
    start[0]=tr.y.median()
    res=minimize(f,start,method='L-BFGS-B',bounds=[(None,None)]*x.shape[1]+[(-6,5)],
                 options={'ftol':1e-12,'gtol':1e-7,'maxiter':1000})
    if not res.success:raise RuntimeError((tr.station.iloc[0],res.message))
    assert -5.999<res.x[-1]<4.999
    xx=design(ts)
    return loss(res.x,xx,ts.y.to_numpy(),ts['lt'].to_numpy()),np.exp(xx@res.x[:-1]),res.x

def run():
    d=pd.read_csv(ROOT/'03_data/atlas/processed/hk_river.csv',dtype={'station':str})
    a=d[(d.q_m3s>0)&(d.ss_mgL>0)&((d.cu_ugL>0)|(d.cu_ugL_lt>0))].copy()
    assert not (a.cu_ugL.notna() & a.cu_ugL_lt.notna()).any()
    a['lt']=a.cu_ugL_lt.notna()
    a['y']=np.log(a.cu_ugL.fillna(a.cu_ugL_lt))
    a['q']=np.log(a.q_m3s)
    a['s']=np.log(a.ss_mgL)
    a['yr']=a.date.str[:4].astype(int)
    # Calendar-year split. No screening on validation-period copper magnitude.
    rows=[];pred=[]
    for sta,b in a.groupby('station'):
        tr=b[b.yr<=2020];ts=b[b.yr>=2021].copy()
        ok=(len(tr)>=60 and tr.cu_ugL.count()>=20 and len(ts)>=24 and
            tr[['q','s']].std().min()>0)
        row=dict(station=sta,river=b.river.iloc[0],zone=b.zone.iloc[0],train=len(tr),
                 train_quantified=tr.cu_ugL.count(),test=len(ts),test_censored=ts['lt'].sum(),included=ok)
        if ok:
            for m,cols in [('Q',['q']),('S',['s']),('QS',['q','s'])]:
                vals,med,par=model(tr,ts,cols)
                ts[m+'_nll']=vals;ts[m+'_median']=med
                row[m+'_nll']=vals.mean()
                row[m+'_sigma']=np.exp(par[-1])
                if m=='QS':row['elasticity_Q'],row['elasticity_SS']=par[1:3]/tr[cols].std().values
            row['gain']=row['Q_nll']-row['QS_nll']
            pred.append(ts[['station','date','sample_id','cu_ugL','cu_ugL_lt','Q_nll','S_nll','QS_nll',
                            'Q_median','S_median','QS_median']])
        rows.append(row)
    r=pd.DataFrame(rows)
    r.to_csv(OUT/'hk_sites.csv',index=False)
    p=pd.concat(pred)
    p.to_csv(OUT/'hk_holdout.csv',index=False)
    y=p.groupby([p.date.str[:4],'station'])[['Q_nll','S_nll','QS_nll']].mean()
    y.assign(gain=y.Q_nll-y.QS_nll).to_csv(OUT/'hk_year_site.csv')
    print(len(a),a['lt'].sum(),len(r),r.included.sum(),len(p),p.cu_ugL_lt.count())
    print(r.gain.describe(),(r.gain>0).sum(),(r.S_nll<r.QS_nll).sum())
    print(r[r.included].groupby('zone').gain.agg(['size','median']))
    print((y.Q_nll-y.QS_nll).groupby(level=0).median())

if __name__=='__main__':run()

