"""Measure gaps in an existing TTF. Reads the font only. Requires numpy and scipy."""
import argparse
from pathlib import Path

import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from scipy.spatial import cKDTree

from check import CHARS


class Outside(BasePen):
    """Sample separate outside contours. Counters are checked by verify.py."""

    def __init__(self, upm):
        super().__init__(None)
        self.scale = 100 / upm
        self.shapes = []

    def _moveTo(self, point):
        self.points = [point]

    def _lineTo(self, point):
        self.points.append(point)

    def _qCurveToOne(self, control, end):
        start = self.points[-1]
        for i in range(1, 16):
            t = i / 16
            self.points.append(tuple(
                (1 - t)**2 * a + 2 * t * (1 - t) * b + t**2 * c
                for a, b, c in zip(start, control, end)
            ))
        self.points.append(end)

    def _closePath(self):
        points = np.asarray([*self.points, self.points[0]]) * self.scale
        x, y = points.T
        if (x[:-1] * y[1:] - x[1:] * y[:-1]).sum() >= 0:
            return
        segment = np.diff(points, axis=0)
        steps = np.maximum(1, np.ceil(4 * np.linalg.norm(segment, axis=1)).astype(int))
        distance = np.arange(steps.sum()) - np.repeat(steps.cumsum() - steps, steps)
        t = distance / np.repeat(steps, steps)
        self.shapes.append(np.repeat(points[:-1], steps, axis=0)
                           + t[:, None] * np.repeat(segment, steps, axis=0))

    def nearest(self):
        trees = []
        best = float("inf")
        for shape in self.shapes:
            for tree in trees:
                distances, _ = tree.query(shape, distance_upper_bound=min(8, best))
                best = min(best, float(distances.min()))
            trees.append(cKDTree(shape))
        return round(best, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ttf", nargs="?", type=Path,
                        default=Path(__file__).resolve().parents[1] / "public/fonts/HanbomDisplay.ttf")
    args = parser.parse_args()
    too_close = {}
    with TTFont(args.ttf) as font:
        letters = font.getBestCmap()
        glyphs = font.getGlyphSet()
        for char in CHARS:
            pen = Outside(font["head"].unitsPerEm)
            glyphs[letters[ord(char)]].draw(pen)
            assert pen.shapes, char
            gap = pen.nearest()
            if gap < 2:
                too_close[char] = gap
    print(f"{len(too_close)} of {len(CHARS)} glyphs have a sampled gap below 2/100 em.")
    for char, gap in too_close.items():
        print(char, gap)


if __name__ == "__main__":
    main()
