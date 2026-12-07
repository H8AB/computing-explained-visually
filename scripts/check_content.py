"""Release checks: bilingual parity, prerequisites and worked examples."""
from pathlib import Path
import json
import re
import subprocess
import sys
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
files=sorted((ROOT/'content/lessons').glob('*.json'),key=lambda p:int(p.stem))
manifest=json.loads((ROOT/'curriculum/seasons.json').read_text())
expected_ids=sorted((i for season in manifest['seasons'] for i in season['lesson_ids']),key=int)
assert len(files)==len(expected_ids)
lessons=[json.loads(p.read_text()) for p in files]
ids=[x['id'] for x in lessons]
assert ids==expected_ids

def shape(value):
    if isinstance(value,dict):return {k:shape(v) for k,v in value.items()}
    if isinstance(value,list):return [shape(v) for v in value]
    return type(value).__name__

def strings(value):
    if isinstance(value,dict):
        for v in value.values():yield from strings(v)
    elif isinstance(value,list):
        for v in value:yield from strings(v)
    elif isinstance(value,str):yield value

required={'title','dek','scenario','sections','diagram','walkthrough','misconceptions','industry','ai','takeaways','glossary'}
edges={}
for l in lessons:
    assert re.fullmatch(r'[a-z0-9-]+',l['slug'])
    edges[l['id']]=l['prerequisites']
    assert set(l['prerequisites']) <= set(ids)
    assert all(int(p)<int(l['id']) for p in l['prerequisites']), l['id']
    assert 2<=len(l['sources'])<=6
    for s in l['sources']:
        assert urlsplit(s['url']).scheme=='https'
        from datetime import date
        assert date.fromisoformat(s['checked'])<=date.fromisoformat(manifest['released_at'])
        assert s['title'] and s['supports']
        if int(l['id'])>=85:assert isinstance(s.get('supports_zh'),str) and s['supports_zh'].strip(),(l['id'],'Chinese source-support note required')
    assert shape(l['zh'])==shape(l['en']), ('bilingual shape',l['id'])
    for lang in ['zh','en']:
        v=l[lang]
        assert required<=set(v), (l['id'],lang)
        assert not({'activity','quiz','exercises','assignments'}&set(v))
        for context in ['industry','ai']:
            assert isinstance(v[context],dict),(l['id'],lang,context,'Expected title/body object')
            assert {'title','body'}<=set(v[context])
            assert all(isinstance(v[context][key],str) and v[context][key].strip() for key in ['title','body'])
        assert 4<=len(v['sections'])<=6
        assert 3<=len(v['walkthrough'])<=5
        assert len(v['takeaways'])==3
        assert 4<=len(v['diagram']['nodes'])<=6
        assert v['diagram']['kind'] in ['pipeline','network','comparison','stack','grid','cycle']
        assert all(s.strip() and not re.search(r'\bTODO\b|lorem ipsum',s,re.I) for s in strings(v))
        main=' '.join(p for section in v['sections'] for p in section['paragraphs'])
        if lang=='en':assert len(main.split())>=300,(l['id'],'short English prose')
        else:assert len(re.findall(r'[\u4e00-\u9fff]',main))>=600,(l['id'],'short Chinese prose')

for script,expected in [('program-blocks.py','2500'),('call-trace.py','7 14')]:
    result=subprocess.run([sys.executable,str(ROOT/'examples'/script)],capture_output=True,text=True,check=True)
    assert result.stdout.strip()==expected,(script,result.stdout)
assert len('A中'.encode('utf-8'))==4
assert 'A中'.encode('utf-8').hex().upper()=='41E4B8AD'
print(f'{len(lessons)} lessons × 2 languages: complete, aligned, ordered, sourced; worked examples verified.')
