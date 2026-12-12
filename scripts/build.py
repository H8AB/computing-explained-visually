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
SEASONS = json.loads((ROOT/"curriculum/seasons.json").read_text())
DATE = SEASONS['released_at']
ROADMAP = json.loads((ROOT/"curriculum/roadmap.json").read_text())
REPO = "https://github.com/H8AB/computing-explained-visually"
SITE = "https://h8ab.github.io/computing-explained-visually"
LESSONS = sorted([json.loads(p.read_text()) for p in (ROOT/"content/lessons").glob("*.json")], key=lambda l:int(l["id"]))
EXAMPLES = json.loads((ROOT/'examples/catalog.json').read_text())
RADARS = {season['id']: json.loads((ROOT/season['current_context_path']).read_text())
          for season in SEASONS['seasons']}
T = {
 "en": {"brand":"Computing, Explained Visually", "series":"FIRST SEASON", "title":"See the system behind everyday life.", "intro":"Twelve illustrated lessons connect everyday questions to computer science, real work, and AI. Follow complete examples at your own pace.", "start":"Start reading", "all":"Explore the lessons", "lessons":"Lessons", "about":"About the project", "radar":"Updates", "source":"Source on GitHub", "read":"Read lesson", "min":"min · estimated", "search":"Find a lesson", "placeholder":"Search titles and topics", "diagram":"The visual explanation", "worked":"A complete example", "misconceptions":"Common misconceptions", "takeaways":"What to remember", "glossary":"Key terms", "sources":"Sources and verification", "previous":"Previous lesson", "next":"Next lesson", "contents":"On this page", "updated":"Verified", "review":"Next review", "prior":"Background reading", "svg":"Open editable SVG", "story":"Start with something familiar", "code":"The example, from input to output", "input":"Synthetic input · USD", "output":"Actual output", "implementation":"Complete Python implementation", "code_note":"This worked example runs locally with Python 3.9+ and the standard library. It uses synthetic purchases, makes no network requests, and writes a new output file. No setup is needed to read the explanation.", "footer":"Original educational content · CC BY 4.0. Code · MIT. Sources retain their own terms.", "empty":"No matching lessons. Try a different term.", "edition":"Season 01 · 12 lessons · English / 中文", "intro1":"Understand the landscape", "intro2":"Open the system", "intro3":"Follow the program", "method":"One question. A clear diagram. A worked example.", "method_body":"Each lesson shows what happens, why it happens, and where the explanation stops. There are no assignments or quizzes. Read the two languages independently, or switch languages within the same lesson.", "about_body":"An open course for curious people, with no assumed university mathematics or programming background. Four recurring stories—messages, purchases, photos, and AI assistants—connect concepts that are often taught separately.", "about_scope":"The full roadmap has 12 directions and six depths. This first season establishes a shared vocabulary and follows a small automation tool all the way to a checked result. This release has editorial and implementation checks; independent classroom or reader validation has not yet been completed.", "current":"Dated observations, not a model leaderboard", "radar_intro":"These short notes separate announcements, evidence, and implications for the course. Publication dates and verification dates are recorded separately.", "implication":"What it changes in the course", "evidence":"Evidence and limits", "checked":"Source checked", "title404":"This page is not here", "back":"Return to the course", "home":"Course home", "status":"Published", "note":"Editorial note", "note_body":"Written and translated with AI assistance, then checked for consistency, sources and example behavior. Corrections are welcome through GitHub Issues. This edition does not claim independent expert peer review.", "diagram_key":"Read each labeled block as a distinct part. Lines show the relationships described in the caption; placement does not represent physical distance or measured time."},
 "zh": {"brand":"图解计算机世界", "series":"第一季", "title":"看见日常生活背后的计算机系统。", "intro":"12 篇图解，从生活问题走进计算机原理、现实工作和 AI。通过完整示例，按自己的节奏理解数字世界。", "start":"开始阅读", "all":"浏览课程", "lessons":"课程", "about":"关于项目", "radar":"资料更新", "source":"GitHub 源码", "read":"阅读本课", "min":"分钟 · 预计", "search":"查找课程", "placeholder":"搜索标题和知识点", "diagram":"核心图解", "worked":"完整示例", "misconceptions":"常见误解", "takeaways":"值得记住的结论", "glossary":"术语解释", "sources":"来源与核对记录", "previous":"上一课", "next":"下一课", "contents":"本课目录", "updated":"资料核对", "review":"下次复核", "prior":"相关基础", "svg":"打开可编辑 SVG", "story":"生活中的例子", "code":"示例代码与运行结果", "input":"虚构输入数据 · 美元", "output":"实际运行结果", "implementation":"完整 Python 实现", "code_note":"这个完整示例使用 Python 3.9 及以上版本和标准库，在本地运行。数据为虚构购买记录，不访问网络，只创建新的输出文件。只阅读讲解无需安装环境。", "footer":"原创教学内容与图解：CC BY 4.0；代码：MIT。引用资料保留原有许可。", "empty":"没有匹配的课程，可以换一个关键词。", "edition":"第一季 · 12 课 · English / 中文", "intro1":"计算机系统概览", "intro2":"系统内部机制", "intro3":"程序执行过程", "method":"一个问题、一张图解、一个完整示例。", "method_body":"每课解释发生了什么、为什么发生，以及解释适用的边界。没有作业和测验。两种语言可独立阅读，也可以在同一课中切换。", "about_body":"面向有好奇心的大众，不预设大学数学或编程基础。用消息、购物、照片和 AI 助手四条生活线索，把常被分开讲授的概念连接起来。", "about_scope":"长期地图包含 12 个方向和 6 种深度。首期建立共同语言，并完整展示一个生活自动化工具。本版已做编辑一致性与程序检查，尚未完成独立读者试学或课堂验证。", "current":"技术与产业动态", "radar_intro":"这些资料记录了相关的技术与产业动态，并分别标明发布日期、核对日期和适用边界。", "implication":"对课程的启示", "evidence":"证据与边界", "checked":"来源核对", "title404":"这个页面不存在", "back":"返回课程", "home":"课程首页", "status":"已发布", "note":"编辑说明", "note_body":"内容由 AI 辅助编写和翻译，已检查双语内容、资料来源和示例运行结果。欢迎通过 GitHub Issue 提出更正；本版尚未经过独立专家评审。", "diagram_key":"每个带标签的块表示一个组成部分，连线关系以图注为准；位置不代表实际距离或实测时间。"}
}

def e(value): return html.escape(str(value), quote=True)
def prose(value):
    escaped=e(value)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',escaped)
def paragraphs(items): return ''.join(f'<p>{prose(x)}</p>' for x in items)
def lesson_path(lesson, lang): return f'{lang}/lessons/{lesson["id"]}-{lesson["slug"]}/index.html'
def poster_source(lesson,lang,pre):
    if lesson['id'].startswith('M'):
        return f'{pre}posters/math/{lang}/{lesson["id"]}.png'
    suffix=f'?v={lesson["poster_revision"]}' if lesson.get('poster_revision') else ''
    return f'{pre}posters/{lang}/{lesson["id"]}.png'+suffix
def root_prefix(path): return '../'*(len(Path(path).parts)-1)
def write(out, path, content):
    target=out/path; target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding='utf-8')

def shell(lang,path,title,description,content,otherpath,lesson_id=None):
    t=T[lang];pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    links=[('index.html#paths','学习路线','Learning paths'), ('index.html#lessons','课程','Lessons'),
           ('curriculum/index.html','知识地图','Map'),
           ('terms/index.html','术语','Terms'),('library/index.html','我的阅读','My reading')]
    section=path.split('/')[1] if '/' in path else ''
    selected={'seasons':1,'lessons':1,'math':1,'curriculum':2,'terms':3,'library':4,'paths':0}.get(section)
    nav=''
    for i,(url,zh,en) in enumerate(links):
        active=' aria-current="location"' if i==selected else ''
        nav+=f'<a href="{pre}{lang}/{url}"{active}>{zh if lang=="zh" else en}</a>'
    languages=''
    for code,label in [('en','English'),('zh','中文')]:
        current='aria-current="page"' if code==lang else ''
        href=pre+(path if code==lang else otherpath)
        languages+=f'<a data-language="{code}" lang="{code}" hreflang="{code if code=="en" else "zh-CN"}" href="{href}" {current}>{label}</a>'
    cover_id=lesson_id or ('M01' if path==math_path(lang) else '01')
    cover=('math/' if cover_id.startswith('M') else '')+lang+'/'+cover_id
    return f'''<!doctype html><html lang="{'en' if lang=='en' else 'zh-CN'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(description)}"><meta name="color-scheme" content="light"><title>{e(title)} · {e(t['brand'])}</title><link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{pre}assets/site.css?v={SEASONS['release_version']}"><link rel="alternate" hreflang="{'zh-CN' if other=='zh' else 'en'}" href="{pre}{otherpath}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="article"><meta property="og:image" content="{SITE}/posters/{cover}.png"><script defer src="{pre}assets/site.js?v={SEASONS['release_version']}"></script></head><body data-root="{pre}" data-version="{SEASONS['release_version']}" data-lang="{lang}" data-lesson="{lesson_id or ''}"><a class="skip" href="#main">{'Skip to content' if lang=='en' else '跳到正文'}</a><header class="site-header"><a class="brand" href="{pre}{lang}/index.html"><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" rx="7" fill="#234de1"/><path d="m11 9-5 6 5 6m8-12 5 6-5 6" fill="none" stroke="white" stroke-width="2"/></svg><span>{e(t['brand'])}</span></a><nav class="main-nav" aria-label="{'Main navigation' if lang=='en' else '主导航'}">{nav}</nav><nav class="languages" aria-label="{'Language' if lang=='en' else '语言'}">{languages}</nav></header>{content}<footer class="site-footer"><div><b>{e(t['brand'])}</b><p>{e(t['footer'])}</p></div><div><nav><a href="{pre}{lang}/index.html#about">{e(t['about'])}</a><a href="{pre}{lang}/index.html#radar">{e(t['radar'])}</a><a href="{REPO}">GitHub ↗</a></nav><span>v{SEASONS['release_version']} · {SEASONS['released_at']}</span></div></footer></body></html>'''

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

def lesson_page(l,lang):
    t=T[lang];v=l[lang];path=lesson_path(l,lang);pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    sections=''.join(f'<section class="reading-section" id="section-{i}"><h2>{e(s["heading"])}</h2>{paragraphs(s["paragraphs"])}</section>' for i,s in enumerate(v['sections']))
    toc=''.join(f'<a href="#section-{i}">{e(s["heading"])}</a>' for i,s in enumerate(v['sections']))
    earlier=' · '.join(f'<a href="{pre}{lesson_path(next(x for x in LESSONS if x["id"]==p),lang)}">{p}</a>' for p in l['prerequisites'])
    walkthrough=''.join(f'<div class="worked-step"><h3>{e(s["title"])}</h3><p>{prose(s["text"])}</p></div>' for s in v['walkthrough'])
    misconception=''.join(f'<div class="distinction"><h3>{prose(m["claim"])}</h3><p>{prose(m["correction"])}</p></div>' for m in v['misconceptions'])
    glossary=''.join(f'<div><dt>{e(g["term"])}</dt><dd>{prose(g["definition"])}</dd></div>' for g in v['glossary'])
    sources=''.join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a><p>{e(s.get("supports_zh",s["supports"]) if lang=="zh" else s["supports"])}</p><span>{e(t["checked"])} {e(s["checked"])}</span></li>' for s in l['sources'])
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
    content=f'''<main id="main" class="reader"><aside class="toc"><a href="{pre}{lang}/index.html#lessons">{e(t['lessons'])}</a><p class="eyebrow">{e(t['contents'])}</p><a href="#visual">{e(t['diagram'])}</a>{toc}<a href="#worked">{e(t['worked'])}</a><a href="#sources">{e(t['sources'])}</a></aside><article class="lesson"><header class="lesson-header"><p class="eyebrow">{e(t['series'])} / {l['id']} · {e(l['level'])}</p><h1>{e(v['title'])}</h1><p class="lesson-dek">{e(v['dek'])}</p><p class="metadata">{l['minutes']} {e(t['min'])} · {e(t['updated'])} {DATE} · {e(t['review'])} 2027-06-02</p>{f'<p class="metadata">{e(t["prior"])}: {earlier}</p>' if earlier else ''}</header><div class="scenario"><p class="eyebrow">{e(t['story'])}</p><p>{prose(v['scenario'])}</p></div><figure id="visual" class="main-diagram"><div class="diagram-viewport"><img src="{pre}diagrams/{lang}/{l['id']}.svg" alt="{e(v['diagram']['alt'])}" width="960" height="560"></div><p class="diagram-hint">{'可横向滚动查看完整图解' if lang=='zh' else 'Scroll horizontally to inspect the full diagram on a small screen'}</p><figcaption>{e(v['diagram']['caption'])}</figcaption><a class="svg-link" href="{pre}diagrams/{lang}/{l['id']}.svg">{e(t['svg'])}</a></figure>{sections}<section class="worked" id="worked"><p class="eyebrow">{e(t['worked'])}</p>{walkthrough}</section>{code}<section class="reading-section"><h2>{e(t['misconceptions'])}</h2>{misconception}</section><section class="reality"><div><p class="eyebrow">{'IN PRACTICE' if lang=='en' else '实际应用'}</p><h2>{e(v['industry']['title'])}</h2><p>{prose(v['industry']['body'])}</p></div><div><p class="eyebrow">{'AI IN PRACTICE' if lang=='en' else 'AI 应用'}</p><h2>{e(v['ai']['title'])}</h2><p>{prose(v['ai']['body'])}</p></div></section><section class="takeaways"><h2>{e(t['takeaways'])}</h2><ul>{''.join(f'<li>{prose(x)}</li>' for x in v['takeaways'])}</ul></section><section class="reading-section" id="glossary"><h2>{e(t['glossary'])}</h2><dl class="glossary">{glossary}</dl></section><section id="sources" class="sources"><h2>{e(t['sources'])}</h2><ol>{sources}</ol></section><nav class="page-nav" aria-label="{'Lesson navigation' if lang=='en' else '课程导航'}">{pagenav}</nav></article></main>'''
    return shell(lang,path,v['title'],v['dek'],content,lesson_path(l,other),l['id'])


# The illustrated posters are the primary teaching surface. The full earlier
# explanations remain available in a closed supplement for accessibility/depth.
supplement_page = lesson_page

def season_for(l):
    return next(season for season in SEASONS['seasons'] if l['id'] in season['lesson_ids'])

def season_name(number,lang):
    return f'第 {number} 期' if lang=='zh' else f'Season {number:02d}'

def casebook_links(lang,pre):
    """Keep the 72-unit map separate from articles applying those units."""
    cases=[l for l in LESSONS if l.get('lesson_type')=='case-study']
    if not cases:return ''
    title='四个完整系统案例' if lang=='zh' else 'Four complete system cases'
    note=('以下图解复用原规划知识，追踪消息、购物、相册和知识助手的完整过程；不增加新的基础单元。' if lang=='zh' else 'These articles apply the original units to messages, shopping, photos and a knowledge assistant; they add no new core units.')
    links=''.join(f'<a href="{pre}{lesson_path(l,lang)}">{e(l[lang]["title"])}</a>' for l in cases)
    return f'<section id="casebook" class="home-supplement"><h2>{title}</h2><p>{note}</p><nav class="story-paths">{links}</nav></section>'

def deep_dive_links(lang,pre):
    articles=[l for l in LESSONS if l.get('lesson_type')=='deep-dive']
    if not articles:return ''
    title='基础知识专题详解' if lang=='zh' else 'Explore the mechanisms in depth'
    note=('沿原单元继续展开具体机制；以下是补充图解，72个基础单元的入口保持不变。' if lang=='zh' else 'These additional illustrated articles develop mechanisms within the original units. The 72 canonical entry points remain unchanged.')
    groups=''
    for season in SEASONS['seasons']:
        items=[l for l in articles if l['id'] in season['lesson_ids']]
        if not items:continue
        links=''.join(f'<a href="{pre}{lesson_path(l,lang)}">{e(l[lang]["title"])}</a>' for l in items)
        groups+=f'<h3>{season_name(season["id"],lang)} · {e(season["title_zh" if lang=="zh" else "title_en"])}</h3><nav class="story-paths">{links}</nav>'
    return f'<section id="deep-dives" class="home-supplement"><h2>{title}</h2><p>{note}</p>{groups}</section>'

def context_for(lesson_id=None,season_id=None):
    if lesson_id:
        lesson=next(l for l in LESSONS if l['id']==lesson_id)
        season_id=season_for(lesson)['id']
    return RADARS[season_id or max(RADARS)]

def evidence_dateline(note,lang):
    if note.get('published'):
        label='发布' if lang=='zh' else 'Published';stamp=note['published']
    elif note.get('document_updated_at'):
        label='文档更新' if lang=='zh' else 'Document updated';stamp=note['document_updated_at']
    else:
        label='资料观察' if lang=='zh' else 'Documentation observed';stamp=note['observed_at']
    return f'{label} {stamp}'

def recent_context(lang,pre,lesson_id=None,season_id=None):
    radar=context_for(lesson_id,season_id)
    notes=[n for n in radar['notes'] if lesson_id is None or lesson_id in n.get('lesson_ids',[])]
    result=''
    for note in notes:
        related=' · '.join(f'<a href="{pre}{lesson_path(next(x for x in LESSONS if x["id"]==i),lang)}">{i}</a>' for i in note.get('lesson_ids',[]))
        label='课程解读' if lang=='zh' else 'Course interpretation'
        result+=f'<article class="radar-note"><p class="eyebrow">{e(evidence_dateline(note,lang))} · {e(note[lang]["category"])}</p><h3>{e(note[lang]["title"])}</h3><p>{e(note[lang]["body"])}</p><p><b>{label}：</b>{e(note[lang]["implication"])}</p><p class="metadata">{e(note[lang].get("limit", ""))}</p><a href="{e(note["url"])}">{e(note.get("source_zh",note["source"]) if lang=="zh" else note["source"])}</a><p class="metadata">{related} · {T[lang]["checked"]} {radar["verified_at"]} · {T[lang]["review"]} {note.get("review_due_at",radar["review_due_at"])}</p></article>'
    return result

def card_scope(lesson,lang):
    if lesson.get("lesson_type")=="case-study":return "综合案例" if lang=="zh" else "Case study"
    if lesson.get("lesson_type")=="deep-dive":return "专题详解" if lang=="zh" else "Deep dive"
    return lesson["level"]

def poster_cards(items,lang,pre,eager,heading="h3"):
    return ''.join(f'<a class="poster-card" data-course data-course-id="{l["id"]}" data-search="{e(l[lang]["title"]+" "+l[lang]["dek"])}" href="{pre}{lesson_path(l,lang)}"><img src="{thumb(l["id"],lang,pre)}" alt="{e(l[lang]["diagram"]["alt"])}" width="1024" height="1536" loading="{"eager" if l["id"] in eager else "lazy"}"><div class="poster-card-caption"><span>{l["id"]} · {card_scope(l,lang)}</span><{heading} data-course-title>{e(l[lang]["title"])}</{heading}></div></a>' for l in items)

MATH = json.loads((ROOT/SEASONS['math_path']).read_text())
CARDS = [dict(spec, **json.loads((ROOT/f"content/math/{spec['id']}.json").read_text()))
         for spec in MATH['cards']]
PLAN = json.loads((ROOT/'curriculum/plan.json').read_text())
UNIT_CARDS = {u['id']: u['math_cards'] for d in PLAN['directions'] for u in d['units']}

def related_math(lesson, card):
    unit = lesson['track']+'-'+lesson['level']
    return (lesson['id'] in card['additional_lessons'] or
            (lesson.get('lesson_type','unit') == 'unit' and card['id'] in UNIT_CARDS[unit]))

def math_path(lang, card=None):
    return f"{lang}/math/" + (card['id'].lower()+'/' if card else '') + 'index.html'

def math_title(lang):
    return '计算机数学图解' if lang=='zh' else 'Math for computing'

def math_links(lesson, lang, pre):
    links = [f'<a href="{pre}{math_path(lang,c)}">{e(c["topic_"+lang])}</a>'
             for c in CARDS if related_math(lesson,c)]
    if not links:
        return ''
    label = '配套数学图解' if lang=='zh' else 'Related math'
    return f'<nav class="math-links" aria-label="{label}"><b>{label}</b>{"".join(links)}</nav>'

def math_grid(lang,pre,home=False):
    tiles = []
    for i,c in enumerate(CARDS):
        v,mid,topic=c[lang],c['id'],c['topic_'+lang]
        search=' '.join([mid,math_title(lang),topic,v['title'],v['dek']]+[s[0] for s in v['sections']])
        loading='lazy' if home or i>=4 else 'eager'
        h='h3' if home else 'h2'
        tiles.append(f"""<a class="poster-card" href="{pre}{math_path(lang,c)}" data-course
 data-course-id="{mid}" data-search="{e(search)}">
 <img src="{thumb(mid,lang,pre)}" width="1024" height="1536" loading="{loading}" alt="{e(v['alt'])}">
 <div class="math-caption"><span>{mid} · {e(topic)}</span>
 <{h} data-course-title>{e(v['title'])}</{h}></div></a>""")
    return '<div class="poster-grid math-grid">'+''.join(tiles)+'</div>'

def math_index(lang):
    path=math_path(lang)
    title=math_title(lang)
    intro=('从 AI 搜索、邮件过滤到数据压缩。选一个感兴趣的问题，点开图解，看清每一步怎么算。'
           if lang=='zh' else 'From AI search to spam filters and compression. Pick a topic and open the picture to follow the math step by step.')
    content=f"""<main id="main" class="visual-home"><header class="gallery-intro">
 <p class="eyebrow">M01 – M08 · English / 中文</p><h1>{title}</h1><p>{intro}</p>
 </header>{math_grid(lang,root_prefix(path))}</main>"""
    return shell(lang,path,title,intro,content,math_path('en' if lang=='zh' else 'zh'))

PATHS = json.loads((ROOT/'curriculum/paths.json').read_text())
ALL = {x['id']:x for x in LESSONS+CARDS}
TRACKS = {t['id']:t for t in ROADMAP['tracks']}

def href(item,lang):
    return math_path(lang,item) if item['id'].startswith('M') else lesson_path(item,lang)

def translation(lang,zh,en):
    return zh if lang=='zh' else en

def thumb(uid,lang,pre):
    revision = ALL[uid].get('poster_revision','1')
    return f'{pre}assets/thumbs/{lang}/{uid}.webp?v={revision}'

def svg(body):
    return f'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75" aria-hidden="true">{body}</svg>'
def icon(d):
    return svg(f'<path d="{d}"/>')
arrow=icon("M4 12h16m-6-6 6 6-6 6")
search=svg('<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>')
icons=[
svg('<rect x="2.5" y="4" width="19" height="13" rx="2"/><path d="M8 21h8m-4-4v4M6 8l2 2-2 2m5 0h3"/>'),
svg('<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><circle cx="12" cy="13" r="2"/><path d="M12 8v3m-2 3-3 2m7-2 3 2M4 13 8 6m8 0 4 7M10 19h4"/>'),
svg('<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4" ry="9.5"/><path d="M3 9h18M3 15h18"/>'),
icon("m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"),
svg('<ellipse cx="12" cy="5.5" rx="8" ry="3.2"/><path d="M4 5.5v13c0 4 16 4 16 0v-13M4 12c0 4 16 4 16 0"/>'),
svg('<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3"/>'),
icon("M3 20h18M5 16v-4m6 4V9m6 7V7M4 8l6-5 4 1 6-2"),
icon("M3 7h6m-3-3v6m9-3h6M4 15l5 5m0-5-5 5m11-4h6m-6 4h6")]
# Navigation artwork is decorative. Course illustrations remain the original posters.
ROUTE_INDEX={slug:i for i,slug in enumerate(('start','ai','web','code','data','systems','industry','math'))}
ZH_TOPICS = ['程序、硬件与网络','模型训练与生成','消息传输与重试','计价规则与程序验证',
             '查询、事务与索引','CPU、内存与进程','AI 服务的成本与定价','向量、概率与统计']
EN_TOPICS = ['Software and hardware','Training and generation','Delivery and retries','From rules to tests',
             'Queries and transactions','CPU, memory and processes','AI pricing and costs','Vectors and statistics']
STORIES = [
    ('08','发出消息后，什么时候才算送达？','When has a message actually arrived?'),
    ('12','怎样用 Python 自动整理一份账单？','How can Python sort a bill automatically?'),
    ('32','屏幕上的三角形是怎样画出来的？','How does a triangle get drawn on screen?'),
    ('36','AI 怎样找到回答问题的依据？','How does AI find evidence for an answer?')
]

def path_content(lang,pre):
    zh=lang=='zh'
    tiles=''
    for slug,z,t,_,__,ids in PATHS:
        i=ROUTE_INDEX[slug]
        summary=(ZH_TOPICS if zh else EN_TOPICS)[i]
        count=len(ids.split())
        tiles+=f"""<a class="route r{i%4}" href="{pre}{lang}/paths/{slug}/index.html">
 <span class="symbol">{icons[i]}</span><div><h3>{e(z if zh else t)}</h3><p>{e(summary)}</p></div>
 <small>{count} {'篇' if zh else 'reads'}</small></a>"""
    return f"""<section id="paths"><div class="heading"><h2>{'学习路线' if zh else 'Learning paths'}</h2>
 <a href="{pre}{lang}/curriculum/index.html">{'查看知识地图' if zh else 'Course map'} {arrow}</a></div>
 <div class="routes">{tiles}</div></section>"""

def focus_home(lang,pre):
    zh=lang=='zh'
    title='看懂计算机怎样工作' if zh else 'How computers work'
    sub=('消息怎样到达朋友的手机？AI 怎样生成回答？从一张图开始，了解背后的计算机原理。'
         if zh else 'How does a message reach a friend’s phone? How does AI write a reply? Follow the pictures to see how it works.')
    counts=(f'{len(SEASONS["seasons"])} 期 · {len(LESSONS)} 课 · {len(CARDS)} 张数学图解' if zh else
            f'{len(SEASONS["seasons"])} seasons · {len(LESSONS)} lessons · {len(CARDS)} math guides')
    stories=''
    for uid,z,en in STORIES:
        l=ALL[uid]
        meta=f'第 {int(uid)} 课　·　约 {l["minutes"]} 分钟' if zh else f'Lesson {int(uid)} · ~{l["minutes"]} min'
        stories+=f"""<a class="story" href="{pre}{href(l,lang)}">
 <img alt="" width="98" height="147" loading="lazy" src="{thumb(uid,lang,pre)}">
 <div><small>{e(l[lang]['title'])}</small><h3>{e(z if zh else en)}</h3><p>{meta}</p></div></a>"""
    return f"""<header class="welcome"><div class="intro"><div class="kicker">{counts}</div><h1>{title}</h1><p>{sub}</p>
 <div class="actions"><a class="primary" href="{pre}{lang}/paths/start/index.html">{'从零开始' if zh else 'Start here'} {arrow}</a>
 <a class="secondary" href="#lessons">{search} {'搜索课程' if zh else 'Find lessons'}</a></div></div>
 <img width="960" height="640" src="{pre}assets/paths.webp" alt="" fetchpriority="high"></header>
 <a class="resume-reading" data-resume-label="{'继续阅读' if zh else 'Continue reading'}" hidden></a>
 {path_content(lang,pre)}
 <section id="stories"><div class="heading"><h2>{'从日常问题开始' if zh else 'Everyday questions'}</h2>
 <a href="{pre}{lang}/seasons/07/index.html">{'更多案例' if zh else 'More cases'} {arrow}</a></div>
 <div class="stories">{stories}</div></section>"""

def course_directory(lang,pre,groups):
    zh=lang=='zh'
    links=[]
    for season in SEASONS['seasons']:
        n=season['id']
        title=season['title_'+lang].replace('AI系统','AI 系统').replace('AI评估','AI 评估').replace('AI基础','AI 基础')
        links.append(f'<a href="{pre}{lang}/seasons/{n:02}/index.html"><small>{season_name(n,lang)}</small><b>{e(title)}</b>{arrow}</a>')
    remaining=len(links)-4
    expand=f'展开其余 {remaining} 期' if zh else f'Show {remaining} more seasons'
    return f"""<div class="season-list">{''.join(links[:4])}</div>
 <details class="other-seasons"><summary><span>{expand}</span><span>{'收起其余各期' if zh else 'Show fewer seasons'}</span></summary><div class="season-list">{''.join(links[4:])}</div></details>
 <a class="feature" href="{pre}{math_path(lang)}">{math_title(lang)} · {len(CARDS)} {'篇' if zh else 'guides'} {arrow}</a>
 <details class="all-posters"><summary>{'浏览全部图解' if zh else 'Browse all posters'}</summary>{groups}</details>"""


def route_page(lang,route):
    slug,z,t,zsub,esub,ids=route
    zh=lang=='zh'
    path=f'{lang}/paths/{slug}/index.html'
    pre=root_prefix(path)
    title,sub=(z,zsub) if zh else (t,esub)
    units=ids.split()
    mins=sum(ALL[u].get('minutes',8) for u in units)
    lines=''
    for i,uid in enumerate(units,1):
        item=ALL[uid]
        prior=[ALL[k] for k in item.get('prerequisites',[]) if k not in units[:i-1]]
        links=' · '.join(f'<a href="{pre}{href(l,lang)}">{e(l[lang]["title"])}</a>' for l in prior)
        background=f'<details><summary>{T[lang]["prior"]}</summary>{links}</details>' if links else ''
        lines+=f"""<li data-row="{uid}"><img width="112" height="168" loading="lazy" src="{thumb(uid,lang,pre)}" alt="">
 <div><small>{i:02} / {len(units):02} · {item.get('minutes',8)} {'分钟' if zh else 'min'} <span data-status></span></small>
 <h2><a data-step href="{pre}{href(item,lang)}?path={slug}">{e(item[lang]['title'])}</a></h2>
 <p>{e(item[lang]['dek'])}</p>{background}</div></li>"""
    estimate=f'约 {mins} 分钟' if zh else f'~{mins} min'
    content=f"""<main id="main" class="directory route-page"><header class="gallery-intro r{ROUTE_INDEX[slug]%4}"><span class="symbol">{icons[ROUTE_INDEX[slug]]}</span><p class="eyebrow"><a href="{pre}{lang}/index.html#paths">{'全部路线' if zh else 'All paths'}</a> / {estimate}</p>
 <h1>{e(title)}</h1><p>{e(sub)}</p><div data-progress hidden></div></header>
 <ol class="itinerary">{lines}</ol></main>"""
    return path,shell(lang,path,title,sub,content,path.replace(lang+'/',('en' if zh else 'zh')+'/',1))

def library(lang):
    zh=lang=='zh'
    path=f'{lang}/library/index.html'
    pre=root_prefix(path)
    title='我的阅读' if zh else 'My reading'
    sub='阅读记录和收藏只保存在当前浏览器。读完一篇后，可在图解下方标记已读。' if zh else 'Progress and saved items stay in this browser. Mark a lesson as read below its poster.'
    tabs=''.join(f'<button data-shelf="{name}">{label}</button>' for name,label in
        zip(['history','saved','done'],['最近阅读','收藏','已读'] if zh else ['Recent','Saved','Read']))
    rows=''.join(f"""<li hidden data-row="{uid}"><a href="{pre}{href(l,lang)}"><img loading="lazy" width="62" height="93" alt="" src="{thumb(uid,lang,pre)}"><div><small>{uid} · {l.get('minutes',8)} {'分钟' if zh else 'min'}</small>
 <strong data-course-title>{e(l[lang]['title'])}</strong> <span data-status></span></div>{arrow}</a></li>""" for uid,l in ALL.items())
    content=f"""<main id="main" class="directory library-page"><header class="gallery-intro"><h1>{title}</h1><p>{sub}</p>
 <div hidden data-progress></div></header><a hidden class="resume-reading" data-resume-label="{'继续阅读' if zh else 'Continue reading'}"></a><nav class="switch" hidden id="shelves">{tabs}</nav>
 <p id="shelf-empty">{'请启用 JavaScript 和本地存储以查看记录。' if zh else 'Enable JavaScript and local storage to see your history.'}</p>
 <ul id="library">{rows}</ul><a href="{pre}{lang}/index.html#paths">{'选择学习路线' if zh else 'Choose a path'} →</a></main>"""
    return path,shell(lang,path,title,sub,content,('en' if zh else 'zh')+'/library/index.html')

def terms_page(lang):
    zh=lang=='zh'
    path=f'{lang}/terms/index.html'
    title='计算机术语索引' if zh else 'Computing glossary'
    sub='可用中文、英文或缩写搜索，也能按方向和英文首字母筛选。点课程标题查看具体用法。' if zh else 'Search in either language or filter by topic and initial. Follow a lesson title to see a term in context.'
    terms={}
    for l in LESSONS:
        for i,g in enumerate(l[lang]['glossary']):
            pair=l['en' if zh else 'zh']['glossary'][i]['term']
            terms.setdefault((g['term'].split(' · ')[0],pair.split(' · ')[0]),[]).append((l,g['definition'],'glossary'))
    for uid,i,z,en,dz,de in json.loads((ROOT/'curriculum/math-terms.json').read_text()):
        terms.setdefault((z,en) if zh else (en,z),[]).append((ALL[uid],dz if zh else de,f'section-{i}'))
    rows=''
    for (term,other),values in sorted(terms.items(),key=lambda x:x[0][1 if zh else 0].casefold()):
        body=''.join(f'<dd>{prose(desc)} <a href="../../{href(l,lang)}#{anchor}">{e(l[lang]["title"])}</a></dd>' for l,desc,anchor in values)
        label=term.split(' · ')[0]
        extra=other.split(' · ')[0]
        letter=(other if zh else term).strip()[0].upper()
        initial=letter if letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' else '#'
        topics=' '.join(sorted({l.get('track','math') for l,_,_ in values}))
        rows+=f'<div data-term data-letter="{initial}" data-topics="{topics}"><dt>{e(label)} <small>{e(extra) if label.lower()!=extra.lower() else ""}</small></dt>{body}</div>'
    alphabet=''.join(f'<button type="button" data-letter-choice="{ch}">{ch}</button>' for ch in '#ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    content=f"""<main id="main" class="directory terms-page"><header class="gallery-intro"><h1>{title}</h1><p>{sub}</p></header>
 <div class="term-panel" hidden><div class="term-search"><label>{search}<input id="term-filter" aria-label="{title}" type="search" placeholder="{'搜索术语或缩写' if zh else 'Find a term or abbreviation'}"></label>{filters(lang)}</div>
 <div class="alphabet" role="group" aria-label="{'按英文首字母筛选' if zh else 'Filter by initial'}"><button type="button" data-letter-choice="">{'全部' if zh else 'All'}</button>{alphabet}</div>
 <div class="result-line"><span role="status" id="term-count">{len(terms)}</span><button id="reset-terms">{'清除筛选' if zh else 'Reset filters'}</button></div></div>
 <dl class="lexicon">{rows}</dl><p hidden id="no-terms">{'没有匹配的术语，试试其他关键词或清除筛选。' if zh else 'No terms match. Try another word or clear the filters.'}</p>
 <nav class="pagination" hidden><button id="earlier">{'上一页' if zh else 'Previous'}</button><span></span><button id="later">{'下一页' if zh else 'Next'}</button></nav></main>"""
    return path,shell(lang,path,title,sub,content,('en' if zh else 'zh')+'/terms/index.html')

def collection_pages(lang):
    yield library(lang)
    yield terms_page(lang)
    for route in PATHS:
        yield route_page(lang,route)

def directory_data():
    def flatten(v):
        if isinstance(v,list):return ' '.join(map(flatten,v))
        if isinstance(v,dict):return flatten(list(v.values()))
        return str(v)
    def record(l):
        uid=l['id']
        return [l.get('track','math'),l.get('season',0),
                ' '.join(l[lang]['title'] for lang in ['zh','en']),
                flatten([l['zh'],l['en']])]
    data={'entries':{uid:record(l) for uid,l in ALL.items()},
          'aliases':json.loads((ROOT/'curriculum/search-aliases.json').read_text())}
    return 'window.courseData='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n'

def reader_tools(item,lang,pre):
    zh=lang=='zh'
    v=item[lang]
    guide=v.get('walkthrough') or [dict(title=h,text=p) for h,p in v['sections']]
    steps=''.join(f'<li><strong>{e(g["title"])}</strong><p>{prose(g["text"])}</p></li>' for g in guide)
    controls=f"""<div class="reading-tools" hidden>
 <div class="switch"><button data-mode="poster" aria-pressed="true">{'整图' if zh else 'Poster'}</button>
 <button data-mode="guide" aria-pressed="false">{'分段精读' if zh else 'Step by step'}</button></div>
 <button type="button" data-save aria-pressed="false">{'☆ 收藏' if zh else '☆ Save'}</button></div>
 <div id="guide" hidden><h2 class="guide-title">{e(v['title'])}</h2><ol>{steps}</ol></div>"""
    pathnav=''
    for slug,z,t,_,__,ids in PATHS:
        units=ids.split()
        if item['id'] not in units:continue
        idx=units.index(item['id'])
        after=ALL[units[idx+1]] if idx+1<len(units) else None
        step=(f'<a href="{pre}{href(after,lang)}?path={slug}">{("接着读" if zh else "Next")} · {e(after[lang]["title"])} →</a>' if after else ('已到达路线终点' if zh else 'End of this path'))
        pathnav+=f'<nav data-path="{slug}" hidden><a href="{pre}{lang}/paths/{slug}/index.html">{e(z if zh else t)} · {idx+1}/{len(units)}</a>{step}</nav>'
    more=''
    if item.get('unit_id'):
        related=[l for l in LESSONS if l!=item and l['unit_id']==item['unit_id']]
        if not related:related=[l for l in LESSONS if item['id'] in l['prerequisites'] or l['id'] in item['prerequisites']][:3]
        if related:
            links=''.join(f'<a href="{pre}{href(l,lang)}">{e(l[lang]["title"])}</a>' for l in related)
            more=f'<nav class="math-links"><b>{"同一主题" if zh else "Explore this topic"}</b>{links}</nav>'
    return controls, pathnav, more

def filters(lang):
    zh=lang=='zh'
    options=''.join(f'<option value="{k}">{e(v["name_"+lang])}</option>' for k,v in TRACKS.items())
    return f"""<select id="track" hidden aria-label="{'按方向筛选' if zh else 'Filter by topic'}">
 <option value="">{'全部方向' if zh else 'All topics'}</option>{options}
 <option value="math">{'数学图解' if zh else 'Math'}</option></select>"""

def math_page(index,lang):
    c=CARDS[index]
    mid,v,zh=c['id'],c[lang],lang=='zh'
    path=math_path(lang,c)
    pre=root_prefix(path)
    image=poster_source(c,lang,pre)
    def tr(zh_text,en_text):
        return zh_text if zh else en_text
    sections=''.join(f'<section class="reading-section" id="section-{j}"><h2>{e(h)}</h2><p>{prose(p)}</p></section>'
                     for j,(h,p) in enumerate(v['sections'],1))
    sources=''
    for s in c['sources']:
        date=(tr('发布于 ','Published ')+s['published']+' · ' if s['published'] else '')
        sources+=f"""<li><a href="{e(s['url'])}">{e(s['title'])}</a>
 <p>{e(s['version'])} · {date}{T[lang]['updated']} {s['observed']}</p></li>"""
    related=''.join(f'<a href="{pre}{lesson_path(l,lang)}">{e(l[lang]["title"])}</a>'
                    for l in LESSONS if related_math(l,c))
    nav=''
    for pos,label in [(index-1,tr('上一张','Previous')), (index+1,tr('下一张','Next'))]:
        dest=CARDS[pos] if 0<=pos<len(CARDS) else None
        name=dest[lang]['title'] if dest else math_title(lang)
        nav+=f'<a href="{pre}{math_path(lang,dest)}"><span>{label if dest else tr("全部图解","All cards")}</span><strong>{e(name)}</strong></a>'
    content=f"""<main id="main" class="visual-reader"><article class="lesson visual-lesson">
 <header class="visual-title"><p class="eyebrow"><a href="{pre}{math_path(lang)}">{math_title(lang)}</a> / {mid} · {e(c['topic_'+lang])}</p>
 <h1 class="sr-only">{e(v['title'])}</h1></header>
 <figure id="visual" class="teaching-poster"><a class="poster-open" href="{image}" data-open-poster>
 <img src="{image}" alt="{e(v['alt'])}" width="1024" height="1536" fetchpriority="high"></a>
 <figcaption>{prose(v['dek'])}</figcaption></figure>
 <div class="poster-tools"><a class="zoom-button" href="{image}" data-open-poster>{tr('放大图解','Enlarge the illustration')}</a>
 <a href="{image}" download="{mid}-{lang}.png">{tr('下载图解（PNG）','Download the poster')}</a></div>
 <details id="notes" class="supporting-notes"><summary>{tr('逐步推导、适用条件与来源','Worked example, assumptions and sources')}</summary>
 <div class="supplement-content">{sections}
 <section id="sources" class="sources"><h2>{T[lang]['sources']}</h2><p>{prose(v['evidence'])}</p>
 <ol>{sources}</ol><p class="metadata">{T[lang]['review']} {MATH['review_due']}</p></section></div></details>
 <nav class="math-links"><b>{tr('相关课程','Related lessons')}</b>{related}</nav>
 <nav class="page-nav">{nav}</nav></article>
 <dialog id="poster-zoom" class="poster-dialog"><form method="dialog"><button>{tr('关闭放大图','Close enlarged poster')}</button></form>
 <img src="{image}" alt="{e(v['alt'])}"></dialog></main>"""
    content=enhance_reader(content,c,lang,pre)
    return shell(lang,path,v['title'],v['dek'],content,math_path('en' if zh else 'zh',c),mid)


def home(lang,path,selected_season=None):
    t=T[lang];pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    intro='从消息、购物、照片和 AI 助手出发，先读图，再逐层深入。' if lang=='zh' else 'Messages, purchases, photos and AI assistants. Start with a picture, then follow your curiosity deeper.'
    navigation=f'<a href="{pre}{lang}/index.html#lessons">'+('全部课程' if lang=='zh' else 'All lessons')+'</a>'
    for season in SEASONS['seasons']:
        active='aria-current="page"' if selected_season==season['id'] else ''
        navigation+=f'<a {active} href="{pre}{lang}/seasons/{season["id"]:02d}/index.html">{season_name(season["id"],lang)}</a>'
    picker_label=('按期浏览' if lang=='zh' else 'Browse by season')
    picker_scope=season_name(selected_season,lang) if selected_season else ''
    season_picker=f'<details class="season-picker"><summary>{e(picker_label)} · {e(picker_scope)}</summary><nav class="season-tabs" aria-label="{e(picker_label)}">{navigation}</nav></details>'
    groups=''
    for season in SEASONS['seasons']:
        if selected_season and selected_season!=season['id']:continue
        items=[l for l in LESSONS if l['id'] in season['lesson_ids']]
        eager={l['id'] for l in items[:3]} if selected_season else set()
        if season.get('kind')=='case-study':
            casebook=json.loads((ROOT/'curriculum/casebook.json').read_text())
            cards=''
            for case in casebook['cases']:
                articles=[l for l in items if l['id'] in case['lesson_ids']]
                name=case['title_zh' if lang=='zh' else 'title_en']
                cards+=f'<section class="case-group" id="case-{case["id"]}"><h3>{e(name)}</h3><div class="poster-grid">{poster_cards(articles,lang,pre,eager,"h4")}</div></section>'
        else:
            cards=f'<div class="poster-grid">{poster_cards(items,lang,pre,eager)}</div>'
        if selected_season:
            title=season["title_"+lang]
            edition=f'{season_name(selected_season,lang)} · {len(items)} '+('课' if lang=='zh' else 'lessons')
            groups=f'<section class="season-group" id="season-{selected_season}">{cards}</section>'
        else:
            groups+=f'<section class="season-group" id="season-{season["id"]}"><header><p class="eyebrow">{season_name(season["id"],lang)}</p><h2>{e(season["title_"+lang])}</h2></header>{cards}</section>'
    if selected_season:
        heading=f'<header class="gallery-intro"><p class="eyebrow">{edition}</p><h1>{e(title)}</h1></header>'
        label='本期课程' if lang=='zh' else 'In this season'
        page_class='season-page'
    else:
        groups+=f'<section class="season-group"><header><h2><a href="{pre}{math_path(lang)}">{math_title(lang)}</a></h2></header>{math_grid(lang,pre,True)}</section>'
        groups=course_directory(lang,pre,groups)
        heading=focus_home(lang,pre)
        label='全部课程' if lang=='zh' else 'All lessons'
        page_class='front'
        season_picker=''
    notes_title='资料更新与来源' if lang=='zh' else 'Source notes and updates'
    content=f'<main id="main" class="visual-home {page_class}">{heading}<div id="lessons" class="course-head"><h2>{label}</h2><label>{search}<span class="sr-only">{e(t["search"])}</span><input id="course-search" type="search" placeholder="{e(t["placeholder"])}"></label>{filters(lang)}</div><div class="browse">{season_picker}<span id="search-count" role="status"></span></div><div id="matches" class="poster-grid" hidden></div><div id="catalog">{groups}</div><p id="search-empty" hidden>{e(t["empty"])}</p><section id="radar" class="home-supplement"><details><summary>{notes_title} · {DATE}</summary><p>{e(t["radar_intro"])}</p>{recent_context(lang,pre,season_id=selected_season)}</details></section><section id="about" class="home-supplement"><details><summary>{e(t["about"])}</summary><p>{e(t["about_body"])}</p><p>{e(t["note_body"])}</p><p><a href="{pre}{lang}/curriculum/index.html">{("查看原规划与发布进度" if lang=="zh" else "Original curriculum and publication progress")}</a> · <a href="{REPO}/blob/main/PROJECT_BRIEF.md">{("原始需求与长期要求" if lang=="zh" else "Original brief and permanent requirements")}</a></p></details></section></main>'
    alternate=f'{other}/seasons/{selected_season:02d}/index.html' if selected_season else f'{other}/index.html'
    return shell(lang,path,title if selected_season else t['brand'],intro,content,alternate)

def curriculum_page(lang):
    path=f'{lang}/curriculum/index.html';pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    title='知识地图 · 72 个单元' if lang=='zh' else 'Course map · 72 units'
    info='选一个方向，从生活现象读到产业应用。课内的“相关基础”可以帮你补齐前面的知识。' if lang=='zh' else 'Pick a topic and follow it from everyday questions to industry applications. Each lesson links to background reading.'
    labels=[level['name_zh' if lang=='zh' else 'name_en'] for level in ROADMAP['levels']]
    rows=''
    for track in ROADMAP['tracks']:
        cells=''
        for unit in track['units']:
            name=unit['title_zh' if lang=='zh' else 'title_en'];uid=unit['id']
            published=next((l for l in LESSONS if l.get('lesson_type','unit')=='unit' and l['track']+'-'+l['level']==uid),None)
            if published:
                item=f'<a data-unit="{published["id"]}" href="{pre}{lesson_path(published,lang)}">{e(published[lang]["title"])}</a><small>{season_name(season_for(published)["id"],lang)} · {published["id"]}</small>'
            else:item=f'<span>{e(name)}</span><small>{"待发布" if lang=="zh" else "Planned"}</small>'
            cells+=f'<td><code>{uid}</code>{item}</td>'
        rows+=f'<tr><th>{track["id"]}<br>{e(track["name_zh" if lang=="zh" else "name_en"])}</th>{cells}</tr>'
    content=f'<main id="main" class="visual-home curriculum-page"><header class="gallery-intro"><p class="eyebrow">{"12 个方向 · 6 个层次" if lang=="zh" else "12 topics · 6 levels"}</p><h1>{title}</h1><p>{info}</p><div data-map-progress hidden></div><p><a href="{pre}{math_path(lang)}">{math_title(lang)} · M01 – M08</a></p></header><div class="curriculum-table"><table><thead><tr><th>{"方向" if lang=="zh" else "Direction"}</th>'+''.join(f'<th>L{i} · {name}</th>' for i,name in enumerate(labels))+f'</tr></thead><tbody>{rows}</tbody></table></div>{casebook_links(lang,pre)}{deep_dive_links(lang,pre)}<p><a href="{REPO}/blob/main/curriculum/original-blueprint.json">{("完整原始规划" if lang=="zh" else "Full original blueprint")}</a> · <a href="{REPO}/blob/main/PROJECT_BRIEF.md">{("原始需求与已确认要求" if lang=="zh" else "Original brief and accepted requirements")}</a></p></main>'
    choices=''
    for track in ROADMAP['tracks']:
        units=''
        for unit in track['units']:
            core=next(l for l in LESSONS if l['unit_id']==unit['id'] and l.get('lesson_type','unit')=='unit')
            units+=f'<a data-unit="{core["id"]}" href="{pre}{lesson_path(core,lang)}"><small>{core["level"]} · {e(labels[int(core["level"][1])])}</small> {e(core[lang]["title"])}</a>'
        choices+=f'<details><summary>{e(track["name_"+lang])}<span data-track-count></span></summary>{units}</details>'
    content=content.replace('<div class="curriculum-table">',f'<div class="compact-map">{choices}</div><div class="curriculum-table">')
    return shell(lang,path,title,info,content,f'{other}/curriculum/index.html')

def lesson_page(l,lang):
    t=T[lang];v=l[lang];path=lesson_path(l,lang);pre=root_prefix(path);other='zh' if lang=='en' else 'en'
    season=season_for(l); unit_id=l['track']+'-'+l['level']
    scope_label=(card_scope(l,lang)+' · '+unit_id) if l.get('lesson_type') in ['case-study','deep-dive'] else unit_id
    verified=l.get('verified_at',max(src['checked'] for src in l['sources']))
    review=l.get('review_due_at', '2027-06-06' if season['id']>1 else '2027-06-02')
    original=supplement_page(l,lang)
    body=re.search(r'<article class="lesson">(.*?)</article>',original,re.S).group(1)
    body=re.sub(r'<header class="lesson-header">.*?</header>','',body,count=1,flags=re.S)
    body=re.sub(r'<div class="scenario">.*?</div>','',body,count=1,flags=re.S)
    body=re.sub(r'<figure id="visual".*?</figure>','',body,count=1,flags=re.S)
    body=re.sub(r'<nav class="page-nav".*?</nav>','',body,count=1,flags=re.S)
    if l.get('lesson_type') in ['case-study','deep-dive']:
        related=[next(x for x in LESSONS if x.get('lesson_type','unit')=='unit' and x['track']+'-'+x['level']==uid) for uid in l['related_unit_ids']]
        label=('本篇展开的基础知识' if lang=='zh' else 'Foundations developed in this article') if l.get('lesson_type')=='deep-dive' else ('本篇综合运用的基础知识' if lang=='zh' else 'Foundations applied in this case')
        links=' · '.join(f'<a href="{pre}{lesson_path(x,lang)}">{e(x[lang]["title"])}</a>' for x in related)
        body=f'<p><b>{label}：</b>{links}</p>'+body
    if l.get('depth_review_id'):
        label='按信息充实度要求逐课审查并修订' if lang=='zh' else 'Reviewed and revised for explanatory depth'
        body=f'<p class="metadata">{label} · {l["revised_at"]} · <a href="{REPO}/tree/main/reviews/{l["depth_review_id"]}">{"逐课审查记录" if lang=="zh" else "Lesson review records"}</a></p>'+body
    supplement_title='详解、完整示例与来源' if lang=='zh' else 'Explanation, examples and sources'
    enlarge='放大图解' if lang=='zh' else 'Enlarge the illustration'
    download='下载图解（PNG）' if lang=='zh' else 'Download the poster'
    close='关闭放大图' if lang=='zh' else 'Close enlarged poster'
    caption='核心内容请从图中阅读；详细解释与来源可在下方展开。图中价格与场景为教学示例。' if lang=='zh' else 'Read the core explanation inside the image. Supporting text and sources are below. Prices and scenes are teaching examples.'
    if l['id']=='24':
        caption=('图中展示监督学习的简化示例，不代表机器学习的全部范式。详解、来源和相关案例可在下方展开。' if lang=='zh' else 'The poster illustrates supervised learning, one machine-learning approach. Explanation, sources and contemporary context are below.')
    if int(l['id'])>=25 or l.get('depth_review_id'):
        caption=v['diagram']['caption']
    image=poster_source(l,lang,pre)
    previous=next((x for x in LESSONS if int(x['id'])==int(l['id'])-1),None);following=next((x for x in LESSONS if int(x['id'])==int(l['id'])+1),None)
    nav=''.join(f'<a href="{pre}{lesson_path(x,lang)}"><span>{e(t[key])}</span><strong>{e(x[lang]["title"])}</strong></a>' for x,key in [(previous,'previous'),(following,'next')] if x)
    if l['id'] in ['21','22']:
        folder=ROOT/'examples'/('order-store' if l['id']=='21' else 'retry-service')
        script=folder/('report.py' if l['id']=='21' else 'demo.py')
        output='Ana: USD 55.00\nBo: USD 12.00\nTOTAL: USD 67.00' if l['id']=='21' else 'First attempt: no response; outcome unknown to client\nRetry: HTTP 200, order-1\nOrders created: 1'
        demo_title='完整示例与已核对输出' if lang=='zh' else 'Complete example and checked output'
        body+=f'<section id="code" class="reading-section"><h2>{demo_title}</h2><pre><code>{e(output)}</code></pre><details><summary>{T[lang]["implementation"]}</summary><pre><code>{e(script.read_text())}</code></pre></details><p><a href="{REPO}/tree/main/examples/{folder.name}">{T[lang]["source"]}</a></p></section>'
        if l['id']=='21':
            extra=('该实现从 orders.csv 导入数据：去除首尾空白，检查日期、整数及引用，再以整文件事务写入。后续行出错会回滚本次导入，不猜测冲突事实。--timing 输出本机实际查询耗时、SQLite 版本与查询计划。' if lang=='zh' else 'The implementation imports orders.csv: trim boundary whitespace, validate dates, integers and references, then write the file as one transaction. A later error rolls back the import; conflicting facts are not guessed. --timing prints actual local query duration, SQLite version and query plan.')
            body+=f'<details><summary>{"完整 CSV 输入" if lang=="zh" else "Complete CSV input"}</summary><pre><code>{e((folder/"orders.csv").read_text())}</code></pre></details>'
        else:
            extra=('另一个完整模式用 --failure timeout --timing 延迟服务端响应，并实际触发客户端超时。分别输出配置阈值与实际耗时；客户端超时并不能判断订单是否已提交。同键重试复用结果，进程重启则丢失去重历史。' if lang=='zh' else 'A second complete mode, --failure timeout --timing, delays the server response and actually triggers a client timeout. It prints configured thresholds separately from measured duration; a timeout does not establish whether the order committed. Same-key retries reuse the receipt, while a restart loses deduplication history.')
        body+=f'<p>{e(extra)}</p>'
    if l['id'] in EXAMPLES:
        example=EXAMPLES[l['id']];folder=ROOT/'examples'/example['folder']
        title='完整示例与实际输出' if lang=='zh' else 'Complete example and actual output'
        body+=f'<section id="code" class="reading-section"><h2>{title}</h2><p>{e(example[lang])}</p><pre><code>{e((folder/"expected-output.txt").read_text())}</code></pre><details><summary>{T[lang]["implementation"]}</summary><pre><code>{e((folder/example["entrypoint"]).read_text())}</code></pre></details><p><a href="{REPO}/tree/main/examples/{example["folder"]}">{("代码、输入和双语说明" if lang=="zh" else "Code, inputs and bilingual notes")}</a></p></section>'
    if l['id']=='107':
        label='打开完整操作演示' if lang=='zh' else 'Open the complete action demonstration'
        note=('使用固定的虚构照片说明，跟随预览、确认、取消、版本检查与撤销；支持键盘与双语切换。' if lang=='zh' else 'A fixed synthetic caption demonstrates preview, confirmation, cancellation, version checks and undo, with keyboard controls and language choice.')
        body+=f'<section id="code" class="reading-section"><h2>{label}</h2><p>{note}</p><p><a href="{pre}examples/accessible-workflow/index.html?lang={lang}">{label}</a> · <a href="{REPO}/tree/main/examples/accessible-workflow">{T[lang]["source"]}</a></p></section>'
    if l['id']=='32':
        label='打开完整交互示例' if lang=='zh' else 'Open the complete interactive example'
        title='三角形怎样变成像素' if lang=='zh' else 'A triangle becomes pixels'
        note=('四个状态、三个采样格；可逐步查看、暂停或使用键盘。减少动态效果开启时只提供手动步进。这里核对的是实现行为，尚未做独立用户研究。' if lang=='zh' else 'Four states and three sampled cells, with stepping, pause and keyboard controls. Reduced-motion mode keeps manual stepping. Implementation behavior has been checked; no independent user study has been completed.')
        body+=f'<section id="code" class="reading-section"><h2>{label}</h2><p>{note}</p><p><a href="{pre}examples/pixel-viewer/index.html?lang={lang}">{title}</a> · <a href="{REPO}/tree/main/examples/pixel-viewer">{T[lang]["source"]}</a></p><details><summary>{label}</summary><iframe class="example-frame" src="{pre}examples/pixel-viewer/index.html?lang={lang}" title="{title}" loading="lazy" width="760" height="1120"></iframe></details></section>'
    if l['id']=='36':
        label='完整离线实现与核对结果' if lang=='zh' else 'Complete offline implementation and checked results'
        note=('微型分类器仅作主题路由；权限、版本和删除状态在检索评分前单独检查，回答逐字摘录资料。没有大模型调用。每种语言的四个固定虚构案例均通过，包括无权限和无依据时拒答；这不是通用准确率。' if lang=='zh' else 'A tiny trained classifier routes topics. Permissions, versions and deletion state are checked separately before retrieval scoring; answers quote a source verbatim. There is no LLM call. Four fixed synthetic cases per language pass, including access-limited and unsupported refusals; this is not a general accuracy estimate.')
        output=('我可以分享团队照片吗？\nphoto（主题路由，不授予权限）\n取得同意后才能分享。[KB-PHOTO-v2]\n客户照片公开日期：没有找到可支持回答的资料。\n未知主题：没有找到可支持回答的资料。' if lang=='zh' else 'May I share a team photo?\nphoto (routing, not authorization)\nShare only after consent. [KB-PHOTO-v2]\nClient photo publication date: No supported answer.\nUnknown topic: No supported answer.')
        script=ROOT/'examples/source-assistant/assistant.py'
        body+=f'<section id="code" class="reading-section"><h2>{label}</h2><p>{note}</p><pre><code>{e(output)}</code></pre><details><summary>{T[lang]["implementation"]}</summary><pre><code>{e(script.read_text())}</code></pre></details><p><a href="{REPO}/tree/main/examples/source-assistant">{T[lang]["source"]}</a></p></section>'
    if l.get('current_context_ids'):
        context_title='相关产业案例与资料' if lang=='zh' else 'Industry cases and evidence'
        body+=f'<section class="reading-section" id="current-context"><h2>{context_title}</h2>{recent_context(lang,pre,l["id"])}</section>'
    prerequisite_links=' · '.join(f'<a href="{pre}{lesson_path(next(x for x in LESSONS if x["id"]==i),lang)}">{i} · {e(next(x for x in LESSONS if x["id"]==i)[lang]["title"])}</a>' for i in l['prerequisites'])
    prerequisite_text=(f'<details class="prerequisite-links"><summary>{T[lang]["prior"]} · {len(l["prerequisites"])}</summary><p>{prerequisite_links}</p></details>' if prerequisite_links else '')
    content=f'<main id="main" class="visual-reader"><article class="lesson visual-lesson"><header class="visual-title"><p class="eyebrow"><a href="{pre}{lang}/seasons/{season["id"]:02}/index.html">{season_name(season["id"],lang)}</a> / {l["id"]} · {scope_label}</p><h1 class="sr-only">{e(v["title"])}</h1>{prerequisite_text}</header><figure id="visual" class="teaching-poster"><a class="poster-open" href="{image}" data-open-poster><img src="{image}" alt="{e(v["diagram"]["alt"])}" width="1024" height="1536" fetchpriority="high"></a><figcaption>{e(caption)}</figcaption></figure><div class="poster-tools"><button type="button" class="zoom-button" data-open-poster>{e(enlarge)}</button><a href="{image}" download="{l["id"]}-{lang}.png">{e(download)}</a></div><details id="notes" class="supporting-notes"><summary>{e(supplement_title)}</summary><div class="supplement-content"><p class="metadata">{e(t["updated"])} {verified} · {e(t["review"])} {review}</p><p>{prose(v["scenario"])}</p>{body}</div></details>{math_links(l,lang,pre)}<nav class="page-nav">{nav}</nav></article><dialog id="poster-zoom" class="poster-dialog"><form method="dialog"><button>{e(close)}</button></form><img src="{image}" alt="{e(v["diagram"]["alt"])}"></dialog></main>'
    content=enhance_reader(content,l,lang,pre)
    return shell(lang,path,v['title'],v['dek'],content,lesson_path(l,other),l['id'])


def enhance_reader(content,item,lang,pre):
    tools,pathnav,more=reader_tools(item,lang,pre)
    done=translation(lang,'标记已读','Mark as read')
    content=content.replace('<figure id="visual"', tools+'<figure id="visual"')
    content=content.replace('<details id="notes"', f'<button hidden data-done aria-pressed="false">{done}</button>'+pathnav+'<details id="notes"')
    if more:
        content=content.replace('<nav class="page-nav">',more+'<nav class="page-nav">')
    return content

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    extra=[]
    for lang in ['en','zh']:
        for path,html_text in collection_pages(lang):
            write(out,path,html_text)
            extra.append(path)
        write(out,f'{lang}/index.html',home(lang,f'{lang}/index.html'))
        for season in SEASONS['seasons']:
            path=f'{lang}/seasons/{season["id"]:02d}/index.html'
            write(out,path,home(lang,path,season["id"]))
        write(out,math_path(lang),math_index(lang))
        for index,card in enumerate(CARDS):
            write(out,math_path(lang,card),math_page(index,lang))
            target=out/'posters/math'/lang/(card['id']+'.png')
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/'visual-assets/math'/f"{card['id']}-{lang}.png",target)
        write(out,f'{lang}/curriculum/index.html',curriculum_page(lang))
        for l in LESSONS:
            write(out,lesson_path(l,lang),lesson_page(l,lang))
            if int(l['id'])<=12:
                write(out,f'diagrams/{lang}/{l["id"]}.svg',diagram_svg(l[lang]['diagram'],lang,l['id']))
    write(out,'index.html',home('en','index.html'))
    write(out,'404.html',shell('en','404.html',T['en']['title404'],'Page not found',f'<main id="main" class="not-found"><h1>{T["en"]["title404"]}</h1><a href="en/index.html">{T["en"]["back"]}</a></main>','zh/index.html'))
    shutil.copytree(ROOT/'site-assets',out/'assets',dirs_exist_ok=True)
    demo=ROOT/'examples/pixel-viewer'
    for name in ['index.html','style.css','app.js','model.mjs']:
        target=out/'examples/pixel-viewer'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(demo/name,target)
    demo=ROOT/'examples/accessible-workflow'
    for name in ['index.html','style.css','app.js','model.mjs']:
        target=out/'examples/accessible-workflow'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(demo/name,target)
    for lang in ['en','zh']:
        shutil.copytree(ROOT/'visual-assets'/lang,out/'posters'/lang,dirs_exist_ok=True)
    write(out,'assets/search.js',directory_data())
    write(out,'.nojekyll','')
    write(out,'robots.txt','User-agent: *\nAllow: /\nSitemap: '+SITE+'/sitemap.xml\n')
    urls=['en/index.html','zh/index.html']+[f'{lang}/seasons/{season["id"]:02d}/index.html' for lang in ['en','zh'] for season in SEASONS['seasons']]+[f'{lang}/curriculum/index.html' for lang in ['en','zh']]+[lesson_path(l,lang) for l in LESSONS for lang in ['en','zh']]
    urls+=extra
    urls+=[math_path(lang,c) for lang in ['en','zh'] for c in [None]+CARDS]
    write(out,'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}/{p}</loc><lastmod>{DATE}</lastmod></url>' for p in urls)+'</urlset>')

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
        build(ROOT/'docs');print(f'Built {(len(LESSONS)+len(CARDS))*2} bilingual reading pages, season galleries and curriculum maps.')
