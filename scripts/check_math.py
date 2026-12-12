"""Check the optional math series independently of the 72-unit lesson count."""
from datetime import date
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from build import ROOT, MATH, CARDS, LESSONS, UNIT_CARDS, related_math


def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


blueprint = json.loads((ROOT/'curriculum/original-blueprint.json').read_text())
expected = {c['id']: c['name'] for c in blueprint['math_cards']}
assert {c['id']: c['topic_zh'] for c in CARDS} == expected
assert set(expected) == {f'M{i:02}' for i in range(1,9)}
assert len(CARDS) == len(expected)
assert {p.stem for p in (ROOT/'content/math').glob('*.json')} == set(expected)
assert all(set(ids) <= set(expected) for ids in UNIT_CARDS.values())
art = json.loads((ROOT/'visual-assets/math/manifest.json').read_text())
images = {(r['card_id'],r['language']):r for r in art['images']}
assert len(images) == len(art['images']) == 2 * len(expected)
assert art['generation_mode'] == 'built-in image_gen'
release = date.fromisoformat(MATH['released_at'])
assert release < date.fromisoformat(MATH['review_due'])
related = set()
for card in CARDS:
    mid = card['id']
    primary = {l['track']+'-'+l['level'] for l in LESSONS
               if l.get('lesson_type','unit')=='unit' and related_math(l,card)}
    assert all(uid in primary for uid, ids in UNIT_CARDS.items() if mid in ids)
    targets = {l['id'] for l in LESSONS if related_math(l,card)}
    assert targets and set(card['additional_lessons']) <= targets
    related.update(targets)
    assert 2 <= len(card['sources']) <= 6
    for source in card['sources']:
        assert source['url'].startswith('https://') and source['version'] and source['title']
        seen = date.fromisoformat(source['observed'])
        assert seen <= release
        if source['published']:
            assert date.fromisoformat(source['published']) <= seen
    assert len(card['zh']['sections']) == len(card['en']['sections']) >= 4
    for lang in ('zh','en'):
        copy = card[lang]
        assert all(copy[k].strip() for k in ('title','dek','alt','evidence'))
        assert all(h.strip() and p.strip() for h,p in copy['sections'])
        rec = images[mid,lang]
        assert rec['path'] == f'visual-assets/math/{mid}-{lang}.png'
        assert rec['review_notes'] and rec['sha256'] == digest(rec['path'])
        assert rec['prompt_sha256'] == digest(rec['prompt'])
        for field in ('referenced_png','referenced_txt'):
            if field in rec:
                assert digest(rec[field]['path']) == rec[field]['sha256']
        data = (ROOT/rec['path']).read_bytes()
        assert data.startswith(b'\x89PNG\r\n\x1a\n') and len(data) == rec['bytes']
        assert struct.unpack('>II',data[16:24]) == (rec['width'],rec['height']) == (1024,1536)

examples = ROOT/'examples/math-cards'
result = subprocess.check_output([sys.executable,'worked.py'],cwd=examples,text=True)
assert result == (examples/'expected-output.txt').read_text()
subprocess.run([sys.executable,'-m','unittest','discover','-v'],cwd=examples,check=True)
print(f'{len(CARDS)} math cards, {len(images)} GPT posters, {len(related)} linked lessons and all worked outputs verified.')
