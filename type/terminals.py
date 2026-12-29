"""Check the finished ㅅ, ㅈ and ㅊ outlines and report their guides in SVG units."""

import argparse
import json
import re
from pathlib import Path

from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont

from check import check
from ink import outline

PUBLIC = Path(__file__).resolve().parents[1] / "public"


def branches(char, paths):
    """Identify existing strokes for inspection only. Each entry has two legs and an optional bar."""
    first, rest = divmod(ord(char) - 0xAC00, 588)
    initial = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"[first]
    final = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"[rest % 28]
    if initial in "ㅆㅉ":
        offset = 2 if initial == "ㅉ" else 0
        for i in range(2):
            yield paths[offset + i], None, paths[i] if offset else None
    elif initial == "ㅅ":
        yield paths[0], paths[1], None
    elif initial == "ㅈ":
        yield paths[1], paths[2], paths[0]
    elif initial == "ㅊ":
        yield paths[2], paths[3], paths[1]

    if final == "ㅆ":
        yield paths[-2], None, None
        yield paths[-1], None, None
    elif final in ("ㅅ", "ㄳ", "ㄽ", "ㅄ"):
        yield paths[-2], paths[-1], None
    elif final in ("ㅈ", "ㅊ", "ㄵ"):
        yield paths[-2], paths[-1], paths[-3]


def vertical_edges(glyph):
    """Keep true straight segments, including a contour's closing edge."""
    start = 0
    for end in glyph.endPtsOfContours:
        edges = set()
        for i in range(start, end + 1):
            j = end if i == start else i - 1
            if not (glyph.flags[i] & glyph.flags[j] & 1):
                continue
            (x, y), (u, v) = glyph.coordinates[i], glyph.coordinates[j]
            if x == u:
                edges.add((x, 880 - max(y, v), 880 - min(y, v)))
        yield edges
        start = end + 1


def width(stroke):
    return float(stroke.split(":")[0]) if ":" in stroke else 12


def cap(x, y, pen):
    # Match TrueType rounding in font coordinates, even for a half-unit pen.
    center = 880 - 10 * y
    return (10 * x, 880 - otRound(center + 5 * pen), 880 - otRound(center - 5 * pen))


def coordinates(spec):
    return [(int(x), int(y)) for x, y in re.findall(r"(\d{3})(\d{3})", spec)]


def mirrored(char, first, second):
    # The inner two arms are deliberately different from the outer two.
    a, b = coordinates(first), coordinates(second)
    total = a[4][0] + b[11][0]
    assert a[11][0] < b[4][0], char
    assert all(x + u == total and y == v for (x, y), (u, v)
               in zip(a, reversed(b), strict=True)), (char, "mirror")


def check_drawn_pair(char, contours, spec, bar):
    """Verify a filled contour against actual cap segments, including the two inner tips."""
    assert re.fullmatch(r"F\d{12}C\d{24}C\d{18}C\d{24}C\d{24}Z", spec), (char, spec)
    pts = coordinates(spec)
    (stem_l, top), (stem_r, other_top) = pts[0], pts[-1]
    (x1, cap_top), (x, bottom) = pts[4:6]
    (x2, other_bottom), (u, other_cap_top) = pts[11:13]
    axis, notch = pts[8]
    assert x1 == x < stem_l < axis < stem_r < u == x2, (char, spec)
    assert top == other_top < cap_top == other_cap_top < bottom == other_bottom, char
    assert top < notch < bottom and pts[7][1] > notch and pts[9][1] > notch, char
    assert bottom - cap_top == stem_r - stem_l, (char, "stem weight", spec)
    assert pts[1][0] == pts[2][0] == stem_l and pts[-2][0] == pts[-3][0] == stem_r, char
    assert pts[1][1] == pts[-2][1] and pts[1][1] < notch, char
    assert all(x1 <= x <= x2 and top <= y <= bottom for x, y in pts), char
    assert all(a <= b for (_, a), (_, b) in zip(pts[:5], pts[1:6])), char
    assert all(a >= b for (_, a), (_, b) in zip(pts[12:], pts[13:])), char
    expected = {(x1, cap_top, bottom), (x2, cap_top, bottom)}
    guide = [x1, x2, bottom, bottom - cap_top]
    if bar:
        l, t, r, b = (int(n) for n in re.findall(r"\d{2}", bar.split(":")[-1]))
        assert (10*l, 10*t, 10*r, 10*b) == (x1, top, x2, top), (char, bar, spec)
        assert width(bar)*10 == bottom - cap_top, char
        expected.update((cap(l, t, width(bar)), cap(r, b, width(bar))))
        guide.append(cap(l, t, width(bar))[1])
    assert any(expected <= edges for edges in contours), (char, "TTF ends", expected)
    return guide


def measure(char, contours, left, right, bar):
    if right is None:
        return check_drawn_pair(char, contours, left, bar)
    pen = width(left)
    assert pen == width(right), (char, left, right)
    for leg in (left, right):
        assert leg[-13:-12] == "C" and leg[-6:-4] == leg[-2:], (char, "end tangent", leg)
    assert left[-17:-13] == right[-17:-13], (char, "fork", left, right)
    x1, x2 = int(left[-4:-2]), int(right[-4:-2])
    y = int(left[-2:])
    assert x1 < x2 and y == int(right[-2:]), (char, left, right)
    assert int(left[-8:-6]) > x1 and int(right[-8:-6]) < x2, (char, "end direction")
    axis = int(left[-17:-15])
    assert 2 * axis == x1 + x2, (char, "off-center fork")
    assert left[-12:-8] == right[-12:-8] and int(left[-12:-10]) == axis, (char, "upper curve")
    assert int(left[-8:-6]) + int(right[-8:-6]) == 2 * axis, (char, "lower curve")
    # A curled tip can reach the requested line and still extend past it.
    for stroke, index, x in ((left, 0, x1), (right, 2, x2)):
        bounds = outline(stroke).bounds
        assert abs(bounds[index] - x) < 0.05, (char, "side overhang", stroke, bounds)
        assert abs(bounds[3] - y - pen / 2) < 0.05, (char, "base overhang", stroke, bounds)

    first, last = cap(x1, y, pen), cap(x2, y, pen)
    expected = {first, last}
    guide = [first[0], last[0], first[2], first[2] - first[1]]
    if bar:
        line = bar.split(":")[-1]
        assert width(bar) == pen, (char, "bar weight")
        assert len(line) == 8 and line[2:4] == line[6:], (char, bar)
        assert (int(line[:2]), int(line[4:6])) == (x1, x2), (char, bar, x1, x2)
        bar_ends = [cap(x, int(line[2:4]), width(bar)) for x in (x1, x2)]
        expected.update(bar_ends)
        guide.append(bar_ends[0][1])
    assert any(expected <= edges for edges in contours), (char, "TTF edges", expected)
    return guide


def inspect(font):
    assert font["head"].unitsPerEm == 1000
    cmap = font.getBestCmap()
    guides = {}
    source = check()
    assert sum(p.startswith("F") for row in source.values() for p in row) == 548
    for char, paths in source.items():
        pairs = list(branches(char, paths))
        if pairs:
            contours = list(vertical_edges(font["glyf"][cmap[ord(char)]]))
            guides[char] = [measure(char, contours, *pair) for pair in pairs]
            if (ord(char) - 0xAC00) // 588 in (10, 13):  # initial ㅆ or ㅉ
                mirrored(char, pairs[0][0], pairs[1][0])
                assert guides[char][0][2:] == guides[char][1][2:], (char, "initial guides")
            if (ord(char) - 0xAC00) % 28 == 20:  # final ㅆ
                mirrored(char, pairs[-2][0], pairs[-1][0])
                assert guides[char][-2][2:] == guides[char][-1][2:], (char, "final guides")
    assert len(guides) == 856 and sum(map(len, guides.values())) == 1214
    assert sum(len(pair) == 5 for row in guides.values() for pair in row) == 455
    return guides


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guides", action="store_true", help="write the checked measurements")
    args = parser.parse_args()
    with TTFont(PUBLIC / "fonts/HanbomDisplay.ttf") as font:
        guides = inspect(font)
    target = PUBLIC / "guides.json"
    if args.guides:
        data = json.dumps(guides, ensure_ascii=False, separators=(",", ":"))
        target.write_text(data + "\n", encoding="utf-8")
    assert json.loads(target.read_text(encoding="utf-8")) == guides, "Stale proof guides"
    print("856 syllables · 1,214 pairs · 2,428 straight ends match the pen, TTF and proof guides.")


if __name__ == "__main__":
    main()
