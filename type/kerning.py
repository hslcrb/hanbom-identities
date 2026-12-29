"""Optical Hangul pair spacing in an OpenType kern lookup, after drawing is complete."""

from collections import defaultdict
from pathlib import Path
from statistics import median

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildPairPosClassesSubtable, buildValue
from fontTools.pens.basePen import BasePen

from check import CHARS


# Negative values close an optical gap. The narrow junction in 시씨 needs
# extra air. The large recesses between the upper letters of 쓰기 can take
# more tightening than the similarly sized members of its edge classes.
TITLE_PAIRS = {
    "시장": -24, "쌍수": -68, "시씨": 8, "장짱": -12,
    "쓰기": -72, "글씨": -16, "꽃씨": -12, "쌍꺼": -16,
}


class Margins(BasePen):
    """Read the outside of each finished glyph in 14 horizontal bands, in font units."""

    def __init__(self):
        super().__init__(None)
        # From y=10 to y=850. Cap deep recesses and empty bands at 0.35 em.
        self.left = [350] * 14
        self.right = [350] * 14

    def _moveTo(self, p):
        self.first = self.point = p

    def _closePath(self):
        self._lineTo(self.first)

    def _lineTo(self, p):
        x, y = self.point
        self.point = p
        X, Y = p
        if y > Y:
            x, X, y, Y = X, x, Y, y
        start = max(0, int((y - 10) // 60))
        stop = min(14, 1 + int((Y - 10) // 60))
        for i in range(start, stop):
            bottom = 10 + i * 60
            a, b = x, X
            if y < Y:
                a = x + (X - x) * (max(y, bottom) - y) / (Y - y)
                b = x + (X - x) * (min(Y, bottom + 60) - y) / (Y - y)
            self.left[i] = min(self.left[i], round(min(a, b)))
            self.right[i] = min(self.right[i], 1000 - round(max(a, b)))

    def _qCurveToOne(self, control, end):
        start = self.point
        for i in range(1, 9):
            t = i / 8
            self._lineTo(tuple(
                (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c
                for a, b, c in zip(start, control, end)
            ))


def classes(sides):
    """Group like edges; left and right membership can differ on the same glyph."""
    grouped = defaultdict(list)
    for name, (margin, profile) in sides.items():
        # Side bearing within 20 units, plus bottom, middle and upper openness.
        key = (
            min(100, margin + 10) // 20,
            sum(profile[:5]) // 500,
            sum(profile[5:10]) // 500,
            sum(profile[10:]) // 400,
        )
        grouped[key].append(name)
    out = {}
    for names in grouped.values():
        margins, bands = zip(*(sides[name] for name in names))
        out[tuple(names)] = (
            min(margins),
            round(median(margins)),
            tuple(round(median(row)) for row in zip(*bands)),
        )
    return out


def adjustment(right, left):
    """Balance a tight spot against the open area at the other heights."""
    min_r, side_r, profile_r = right
    min_l, side_l, profile_l = left
    gaps = [a + b for a, b in zip(profile_r, profile_l)]
    air = sum(min(g, 320) for g in gaps) / len(gaps)
    distance = 0.2 * (side_r + side_l) + 0.45 * min(gaps) + 0.35 * air
    # Mild compensation in four-unit steps. Check even the closest outlines
    # in the class against exact glyph bounds, independently of the samples.
    delta = 4 * round((150 - distance) / 5.5)
    return max(72 - min_r - min_l, min(36, max(-76, delta)))


def logo_pairs():
    """Keep the original SVG center-to-center advances at 3.88 font units per unit."""
    centers = []
    for row in Path(__file__).with_name("logotype.map").read_text(encoding="utf8").splitlines():
        if row and not row.startswith("#"):
            ch, center, *_ = row.split()
            centers.append((ch, float(center)))
    return {a + b: round(3.88 * (x2 - x1)) - 1000
            for (a, x1), (b, x2) in zip(centers, centers[1:])}


def add_kerning(font):
    """Install one PairPos lookup. Specific pairs take precedence over classes."""
    assert font["head"].unitsPerEm == 1000 and "GPOS" not in font
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    left, right = {}, {}
    for ch in CHARS:
        name = cmap[ord(ch)]
        pen = Margins()
        glyphs[name].draw(pen)
        g = font["glyf"][name]
        left[name] = g.xMin, pen.left
        right[name] = 1000 - g.xMax, pen.right

    rules = []
    for (x, y), delta in (logo_pairs() | TITLE_PAIRS).items():
        a, b = cmap[ord(x)], cmap[ord(y)]
        assert right[a][0] + left[b][0] + delta >= 72, (x, y)
        rules.append(f"pos {a} {b} {delta};")
    addOpenTypeFeaturesFromString(
        font, "languagesystem DFLT dflt; languagesystem hang dflt; feature kern {"
        + " ".join(rules) + "} kern;"
    )
    first, second = classes(right), classes(left)
    pairs = {
        (a, b): (buildValue({"XAdvance": adjustment(r, l)}), None)
        for a, r in first.items() for b, l in second.items()
    }
    pairpos = buildPairPosClassesSubtable(pairs, font.getReverseGlyphMap())
    lookup = font["GPOS"].table.LookupList.Lookup[0]
    lookup.SubTable.append(pairpos)
    lookup.SubTableCount = len(lookup.SubTable)
