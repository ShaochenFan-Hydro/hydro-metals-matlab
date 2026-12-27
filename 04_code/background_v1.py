"""Build an offline, self-contained HTML research report. Local PDF printing is optional."""
from pathlib import Path
import html, csv, re, base64, tempfile, subprocess, argparse, os, shutil
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'06_report/background_v1'
OUT=ROOT/'05_results'
STYLE="""
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{background:#e7edf0;margin:0;color:#173449;font-family:Arial,'Microsoft YaHei','Noto Sans CJK SC',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:210mm;height:296.7mm;background:white;padding:14mm 17mm 15mm;position:relative;margin:5mm auto;break-after:page;box-shadow:0 2px 12px #24465928}
section:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:center;color:#51707e;font-size:9pt;letter-spacing:.35pt}
header{padding-bottom:3mm;border-bottom:1px solid #a9c4c7}
header b{color:#056c69}
footer{position:absolute;bottom:9mm;left:17mm;right:17mm;border-top:1px solid #d3dfe1;padding-top:2.3mm;font-size:8.5pt}
footer b{color:#087971;letter-spacing:1px}
h1{font-size:19pt;line-height:1.38;color:#102f45;letter-spacing:-.4pt;margin:5mm 0 4.7mm}
h2{font-size:12.2pt;line-height:1.4;color:#066c68;margin:4.5mm 0 1.5mm}
main{font-size:10.95pt;line-height:1.69;overflow-wrap:break-word}
p{margin:2.8mm 0;text-align:justify}
a{color:#066c71;text-decoration:none}
cite{display:inline;font-style:normal;font-size:.82em;font-weight:600;color:#047675;white-space:nowrap}
table{width:100%;border-collapse:collapse;margin:3.7mm 0;line-height:1.54;font-size:.928em}
th,td{text-align:left;vertical-align:top;padding:2.15mm 2.4mm;border-bottom:1px solid #cededc}
th{background:#184154;color:white;font-weight:500;white-space:nowrap}
tr:nth-child(odd) td{background:#f1f6f7}
td:first-child{color:#0c595e;font-weight:600;min-width:26mm}
table.long td:first-child{width:22%}
table.long td:nth-child(2){width:37%}
small{display:block;font-size:.87em;line-height:1.64;color:#4b6475;margin:2.4mm 0}
aside{background:#ecf6f3;border-left:3px solid #14867b;padding:2.7mm 3.5mm;margin:4mm 0;font-size:.96em}
.eq{border-left:2px solid #ba6d39;color:#203a50;padding:1.2mm 3.2mm;margin:3mm 0;line-height:1.78;font-family:Cambria,'Cambria Math','Microsoft YaHei',sans-serif;font-size:1.05em;background:#fcf7f1}
img{width:100%;display:block;margin:3.2mm 0 1.2mm}
sup,sub{line-height:0;font-size:.76em}
.cover{border-top:4mm solid #087b74}
.cover h1{font-size:31pt;line-height:1.32;margin:10mm 0 4.5mm}
.cover .pre{color:#087971;font-size:10.5pt;letter-spacing:1.3px;font-weight:600;margin-top:9mm}
.cover .tag{font-size:13pt;line-height:1.65;color:#416174;margin-bottom:7mm}
.cover img{margin:7mm auto 2mm}
.cover .summary{font-size:11.5pt;line-height:1.82;border-top:1px solid #c1d4d5;padding-top:5mm;margin-top:8mm}
.cover .links{font-size:9.5pt;line-height:2;display:grid;grid-template-columns:1fr 1fr;gap:1mm 8mm;margin-top:6mm}
.cover .links a{border-bottom:1px solid #d8e5e4}
.ref{display:grid;grid-template-columns:13mm auto;border-bottom:1px solid #dce8e6;padding:2.6mm 0;font-size:.94em;line-height:1.42;break-inside:avoid}
.ref span{color:#06716a;font-weight:600}
.ref i{font-size:.91em;color:#536a79}
.ref a{font-weight:500}
.ref b{font-weight:600}
.ref:target{background:#fff2de}
@media print{body{background:white}section{box-shadow:none;margin:0}}
"""
def fig(name):
    raw=(OUT/'figures'/(name+'.svg')).read_bytes()
    return '<img alt="'+name+'" src="data:image/svg+xml;base64,'+base64.b64encode(raw).decode()+'">'
def fmt(s):
    t=html.escape(s).replace('&lt;br&gt;','<br>')
    t=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\[(.*?)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',t)
    t=re.sub(r'(?<![a-zA-Z])(L(?:0[1-9]|[12][0-9]|3[0-5]))(?!\d)',r'<cite><a href="#\1">\1</a></cite>',t)
    for k,v in [('Rₕ^(4/3)','R<sub>h</sub><sup>4/3</sup>'),('τb','τ<sub>b</sub>'),('τd','τ<sub>d</sub>'),('τe','τ<sub>e</sub>'),
                ('kdes','k<sub>des</sub>'),('Kd','K<sub>d</sub>'),('Rreact','R<sub>react</sub>'),
                ('Jbur,s','J<sub>bur,s</sub>'),('Jbur','J<sub>bur</sub>'),('Jpw','J<sub>pw</sub>'),('Sf','S<sub>f</sub>')]:
        t=t.replace(k,v)
    t=t.replace('^(0.56)','<sup>0.56</sup>').replace('Lpoint','L<sub>point</sub>').replace('Cmix','C<sub>mix</sub>').replace('Cobs','C<sub>obs</sub>')
    t=t.replace('Qⱼ','Q<sub>j</sub>').replace('Cⱼ','C<sub>j</sub>').replace('Σⱼ','Σ<sub>j</sub>').replace('Lᵢₙ','L<sub>in</sub>')
    return t
pages=[]
def section(label,title,body,css=''):
    n=len(pages)+1
    top=f'<header><b>{label}</b><span>流域水文与重金属迁移　 /　研究报告</span></header>'
    title=f'<h1>{title}</h1>' if title else ''
    end=f'<footer><span>水环境研究　·　2026 年 12 月　 /　分享版 1.0</span><b>{n:02d}　/　TOTAL</b></footer>'
    pages.append(f'<section class="{css}" id="p{n}">{top}<main>{title}{body}</main>{end}</section>')

section('水环境研究　 /　先导研究与技术路线','',"""
<div class="pre">流域　 /　河流　 /　河口</div>
<h1>从降雨径流到重金属迁移</h1>
<div class="tag">悬浮颗粒如何改变铜的浓度、到达时间与输出负荷</div>
"""+fig('event')+"""
<small>Clark Fork，2019 年 4 月 6–9 日。两站实测流量与浊度。浊度峰的时间差提示需要追踪颗粒输移，铜的到达时间仍需分相采样验证。</small>
<div class="summary"><b>研究判断</b>　先检测悬沙在什么条件下能改善铜浓度估计，再用守恒模型检验颗粒在河床的暂存和回输。美国与香港记录都显示，悬沙提供的信息会随站点和年份改变。实测、合成边界和假设性输移试验在本报告中分别标明。</div>
<div class="links">
<a href="#p2">02　研究判断与证据范围</a><a href="#p5">05　控制方程与参数</a>
<a href="#p9">09　模型选择与耦合接口</a><a href="#p11">11　数据来源与实测检验</a>
<a href="#p16">16　SWAT+ 接口与输移模拟</a><a href="#p19">19　假设、研究计划与书目</a>
</div>""",'cover')

for chunk in re.split(r'(?m)^# ',(DEST/'report_source.txt').read_text(encoding='utf8'))[1:]:
    first,*ls=chunk.splitlines();lab,title=first.split(' | ')
    parts=[];tab=[]
    for s in ls+['']:
        if s.startswith('|'):
            tab.append([fmt(c.strip()) for c in s.strip('|').split('|')]);continue
        if tab:
            t='<table class="'+('long' if len(tab[0])==3 else '')+'">'
            for j,cells in enumerate(tab):
                tag='th' if j==0 else 'td'
                assert len(cells)==len(tab[0])
                t+='<tr>'+''.join(f'<{tag}>{v}</{tag}>' for v in cells)+'</tr>'
            parts.append(t+'</table>');tab=[]
        if not s:continue
        if s.startswith('!'):parts.append(fig(s[1:]));continue
        for prefix,tag in [('## ','h2'),('~ ','small'),('> ','aside'),('= ','div class="eq"'),('','p')]:
            if s.startswith(prefix):
                parts.append('<'+tag+'>'+fmt(s[len(prefix):])+'</'+tag.split()[0]+'>');break
    section(lab,title,''.join(parts))
refs=list(csv.DictReader((ROOT/'01_literature/evidence.csv').open(encoding='utf-8-sig')))
assert len(refs)==35
for i in range(0,len(refs),9):
    pieces=['<small>F　核读正文相关段落　　 A　摘要或网页摘录　　 完整作者、定位与证据限制见 evidence.csv</small>']
    for r in refs[i:i+9]:
        k=r['id'];s=r['scope']
        url=('https://doi.org/'+r['doi']) if r['doi'] else r['source_url']
        detail=html.escape(' · '.join(z for z in (r['venue'],r['volume'],r['pages_or_article']) if z))
        who=html.escape(r['first_author'])+(' 等' if ' and ' in r['authors'] else '')+' ('+r['year']+')'
        link=html.escape(url,quote=True)
        pieces.append(f'<div class="ref" id="{k}"><span>{k}<br>{s}</span><div><b>{who}.</b> {html.escape(r["title"])}<br><i>{detail}</i>　<a href="{link}">{r["doi"] or "原文"}</a></div></div>')
    section('书目与阅读范围',f'核心资料　{i+1:02d} – {min(i+9,len(refs)):02d}',''.join(pieces),'bib')
# The fit pass is deterministic for the local typefaces and checks all paginated blocks.
layout="""
<script>
function fitPages(){
 document.querySelectorAll('section').forEach(s=>{
 let m=s.querySelector('main'), f=s.querySelector('footer');
 m.style.fontSize='';m.style.lineHeight='';
 let px=parseFloat(getComputedStyle(m).fontSize);
 let gap=()=>f.getBoundingClientRect().top-m.getBoundingClientRect().bottom;
 let i=0;
 while(gap()<13 && i++<36){px-=.1;m.style.fontSize=px+'px';if(i>7)m.style.lineHeight='1.52';}
 s.dataset.gap=gap().toFixed(2);s.dataset.px=px.toFixed(1);
 });
}
window.addEventListener('load',fitPages);window.addEventListener('beforeprint',fitPages)
</script>"""
ht=DEST/'report.html'
ht.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>从降雨径流到重金属迁移</title><style>'+STYLE+'</style><body>'+''.join(pages).replace('TOTAL',str(len(pages)))+layout+'</body></html>',encoding='utf8')
print(ht,len(pages))
parser=argparse.ArgumentParser()
parser.add_argument('--pdf',action='store_true')
args=parser.parse_args()
if args.pdf:
    options=[shutil.which('google-chrome'),shutil.which('chromium'),r'C:\Program Files\Google\Chrome\Application\chrome.exe',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    exe=next(x for x in options if x and Path(x).is_file())
    target=DEST/'report.pdf'
    with tempfile.TemporaryDirectory(prefix='print-water-',ignore_cleanup_errors=True) as temp:
        cmd=[exe,'--headless','--disable-gpu','--disable-extensions','--no-first-run','--disable-background-networking',
             '--user-data-dir='+temp,'--no-pdf-header-footer','--print-to-pdf='+str(target),ht.as_uri()]
        subprocess.run(cmd,timeout=90,check=True,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        assert target.stat().st_size>80000
    print(target)

