"""Enforce the retained curriculum and permanent editorial requirements."""
from pathlib import Path
from datetime import date
from collections import Counter
import json

ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text())
plan=read('curriculum/plan.json');seasons=read('curriculum/seasons.json')
units={u['id']:u for t in plan['directions'] for u in t['units']}
assert len(plan['directions'])==12 and len(units)==72
lessons=[read(str(p.relative_to(ROOT))) for p in sorted((ROOT/'content/lessons').glob('*.json'),key=lambda p:int(p.stem))]
by_id={l['id']:l for l in lessons}
allocated=[i for season in seasons['seasons'] for i in season['lesson_ids']]
assert len(allocated)==len(set(allocated)) and set(allocated)==set(by_id)
foundations=[l for l in lessons if l.get('lesson_type','unit')=='unit']
cases=[l for l in lessons if l.get('lesson_type')=='case-study']
deep_dives=[l for l in lessons if l.get('lesson_type')=='deep-dive']
assert len(foundations)+len(cases)+len(deep_dives)==len(lessons),'Unknown lesson type'
unit_to_lesson={l['track']+'-'+l['level']:l['id'] for l in foundations}
assert len(unit_to_lesson)==len(foundations),'Canonical original units must not be duplicated.'
if deep_dives:
    index=read('curriculum/deep-dives.json')
    indexed={item['id']:item for item in index['articles']}
    assert len(indexed)==len(index['articles']) and set(indexed)=={l['id'] for l in deep_dives}
    for l in deep_dives:
        assert all(indexed[l['id']][k]==l[k] for k in ['unit_id','related_unit_ids','season','slug'])
        assert indexed[l['id']]['title_en']==l['en']['title'] and indexed[l['id']]['title_zh']==l['zh']['title'],(l['id'],'Deep-dive index title mismatch')
    count=Counter(l['track']+'-'+l['level'] for l in lessons)
    assert all(n<=3 for n in count.values()),'Original scope allows 1–3 primary articles per unit'
if cases:
    casebook=read('curriculum/casebook.json')
    blueprint=read('curriculum/original-blueprint.json')
    assert len(unit_to_lesson)==72,'Casebook follows the complete original core'
    assert len(casebook['cases'])==len(blueprint['case_studies'])==4
    assert [c['original_name_zh'] for c in casebook['cases']]==[c['name'] for c in blueprint['case_studies']]
    case_ids=[i for c in casebook['cases'] for i in c['lesson_ids']]
    assert len(case_ids)==len(set(case_ids)) and set(case_ids)=={l['id'] for l in cases}
    for c in casebook['cases']:
        assert len(c['lesson_ids'])==3
        assert all(by_id[i]['case_id']==c['id'] for i in c['lesson_ids'])
roadmap=read('curriculum/roadmap.json')
mapped={u['id']:u for track in roadmap['tracks'] for u in track['units']}
assert set(mapped)==set(units)
for uid,unit in mapped.items():
    published=uid in unit_to_lesson
    assert unit['status']==('published' if published else 'planned'),uid
    assert unit['lesson_id']==unit_to_lesson.get(uid),(uid,'Stale publication map')
for season in seasons['seasons']:
    for i in season['lesson_ids']:
        l=by_id[i];uid=l['track']+'-'+l['level'];assert uid in units
        assert all(p in unit_to_lesson for p in units[uid]['prerequisites']),uid
        expected=[unit_to_lesson[p] for p in units[uid]['prerequisites']]
        assert all(int(p)<int(i) for p in expected),(i,expected)
        if 'original_title_zh' in l:
            assert l['original_title_zh']==units[uid]['title'],(i,'Original title trace lost')
        if season['id']>1:
            assert l['season']==season['id'] and l['unit_id']==uid
            assert l.get('original_title_zh',l['zh']['title'])==units[uid]['title'],(i,'Original title trace lost')
            if l.get('lesson_type') in ['case-study','deep-dive']:
                related=l['related_unit_ids']
                assert uid in related and len(related)==len(set(related))
                assert set(related)<=set(units),(i,'Unknown related unit')
                expected=sorted((unit_to_lesson[u] for u in related),key=int)
                assert l['prerequisites']==expected,(i,'Additional articles must link the reused canonical units')
                assert all(int(p)<int(i) for p in expected)
            else:
                assert l['prerequisites']==expected,(i,'Original prerequisites changed')
    if season.get('current_context_path'):
        context=read(season['current_context_path']);ids=set(season['lesson_ids'])
        evidence={n['id']:n for n in context['notes']}
        assert date.fromisoformat(context['verified_at'])<=date.fromisoformat(seasons['released_at'])
        assert date.fromisoformat(context['review_due_at'])>date.fromisoformat(context['verified_at'])
        for n in evidence.values():
            assert n['url'].startswith('https://') and n['source'] and n['lesson_ids']
            assert set(n['lesson_ids'])<=ids
            event=n.get('published') or n.get('document_updated_at') or n.get('observed_at')
            assert event and date.fromisoformat(event)<=date.fromisoformat(context['verified_at'])
            if not n.get('published'):
                assert n.get('publication_date_status')=='unknown'
                assert n.get('document_updated_at') or n.get('observed_at')
            for lang in ['en','zh']:
                assert all(n[lang][k] for k in ['body','implication','limit'])
        for i in ids:
            refs=by_id[i]['current_context_ids'];assert refs
            assert all(r in evidence and i in evidence[r]['lesson_ids'] for r in refs)
            assert all(by_id[i][lang][k]['body'] for lang in ['en','zh'] for k in ['industry','ai'])
for path in ['AGENTS.md','PROJECT_BRIEF.md','EDITORIAL.md','curriculum/original-blueprint.json',
             '.cursor/rules/course-editorial.mdc']:
    assert (ROOT/path).is_file(),('Retained context missing',path)
print(f'{len(foundations)}/72 original units + {len(cases)} case articles + {len(deep_dives)} deep dives: mapping, prerequisites and dated industry/society/AI context verified.')
