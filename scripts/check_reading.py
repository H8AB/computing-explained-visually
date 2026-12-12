"""Validate the bilingual reader, poster previews and local link targets."""
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
from build import ALL, PATHS, ROOT, href, directory_data

DOCS = ROOT / 'docs'
for route in PATHS:
    units = route[-1].split()
    assert units and len(units) == len(set(units)) and set(units) <= ALL.keys(), route
assert len(PATHS) == len(set(p[0] for p in PATHS))
for aliases, units in json.loads((ROOT / 'curriculum/search-aliases.json').read_text()):
    assert aliases and units and set(units.split()) <= ALL.keys(), aliases
assert (DOCS / 'assets/search.js').read_text() == directory_data()

pairs = {}
for uid, item in ALL.items():
    assert len(item['zh'].get('glossary', [])) == len(item['en'].get('glossary', [])), uid
    for lang in ('zh', 'en'):
        sub = 'math/' if uid.startswith('M') else ''
        original = DOCS / f'posters/{sub}{lang}/{uid}.png'
        preview = ROOT / f'site-assets/thumbs/{lang}/{uid}.webp'
        webp = preview.read_bytes()
        assert webp[:4] == b'RIFF' and webp[8:12] == b'WEBP' and len(webp) < original.stat().st_size
        assert webp == (DOCS / f'assets/thumbs/{lang}/{uid}.webp').read_bytes()
        pairs[f'{lang}/{uid}'] = [sha256(original.read_bytes()).hexdigest(), sha256(webp).hexdigest()]
        page = (DOCS / href(item, lang)).read_text()
        assert all(x in page for x in ('id="guide"', 'data-save', 'data-done', 'id="notes"')), uid
        if not sub:
            assert 'id="glossary"' in page, uid
assert pairs == json.loads((ROOT / 'visual-assets/preview-hashes.json').read_text()), 'Check changed preview pairs'

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])

pages = {}
for path in DOCS.rglob('*.html'):
    parser = Links()
    parser.feed(path.read_text())
    pages[path.resolve()] = parser
refs = 0
for path, parser in pages.items():
    for link in parser.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target = target / 'index.html'
        assert target.exists(), (path, link)
        if url.fragment and target.suffix == '.html':
            assert unquote(url.fragment) in pages[target].ids, (path, link)
        refs += 1
print(f'Checked {len(PATHS)} routes per language, {len(pairs)} preview pairs, {len(pages)} pages and {refs} local references.')

# Keep the expandable gallery searchable, and keep related tools aligned with it.
for language in ('en', 'zh'):
    root = DOCS / language
    home = (root / 'index.html').read_text()
    assert home.count('<a class="route ') == len(PATHS)
    assert home.count('<a class="story"') == 4
    assert home.count('data-course-id=') == len(ALL)
    assert '<details class="all-posters">' in home
    assert '<details class="other-seasons">' in home
    terms = (root / 'terms/index.html').read_text()
    assert terms.count('data-letter-choice=') == 28
    assert terms.count('data-term data-letter=') == terms.count('data-topics=') > 0
    library = (root / 'library/index.html').read_text()
    assert library.count('data-row=') == len(ALL)
    assert library.count('data-course-title') == len(ALL)
    course_map = (root / 'curriculum/index.html').read_text()
    for uid, item in ALL.items():
        if not uid.startswith('M') and item.get('lesson_type', 'unit') == 'unit':
            assert course_map.count(f'data-unit="{uid}"') == 2, uid
print('Both directories, reading lists, glossary filters and map layouts verified.')
