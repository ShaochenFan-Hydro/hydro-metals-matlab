"""Fixed temporal holdouts, with identical train/test rows for each model family."""
import numpy as np
import pandas as pd
from match import BASE

# Ellison et al. (2023), table 8 (SSC), table 9 FIRST two groups (turbidity).
PUBLISHED = {
    'Deer Lodge':{'SSC':(1.277,.764,1.035),'T':(1.877,.810,1.062)},
    'Garrison':{'SSC':(1.111,.816,1.013),'T':(1.039,1.030,1.013)}}
FEATURES = {'Q':['Q'], 'SSC':['SSC'],'QS':['Q','SSC'],
            'Q_season':['Q','sin','cos'],'QS_season':['Q','SSC','sin','cos'],
            'T':['T'],'QT':['Q','T']}
WINDOWS = {'2021-22':(2021,2022),'2023':(2023,2023),'2024':(2024,2024),
           '2021-24':(2021,2024),'2021':(2021,2021),'2022':(2022,2022)}

def mat(df,cols):
    return np.column_stack([np.ones(len(df))]+[df[c] if c in ['sin','cos'] else np.log(df[c]) for c in cols])

def predict(df):
    rows,coefs=[],[]
    for clock in ['nearest','past']:
        d = df.copy()
        if clock=='past':
            d['Q'],d['T'] = d.past_Q,d.past_T
        d['sin']=np.sin(d.month*2*np.pi/12)
        d['cos']=np.cos(d.month*2*np.pi/12)
        for name,station in d.groupby('name'):
            for family in ['flow','sensor']:
                if family=='sensor' and name not in PUBLISHED: continue
                required=['Q','SSC']+(['T'] if family=='sensor' else [])
                complete=station.dropna(subset=required)
                train=complete[complete.wy<=2020]
                test=complete[complete.wy>=2021]
                assert len(train)>=10 and not set(train.id)&set(test.id)
                for target in ('U','F'):
                    key={'clock':clock,'family':family,'name':name,'target':target,'ntrain':len(train)}
                    z=test[['site','id','wy','date','time','Q','SSC','T']].assign(**key)
                    z['obs']=test[target]
                    for c in required:
                        z['outside_'+c]=~test[c].between(train[c].min(),train[c].max())
                    for model,cols in FEATURES.items():
                        if 'T' in cols and family=='flow': continue
                        X=mat(train,cols)
                        b,_,rank,_=np.linalg.lstsq(X,np.log(train[target]),rcond=None)
                        assert rank==X.shape[1]
                        z['p_'+model]=np.exp(mat(test,cols)@b)
                        coefs.append({**key,'model':model,**dict(zip(['intercept']+cols,b))})
                    if target=='U' and family=='sensor':
                        for c,(a,b,bcf) in PUBLISHED[name].items():
                            z['p_published_'+c]=np.exp(a)*test[c]**b*bcf
                    rows.append(z)
    preds=pd.concat(rows,ignore_index=True)
    preds.to_csv(BASE/'predictions.csv',index=False)
    pd.DataFrame(coefs).to_csv(BASE/'coefficients.csv',index=False)
    return preds

def evaluate(p):
    scores,changes,drop_year=[],[],[]
    groups=['clock','family','name','target','ntrain']
    for vals,d in p.groupby(groups):
        for w,(a,b) in WINDOWS.items():
            h=d[d.wy.between(a,b)]
            if not len(h): continue
            key=dict(zip(groups,vals),window=w,n=len(h))
            residual={}
            for c in h:
                if not c.startswith('p_') or h[c].isna().all(): continue
                err=h[c]-h.obs
                assert np.isfinite(err).all()
                residual[c[2:]]=err.abs()
                scores.append({**key,'model':c[2:],'MAE':err.abs().mean(),'MedAE':err.abs().median(),
                               'bias':err.mean(),'RMSE':np.sqrt(np.mean(err**2))})
            for first,second in [('Q','QS'),('SSC','QS'),('Q_season','QS_season'),('Q','SSC'),
                                 ('Q','T'),('Q','QT'),('T','QT'),('SSC','T'),('published_SSC','published_T')]:
                if second not in residual: continue
                g=residual[first]-residual[second]
                i=g.abs().idxmax()
                if w=='2021-24':
                    for yr in sorted(h.wy.unique()):
                        kept=g[h.wy!=yr]
                        drop_year.append({**key,'baseline':first,'new':second,'omitted_wy':yr,
                                          'n_remaining':len(kept),'gain':kept.mean()})
                changes.append({**key,'baseline':first,'new':second,'gain':g.mean(),'wins':(g>0).sum(),
                                'median_gain':g.median(),'influential_date':h.loc[i,'date'],
                                'gain_no_largest_abs':g.drop(i).mean(),'min_loo_gain':(g.sum()-g.max())/(len(g)-1) if len(g)>1 else None,
                                'max_loo_gain':(g.sum()-g.min())/(len(g)-1) if len(g)>1 else None})
    scores=pd.DataFrame(scores)
    scores.to_csv(BASE/'metrics.csv',index=False)
    pd.DataFrame(changes).to_csv(BASE/'changes.csv',index=False)
    pd.DataFrame(drop_year).to_csv(BASE/'omit_year_all.csv',index=False)
    m=scores[(scores.clock=='nearest') & (scores.target=='U') & scores.window.isin(['2021-22','2023','2024','2021-24'])]
    print(m.pivot(index=['family','name','window','ntrain','n'],columns='model',values='MAE').round(2).to_string())

if __name__=='__main__':
    evaluate(predict(pd.read_csv(BASE/'paired.csv')))
