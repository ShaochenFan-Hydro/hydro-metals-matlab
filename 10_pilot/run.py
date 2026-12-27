"""Run the pilot offline from its local sources. Does not invoke the original pipeline."""
import hashlib
import sys
import subprocess
from pathlib import Path
import json
import platform
import numpy as np
import pandas as pd
import scipy
import matplotlib

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
STEPS=['observations/validate.py','sensors/match.py','sensors/compare.py','sensors/diagnostics.py',
       'sensors/plot.py','partition/check.py','mechanism/column.py','reach/run.py','reach/timing.py',
       'reach/controlled.py']

def inputs():
    deps=['05_results/us_pairs.csv','05_results/us_alt_00060.csv','04_code/transport.py','04_code/observations.py',
          '02_models/checks/waqtel_reference.py','03_data/clark/sources.json','10_pilot/sensors/sources.json',
          '10_pilot/partition/source.json']
    return {s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in deps}

def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    frozen=inputs()
    report={'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,
            'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,'input_sha256':frozen,'steps':[]}
    for rel in STEPS:
        print('Running',rel,flush=True)
        proc=subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/rel)],cwd=ROOT,
                            capture_output=True,encoding='utf-8',timeout=300)
        if proc.returncode:
            print(proc.stdout,proc.stderr)
            proc.check_returncode()
        if rel=='mechanism/column.py':
            reference = next(s for s in proc.stdout.splitlines() if s.startswith('TELEMAC_REFERENCE='))
            report['telemac_reference'] = json.loads(reference.split('=',1)[1])
            print(reference,flush=True)
        if 'PLOT_SKIPPED' in proc.stdout:
            report.setdefault('skipped_plots',[]).append(rel)
            print('Keeping existing plot. No compatible CJK font.',flush=True)
        report['steps'].append({'file':rel,'exit_code':proc.returncode,
            'sha256':hashlib.sha256((BASE/rel).read_bytes()).hexdigest(),'stderr_lines':len(proc.stderr.splitlines())})
    assert inputs()==frozen
    pairs=pd.read_csv(BASE/'sensors/paired.csv')
    assert len(pairs)==276 and pairs.Q.count()==271 and pairs.dropna(subset=['Q','T']).shape[0]==108
    assert len(pairs.query('wy==2024 and Q==Q'))==32
    assert pairs.loc[pairs.wy>=2021,'Q'].count()==114
    scores=pd.read_csv(BASE/'sensors/metrics.csv').query("target=='U' and window=='2021-24' and clock=='nearest'")
    table=scores.pivot(index=['family','name','n'],columns='model',values='MAE')
    np.testing.assert_allclose(table.loc['flow'][['Q','SSC','QS']].values,
        [[14.42,7.,7.4],[3.91,3.79,3.70],[14.19,7.04,6.72],[4.72,3.14,2.82]],atol=.005)
    np.testing.assert_allclose(table.loc['sensor'][['SSC','T']].values,[[8.17,22.55],[8.07,22.77]],atol=.005)
    r=pd.read_csv(BASE/'reach/grid.csv')
    assert abs(r.delta_export_kg.iloc[-1]-.016596)<.000001
    m=pd.read_csv(BASE/'mechanism/summary.csv')
    subset=m.query('depth_m==1.2 and SSC0_mg_L==40 and time_h==18').set_index('case')
    assert abs(subset.loc['legacy','bed_cu_pct']-subset.loc['pulse','bed_cu_pct']-12.75)<.005
    report['status']='passed'
    report['results_sha256']={str(p.relative_to(BASE).as_posix()):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted(BASE.glob('*/*.csv')) if not p.name.startswith('Table_')}
    (BASE/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Pilot passed. Result tables:',len(report['results_sha256']))

if __name__=='__main__':
    main()
