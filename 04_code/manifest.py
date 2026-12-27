"""Write a file inventory only if explicitly requested, otherwise compare to the inventory."""
import argparse,csv,hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'07_audit/manifest.csv'
def listing():
    for f in sorted(ROOT.rglob('*')):
        p=f.relative_to(ROOT)
        if not f.is_file() or f==out or set(p.parts)&{'.git','.venv','__pycache__'} or f.suffix=='.pyc':continue
        yield [p.as_posix(),str(f.stat().st_size),hashlib.sha256(f.read_bytes()).hexdigest()]

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true',help='Replace inventory after deliberately revising the snapshot')
    if ap.parse_args().write:
        rows=list(listing())
        with out.open('w',encoding='utf-8-sig',newline='') as fh:
            w=csv.writer(fh);w.writerow(['file','bytes','sha256']);w.writerows(rows)
        print('files:',len(rows),'bytes:',sum(int(r[1]) for r in rows))
    else:
        with out.open(encoding='utf-8-sig',newline='') as fh:expected=list(csv.reader(fh))[1:]
        current={row[0]:row for row in listing()}
        changes=[row[0] for row in expected if current.get(row[0])!=row]
        if changes:raise SystemExit('Changed or missing: '+str(changes))
        print('Verified',len(expected),'registered files')

