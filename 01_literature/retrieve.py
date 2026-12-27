"""Capture OpenAlex title-search results as citation metadata only."""
from pathlib import Path
from datetime import datetime, timezone
import requests,csv,json,time,os,sys
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
BASE=Path(__file__).resolve().parent
OUT=BASE/'index'
QUERIES=[
('Q1','SWAT metal',9),
('Q2','trace metal river modelling',8),
('Q3','cadmium estuary',10),
('Q4','trace metals estuarine mixing',8),
('Q5','trace metals flood river',8),
('Q6','trace metals Yangtze estuary',8),
('Q7','copper river stormflow',6),
('Q8','suspended metals partitioning river',8),
('Q9','trace metals Pearl River estuary',8),
('Q10','SWAT-HM',6),
('Q11','turbidity surrogate metals',5),
('Q12','copper speciation estuarine',6),
('Q13','river metals hydrodynamic',6),
]
def get(q):
    code,terms,n=q
    params=dict(filter=f'title.search:{terms},has_doi:true,to_publication_date:2026-12-27',
                per_page=n,select='id,doi,title,publication_year,primary_location,open_access,authorships,is_retracted,type')
    url='https://api.openalex.org/works'
    for i in range(3):
        try:
            r=requests.get(url,params=params,timeout=25)
            r.raise_for_status()
            obj=r.json()
            break
        except Exception as e:
            if i==2: raise
            time.sleep(4*(i+1))
    rows=[]
    for j,x in enumerate(obj['results'],1):
        src=x['primary_location'] or {}
        rows.append({'code':f'{code}.{j:02d}','doi':x['doi'].split('doi.org/')[-1].lower(),'year':x['publication_year'],'title':x['title'],'venue':(src.get('source') or {}).get('display_name'),'type':x['type'],'is_retracted':x['is_retracted'],'openalex_id':x['id'],'oa_url':x['open_access']['oa_url'],'first_author': x['authorships'][0]['author']['display_name'] if x['authorships'] else ''})
    print(code, len(rows))
    return (dict(query_id=code,title_terms=terms,cutoff='2026-12-27',order='API default',max_retrieved=n,total_matched=obj['meta']['count'],retrieved=len(rows),requested_url=r.url,utc=datetime.now(timezone.utc).isoformat()),rows)
def write(fn,ls):
    with (OUT/f'{fn}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ls[0]));w.writeheader();w.writerows(ls)
if __name__=='__main__':
    if '--refresh' in sys.argv:
        OUT=BASE/'refresh'
    else:
        if (OUT/'queries.csv').exists():
            raise SystemExit('Snapshot already present. Use --refresh to create a separate snapshot.')
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as t:
        items=list(t.map(get,QUERIES))
    write('queries',[x[0] for x in items]);write('records',[r for _,rows in items for r in rows])
