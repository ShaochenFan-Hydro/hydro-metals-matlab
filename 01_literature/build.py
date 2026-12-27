"""Rebuild the curated reading list and screen record from the immutable local snapshot."""
from pathlib import Path
import csv,html,json,hashlib,re
from collections import defaultdict,Counter
from verify_doi import ROWS,SELECT,SEL
BASE=Path(__file__).resolve().parent
def read_table(name):
    p=BASE/name
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='|' if p.suffix=='.psv' else ','))
def save_csv(name,rows):
    with (BASE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(name,lines):
    (BASE/name).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def meta(c):
    if c in ('L21','L22','L30'):
        base={
          'L21':('article','廖宝淦 刘秋辛 贾珍珍 李适宇 胡嘉镗','珠江口磨刀门水体中重金属分布、分配特征及其影响因素','海洋环境科学',2021,'40','1','8-15',''),
          'L22':('article','樊新建 贾昊 王彦虎 马海华 程扬威 赵亚萍 刘刚','基于二维模型的挟沙水流重金属运移数值模拟','水生态学杂志',2026,'47','2','224-234','10.15928/j.1674-3075.202310210291'),
          'L30':('inproceedings','Amama, Zied and Taccone, Florent and Ciffroy, Philippe','Micropollutant and sediment interaction models using WAQTEL-MICROPOL module','Proceedings of the XXVIIIth TELEMAC User Conference',2022,'','','237-245','')}
        typ,authors,title,journal,yr,vol,issue,pages,doi=base[c]
        family=authors.split()[0].strip(',')
        if c!='L30': authors=authors.replace(' ',' and ')
        check={'L21':'期刊 PDF 首页；DOI 未核实','L22':'期刊网页及页面标注 DOI；网络首发 2024','L30':'BAW HENRY 存档号 20.500.11970/110863'}[c]
    else:
        rec=json.loads((BASE/'index/crossref'/f'{c}.json').read_text(encoding='utf-8'))
        yr=(rec['published-print'] or rec['published'])['date-parts'][0][0]
        doi=rec['DOI']
        assert doi.lower()==SELECT[c]
        title=html.unescape(rec['title'][0]);journal=html.unescape(rec['container-title'][0])
        vol=rec['volume'] or '';issue=rec['issue'] or '';pages=rec['page'] or rec['article-number'] or ''
        typ='techreport' if c in ('L05','L27') else 'article'
        if typ=='techreport':issue={'L05':'2023-5021','L27':'2024-1049'}[c]
        authors=' and '.join(', '.join(str(n) for n in [a['family'].rstrip(','),a.get('suffix'),a.get('given')] if n) for a in rec['author'])
        family=rec['author'][0]['family']
        check='Crossref DOI 元数据'
        if c=='L23':
            family='Wang Danyang'
            authors=' and '.join('{'+a['given']+' '+a['family']+'}' for a in rec['author'])
            check+='，保留登记顺序，姓与名待复核'
        if c=='L20':check+='（英文版本），查阅中文刊文'
    return dict(first_author=family,authors=authors,year=yr,title=title,venue=journal,volume=vol,issue=issue,pages_or_article=pages,doi=doi,kind=typ,metadata_check=check)
def bib(r):
    t=r['kind'];code=r['id']
    ven={'article':'journal','inproceedings':'booktitle','techreport':'type'}[t]
    pairs=dict(author=r['authors'],title='{'+r['title']+'}',year=r['year'],**{ven:r['venue']},volume=r['volume'],number=r['issue'],pages=r['pages_or_article'].replace('-','--'),doi=r['doi'],url='https://doi.org/'+r['doi'] if r['doi'] else r['source_url'])
    if t=='techreport':pairs['institution']='U.S. Geological Survey'
    if t=='inproceedings':pairs['publisher']='EDF Direction Recherche et Développement'
    escape=lambda v: str(v).replace('&',r'\&').replace('%',r'\%')
    return '@'+t+'{'+code+',\n'+',\n'.join('  '+k+' = {'+escape(v)+'}' for k,v in pairs.items() if v)+'\n}\n'
extract=read_table('index/extraction.psv')
assert [r['id'] for r in extract]==list(SELECT)
extra={k:r['code'] for r in read_table('index/supplement.psv') for k in r['included_ids'].split()}
exclude={k:(r['code'],r['reason']) for r in read_table('index/screen_out.psv') for k in r['records'].split()}
pdfs=[r for r in read_table('fulltext/manifest.csv') if (BASE/'fulltext'/(r['id']+'.pdf')).is_file()]
for r in pdfs:
    p=BASE/'fulltext'/(r['id']+'.pdf')
    if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:raise ValueError(p)
idx={q:f'L{n:02d}' for n,q in enumerate(SEL,1) if q.startswith('Q')}
assert not (set(extra)&set(idx.values())) and set(extra)|set(idx.values())==set(SELECT)
seen={};audit=[]
for r in ROWS:
    k=r['code'];doi=r['doi'];ref=idx.get(k,'')
    if doi in seen:
        reason='重复，已见 '+seen[doi];tag='D';ref=idx.get(seen[doi],'')
    elif ref:
        tag='I';reason='进入核心证据表'
        assert r['is_retracted']=='False'
    else:
        tag,reason=exclude[k]
    seen.setdefault(doi,k)
    audit.append(dict(record=k,doi=doi,title=r['title'],decision=tag,reason=reason,ref=ref))
assert len(ROWS)==len(idx)+len(exclude)+len(ROWS)-len(seen)
save_csv('index/screening.csv',audit)
entries=[];bytheme=defaultdict(list)
for x in extract:
    c=x['id'];origin=extra.get(c,SEL[int(c[1:])-1])
    m=meta(c)
    local='fulltext/'+c+'.pdf' if any(row['id']==c for row in pdfs) else ''
    row=dict(id=c,origin=origin,**m,**{k:v for k,v in x.items() if k!='id'},local_pdf=local)
    entries.append(row);bytheme[row['theme']].append(row)
assert len(set(x['doi'].lower() for x in entries if x['doi']))==sum(bool(x['doi']) for x in entries)
save_csv('evidence.csv',entries)
save('references.bib',[bib(r) for r in entries])
md=['# 证据表与文献定位','', '按科学问题归组，同一条目可在报告、CSV 和 BibTeX 中用 L 编号检索。F 表示已核读正文相关段落，A 表示只据摘要或出版页面摘录。两者描述查阅深度，不能代替质量评级。表格末列为本项目判断。','',
    '[检索与筛选](README.md) · [完整字段](evidence.csv) · [文献管理器导入](references.bib)','']
for theme,rows in bytheme.items():
    md+=['## '+theme,'','| 研究与证据位置 | 对本课题有用的结果 | 适用范围与验证缺口 |','|---|---|---|']
    for r in rows:
        source=r['source_url'];c=r['id'];pdf=r['local_pdf']
        cite='**'+c+'** ['+r['first_author']+' '+str(r['year'])+']('+source+')'
        cite+=('<br>'+r['domain']+'<br>'+r['design']+' · '+r['scope']+'<br>'+r['location'])
        if pdf: cite+=' · [本地 PDF]('+pdf+')'
        md+=['| '+cite+' | '+r['finding']+' | '+r['limit']+' |']
    md+=['']
md+=['## 书目','', '以下列第一作者和正式出版年。全体作者、原始 DOI、期卷页见 CSV 或 BibTeX。无 DOI 或未核实者保留出处。','']
for r in entries:
    doi=r['doi']
    url='https://doi.org/'+doi if doi else r['source_url']
    dlabel=' · DOI '+doi if doi else ''
    num=r['volume']+('('+r['issue']+')' if r['issue'] else '')
    if r['kind']=='techreport':num=r['issue']
    v=', '.join(z for z in [r['venue'],num,r['pages_or_article']] if z)
    md+=['**'+r['id']+'** '+r['first_author']+(' 等' if ' and ' in r['authors'] else '')+' ('+str(r['year'])+'). ['+r['title']+']('+url+'). '+v+dlabel+'。','']
save('evidence.md',md)
stats=dict(raw=len(ROWS),unique=len(seen),decisions=Counter(x['decision'] for x in audit),additional=len(extra),total=len(entries),pdf=len(pdfs),scope=Counter(r['scope'] for r in entries),kind=Counter(r['kind'] for r in entries))
print(json.dumps(stats,ensure_ascii=False))
