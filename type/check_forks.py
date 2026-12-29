"""Compare the actual V-shaped openings of the 0.500 and 0.600 TrueType outlines."""

import argparse
from io import BytesIO
from pathlib import Path
from subprocess import check_output

from fontTools.ttLib import TTFont

from check import check
from terminals import PUBLIC, branches, coordinates, inspect

BASELINE = "f1b0e29d2339ba6cc0ecd796adc0da9701c13c39"


def opening(glyph, guide):
    """Find the lowest on-curve point near the axis on the contour joining both feet."""
    left, right, bottom, *_ = guide
    start = 0
    for end in glyph.endPtsOfContours:
        pts = [(glyph.coordinates[i][0], 880 - glyph.coordinates[i][1])
               for i in range(start, end + 1) if glyph.flags[i] & 1]
        start = end + 1
        if (left, bottom) in pts and (right, bottom) in pts:
            return max(y for x, y in pts if abs(2 * x - left - right) < 40)
    raise AssertionError(("missing feet", guide))


def compare(old, new):
    assert old["name"].getDebugName(5) == "Version 0.500"
    assert new["name"].getDebugName(5) == "Version 0.600"
    assert old.getBestCmap() == new.getBestCmap()
    cmap = new.getBestCmap()
    guides = inspect(new)
    records = []
    for ch, paths in check().items():
        if ch not in guides:
            continue
        name = cmap[ord(ch)]
        for branch, guide in zip(branches(ch, paths), guides[ch], strict=True):
            spec, other, bar = branch
            if other is not None:
                continue
            before = opening(old["glyf"][name], guide)
            after = opening(new["glyf"][name], guide)
            assert before > after == coordinates(spec)[8][1], (ch, before, after)
            records.append((ch, before, after, guide[2]))
    assert len(records) == 548
    assert records[::2] == records[1::2]
    assert len(set(r[0] for r in records)) == 261
    return records[::2]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-font", type=Path, help="0.500 TTF for checkouts without history")
    parser.add_argument("--rows", action="store_true", help="show both heights and common baseline")
    args = parser.parse_args()
    previous = args.old_font or BytesIO(check_output(
        ["git", "show", BASELINE + ":public/fonts/HanbomDisplay.ttf"], cwd=PUBLIC.parent
    ))
    with TTFont(previous) as old, TTFont(PUBLIC / "fonts/HanbomDisplay.ttf") as new:
        rows = compare(old, new)
    amounts = [a - b for _, a, b, _ in rows]
    print(f"261 syllables · {len(rows)} double consonants · openings raised {min(amounts)}–{max(amounts)} units")
    if args.rows:
        for row in rows:
            print(*row)
