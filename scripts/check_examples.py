"""Verify complete teaching examples against their recorded, actual output."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / 'examples/catalog.json').read_text())
lessons = {json.loads(p.read_text())['id'] for p in (ROOT / 'content/lessons').glob('*.json')}
checked_folders = set()
for lesson_id, example in catalog.items():
    assert lesson_id in lessons, lesson_id
    folder = ROOT / 'examples' / example['folder']
    assert folder.parent == ROOT / 'examples'
    assert (folder / 'README.md').is_file()
    assert Path(example['entrypoint']).name == example['entrypoint']
    if folder in checked_folders:
        continue
    checked_folders.add(folder)
    result = subprocess.run([sys.executable, example['entrypoint']], cwd=folder,
                            capture_output=True, text=True, check=True, timeout=30)
    expected = (folder / 'expected-output.txt').read_text()
    assert result.stdout == expected, (lesson_id, 'Recorded output differs', result.stdout)
    subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(folder), '-v'],
                   cwd=folder, check=True, timeout=60)
print(f'{len(checked_folders)} complete examples linked from {len(catalog)} lessons: recorded outputs and maintainer tests passed.')
