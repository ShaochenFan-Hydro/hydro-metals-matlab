"""Regression checks for reported numbers. These are not field performance criteria."""
import json,sys,platform
from pathlib import Path
import numpy as np
import pandas as pd
import scipy,matplotlib
from observations import ROOT,OUT
audit=ROOT/'07_audit'
audit.mkdir(exist_ok=True)
def read(name):return pd.read_csv(OUT/(name+'.csv'))
def run():
    verified={}
    def expect(label,value,ref,tol=1e-6):
        if not np.isfinite(value) or abs(value-ref)>tol:
            raise AssertionError(f'{label}: {value}, expected {ref} ± {tol}')
        verified[label]=float(value)
    r=pd.read_csv(ROOT/'01_literature/evidence.csv')
    expect('literature_records',r.id.nunique(),35)
    expect('fulltext_passages',sum(r.scope=='F'),11)
    d=read('us_pairs')
    expect('US_main_pairs',len(d),143)
    expect('US_F_gt_U',(d.F>d.U).sum(),1)
    expect('US_duplicate_times',d.duplicated(['site','date','time']).sum(),0)
    expect('US_concentration_instant_conversion',max(abs(d.instant_g_s-.001*d.Q*d.U)),0)
    p=read('us_predictions')
    assert not set(p.id)&set(d[d.wy<=2018].id)
    dl=p[(p.site==12324200)&(p.source=='WQP2')]
    for k,a in [('Q_only',54.398037),('S_only',26.566558),('QS',30.892338)]:
        expect('DL_MAE_'+k,abs(dl[k]-dl.U).mean(),a)
    au=read('us_alt_00060')
    expect('US_alt_pairs',len(au),42)
    for k,v in [(12323800,4.611548),(12324400,22.094815)]:
        x=au[au.site==k];expect('alt_QS_MAE_'+str(k),abs(x.QS-x.U).mean(),v)
    assert not set(au.id)&set(d.id)
    h=read('hk_sites')
    expect('HK_sites',h.included.sum(),48)
    expect('HK_improved',(h.gain>0).sum(),29)
    expect('HK_median_gain',h.gain.median(),.017438,.00001)
    expect('HK_annual_reweightings',len(read('hk_year_resampling')),3125)
    expect('HK_left_test',read('hk_holdout').cu_ugL_lt.count(),1119)
    expect('HK_improved_seasonal',(read('hk_season').gain_seasonal>0).sum(),31)
    hr=read('hk_rain_check')
    expect('HK_rain_unimproved',(hr.QSR>hr.QS).sum(),3)
    a=pd.read_csv(ROOT/'03_data/atlas/processed/pearl_2017.csv')
    expect('PRE_paired',a.cu_Rreact_Lkg.count(),20)
    expect('PRE_Cu_median',a.cu_Rreact_Lkg.median(),54169.04,.01)
    t=read('transport_check').set_index('case')
    expect('benchmarks',len(t),16)
    expect('metal_budget_max_abs_kg',abs(t.exported+t.water+t.bed-1).max(),0,1e-10)
    expect('sediment_budget_max_abs_kg',t.max_abs_sederr_kg.max(),0,1e-7)
    expect('ref_export_kg',t.loc['base','exported'],.63532)
    expect('advective_centroid_h',t.loc['analytic','centroid_h'],37.5,1e-5)
    expect('smoothed_below_threshold',t.loc['dailyQ','exported']-t.loc['dailyQ_no_resusp','exported'],0,1e-10)
    m=ROOT/'02_models/checks/results'
    expect('SWAT_test_days',len(pd.read_csv(m/'swat_hru1_1979.csv')),365)
    expect('PHREEQC_n',len(pd.read_csv(m/'phreeqc_zinc.csv')),26)
    expect('WAQTEL_archived_references',len(pd.read_csv(m/'waqtel_reference.csv')),3)
    summary={'platform':platform.system()+' '+platform.machine(),'python':sys.version.split()[0],
             'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,
             'matplotlib':matplotlib.__version__,'passed':len(verified),'observed':verified}
    (audit/'checks.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print(len(verified),'checks passed')
if __name__=='__main__':run()

