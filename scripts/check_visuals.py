"""Validate the published visual inventory without third-party image libraries."""
from pathlib import Path
import json
import struct

ROOT=Path(__file__).resolve().parents[1]
ids=[f'{i:02d}' for i in range(1,13)]
for lang in ['en','zh']:
    files=sorted((ROOT/'visual-assets'/lang).glob('*.png'))
    assert [p.stem for p in files]==ids,(lang,'Expected 12 final posters')
    for p in files:
        header=p.read_bytes()[:24]
        assert header[:8]==b'\x89PNG\r\n\x1a\n',p
        width,height=struct.unpack('>II',header[16:24])
        assert width>=800 and height>=1200,(p,width,height)
        meta=json.loads((ROOT/'visual-assets'/f'{p.stem}-{lang}.json').read_text())
        assert meta['lesson_id']==p.stem and meta['language']==lang,meta
        assert 'built-in' in meta['mode'],meta
        assert (ROOT/meta['path']).resolve()==p.resolve(),meta
        assert (ROOT/meta['prompt_path']).is_file(),meta
        assert (ROOT/meta['prompt_path']).stat().st_size>200,meta
        assert meta['review_notes'],meta
        for key,value in meta.items():
            if key.endswith('_prompt_path'):
                assert (ROOT/value).is_file(),(p,key,value)
print('24 high-resolution GPT-generated bilingual posters; prompts and review records present.')
