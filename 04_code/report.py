"""Build the offline bilingual article. Use --pdf for an isolated, headless print."""
from pathlib import Path
import os, re, shutil, argparse, subprocess, tempfile, base64
import mistune
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'06_report'
SRC=DEST/'report_source.txt'
FIG=ROOT/'11_study/figures'
STYLE="""
@page {size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;background:#e7ebe9;color:#172d3c;font-family:'Times New Roman','SimSun','Songti SC','Noto Serif CJK SC',serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{background:white;margin:7mm auto;width:210mm;min-height:296.7mm;position:relative;padding:14mm 19mm 19mm;break-after:page;box-shadow:0 2px 12px #182b3d20}
section:last-child{break-after:auto}
header,footer,.subtitle,h1,h2,h3,.enTitle,table,small{font-family:Arial,'Microsoft YaHei','Noto Sans CJK SC',sans-serif}
header,footer{font-size:8.6pt;display:flex;justify-content:space-between;align-items:center;letter-spacing:.38pt;color:#496574}
header{border-bottom:1.2px solid #1b5b63;padding-bottom:2.6mm;margin-bottom:6.2mm}
header b{color:#0a6964;font-size:9pt}
footer{position:absolute;left:19mm;right:19mm;bottom:11mm;border-top:1px solid #bac9cb;padding-top:2.6mm}
footer b{color:#153743}
main{font-size:12.1pt;line-height:1.76}
h1,h2,h3{font-weight:700;text-wrap:balance;line-height:1.39;color:#12374c;margin:0}
h1{font-size:1.7em;letter-spacing:-.045em;margin:1.2mm 0}
.subtitle{font-size:1.18em;line-height:1.55;color:#12655f;margin:1.9mm 0 4mm}
.enTitle{font-size:1.02em;line-height:1.4;color:#355663;font-weight:600;max-width:98%}
h2{font-size:1.32em;line-height:1.36;margin:1em 0 .56em;letter-spacing:.02em}
h3{font-size:1.13em;color:#07665e;margin:1.05em 0 .58em}
main>*:first-child{margin-top:0}
p{margin:.64em 0;text-align:justify;line-break:strict}
strong{font-weight:bold;color:#113d4d}
small{display:block;font-size:.82em;color:#48616a;line-height:1.59;margin:.48em 0 1.12em}
table{width:100%;border-collapse:collapse;font-size:.869em;font-variant-numeric:tabular-nums;border-top:1.3px solid #214856;border-bottom:1.3px solid #214856;margin:.7em 0 1em}
td,th{padding:.39em .46em;line-height:1.42}
th{text-align:left;border-bottom:1px solid #436575;font-weight:600;color:#134957}
tbody tr:nth-child(even){background:#f1f6f6}
.eq{font-family:'Cambria Math','Times New Roman',serif;text-align:center;margin:.85em 0;color:#102e41;font-size:1.035em}
.eq span{float:right;font-family:'Microsoft YaHei',sans-serif;font-size:.8em}
.abstract{font-size:1.01em;line-height:1.48;text-align:justify}
a{color:#005e64;text-decoration:none;overflow-wrap:anywhere}
p:has(img){margin:0}
img{display:block;width:100%;height:auto}
.refs p{font-size:.885em;margin:.62em 0;line-height:1.29;text-align:left;text-indent:-1.8em;padding-left:1.8em}
.cite{font:normal 0.78em Arial,sans-serif;color:#096b65;vertical-align:super}
@media print{body{background:white}section{height:296.7mm;margin:0;box-shadow:none}}
@media screen and (max-width:800px){section{width:100%;min-height:0;padding:6vw 5vw 10vw;margin:4mm auto}main{font-size:15px!important}footer{position:static;margin-top:7mm}table{font-size:clamp(9px,2.2vw,13px)}header,footer{letter-spacing:0;font-size:10px}h1{font-size:1.45em}}
"""
FIT="""
<script>
function fit() {
 document.querySelectorAll('section').forEach(s=>{
  const m=s.querySelector('main'),f=s.querySelector('footer');
  m.style.fontSize='';s.style.height='296.7mm';
  let px=parseFloat(getComputedStyle(m).fontSize);
  const gap=()=>f.getBoundingClientRect().top-m.getBoundingClientRect().bottom;
  for(let i=0; gap()<19 && i<55; i++){px-=0.07;m.style.fontSize=px+'px'}
  s.style.height='';
 })
}
window.addEventListener('load',fit);window.addEventListener('beforeprint',fit)
</script>
"""
def html():
    text=SRC.read_text(encoding='utf-8-sig')
    md=mistune.create_markdown(escape=False,plugins=['table'])
    titles=['摘要与关键词','研究背景与数据','配对设计与误差分解','样本外表现','偏差传递','粒径与测量对照','讨论','监测意义与结论','资料与参考文献']
    blocks=text.split('<!--page-->')
    assert len(titles)==len(blocks)
    pieces=[]
    for i,(head,block) in enumerate(zip(titles,blocks),1):
        body=md(block.strip())
        if i!=len(blocks):
            body=re.sub(r'\[(\d+(?:,\d+)*)\]',r'<span class="cite">[\1]</span>',body)
        for fig in re.findall('src="(fig[1-3]_[a-z]+)"',body):
            svg=base64.b64encode((FIG/(fig+'.svg')).read_bytes()).decode()
            body=body.replace('src="'+fig+'"','src="data:image/svg+xml;base64,'+svg+'"')
        pieces.append(f'<section><header><b>CLARK FORK　 /　 铜浓度监测</b><span>{head}</span></header>'
                      f'<main>{body}</main><footer><span>研究稿　·　v2.0　 /　 2026.12</span><b>{i:02d}　 /　 {len(blocks):02d}</b></footer></section>')
    target=DEST/'report.html'
    content=''.join(pieces)
    assert content.count('data:image/svg+xml;base64,')==3
    assert content.count('<table>')==5
    assert content.count('href="https://doi.org/')==12
    target.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>浊度与实测悬沙估算河流铜浓度的跨年表现</title><style>'+STYLE+'</style><body>'+content+FIT+'</body></html>',encoding='utf8')
    return target

def print_pdf(src):
    options=[shutil.which(k) for k in ('google-chrome','chromium','chrome','msedge')]+[r'C:\Program Files\Google\Chrome\Application\chrome.exe',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    exe=next((s for s in options if s and Path(s).is_file()),None)
    if not exe:raise RuntimeError('Install Chrome, Chromium or Edge to use --pdf')
    with tempfile.TemporaryDirectory(prefix='clark-print-',ignore_cleanup_errors=True) as td:
        out=Path(td)/'article.pdf'
        subprocess.run([exe,'--headless','--disable-gpu','--disable-extensions','--no-first-run','--disable-background-networking','--user-data-dir='+td,'--no-pdf-header-footer','--print-to-pdf='+str(out),src.as_uri()],
                  timeout=90,check=True,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        assert out.stat().st_size>100000 and out.read_bytes().startswith(b'%PDF-')
        temp=DEST/'report-v2.pdf'
        shutil.copyfile(out,temp)
        version_link='(06_report/report-v2.pdf)' in (ROOT/'README.md').read_text(encoding='utf-8-sig')
        staged=DEST/'report-print.tmp' if version_link else temp
        if version_link:shutil.copyfile(temp,staged)
        try:
            os.replace(staged,DEST/'report.pdf')
        except PermissionError:
            if version_link:staged.unlink(missing_ok=True)
            print('Previous PDF in use. New edition in report-v2.pdf.')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--pdf',action='store_true')
    args=cli.parse_args()
    src=html()
    if args.pdf:print_pdf(src)
    print('Article built:', 'HTML + PDF' if args.pdf else 'HTML')
