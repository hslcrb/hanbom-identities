"""Audit the saved pair positions against shaping and bounding boxes at 1,000 UPM.

Install uharfbuzz for the command-line test. The font build does not need it.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from fontTools.ttLib import TTFont

from check import CHARS, LOGO


def lookups(font):
    gpos = font["GPOS"].table
    assert gpos.LookupList.LookupCount == 1
    lookup = gpos.LookupList.Lookup[0]
    assert lookup.LookupType == 2 and lookup.LookupFlag == 0
    specific, classes = lookup.SubTable
    assert specific.Format == 1 and classes.Format == 2
    assert all(s.ValueFormat1 == 4 and s.ValueFormat2 == 0 for s in lookup.SubTable)
    pairs = defaultdict(dict)
    for first, group in zip(specific.Coverage.glyphs, specific.PairSet):
        for p in group.PairValueRecord:
            pairs[first][p.SecondGlyph] = p.Value1.XAdvance
    return pairs, classes


def pair_adjustment(font, a, b):
    """Return this font's GPOS correction for two characters, e.g. in a PDF proof."""
    if a not in CHARS or b not in CHARS:
        return 0
    cmap = font.getBestCmap()
    first, second = cmap[ord(a)], cmap[ord(b)]
    pairs, classes = lookups(font)
    if second in pairs[first]:
        return pairs[first][second]
    row = classes.ClassDef1.classDefs.get(first, 0)
    col = classes.ClassDef2.classDefs.get(second, 0)
    return classes.Class1Record[row].Class2Record[col].Value1.XAdvance


def check_layout(font, shaper):
    gpos = font["GPOS"].table
    scripts = {s.ScriptTag: s.Script.DefaultLangSys for s in gpos.ScriptList.ScriptRecord}
    for tag in ("hang", "DFLT"):
        i, = scripts[tag].FeatureIndex
        feature = gpos.FeatureList.FeatureRecord[i]
        assert feature.FeatureTag == "kern" and feature.Feature.LookupListIndex == [0]

    assert font["head"].unitsPerEm == 1000
    assert shaper(LOGO, False) == [1000] * 6
    assert shaper(LOGO) == [967, 945, 922, 951, 979, 1000]
    assert shaper("시장 쌍수 글씨") == [976, 1000, 330, 932, 1000, 330, 984, 1000]
    assert shaper("시씨") == [1008, 1000] and shaper("장짱") == [988, 1000]
    for text in ("한봄고등학교", "시장 쌍수", "시씨 장짱", "상업 조선", "글씨 쓰기", "꽃씨 짝꿍"):
        before, after = shaper(text, False), shaper(text)
        expected = [pair_adjustment(font, a, b) for a, b in zip(text, text[1:])] + [0]
        assert after == [v + delta for v, delta in zip(before, expected)]
        print(text, sum(before), "→", sum(after))

    cmap = font.getBestCmap()
    names = [cmap[ord(ch)] for ch in CHARS]
    pairs, classes = lookups(font)
    assert set(classes.Coverage.glyphs) == set(names)
    assert all(font["hmtx"][n][0] == 1000 for n in names)
    left = [font["glyf"][n].xMin for n in names]
    cols = [classes.ClassDef2.classDefs[n] for n in names]
    rows = [[v.Value1.XAdvance for v in r.Class2Record] for r in classes.Class1Record]
    histogram = Counter()
    minimum = (1000, "")
    # Each run alternates one first syllable with every possible second.
    # Compare only even positions so the intervening pairs cannot mask a defect.
    for char, name in zip(CHARS, names):
        row = rows[classes.ClassDef1.classDefs.get(name, 0)]
        exceptions = pairs.get(name, {})
        shifts = [exceptions.get(n, row[c]) for n, c in zip(names, cols)]
        run = char + char.join(CHARS)
        advances = shaper(run)
        assert len(advances) == 2 * len(CHARS)
        assert advances[::2] == [1000 + v for v in shifts], char
        histogram.update(shifts)
        side = 1000 - font["glyf"][name].xMax
        gaps = [side + delta + bearing for delta, bearing in zip(shifts, left)]
        gap = min(gaps)
        if gap < minimum[0]:
            minimum = gap, char + CHARS[gaps.index(gap)]
    assert minimum[0] >= 72, minimum
    assert sum(histogram.values()) == 2350 ** 2
    closed = sum(count for shift, count in histogram.items() if shift < 0)
    opened = sum(count for shift, count in histogram.items() if shift > 0)
    print(f"{len(rows)} × {len(rows[0]) - 1} classes, {sum(map(len, pairs.values()))} exceptions")
    print(f"{closed:,} tighter, {opened:,} wider, {histogram[0]:,} unchanged")
    print(f"{min(histogram)} to {max(histogram)} units. Minimum box clearance {minimum}.")


def main():
    import uharfbuzz as hb

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?",
                        default=Path(__file__).resolve().parents[1] / "public/fonts")
    folder = parser.parse_args().folder
    ttf, web = (folder / ("HanbomDisplay." + ext) for ext in ("ttf", "woff2"))
    engine = hb.Font(hb.Face(ttf.read_bytes()))

    def shape(text, kern=True):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(engine, buf, {"kern": kern})
        return [item.x_advance for item in buf.glyph_positions]

    with TTFont(ttf) as font, TTFont(web) as other:
        assert font.getTableData("GPOS") == other.getTableData("GPOS")
        assert font.getBestCmap() == other.getBestCmap()
        assert font["hmtx"].metrics == other["hmtx"].metrics
        check_layout(font, shape)


if __name__ == "__main__":
    main()
