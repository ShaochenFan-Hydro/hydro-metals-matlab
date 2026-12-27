"""Post-hoc checks. Keep instrument data and field measurements separate."""
import numpy as np
import pandas as pd
from match import BASE, ROOT, RAW, record, nearest
from compare import PUBLISHED

def field_check(samples):
    sources = []
    for yr,folder in [(23,ROOT/'03_data/clark/raw'),(24,RAW)]:
        x = pd.read_csv(next(folder.glob(f'FY{yr}*csv')))
        fine = next(c for c in x if 'finer_than' in c.lower())
        x['id'] = f'FY{yr}_line_'+(x.index+2).astype(str)
        sources.append(x[['id','Turbidity_Field',fine,'Copper_wu','Station_ID']].rename(columns={fine:'fine_pct'}))
    z = samples[samples.wy>=2023].merge(pd.concat(sources),on='id',validate='one_to_one')
    assert len(z)==64 and (z.site==z.Station_ID).all()
    np.testing.assert_allclose(z.U,z.Copper_wu)
    z['delta_FNU'] = z['T']-z.Turbidity_Field
    z['station_T_to_SSC'] = z['T']/z.SSC
    z['field_T_to_SSC'] = z.Turbidity_Field/z.SSC
    for s in ['station','field','SSC']:
        z['U_from_'+s] = np.nan
    for name,coeffs in PUBLISHED.items():
        pick = z.name==name
        for var,label in [('T','station'),('Turbidity_Field','field'),('SSC','SSC')]:
            a,b,k = coeffs['SSC' if var=='SSC' else 'T']
            z.loc[pick,'U_from_'+label] = np.exp(a)*z.loc[pick,var]**b*k
    z.to_csv(BASE/'field_check.csv',index=False)
    rows=[]
    for name in PUBLISHED:
        subset = z[z.name==name].dropna(subset=['T','Turbidity_Field','Q'])
        for years in [[2023],[2024],[2023,2024]]:
            a = subset[subset.wy.isin(years)]
            for src in ['station','field','SSC']:
                err = a['U_from_'+src]-a.U
                rows.append({'name':name,'years':','.join(map(str,years)),'n':len(a),'source':src,
                             'MAE':err.abs().mean(),'bias':err.mean(),'MedAE':err.abs().median()})
    pd.DataFrame(rows).to_csv(BASE/'field_metrics.csv',index=False)
    print(pd.DataFrame(rows).pivot(index=['name','years','n'],columns='source',values='MAE').round(2))

def verify_release(samples):
    ell = pd.read_csv(next(RAW.glob('Ellison_*.csv'))).rename(columns={'Site.no':'site','Cu.total.ugL':'U_ref',
                  'Cu.filtered.ugL':'F_ref','SSC.mgL':'SSC_ref','Turbidity.FNU':'T_ref','Turbidity.R':'T_ref_flag'})
    ell['date']=pd.to_datetime(ell['Sample.dt']).dt.strftime('%Y-%m-%d')
    ell['time']=pd.to_datetime(ell['Sample.tm'],format='%H:%M').dt.strftime('%H:%M:%S')
    cols=['site','date','time','U_ref','F_ref','SSC_ref','T_ref','T_ref_flag']
    a = ell[ell.U_ref.notna()][cols].merge(samples,on=['site','date','time'],how='left',validate='one_to_one')
    a.to_csv(BASE/'ellison_check.csv',index=False)
    for c in ['U','F','SSC']:
        d=(a[c]-a[c+'_ref']).abs().dropna()
        print(c,'Ellison vs included',len(d),'nonzero differences',(d>1e-7).sum())
    event = a[(a.site==12324200)&a.date.between('2020-05-19','2020-05-21')]
    assert len(event)==3
    for c in ['U','F','SSC','T']:
        np.testing.assert_allclose(event[c],event[c+'_ref'])

def checks(samples,pr,coefs):
    # The paired timestamps are local plus recorded offsets. Test the civil clock separately.
    tz = pd.to_datetime(samples.date+' '+samples.time).dt.tz_localize('America/Denver')
    local = tz.dt.tz_convert('UTC').dt.tz_localize(None)
    wrong = samples[pd.to_datetime(samples.utc)!=local].copy()
    assert len(wrong)==4 and wrong['T'].isna().all()
    out=[]
    for i,r in wrong.iterrows():
        rec = record(str(r.site),int(r.wy))
        q = nearest(pd.DataFrame({'utc':[local[i]]}),rec,'Q','nearest',7.5)[0][0]
        change = dict(name=r['name'],date=r.date,time=r.time,zone=r.zone,recorded_Q=r.Q,civil_Q=q)
        for model in ['Q','QS']:
            b = coefs[(coefs.name==r['name']) & (coefs.model==model)].iloc[0]
            def err(flow):
                return abs(r.U-np.exp(b.intercept+b.Q*np.log(flow)+np.nan_to_num(b.SSC)*np.log(r.SSC)))
            change['delta_MAE_'+model]=(err(q)-err(r.Q))/sum(pr.name==r['name'])
        out.append(change)
    print(pd.DataFrame(out).round(4).to_string(index=False))
    pd.DataFrame(out).to_csv(BASE/'timezones.csv',index=False)
    # Analysis conditional on a proportional change in Q. This is not an event classification.
    t=pr.merge(samples[['site','id','Q_change_12h']],on=['site','id'],validate='one_to_one')
    t['abs_Q_change']=t.Q_change_12h.abs()
    t['gain']=(t.obs-t.p_Q).abs()-(t.obs-t.p_QS).abs()
    t['change_bin']=pd.cut(t.Q_change_12h,[-np.inf,-.1,.1,np.inf],labels=['declining','within_10pct','rising'])
    a=t.groupby(['name','change_bin'],observed=True).gain.agg(['size','median','mean'])
    a.to_csv(BASE/'flow_changes.csv')
    omit=pd.read_csv(BASE/'omit_year_all.csv')
    y=omit.query("clock=='nearest' and family=='flow' and target=='U' and baseline=='Q' and new=='QS'")
    y=y.pivot(index='name',columns='omitted_wy',values='gain')
    y.to_csv(BASE/'omit_year.csv')
    print(y.round(2))

if __name__=='__main__':
    a=pd.read_csv(BASE/'paired.csv')
    field_check(a)
    verify_release(a)
    filt="clock=='nearest' and family=='flow' and target=='U'"
    checks(a,pd.read_csv(BASE/'predictions.csv').query(filt),pd.read_csv(BASE/'coefficients.csv').query(filt))
