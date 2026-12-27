"""Offline build. Run from any directory. Never downloads or edits original inputs."""
import argparse,sys,subprocess,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--engines',action='store_true',help='Run previously fetched SWAT+ and PHREEQC tests (Windows x64, CPython 3.10)')
parser.add_argument('--pdf',action='store_true',help='Also print local HTML using Chromium/Chrome')
arg=parser.parse_args()
if arg.engines and (os.name!='nt' or sys.version_info[:2]!=(3,10)):
    parser.error('--engines requires Windows x64 CPython 3.10 for these previously fetched examples')
def execute(path,*extra):
    print('>>>',path,flush=True)
    subprocess.run([sys.executable,'-B','-X','utf8',str(ROOT/path),*extra],cwd=ROOT,check=True,
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1'))
execute('01_literature/build.py')
if arg.engines:
    execute('02_models/verify_sources.py')
    execute('02_models/checks/waqtel_reference.py')
    execute('02_models/checks/swat_hru.py')
    execute('02_models/checks/phreeqc_zinc.py')
execute('03_data/atlas/prepare.py')
for name in ['observations','hongkong','sensitivity','transport','checks','figures']:
    execute('04_code/'+name+'.py')
execute('11_study/run.py','--full',*(['--pdf'] if arg.pdf else []))
print('Build complete. Report text contains frozen interpretations and must be reviewed after changing inputs.')

