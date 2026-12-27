import csv,json,time,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
BASE=Path(__file__).resolve().parent
ROWS=list(csv.DictReader((BASE/'index'/'records.csv').open(encoding='utf-8-sig')))
SEL=['Q1.06','10.1016/j.jhydrol.2020.124699','Q10.01','Q2.03','10.3133/sir20235021','Q1.07','Q1.08','Q2.04','Q2.05','Q2.02','Q5.01','Q5.02','10.1007/bf00619288','Q3.01','Q3.02','Q4.02','Q9.04','Q9.06','10.1016/0012-821x(78)90043-2','10.1007/s11431-009-0389-5','Modaomen','Liujiaxia','Q8.04','Q13.02','Q2.01','10.1016/j.jhydrol.2018.08.030','10.3133/ofr20241049','10.1016/j.jhazmat.2015.09.060','10.1016/s0304-3800(99)00182-9','WAQTEL','10.3390/jmse14232222','10.1016/j.scitotenv.2011.01.022','10.1007/s11368-016-1646-4','10.1021/es103532a','10.1007/s11270-016-2934-8']
D={r['code']:r['doi'] for r in ROWS}
SELECT={f'L{i:02}':D.get(v,v) for i,v in enumerate(SEL,1)}
def fetch(doi):
    import requests
    for a in range(3):
        try:
            r=requests.get('https://api.crossref.org/works/'+doi,timeout=18)
            r.raise_for_status()
            d=r.json()['message']
            assert d['DOI'].lower()==doi
            return dict(source='Crossref',checked_utc=datetime.now(timezone.utc).isoformat(),**{k:d.get(k) for k in ['DOI','title','author','volume','issue','page','article-number','container-title','publisher','published-print','published-online','published','issued','type','URL','update-to','relation']})
        except Exception as e:
            time.sleep(a+1)
    return None
def fetch_one(pair):
    c,doi=pair
    if not doi.startswith('10.'):return
    d=fetch(doi)
    if not d:print('Unavailable',c,doi);return
    print(c,d['published-print'] or d['published'],d['title'][0],d['DOI'])
    (OUT/(c+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    OUT=BASE/('refresh' if '--refresh' in sys.argv else 'index')/'crossref'
    OUT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as t:list(t.map(fetch_one,[(k,v) for k,v in SELECT.items() if not (OUT/f'{k}.json').exists()]))
