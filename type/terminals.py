"""Check the finished ㅅ, ㅈ and ㅊ outlines and report their guides in SVG units."""

import argparse
import json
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
    if initial in "ㅅㅆ":
        yield paths[0], paths[1], None
        if initial == "ㅆ":
            yield paths[2], paths[3], None
    elif initial == "ㅈ":
        yield paths[1], paths[2], paths[0]
    elif initial == "ㅊ":
        yield paths[2], paths[3], paths[1]
    elif initial == "ㅉ":
        yield paths[2], paths[3], paths[0]
        yield paths[4], paths[5], paths[1]

    if final == "ㅆ":
        yield paths[-4], paths[-3], None
    if final in "ㅅㅆㄳㄽㅄ":
        yield paths[-2], paths[-1], None
    elif final in "ㅈㅊㄵ":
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


def measure(char, contours, left, right, bar):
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
    for char, paths in check().items():
        pairs = list(branches(char, paths))
        if pairs:
            contours = list(vertical_edges(font["glyf"][cmap[ord(char)]]))
            guides[char] = [measure(char, contours, *pair) for pair in pairs]
            if (ord(char) - 0xAC00) // 588 in (10, 13):  # initial ㅆ or ㅉ
                assert guides[char][0][2:] == guides[char][1][2:], (char, "initial guides")
            if (ord(char) - 0xAC00) % 28 == 20:  # final ㅆ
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
