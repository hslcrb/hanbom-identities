"""Verify the pen drawings, both font files, their enclosed spaces and downloads."""

from pathlib import Path
from zipfile import ZipFile
import re
import pathops
from fontTools.misc.arrayTools import calcBounds
from fontTools.ttLib import TTFont
from check import check, CHARS, LOGO
from compile import artwork, truetype
from ink import outline, read_row

public = Path(__file__).resolve().parents[1] / "public"
ttf, woff = [
    TTFont(public / "fonts" / ("HanbomDisplay." + ext)) for ext in ("ttf", "woff2")
]
source = check()
original = dict(artwork())
cmap = ttf.getBestCmap()
assert set(cmap) == set(map(ord, CHARS + " ")) and cmap == woff.getBestCmap()
assert ttf["name"].getDebugName(5) == woff["name"].getDebugName(5) == "Version 0.300"


def geometry(g):
    return tuple(g.coordinates), tuple(g.flags), tuple(g.endPtsOfContours)


def bounds(paths):
    ink = pathops.Path()
    for path in paths:
        ink.addPath(outline(path))
    x, y, X, Y = ink.bounds
    return tuple(round(num, 2) for num in (x, X, Y - y))


def check_repeats(ch, paths):
    # Count explicit strokes at the beginning and end of a drawing.
    if ch in "곡국극논뇬눈는돋듣롤룔룰률를몸뭄뮴믐옹용웅융응":
        n = 1
    elif ch in "봅붑븝솟숏숫슛슷":
        n = 2
    elif ch == "좆":
        n = 3
    else:
        return 0
    assert bounds(paths[:n]) == bounds(paths[-n:]), (
        ch,
        bounds(paths[:n]),
        bounds(paths[-n:]),
    )
    return 1


def counters(g):
    start = 0
    for end in g.endPtsOfContours:
        coords = g.coordinates[start : end + 1]
        start = end + 1
        x, y, X, Y = calcBounds(coords)
        assert X > x and Y > y
        area = sum(
            x * v - y * u for (x, y), (u, v) in zip(coords, coords[1:] + [coords[0]])
        )
        assert area != 0
        if area > 0:
            yield x, y, X, Y


def check_white_space(ch, holes):
    # Unicode spelling is only used to test the number of enclosed spaces.
    first, remaining = divmod(ord(ch) - 0xAC00, 588)
    vowel, last = divmod(remaining, 28)
    initial = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"[first]
    final = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"[last]
    expected = (
        (initial in "ㅁㅂㅇㅍㅎ")
        + 2 * (initial == "ㅃ")
        + (vowel == 3)
        + (final in "ㄶㄻㄼㄿㅀㅁㅂㅄㅇㅍㅎ")
    )
    assert len(holes) == expected, (ch, holes, expected)


signatures = {}
contours = points = stems = rings = repeats = hieut = 0
for ch in CHARS:
    name = cmap[ord(ch)]
    a, b = ttf["glyf"][name], woff["glyf"][name]
    assert not a.isComposite() and not b.isComposite() and a.numberOfContours > 0, ch
    assert ttf["hmtx"][name] == woff["hmtx"][name] and ttf["hmtx"][name][0] == 1000, ch
    key = geometry(a)
    assert key == geometry(b) and key not in signatures, (ch, signatures.get(key))
    signatures[key] = ch
    if ch in LOGO:
        assert key == geometry(truetype(original[ch])), ch
    else:
        paths = source[ch]
        _, glyph = read_row(" ".join([ch, *paths]))
        assert key == geometry(truetype(glyph)), ch
        holes = list(counters(a))
        check_white_space(ch, holes)
        repeats += check_repeats(ch, paths)
        circles = []
        for path in paths:
            if "O" in path:
                x, y, d = map(int, re.findall(r"\d{2}", path.split("O")[1]))
                pen = float(path.split(":")[0]) if ":" in path else 12
                inside = round(10 * (d - 2 * pen))
                circles.append((d, inside))
                # The bar above ㅎ can cover part of the outside arc.
                matching = [
                    (X - l, Y - b)
                    for l, b, X, Y in holes
                    if abs(X + l - 20 * x) <= 2 and abs(Y + b - 2 * (880 - 10 * y)) <= 2
                ]
                assert len(matching) == 1 and all(
                    abs(w - inside) <= 1 for w in matching[0]
                ), (ch, inside, matching)
        if len(circles) > 1:
            assert len(circles) == 2 and circles[0] == circles[1], (ch, circles)
            rings += 1
        if (
            (ord(ch) - 0xAC00) // 588 == 18
            and 8 <= (ord(ch) - 0xAC00) // 28 % 21 <= 17
            and (ord(ch) - 0xAC00) % 28
        ):
            assert circles[0][0] == 28, (ch, circles)
            hieut += 1
        if (ord(ch) - 0xAC00) // 28 % 21 in (11, 16, 19, 20):
            assert any(
                re.fullmatch(r"([0-9]{2})[0-9]{2}\1[0-9]{2}", p)
                and int(p[:2]) >= 70
                and int(p[-2:]) - int(p[2:4]) > 36
                for p in paths
            ), ch
            stems += 1
    points += len(a.coordinates)
    contours += a.numberOfContours
print("Syllables:", len(signatures), "Contours:", contours, "Points:", points)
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
assert (rings, stems, repeats, hieut) == (44, 421, 32, 56)
with ZipFile(public / "Hanbom-Identity.zip") as package:
    assert len(package.namelist()) == 6
    for item in package.namelist():
        assert package.read(item) == (public / item).read_bytes(), item
print("ZIP matches the individual assets.")
