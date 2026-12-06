"""Check review coverage and provenance, not fluency by a numerical score."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text())
manifest = read('curriculum/seasons.json')
revision = manifest.get('title_language_revision')
if revision:
    folder = revision['records_path']
    plan = read(folder + '/plan.json')
    review = read(folder + '/review.json')
    baseline = read(folder + '/baseline.json')
    expected = set(revision['lesson_ids'])
    planned = {r['lesson_id']: r for r in plan['lessons']}
    records = {r['lesson_id']: r for r in review['lessons']}
    old = {(i['lesson_id'], i['language']): i['sha256'] for i in baseline['images']}
    assert set(planned) == set(records) == expected
    assert len(review['lessons']) == len(expected)
    current = manifest['release_version'] == revision['release_version']
    for uid, record in records.items():
        assert record['record_path'] and (ROOT / record['record_path']).is_file()
        assert record['language_review_notes'] and record['mechanisms_preserved']
        assert set(record['images']) == {'en', 'zh'}
        lesson = read('content/lessons/' + uid + '.json')
        if current:
            assert lesson['language_reviewed_at'] == revision['reviewed_at']
            for lang in ['en', 'zh']:
                assert lesson[lang]['title'] == planned[uid]['display_title'][lang]
            assert all(source.get('supports_zh', '').strip() for source in lesson['sources'])
        for lang, image in record['images'].items():
            assert image['action'] in {'revised', 'retained'}
            assert image['notes'] and image['sha256']
            if current:
                path = ROOT / ('visual-assets/' + lang + '/' + uid + '.png')
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                assert image['sha256'] == digest
                assert (digest != old[(uid, lang)]) == (image['action'] == 'revised')
                if image['action'] == 'revised':
                    meta = read('visual-assets/' + uid + '-' + lang + '.json')
                    assert meta['title_language_review_id'] == revision['id']
                    assert (ROOT / meta['title_language_revision_prompt_path']).is_file()
    print(f'{len(records)} bilingual title/language review records checked; current artwork checks: {current}.')
