"""Verify the published review's scope and provenance, not editorial truth."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text())
manifest=read('curriculum/seasons.json')
revision=manifest['depth_revision']
current_revision=manifest['release_version']==revision['release_version']
folder=revision['records_path']
records=[entry for name in ['01-08','09-16','17-24']
         for entry in read(f'{folder}/{name}.json')['lessons']]
by_id={entry['lesson_id']:entry for entry in records}
assert len(records)==24 and set(by_id)==set(revision['lesson_ids'])
baseline=read(f'{folder}/baseline.json')
for lesson_id,record in by_id.items():
    lesson=read(f'content/lessons/{lesson_id}.json')
    if current_revision:
        assert lesson['depth_review_id']==revision['id'] and lesson['revised_at']==revision['reviewed_at']
    assert all(record.get(key) for key in ['findings','changes','poster_reason','worked_trace',
                                         'assumptions_and_tradeoffs','sources_verified','limits'])
    assert record['poster_decision'] in ['retained','revised']
    changed=[]
    for language in ['en','zh']:
        name=f'visual-assets/{language}/{lesson_id}.png'
        digest=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        changed.append(digest!=baseline['posters'][name])
    if current_revision:
        assert any(changed)==(record['poster_decision']=='revised'),lesson_id
for name,digest in baseline['posters'].items():
    if current_revision and int(Path(name).stem)>24:
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,('Season03 changed',name)
if current_revision:
    for name,digest in baseline['season3_lesson_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,('Season03 source changed',name)
print('24-lesson review records verified; current-revision artwork checks: '+str(current_revision))
