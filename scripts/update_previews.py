"""Regenerate missing or changed thumbnail pairs after a build. Needs cwebp."""
from hashlib import sha256
import json
import subprocess
from build import ALL, ROOT

manifest = ROOT / 'visual-assets/preview-hashes.json'
known = json.loads(manifest.read_text()) if manifest.exists() else {}
pairs = {}
for uid in ALL:
    for lang in ('zh', 'en'):
        key = f'{lang}/{uid}'
        sub = 'math/' if uid.startswith('M') else ''
        original = ROOT / f'docs/posters/{sub}{key}.png'
        preview = ROOT / f'site-assets/thumbs/{key}.webp'
        digest = sha256(original.read_bytes()).hexdigest()
        current = sha256(preview.read_bytes()).hexdigest() if preview.exists() else None
        if not current or known.get(key) != [digest, current]:
            preview.parent.mkdir(parents=True, exist_ok=True)
            print('Rendering', key)
            subprocess.run(['cwebp', '-quiet', '-q', '83', '-sharp_yuv', '-resize', '448', '0',
                            str(original), '-o', str(preview)], check=True)
        pairs[key] = [digest, sha256(preview.read_bytes()).hexdigest()]
manifest.write_text(json.dumps(pairs, indent=2, sort_keys=True) + '\n')
