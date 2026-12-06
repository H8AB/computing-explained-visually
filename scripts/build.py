"""Dependency-free static publishing. Source content is separate from generated docs/."""
from pathlib import Path
import argparse
import hashlib
import html
import json
import math
import re
import shutil
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-02"
REPO = "https://github.com/H8AB/computing-explained-visually"
SITE = "https://h8ab.github.io/computing-explained-visually"
LESSONS = sorted([json.loads(p.read_text()) for p in (ROOT/"content/lessons").glob("*.json")], key=lambda l:l["id"])
RADAR = json.loads((ROOT/"radar/2026-12-02.json").read_text())
T = {
 "en": {"brand":"Computing, Explained Visually", "series":"FIRST SEASON", "title":"See the system behind everyday life.", "intro":"Twelve illustrated lessons connect everyday questions to computer science, real work, and AI. Follow complete examples at your own pace.", "start":"Start reading", "all":"Explore the lessons", "lessons":"Lessons", "about":"About the project", "radar":"AI field notes", "source":"Source on GitHub", "read":"Read lesson", "min":"min · estimated", "search":"Find a lesson", "placeholder":"Search titles and topics", "diagram":"The visual explanation", "worked":"A complete example", "misconceptions":"Two distinctions that matter", "takeaways":"What to remember", "glossary":"Terms in context", "sources":"Sources and verification", "previous":"Previous lesson", "next":"Next lesson", "contents":"On this page", "updated":"Verified", "review":"Next review", "prior":"Useful earlier reading", "svg":"Open editable SVG", "story":"Start with something familiar", "code":"The example, from input to output", "input":"Synthetic input · USD", "output":"Actual output", "implementation":"Complete Python implementation", "code_note":"This worked example runs locally with Python 3.9+ and the standard library. It uses synthetic purchases, makes no network requests, and writes a new output file. No setup is needed to read the explanation.", "footer":"Original educational content · CC BY 4.0. Code · MIT. Sources retain their own terms.", "empty":"No matching lessons. Try a different term.", "edition":"Season 01 · 12 lessons · English / 中文", "intro1":"Understand the landscape", "intro2":"Open the system", "intro3":"Follow the program", "method":"One question. A clear diagram. A worked example.", "method_body":"Each lesson shows what happens, why it happens, and where the explanation stops. There are no assignments or quizzes. Read the two languages independently, or switch languages within the same lesson.", "about_body":"An open course for curious people, with no assumed university mathematics or programming background. Four recurring stories—messages, purchases, photos, and AI assistants—connect concepts that are often taught separately.", "about_scope":"The full roadmap has 12 directions and six depths. This first season establishes a shared vocabulary and follows a small automation tool all the way to a checked result. This release has editorial and implementation checks; independent classroom or reader validation has not yet been completed.", "current":"Dated observations, not a model leaderboard", "radar_intro":"These short notes separate announcements, evidence, and implications for the course. Publication dates and verification dates are recorded separately.", "implication":"What it changes in the course", "evidence":"Evidence and limits", "checked":"Source checked", "title404":"This page is not here", "back":"Return to the course", "home":"Course home", "status":"Published", "note":"Editorial note", "note_body":"Written and translated with AI assistance, then checked for consistency, sources and example behavior. Corrections are welcome through GitHub Issues. This edition does not claim independent expert peer review.", "diagram_key":"Read each labeled block as a distinct part. Lines show the relationships described in the caption; placement does not represent physical distance or measured time."},
 "zh": {"brand":"图解计算机世界", "series":"第一季", "title":"看见日常生活背后的计算机系统。", "intro":"12 篇图解，从生活问题走进计算机原理、现实工作和 AI。通过完整示例，按自己的节奏理解数字世界。", "start":"开始阅读", "all":"浏览课程", "lessons":"课程", "about":"关于项目", "radar":"AI 观察", "source":"GitHub 源码", "read":"阅读本课", "min":"分钟 · 预计", "search":"查找课程", "placeholder":"搜索标题和知识点", "diagram":"图解：打开这个系统", "worked":"完整示例", "misconceptions":"两个需要分清的概念", "takeaways":"值得记住的结论", "glossary":"放回语境的术语", "sources":"来源与核对记录", "previous":"上一课", "next":"下一课", "contents":"本课目录", "updated":"资料核对", "review":"下次复核", "prior":"相关前置阅读", "svg":"打开可编辑 SVG", "story":"从一个熟悉的情景开始", "code":"这个示例，从输入走到输出", "input":"虚构输入数据 · 美元", "output":"实际运行结果", "implementation":"完整 Python 实现", "code_note":"这个完整示例使用 Python 3.9 及以上版本和标准库，在本地运行。数据为虚构购买记录，不访问网络，只创建新的输出文件。只阅读讲解无需安装环境。", "footer":"原创教学内容与图解：CC BY 4.0；代码：MIT。引用资料保留原有许可。", "empty":"没有匹配的课程，可以换一个关键词。", "edition":"第一季 · 12 课 · English / 中文", "intro1":"建立世界地图", "intro2":"打开系统内部", "intro3":"跟踪程序运行", "method":"一个问题，一张主图，一个完整示例。", "method_body":"每课解释发生了什么、为什么发生，以及解释适用的边界。没有作业和测验。两种语言可独立阅读，也可以在同一课中切换。", "about_body":"面向有好奇心的大众，不预设大学数学或编程基础。用消息、购物、照片和 AI 助手四条生活线索，把常被分开讲授的概念连接起来。", "about_scope":"长期地图包含 12 个方向和 6 种深度。首期建立共同语言，并完整展示一个生活自动化工具。本版已做编辑一致性与程序检查，尚未完成独立读者试学或课堂验证。", "current":"有日期的观察，不做模型排行榜", "radar_intro":"这些短札区分发布消息、证据与课程启示，分别记录资料发布日期和核对日期。", "implication":"对课程的启示", "evidence":"证据与边界", "checked":"来源核对", "title404":"这个页面不存在", "back":"返回课程", "home":"课程首页", "status":"已发布", "note":"编辑说明", "note_body":"内容与翻译由 AI 辅助制作，已检查双语结构、来源与示例行为。欢迎通过 GitHub Issue 纠错。本版不声称经过独立专家同行审阅。", "diagram_key":"每个带标签的块表示一个组成部分，连线关系以图注为准；位置不代表实际距离或实测时间。"}
}

def e(value): return html.escape(str(value), quote=True)
def prose(value):
    escaped=e(value)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',escaped)
def paragraphs(items): return ''.join(f'<p>{prose(x)}</p>' for x in items)
def lesson_path(lesson, lang): return f'{lang}/lessons/{lesson["id"]}-{lesson["slug"]}/index.html'
def root_prefix(path): return '../'*(len(Path(path).parts)-1)
def write(out, path, content):
    target=out/path; target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding='utf-8')

def shell(lang,path,title,description,content,otherpath,lesson_id=None):
    t=T[lang];pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    nav=''.join(f'<a href="{pre}{lang}/index.html#{anchor}">{e(t[key])}</a>' for anchor,key in [('lessons','lessons'),('radar','radar'),('about','about')])
    languages=''
    for code,label in [('en','English'),('zh','中文')]:
        current='aria-current="page"' if code==lang else ''
        href=pre+(path if code==lang else otherpath)
        languages+=f'<a data-language="{code}" lang="{code}" hreflang="{code if code=="en" else "zh-CN"}" href="{href}" {current}>{label}</a>'
    return f'''<!doctype html><html lang="{'en' if lang=='en' else 'zh-CN'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(description)}"><meta name="color-scheme" content="light"><title>{e(title)} · {e(t['brand'])}</title><link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{pre}assets/site.css"><link rel="alternate" hreflang="{'zh-CN' if other=='zh' else 'en'}" href="{pre}{otherpath}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="article"><meta property="og:image" content="{SITE}/posters/{lang}/01.png"><script defer src="{pre}assets/site.js"></script></head><body data-lang="{lang}" data-lesson="{lesson_id or ''}"><a class="skip" href="#main">{'Skip to content' if lang=='en' else '跳到正文'}</a><header class="site-header"><a class="brand" href="{pre}{lang}/index.html"><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" rx="7" fill="#234de1"/><path d="m11 9-5 6 5 6m8-12 5 6-5 6" fill="none" stroke="white" stroke-width="2"/></svg><span>{e(t['brand'])}</span></a><nav class="main-nav" aria-label="{'Main navigation' if lang=='en' else '主导航'}">{nav}</nav><nav class="languages" aria-label="{'Language' if lang=='en' else '语言'}">{languages}</nav></header>{content}<footer class="site-footer"><div><b>{e(t['brand'])}</b><p>{e(t['footer'])}</p></div><a href="{REPO}">{e(t['source'])}</a><span>v0.1.0 · 2026-12-06</span></footer></body></html>'''

def wrapped(text,width):
    # East-Asian characters get roughly twice the width of Latin glyphs.
    lines=[];line='';used=0
    for token in re.findall(r'[\u2e80-\uffff]|[^\u2e80-\uffff\s]+\s*',text):
        weight=sum(2 if ord(c)>0x2e80 else 1 for c in token)
        if used+weight>width and line:lines.append(line.rstrip());line='';used=0
        line+=token;used+=weight
    if line:lines.append(line.rstrip())
    return lines or ['']

def svg_text(x,y,text,width,size=20,color='#18243c',weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">'+''.join(f'<tspan x="{x}" dy="{0 if i==0 else size*1.5}">{e(line)}</tspan>' for i,line in enumerate(wrapped(text,width)))+'</text>'

def diagram_svg(d,lang,uid):
    nodes=d['nodes'];kind=d['kind'];n=len(nodes)
    # Independent concept sets are shown as grids; only explicit pipelines get arrows.
    cols=4 if uid=='09' else (2 if kind=='stack' else 3)
    gap=70 if kind=='comparison' else 32
    rows=math.ceil(n/cols);w=960;boxw=(880-(cols-1)*20)/cols;boxh=175
    top=102;bottom=top+rows*(boxh+gap);height=bottom+45
    pieces=[f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img" aria-labelledby="title desc"><title id="title">{e(d["title"])}</title><desc id="desc">{e(d["alt"])}</desc><defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 7 3.5 0 7" fill="none" stroke="#234de1" stroke-width="1.4"/></marker></defs><rect width="960" height="{height}" rx="16" fill="#f0f4ff"/><g font-family="system-ui,-apple-system,PingFang SC,Microsoft YaHei,sans-serif">']
    pieces.append(svg_text(40,48,d['title'],76,25,weight=650))
    for i,node in enumerate(nodes):
        col=i%cols;row=i//cols;x=40+col*(boxw+20);y=top+row*(boxh+gap)
        pieces.append(f'<rect x="{x}" y="{y}" width="{boxw}" height="{boxh}" rx="10" fill="white" stroke="#bfcbe9"/>')
        label_lines=wrapped(node['label'],int((boxw-36)/10))
        detail_lines=wrapped(node['detail'],int((boxw-36)/8))
        maxlines=len(label_lines)*28+len(detail_lines)*24
        label_size=19 if maxlines<140 else 16
        pieces.append(svg_text(x+18,y+33,node['label'],int((boxw-36)/10),label_size,weight=650))
        detail_y=y+42+len(label_lines)*(label_size*1.5)
        pieces.append(svg_text(x+18,detail_y,node['detail'],int((boxw-36)/8),15,'#465475'))
        is_path=kind in ['pipeline','cycle','stack','comparison'] or (uid=='01' and i<4) or uid=='09'
        if is_path and i<n-1 and not(kind=='comparison' and col==cols-1):
            if col<cols-1:
                pieces.append(f'<path d="M{x+boxw+2} {y+boxh/2}h16" stroke="#234de1" stroke-width="2" marker-end="url(#arrow)"/>')
            else:
                ny=y+boxh+gap
                pieces.append(f'<path d="M{x+boxw/2} {y+boxh+2}v14H{40+boxw/2}V{ny-4}" fill="none" stroke="#234de1" stroke-width="2" marker-end="url(#arrow)"/>')
    if uid=='04':
        # Training produces the model that inference subsequently uses.
        x3=40+2*(boxw+20)+boxw/2;x2=40+(boxw+20)+boxw/2
        y=top+boxh
        pieces.append(f'<path d="M{x3} {y+2}v26H{x2}v{gap-32}" fill="none" stroke="#234de1" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#arrow)"/>')
        pieces.append(svg_text(40,top+boxh+gap-16,'回答时使用已训练的模型' if lang=='zh' else 'Inference uses the trained model',66,14,'#234de1'))
    pieces.append(svg_text(40,height-20,'结构示意 · 请结合图注阅读' if lang=='zh' else 'Conceptual view · read with the caption',90,13,'#465475'))
    pieces.append('</g></svg>')
    return ''.join(pieces)

def home(lang,path):
    t=T[lang];pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    rowgroups=[]
    for start,end,key in [(0,4,'intro1'),(4,10,'intro2'),(10,12,'intro3')]:
        rows=''.join(f'''<a class="lesson-row" data-course data-search="{e(l[lang]['title']+' '+l[lang]['dek'])}" href="{pre}{lesson_path(l,lang)}"><span class="lesson-index">{l['id']}</span><div><h3>{e(l[lang]['title'])}</h3><p>{e(l[lang]['dek'])}</p></div><span class="lesson-time">{l['minutes']} {e(t['min'])}</span></a>''' for l in LESSONS[start:end])
        rowgroups.append(f'<section class="lesson-group"><h2>{e(t[key])}</h2>{rows}</section>')
    cover=f'{pre}diagrams/{lang}/01.svg'
    radar=''.join(f'<article class="radar-note"><p class="eyebrow">{e(note["published"])} · {e(note[lang]["category"])}</p><h3>{e(note[lang]["title"])}</h3><p>{e(note[lang]["body"])}</p><p><b>{e(t["implication"])}:</b> {e(note[lang]["implication"])}</p><a href="{e(note["url"])}">{e(note["source"])}</a><p class="metadata">{e(t["checked"])} {DATE}</p></article>' for note in RADAR['notes'])
    content=f'''<main id="main" class="home"><section class="hero"><div class="hero-copy"><p class="eyebrow">{e(t['edition'])}</p><h1>{e(t['title'])}</h1><p class="hero-dek">{e(t['intro'])}</p><div class="hero-actions"><a class="button" href="{pre}{lesson_path(LESSONS[0],lang)}">{e(t['start'])}</a><a class="text-link" href="#lessons">{e(t['all'])}</a></div></div><figure class="hero-figure"><img src="{cover}" alt="{e(LESSONS[0][lang]['diagram']['alt'])}"><figcaption>{e(LESSONS[0][lang]['diagram']['caption'])}</figcaption></figure></section><section class="method"><p class="eyebrow">{e(t['series'])}</p><h2>{e(t['method'])}</h2><p>{e(t['method_body'])}</p></section><div id="lessons" class="course-head"><h2>{e(t['lessons'])}</h2><label><span class="sr-only">{e(t['search'])}</span><input id="course-search" type="search" placeholder="{e(t['placeholder'])}" autocomplete="off"></label></div><div class="course-list">{''.join(rowgroups)}<p id="search-empty" hidden>{e(t['empty'])}</p></div><section id="radar" class="radar"><p class="eyebrow">{DATE} · {e(t['radar'])}</p><h2>{e(t['current'])}</h2><p class="section-dek">{e(t['radar_intro'])}</p>{radar}</section><section id="about" class="about"><div><p class="eyebrow">OPEN KNOWLEDGE</p><h2>{e(t['about'])}</h2></div><div><p>{e(t['about_body'])}</p><p>{e(t['about_scope'])}</p><p><a href="{REPO}">{e(t['source'])}</a></p><details><summary>{e(t['note'])}</summary><p>{e(t['note_body'])}</p></details></div></section></main>'''
    return shell(lang,path,t['brand'],t['intro'],content,f'{other}/index.html')

def lesson_page(l,lang):
    t=T[lang];v=l[lang];path=lesson_path(l,lang);pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    sections=''.join(f'<section class="reading-section" id="section-{i}"><h2>{e(s["heading"])}</h2>{paragraphs(s["paragraphs"])}</section>' for i,s in enumerate(v['sections']))
    toc=''.join(f'<a href="#section-{i}">{e(s["heading"])}</a>' for i,s in enumerate(v['sections']))
    earlier=' · '.join(f'<a href="{pre}{lesson_path(next(x for x in LESSONS if x["id"]==p),lang)}">{p}</a>' for p in l['prerequisites'])
    walkthrough=''.join(f'<div class="worked-step"><h3>{e(s["title"])}</h3><p>{prose(s["text"])}</p></div>' for s in v['walkthrough'])
    misconception=''.join(f'<div class="distinction"><h3>{prose(m["claim"])}</h3><p>{prose(m["correction"])}</p></div>' for m in v['misconceptions'])
    glossary=''.join(f'<div><dt>{e(g["term"])}</dt><dd>{prose(g["definition"])}</dd></div>' for g in v['glossary'])
    sources=''.join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a><p>{e(s["supports"])}</p><span>{e(t["checked"])} {e(s["checked"])}</span></li>' for s in l['sources'])
    previous=next((x for x in LESSONS if int(x['id'])==int(l['id'])-1),None);following=next((x for x in LESSONS if int(x['id'])==int(l['id'])+1),None)
    pagenav=''.join(f'<a href="{pre}{lesson_path(x,lang)}"><span>{e(t[key])}</span><strong>{e(x[lang]["title"])}</strong></a>' for x,key in [(previous,'previous'),(following,'next')] if x)
    code=''
    if l['id'] in ['06','11']:
        filename='program-blocks.py' if l['id']=='06' else 'call-trace.py'
        expected='2500' if l['id']=='06' else '7 14'
        title='把例子写成代码' if lang=='zh' else 'The example as code'
        code=f'<section class="reading-section" id="code"><h2>{title}</h2><pre><code>{e((ROOT/"examples"/filename).read_text())}</code></pre><h3>{e(t["output"])}</h3><pre><code>{expected}</code></pre></section>'
    if l['id']=='12':
        folder=ROOT/'examples/bill-analyzer'
        code=f'<section class="reading-section" id="code"><h2>{e(t["code"])}</h2><p>{e(t["code_note"])}</p><h3>{e(t["input"])}</h3><pre><code>{e((folder/"purchases.csv").read_text())}</code></pre><h3>{e(t["output"])}</h3><pre><code>books: USD 18.90\ngroceries: USD 20.00\nsoftware: USD 9.99\ntransport: USD 6.00\nTOTAL: USD 54.89</code></pre><details class="code-details"><summary>{e(t["implementation"])}</summary><pre><code>{e((folder/"analyze.py").read_text())}</code></pre></details><p><a href="{REPO}/tree/main/examples/bill-analyzer">{e(t["source"])}</a></p></section>'
    content=f'''<main id="main" class="reader"><aside class="toc"><a href="{pre}{lang}/index.html#lessons">{e(t['lessons'])}</a><p class="eyebrow">{e(t['contents'])}</p><a href="#visual">{e(t['diagram'])}</a>{toc}<a href="#worked">{e(t['worked'])}</a><a href="#sources">{e(t['sources'])}</a></aside><article class="lesson"><header class="lesson-header"><p class="eyebrow">{e(t['series'])} / {l['id']} · {e(l['level'])}</p><h1>{e(v['title'])}</h1><p class="lesson-dek">{e(v['dek'])}</p><p class="metadata">{l['minutes']} {e(t['min'])} · {e(t['updated'])} {DATE} · {e(t['review'])} 2027-06-02</p>{f'<p class="metadata">{e(t["prior"])}: {earlier}</p>' if earlier else ''}</header><div class="scenario"><p class="eyebrow">{e(t['story'])}</p><p>{prose(v['scenario'])}</p></div><figure id="visual" class="main-diagram"><div class="diagram-viewport"><img src="{pre}diagrams/{lang}/{l['id']}.svg" alt="{e(v['diagram']['alt'])}" width="960" height="560"></div><p class="diagram-hint">{'可横向滚动查看完整图解' if lang=='zh' else 'Scroll horizontally to inspect the full diagram on a small screen'}</p><figcaption>{e(v['diagram']['caption'])}</figcaption><a class="svg-link" href="{pre}diagrams/{lang}/{l['id']}.svg">{e(t['svg'])}</a></figure>{sections}<section class="worked" id="worked"><p class="eyebrow">{e(t['worked'])}</p>{walkthrough}</section>{code}<section class="reading-section"><h2>{e(t['misconceptions'])}</h2>{misconception}</section><section class="reality"><div><p class="eyebrow">{'IN THE REAL WORLD' if lang=='en' else '回到现实世界'}</p><h2>{e(v['industry']['title'])}</h2><p>{prose(v['industry']['body'])}</p></div><div><p class="eyebrow">{'THE AI CONNECTION' if lang=='en' else '与 AI 的连接'}</p><h2>{e(v['ai']['title'])}</h2><p>{prose(v['ai']['body'])}</p></div></section><section class="takeaways"><h2>{e(t['takeaways'])}</h2><ul>{''.join(f'<li>{prose(x)}</li>' for x in v['takeaways'])}</ul></section><section class="reading-section"><h2>{e(t['glossary'])}</h2><dl class="glossary">{glossary}</dl></section><section id="sources" class="sources"><h2>{e(t['sources'])}</h2><ol>{sources}</ol></section><nav class="page-nav" aria-label="{'Lesson navigation' if lang=='en' else '课程导航'}">{pagenav}</nav></article></main>'''
    return shell(lang,path,v['title'],v['dek'],content,lesson_path(l,other),l['id'])


# The illustrated posters are the primary teaching surface. The full earlier
# explanations remain available in a closed supplement for accessibility/depth.
supplement_page = lesson_page

def home(lang,path):
    t=T[lang];pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    title='先看懂一张图，再打开一个世界。' if lang=='zh' else 'Understand the picture. See the system.'
    intro='12 课图文信息图，把核心原理、过程和例子直接画出来。中英文可切换，详细文字按需展开。' if lang=='zh' else 'Twelve illustrated explainers put the concepts, processes and examples inside the picture. Choose English or Chinese; open the supporting text when you want more.'
    cards=''.join(f'<a class="poster-card" data-course data-search="{e(l[lang]["title"]+" "+l[lang]["dek"])}" href="{pre}{lesson_path(l,lang)}"><img src="{pre}posters/{lang}/{l["id"]}.png" alt="{e(l[lang]["diagram"]["alt"])}" width="1024" height="1536" loading="{"eager" if int(l["id"])<=3 else "lazy"}"><div class="poster-card-caption"><span>{l["id"]} · {l["level"]}</span><h2>{e(l[lang]["title"])}</h2></div></a>' for l in LESSONS)
    notes=''.join(f'<article class="radar-note"><p class="eyebrow">{e(note["published"])} · {e(note[lang]["category"])}</p><h3>{e(note[lang]["title"])}</h3><p>{e(note[lang]["body"])}</p><p>{e(note[lang]["implication"])}</p><a href="{e(note["url"])}">{e(note["source"])}</a></article>' for note in RADAR['notes'])
    content=f'<main id="main" class="visual-home"><header class="gallery-intro"><p class="eyebrow">{e(t["edition"])}</p><h1>{e(title)}</h1><p>{e(intro)}</p></header><section id="lessons"><div class="course-head"><h2>{e(t["lessons"])}</h2><label><span class="sr-only">{e(t["search"])}</span><input id="course-search" type="search" placeholder="{e(t["placeholder"])}"></label></div><div class="poster-grid">{cards}</div><p id="search-empty" hidden>{e(t["empty"])}</p></section><section id="radar" class="home-supplement"><details><summary>{e(t["radar"])} · {DATE}</summary><p>{e(t["radar_intro"])}</p>{notes}</details></section><section id="about" class="home-supplement"><details><summary>{e(t["about"])}</summary><p>{e(t["about_body"])}</p><p>{e(t["about_scope"])}</p><p>{e(t["note_body"])}</p><p><a href="{REPO}">{e(t["source"])}</a></p></details></section></main>'
    return shell(lang,path,t['brand'],intro,content,f'{other}/index.html')

def lesson_page(l,lang):
    t=T[lang];v=l[lang];path=lesson_path(l,lang);pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    original=supplement_page(l,lang)
    body=re.search(r'<article class="lesson">(.*?)</article>',original,re.S).group(1)
    body=re.sub(r'<header class="lesson-header">.*?</header>','',body,count=1,flags=re.S)
    body=re.sub(r'<div class="scenario">.*?</div>','',body,count=1,flags=re.S)
    body=re.sub(r'<figure id="visual".*?</figure>','',body,count=1,flags=re.S)
    body=re.sub(r'<nav class="page-nav".*?</nav>','',body,count=1,flags=re.S)
    supplement_title='补充说明、完整示例、术语与来源' if lang=='zh' else 'Supporting explanation, complete examples, terms and sources'
    enlarge='放大查看图文' if lang=='zh' else 'Enlarge the illustrated explanation'
    download='下载图文 PNG' if lang=='zh' else 'Download the poster'
    close='关闭放大图' if lang=='zh' else 'Close enlarged poster'
    caption='核心内容请从图中阅读；详细解释与来源可在下方展开。图中价格与场景为教学示例。' if lang=='zh' else 'Read the core explanation inside the image. Supporting text and sources are below. Prices and scenes are teaching examples.'
    image=f'{pre}posters/{lang}/{l["id"]}.png'
    previous=next((x for x in LESSONS if int(x['id'])==int(l['id'])-1),None);following=next((x for x in LESSONS if int(x['id'])==int(l['id'])+1),None)
    nav=''.join(f'<a href="{pre}{lesson_path(x,lang)}"><span>{e(t[key])}</span><strong>{e(x[lang]["title"])}</strong></a>' for x,key in [(previous,'previous'),(following,'next')] if x)
    content=f'<main id="main" class="visual-reader"><article class="lesson visual-lesson"><header class="visual-title"><p class="eyebrow">{e(t["series"])} / {l["id"]} · {l["level"]}</p><h1>{e(v["title"])}</h1></header><figure id="visual" class="teaching-poster"><a class="poster-open" href="{image}" data-open-poster><img src="{image}" alt="{e(v["diagram"]["alt"])}" width="1024" height="1536" fetchpriority="high"></a><figcaption>{e(caption)}</figcaption></figure><div class="poster-tools"><button type="button" class="zoom-button" data-open-poster>{e(enlarge)}</button><a href="{image}" download="{l["id"]}-{lang}.png">{e(download)}</a></div><details id="notes" class="supporting-notes"><summary>{e(supplement_title)}</summary><div class="supplement-content"><p class="metadata">{e(t["updated"])} {DATE} · {e(t["review"])} 2027-06-02</p><p>{prose(v["scenario"])}</p>{body}</div></details><nav class="page-nav">{nav}</nav></article><dialog id="poster-zoom" class="poster-dialog"><form method="dialog"><button>{e(close)}</button></form><img src="{image}" alt="{e(v["diagram"]["alt"])}"></dialog></main>'
    return shell(lang,path,v['title'],v['dek'],content,lesson_path(l,other),l['id'])


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    for lang in ['en','zh']:
        write(out,f'{lang}/index.html',home(lang,f'{lang}/index.html'))
        for l in LESSONS:
            write(out,lesson_path(l,lang),lesson_page(l,lang))
            write(out,f'diagrams/{lang}/{l["id"]}.svg',diagram_svg(l[lang]['diagram'],lang,l['id']))
    write(out,'index.html',home('en','index.html'))
    write(out,'404.html',shell('en','404.html',T['en']['title404'],'Page not found',f'<main id="main" class="not-found"><h1>{T["en"]["title404"]}</h1><a href="en/index.html">{T["en"]["back"]}</a></main>','zh/index.html'))
    shutil.copytree(ROOT/'site-assets',out/'assets',dirs_exist_ok=True)
    for lang in ['en','zh']:
        shutil.copytree(ROOT/'visual-assets'/lang,out/'posters'/lang,dirs_exist_ok=True)
    write(out,'.nojekyll','')
    write(out,'robots.txt','User-agent: *\nAllow: /\nSitemap: '+SITE+'/sitemap.xml\n')
    urls=['en/index.html','zh/index.html']+[lesson_path(l,lang) for l in LESSONS for lang in ['en','zh']]
    write(out,'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}/{p}</loc><lastmod>2026-12-06</lastmod></url>' for p in urls)+'</urlset>')

def fingerprints(path):
    return {str(p.relative_to(path)):hashlib.sha256(p.read_bytes()).hexdigest() for p in path.rglob('*') if p.is_file()}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            build(Path(temp));expected=fingerprints(Path(temp));actual=fingerprints(ROOT/'docs')
            if expected!=actual:raise SystemExit('Generated docs/ is out of date. Run python scripts/build.py')
        print('Generated site matches all source files.')
    else:
        if (ROOT/'docs').exists():shutil.rmtree(ROOT/'docs')
        build(ROOT/'docs');print(f'Built {len(LESSONS)*2} lesson pages, 24 SVG diagrams and bilingual homepages.')
