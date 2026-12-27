"""Pair lab samples and independent, approved unit values on the same UTC clock."""
from pathlib import Path
import json, hashlib
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
RAW = BASE/'raw'
PRE = ROOT/'05_results'
OBS = BASE.parent/'observations'
SITES = {'12323800':'Galen','12324200':'Deer Lodge','12324400':'Garrison','12340500':'Missoula'}
CFS = .028316846592
KEYS = ['site','id','date','time','zone','U','F','SSC']
OFFSET = {'MDT':6,'MST':7}

def verify():
    files = json.loads((BASE/'sources.json').read_text(encoding='utf8'))
    assert len(files)==len(set(x['file'] for x in files))==43
    for item in files:
        path = RAW/item['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],path

def utc(local,zone):
    assert zone.isin(OFFSET).all(),zone.unique()
    return pd.to_datetime(local,format='mixed')+pd.to_timedelta(zone.map(OFFSET),unit='h')

def samples():
    datasets = []
    for f,tag in [(PRE/'us_pairs.csv','base'),(PRE/'us_alt_00060.csv','WQP_mean'),
                  (OBS/'historical_unmatched.csv','WQP_noQ'),(OBS/'pairs_2021_22.csv','WQP_2122')]:
        x = pd.read_csv(f,dtype={'site':str})[KEYS].copy()
        x['origin'] = np.where(x.id.str.startswith('FY23_'),'FY23',tag)
        datasets.append(x)
    raw = pd.read_csv(next(RAW.glob('FY24_*.csv')),dtype=str)
    z = raw[raw.Station_ID.isin(SITES)].copy()
    z['id'] = 'FY24_line_'+(z.index+2).astype(str)
    cols = ['Copper_wu','Copper_wf','Suspended_Sediment_Concentration']
    # King WY2024 provides flags for both copper fractions but no SSC flag column.
    flags = ['RC_'+col for col in cols if 'RC_'+col in z]
    assert set(flags)=={'RC_Copper_wu','RC_Copper_wf'}
    vals = z[cols].apply(pd.to_numeric,errors='coerce')
    z['keep'] = z.Sample_Type.eq('Environmental') & z[flags].isna().all(axis=1) & vals.gt(0).all(axis=1)
    z[['id','Station_ID','Date','Time','Time_Zone','Sample_Type',*flags,*cols,'keep']].to_csv(BASE/'screen_2024.csv',index=False)
    z = z[z.keep].rename(columns=dict(zip(['Station_ID','Date','Time','Time_Zone',*cols],['site','date','time','zone','U','F','SSC'])))[KEYS].copy()
    z['date'] = pd.to_datetime(z.date,format='mixed').dt.strftime('%Y-%m-%d')
    z['origin']='FY24'
    df = pd.concat([*datasets,z],ignore_index=True)
    for v in ['U','F','SSC']:
        df[v] = pd.to_numeric(df[v])
        assert df[v].gt(0).all()
    df['time'] = pd.to_datetime(df.date+' '+df.time,format='mixed').dt.strftime('%H:%M:%S')
    df['utc'] = utc(df.date+' '+df.time,df.zone)
    df['name'] = df.site.map(SITES)
    d = pd.to_datetime(df.date)
    df['wy'] = d.dt.year + (d.dt.month>=10)
    df['month'] = d.dt.month
    assert df[df.origin=='FY24'].wy.eq(2024).all()
    assert df[df.wy<=2022].groupby('site').size().to_dict()==dict(zip(SITES,[55,56,60,41]))
    assert not df.duplicated(['site','utc']).any() and not df.duplicated(['site','id']).any()
    return df.sort_values(['site','utc']).reset_index(drop=True)

def record(site,year):
    f = RAW/f'{site}_{year}.rdb.gz'
    x = pd.read_csv(f,comment='#',sep='\t',dtype=str).iloc[1:].copy()
    assert x.site_no.eq(site).all()
    z = pd.DataFrame({'utc':utc(x.datetime,x.tz_cd),'local':x.datetime,'zone':x.tz_cd})
    for key,name,unit in [('00060','Q',CFS),('63680','T',1.)]:
        names = [k for k in x if k.endswith('_'+key)]
        if not names:
            assert name=='T'
            z[name] = np.nan
            continue
        assert len(names)==1,(f,names)
        col = names[0]
        ok = x[col+'_cd'].isin(['A','A:R'])
        val = pd.to_numeric(x[col],errors='coerce')
        z[name] = val.where(ok & val.gt(0))*unit
    z = z.sort_values('utc').reset_index(drop=True)
    assert z.utc.is_unique, f
    return z

def nearest(rows,rec,k,direction,tolerance,lag_hours=0):
    source = rec[['utc',k]].dropna().rename(columns={'utc':'stamp'})
    left = rows[['utc']].copy()
    left['utc'] -= pd.Timedelta(hours=lag_hours)
    res = pd.merge_asof(left,source,left_on='utc',right_on='stamp',direction=direction,
                        tolerance=pd.Timedelta(minutes=tolerance))
    return res[k].values, (res.stamp-res.utc).dt.total_seconds().values/60

def main():
    verify()
    data = samples()
    coverage = []
    frames = []
    for site,name in SITES.items():
        for year in range(2016,2025):
            block = data[(data.site==site)&(data.wy==year)].copy()
            rec = record(site,year)
            for key in ('Q','T'):
                for prefix,method,tol in [('','nearest',7.5),('past_','backward',15)]:
                    value,offset = nearest(block,rec,key,method,tol)
                    block[prefix+key] = value
                    block[prefix+key+'_offset_min'] = offset
            for delta in (6,-6):
                label = 'before6h' if delta>0 else 'after6h'
                block['Q_'+label] = nearest(block,rec,'Q','nearest',7.5,delta)[0]
            samples_both = block[['Q','T']].notna().all(axis=1)
            coverage.append(dict(site=site,name=name,wy=year,n_samples=len(block),
                                 n_Q=block.Q.count(),n_T=block['T'].count(),n_both=samples_both.sum(),
                                 n_Q_records=rec.Q.count(),n_T_records=rec['T'].count(),
                                 n_both_past=block[['past_Q','past_T']].notna().all(axis=1).sum()))
            if len(block): frames.append(block)
            if site=='12324200' and year==2020:
                event=rec[rec.local.between('2020-05-18','2020-05-22 23:59')].copy()
                assert event.zone.eq('MDT').all()
                event.to_csv(BASE/'may2020.csv',index=False)
    joined = pd.concat(frames,ignore_index=True)
    assert len(joined)==len(data)
    joined['Q_change_12h'] = joined.Q_after6h/joined.Q_before6h-1
    joined['diff_U_F'] = joined.U-joined.F
    joined['UF_reversed'] = joined.U.lt(joined.F)
    joined.to_csv(BASE/'paired.csv',index=False)
    coverage=pd.DataFrame(coverage)
    coverage.to_csv(BASE/'coverage.csv',index=False)
    print(coverage.groupby('name').sum(numeric_only=True).drop(columns='wy'))
    print(joined[(joined.name=='Deer Lodge')&joined.date.between('2020-05-18','2020-05-22')][['date','time','U','F','SSC','Q','T','Q_change_12h']])

if __name__=='__main__':
    main()
