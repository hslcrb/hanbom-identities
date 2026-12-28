"""Read back BOTH packaged fonts and compare all Hangul contours."""

from fontTools.misc.arrayTools import calcBounds
from fontTools.ttLib import TTFont
from pathlib import Path
from zipfile import ZipFile


def design_box(part):
    """Map the 100-unit drawing (y down) to font units (y up)."""
    left, top, right, bottom = (10 * int(part[i : i + 2]) for i in (1, 3, 5, 7))
    return left, 880 - bottom, right, 880 - top


def ring_sizes(ch, boxes):
    """Measure circular counters and the lower half of each outer curve."""
    for x, y, X, Y in boxes:
        for l, b, r, t in boxes:
            if l < x < X < r and b < y < Y < t:
                # The top of ㅎ joins the bar. Double the radius below its counter.
                assert X - x == Y - y, (ch, "counter", X - x, Y - y)
                yield X - x, y + Y - 2 * b


source = Path(__file__).resolve().parent
drawings = {}
for file in ("a.glyphs", "b.glyphs", "c.glyphs"):
    for row in (source / file).read_text(encoding="utf-8").splitlines():
        letter, *parts = row.split()
        drawings[letter] = parts

public = source.parent / "public"
ttf, woff = [
    TTFont(public / "fonts" / ("HanbomDisplay." + ext)) for ext in ("ttf", "woff2")
]
chars = (public / "characters.txt").read_text(encoding="utf-8")
assert len(chars) == len(set(chars)) == 2350
cmap = ttf.getBestCmap()
assert set(cmap) == set(map(ord, chars + " ")) and cmap == woff.getBestCmap()
contours = points = 0
rings = stems = repeats = hieut = 0
for ch in chars:
    name = cmap[ord(ch)]
    a, b = ttf["glyf"][name], woff["glyf"][name]
    assert (
        a.coordinates == b.coordinates
        and a.flags == b.flags
        and a.endPtsOfContours == b.endPtsOfContours
    ), ch
    assert a.numberOfContours > 0 and ttf["hmtx"][name] == woff["hmtx"][name], ch
    start = 0
    boxes = []
    for end in a.endPtsOfContours:
        span = a.coordinates[start : end + 1]
        boxes.append(calcBounds(span))
        for axis in zip(*span):
            assert max(axis) != min(axis), (ch, axis)
        start = end + 1
    parts = drawings[ch]
    names = "".join(part[0] for part in parts)
    if names[0] in "ㅇㅎ" and names[-1] in "ㅇㅎㄶㅀ":
        sizes = list(ring_sizes(ch, boxes))
        assert len(sizes) == 2 and sizes[0] == sizes[1], (ch, sizes)
        rings += 1
    if names[0] == "ㅎ" and names[1] in "ㅗㅛㅜㅠ" and (ord(ch) - 0xAC00) % 28:
        # Only the initial consonant lies entirely above this line.
        top = [box for box in boxes if box[1] >= design_box(parts[0])[1]]
        assert list(ring_sizes(ch, top)) == [(82, 280)], (ch, top)
        hieut += 1
    if "ㅣ" in names:
        stem = design_box(parts[names.index("ㅣ")])
        assert stem[2] - stem[0] == 110 and stem in boxes, (ch, "ㅣ", stem)
        stems += 1
    if len(names) == 3 and names[1] in "ㅗㅛㅜㅠㅡ" and names[0] == names[2]:
        upper, lower = design_box(parts[0]), design_box(parts[2])
        x, y, X, Y = upper
        assert lower == (x, lower[1], X, lower[1] + Y - y), (ch, upper, lower)
        # In 봅 the top ㅂ and ㅗ share a contour. Measure each consonant's band.
        for expected in (upper, lower):
            band = [p for p in a.coordinates if expected[1] <= p[1] <= expected[3]]
            assert band and calcBounds(band) == expected, (ch, expected)
        repeats += 1
    points += len(a.coordinates)
    contours += a.numberOfContours
print("Syllables:", len(chars), "Contours:", contours, "Points:", points)
assert (rings, stems, repeats, hieut) == (44, 421, 32, 56), (
    rings,
    stems,
    repeats,
    hieut,
)
print(
    "Matching rings:",
    rings,
    "ㅣ stems:",
    stems,
    "Repeated consonants:",
    repeats,
    "ㅎ:",
    hieut,
)
with ZipFile(public / "Hanbom-Identity.zip") as package:
    assert len(package.namelist()) == 6
    for item in package.namelist():
        assert package.read(item) == (public / item).read_bytes(), item
print("ZIP matches the individual assets.")
