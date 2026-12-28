"""Read back BOTH packaged fonts and compare all Hangul contours."""
from fontTools.ttLib import TTFont
from pathlib import Path
from zipfile import ZipFile

public = Path(__file__).resolve().parents[1] / 'public'
ttf, woff = [TTFont(public / 'fonts' / ('HanbomDisplay.'+ext)) for ext in ('ttf','woff2')]
chars = (public / 'characters.txt').read_text(encoding='utf-8')
assert len(chars)==len(set(chars))==2350
cmap = ttf.getBestCmap()
assert set(cmap)==set(map(ord,chars+' ')) and cmap==woff.getBestCmap()
contours = points = 0
for ch in chars:
    name = cmap[ord(ch)]
    a, b = ttf['glyf'][name], woff['glyf'][name]
    assert a.coordinates == b.coordinates and a.flags == b.flags and a.endPtsOfContours == b.endPtsOfContours, ch
    assert a.numberOfContours > 0 and ttf['hmtx'][name]==woff['hmtx'][name], ch
    start = 0
    for end in a.endPtsOfContours:
        span = a.coordinates[start:end+1]
        for axis in zip(*span):
            assert max(axis) != min(axis), (ch, axis)
        start = end+1
    points += len(a.coordinates)
    contours += a.numberOfContours
print('Syllables:',len(chars),'Contours:',contours,'Points:',points)
with ZipFile(public / 'Hanbom-Identity.zip') as package:
    assert len(package.namelist()) == 6
    for item in package.namelist():
        assert package.read(item)==(public/item).read_bytes(),item
print('ZIP matches the individual assets.')
