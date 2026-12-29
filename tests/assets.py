"""Cloudflare Pages build check, using only the Python standard library."""
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
from zipfile import ZipFile
from urllib.parse import urlsplit
from xml.etree import ElementTree
import re
import json
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
site = root / 'public'
subprocess.run([sys.executable,str(root/'type/check.py')],check=True)
ids, files, fragments = set(), set(), set()


class References(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, val in attrs:
            if key=='id':
                assert val not in ids, val
                ids.add(val)
            if key in ['href','src'] and not urlsplit(val).scheme:
                if val.startswith('#'):
                    fragments.add(val[1:])
                else:
                    files.add(urlsplit(val).path)


References().feed((site/'index.html').read_text('utf8'))
assert fragments <= ids, fragments - ids
files.update(urlsplit(url).path for url in re.findall(r'url\(([^)]+)\)',(site/'style.css').read_text('utf8')))
files.add('characters.txt')
files.add('guides.json')
guides = json.loads((site / 'guides.json').read_text('utf8'))
assert len(guides) == 856 and sum(map(len, guides.values())) == 1214
assert set(guides) <= set((site / 'characters.txt').read_text('utf8'))
assert all(guides[c][0][:4] == [70, 590, 850, 120] for c in '사자차')
for pairs in guides.values():
    for lft, rgt, base, pen, *bar in pairs:
        assert 0 <= lft < rgt <= 1000 and 0 < pen < base <= 1000
        assert not bar or len(bar) == 1 and 0 <= bar[0] < base - pen
for proof in ('Hanbom-Proof.pdf', 'Hanbom-Proof-Large.pdf', 'Hanbom-Changes.pdf'):
    assert proof in files and (site/proof).read_bytes().startswith(b'%PDF-')
assert 'proof.html' in files
ids.clear()
fragments.clear()
References().feed((site/'proof.html').read_text('utf8'))
assert fragments <= ids and {'proof.css', 'proof.js'} <= files
files.discard('./')
for name in files:
    assert (site/name).stat().st_size > 0, name
for record in (root/'docs/logo-checksums.txt').read_text().splitlines():
    digest, path = record.split()
    assert sha256((root/path).read_bytes()).hexdigest() == digest, path
for scene in ['book','shield','seal']:
    picture = (site/'images'/(scene+'.webp')).read_bytes()
    assert picture[8:12] == b'WEBP'
    assert (root/'art'/(scene+'.blend')).stat().st_size > 100000
with ZipFile(site/'Hanbom-Identity.zip') as bundle:
    assert set(bundle.namelist()) == {'characters.txt','fonts/HanbomDisplay.ttf','fonts/HanbomDisplay.woff2',
                                     'logos/hanbom-fulllogo.svg','logos/hanbom-emblem.svg','logos/habbom-kremblem.svg'}
    for name in bundle.namelist():
        assert bundle.read(name)==(site/name).read_bytes(), name
assert 'Hanbom-Glyphs.zip' in files
with ZipFile(site/'Hanbom-Glyphs.zip') as archive:
    letters = (site/'characters.txt').read_text('utf8')
    expected = [f'{i:04d}-{c}-U{ord(c):04X}.svg' for i,c in enumerate(letters,1)]
    assert archive.namelist() == expected
    for name, letter in zip(expected, letters):
        svg = ElementTree.fromstring(archive.read(name))
        assert svg.attrib['viewBox'] == '0 0 1000 1000'
        assert [item.tag.split('}')[-1] for item in svg.iter()] == ['svg','title','path']
        assert svg[0].text == f'{letter} · U+{ord(letter):04X}' and svg[1].attrib['d'].startswith('M')
print('Local references, logos, WebP, character list, 2,350 SVG outlines and downloads passed.')
