"""Offline computation and manuscript build from the frozen public snapshot."""
import argparse, subprocess, sys, hashlib, json, os
from pathlib import Path
import pandas as pd
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def run(path,*args):
    print(path,flush=True)
    r=subprocess.run([sys.executable,'-B','-X','utf8',str(ROOT/path),*args],
        cwd=ROOT,capture_output=True,encoding='utf8',timeout=420,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
    if r.returncode:
        print(r.stdout,r.stderr)
        r.check_returncode()
    if r.stderr:print(r.stderr,file=sys.stderr)
    if path=='04_code/report.py':print(r.stdout.strip())
def main():
    if not __debug__:raise RuntimeError('Enable Python assertions.')
    cli=argparse.ArgumentParser()
    cli.add_argument('--pdf',action='store_true')
    cli.add_argument('--full',action='store_true',help='Recompute the pilot from the archived data, including hypothetical column and reach examples.')
    opt=cli.parse_args()
    if opt.full:run('10_pilot/run.py')
    a=ROOT/'10_pilot'
    check=json.loads((a/'checks.json').read_text(encoding='utf8'))
    assert check['status']=='passed'
    for f in ['sensors/paired.csv','sensors/predictions.csv','sensors/field_check.csv']:
        assert sha(a/f)==check['results_sha256'][f],f
    for d in json.loads((a/'sensors/sources.json').read_text(encoding='utf8')):
        assert sha(a/'sensors/raw'/d['file'])==d['sha256']
    scripts=['inference/paired_inference.py','diagnosis/diagnose.py','transfer.py','graphics.py']
    for path in scripts:run('11_study/'+path)
    m=pd.read_csv(HERE/'inference/summary.csv')
    s=m.query("station=='both' and wy=='all' and method=='refit'").iloc[0]
    assert (s.n,s.dates,s.rounds,s.d_wins,s.dlog_wins)==(35,21,20,24,26)
    np.testing.assert_allclose([s.MAE_T,s.MAE_SSC,s.d,s.d_median],[22.67,8.11,14.55,3.67],atol=.005)
    d=pd.read_csv(HERE/'results/transfer_rows.csv')
    np.testing.assert_allclose((d.p_T-d.U).abs().mean()-(d.p_SSC-d.U).abs().mean(),s.d,rtol=1e-10)
    u=d[d.window=='AprJun23']
    assert len(u)==7 and u.date.nunique()==4 and (u.S_hat<u.SSC).all() and (u.direct<u.U).all()
    assert abs((u.S_hat/u.SSC).median()-.412)<.0005 and u.support.all()
    i=pd.read_csv(HERE/'diagnosis/instruments.csv')
    j=i[i.date.between('2023-04-01','2023-06-30')]
    assert len(i)==22 and set(j.id)==set(u.id) and (j.error_field<0).all()
    assert len(pd.read_csv(HERE/'diagnosis/particles.csv'))==72
    v=pd.read_csv(HERE/'results/four_sites.csv')
    assert v[v.target=='U'].n.sum()==114
    e=pd.read_csv(HERE/'inference/deletions.csv',dtype={'wy':str})
    assert ((e.wy=='2022')&(e.station=='both')&(e.metric=='d')&(e.method=='refit')&(e.after.between(-1.12,-1.1))).any()
    run('04_code/report.py',*(['--pdf'] if opt.pdf else []))
    tables=sorted(HERE.glob('*/*.csv'))
    status={'passed':True,'samples_tested':35,'days':21,'calibration_n':37,
        'tables':{p.relative_to(HERE).as_posix():sha(p) for p in tables},
        'scripts':{p:sha(HERE/p) for p in scripts},'text':sha(ROOT/'06_report/report_source.txt')}
    (HERE/'checks.json').write_text(json.dumps(status,indent=2),encoding='utf8')
    print('Verified',len(tables),'tables and paired analysis. Review manuscript text again if source data change.')
if __name__=='__main__':main()
