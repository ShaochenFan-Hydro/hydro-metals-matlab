"""Optional fetch of public USGS raw files. Frozen downloads are never overwritten."""
import concurrent.futures as cf
import datetime as dt
import gzip
import hashlib
import json
import time
from pathlib import Path
import requests

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"
CATALOG = ('https://waterservices.usgs.gov/nwis/site/?format=rdb&sites=12324200,12324400,12323800,12340500'
           '&seriesCatalogOutput=true&parameterCd=00060,63680&siteStatus=all')
ITEMS = {'FY24':'693b3f60d4be0227fbb5a07b','Ellison':'64879df5d34ef77fcafe1cd1'}

def acquire(pair):
    filename, url = pair
    path = RAW / filename
    if not path.exists():
        for attempt in range(3):
            try:
                r = requests.get(url,timeout=(12,90))
                r.raise_for_status()
                b = r.content
                if filename.endswith('.json'):
                    assert json.loads(b)['files']
                elif '.rdb' in filename:
                    assert b'agency_cd\tsite_no' in b and b'\nUSGS\t' in b
                else:
                    assert b'<html' not in b[:300].lower() and len(b)>500
                if filename.endswith('.gz'):
                    b = gzip.compress(b, mtime=0)
                path.write_bytes(b)
                print('Saved',filename,len(b),flush=True)
                break
            except Exception as e:
                if attempt == 2:
                    print('ERROR',filename,str(e),flush=True)
                    return None
                time.sleep(2+attempt*3)
    content = path.read_bytes()
    return dict(file=filename,source=url,bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),
                saved_utc=dt.datetime.fromtimestamp(path.stat().st_mtime,dt.timezone.utc).isoformat())

def main():
    RAW.mkdir(exist_ok=True)
    manifest = BASE/'sources.json'
    if manifest.exists():
        saved = json.loads(manifest.read_text(encoding='utf8'))
        assert len(saved)==43
        for entry in saved:
            if not (RAW/entry['file']).exists():
                raise FileNotFoundError("Fetch a new snapshot in a separate folder. Preserve sources.json.")
            assert hashlib.sha256((RAW/entry['file']).read_bytes()).hexdigest()==entry['sha256'],entry['file']
        print("Existing snapshot checked. For a new one run a copy of fetch.py in a fresh folder.")
        return
    items = [('usgs_catalog.rdb',CATALOG)]
    for tag,ident in ITEMS.items():
        items.append((tag+'.json','https://www.sciencebase.gov/catalog/item/'+ident+'?format=json'))
    for year in [2021,2022,2023,2024,2019,2020,2018,2017,2016]:
        for s in ['12324200','12324400','12323800','12340500']:
            url=(f'https://nwis.waterservices.usgs.gov/nwis/iv/?format=rdb&sites={s}'
                 f'&startDT={year-1}-10-01&endDT={year}-09-30&parameterCd=00060,63680&siteStatus=all')
            items.append((f'{s}_{year}.rdb.gz',url))
    with cf.ThreadPoolExecutor(4) as pool:
        work = [pool.submit(acquire,pair) for pair in items]
        for tag in ITEMS:
            md=work[list(ITEMS).index(tag)+1].result()
            if not md:
                continue
            obj=json.loads((RAW / md['file']).read_bytes())
            for f in obj['files']:
                print(tag,f['name'],f.get('size'),flush=True)
                n = f['name']
                if n.lower().endswith(('.xml','.csv')) and f.get('size',0)<2500000:
                    assert n==Path(n).name
                    work.append(pool.submit(acquire,(tag+'_'+n,f['url'])))
        done=[task.result() for task in work]
    assert all(done) and len(done)==43, 'Missing files. Re-run fetch.py to retry.'
    manifest.write_text(json.dumps(done,indent=2),encoding='utf8')
if __name__=='__main__':
    main()
