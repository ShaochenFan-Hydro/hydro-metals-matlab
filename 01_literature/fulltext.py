"""Archive open publications only. Default is hash verification, downloads are explicit."""
from pathlib import Path
import sys,csv,hashlib,requests,time,fitz
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
urls={
'L05':('USGS','https://pubs.usgs.gov/sir/2023/5021/sir20235021.pdf'),
'L09':('MDPI','https://www.mdpi.com/2076-3298/5/4/48/pdf','https://mdpi-res.com/d_attachment/environments/environments-05-00048/article_deploy/environments-05-00048.pdf'),
'L10':('MDPI','https://www.mdpi.com/2073-4441/17/13/1876/pdf','https://mdpi-res.com/d_attachment/water/water-17-01876/article_deploy/water-17-01876.pdf'),
'L12':('Copernicus','https://hess.copernicus.org/articles/8/135/2004/hess-8-135-2004.pdf'),
'L15':('Springer Nature / PMC','https://pmc-oa-opendata.s3.amazonaws.com/PMC7320025.1/PMC7320025.1.pdf','https://europepmc.org/articles/PMC7320025?pdf=render','https://pmc.ncbi.nlm.nih.gov/articles/PMC7320025/pdf/41598_2020_Article_67279.pdf','https://www.nature.com/articles/s41598-020-67279-w.pdf'),
'L24':('MDPI','https://www.mdpi.com/2073-4441/12/5/1345/pdf','https://mdpi-res.com/d_attachment/water/water-12-01345/article_deploy/water-12-01345.pdf'),
'L27':('USGS','https://pubs.usgs.gov/of/2024/1049/ofr20241049.pdf'),
'L31':('MDPI','https://mdpi-res.com/d_attachment/jmse/jmse-14-02222/article_deploy/jmse-14-02222.pdf')}
def get(k):
    owner,*locations=urls[k]
    for url in locations:
        try:
            r=requests.get(url,timeout=28)
            r.raise_for_status()
            data=r.content
            assert data.startswith(b'%PDF')
            with fitz.open(stream=data,filetype='pdf') as p:
                pages=len(p)
                assert pages>=3
                print(k,pages,p[0].get_text()[:120])
            (OUT/f'{k}.pdf').write_bytes(data)
            return dict(id=k,host=owner,url=url,redirected_to=r.url,utc=datetime.now(timezone.utc).isoformat(),pages=pages,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        except Exception as e:print('Skipped',k,url,str(e)[:120])
if __name__=='__main__':
    if '--refresh' in sys.argv or '--initial' in sys.argv:
        OUT=ROOT/('refresh/fulltext' if '--refresh' in sys.argv else 'fulltext')
        OUT.mkdir(parents=True, exist_ok=True)
        if (OUT/'manifest.csv').exists():raise SystemExit('A manifest already exists. Preserve the existing copy or use a new refresh directory.')
        with ThreadPoolExecutor(4) as ex: items=[o for o in ex.map(get,urls) if o]
        if not items:raise SystemExit('No files archived')
        with (OUT/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
    else:
        for r in csv.DictReader((ROOT/'fulltext'/'manifest.csv').open(encoding='utf-8-sig')):
            assert hashlib.sha256((ROOT/'fulltext'/(r['id']+'.pdf')).read_bytes()).hexdigest()==r['sha256']
            print('OK',r['id'])
