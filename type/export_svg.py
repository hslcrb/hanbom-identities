"""Export final glyph contours as individually editable, self-contained SVG files."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from check import CHARS

public = Path(__file__).resolve().parents[1] / "public"
with (
    TTFont(public / "fonts/HanbomDisplay.ttf") as font,
    ZipFile(public / "Hanbom-Glyphs.zip", "w") as bundle,
):
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    for index, char in enumerate(CHARS, 1):
        pen = SVGPathPen(glyphs)
        glyphs[cmap[ord(char)]].draw(TransformPen(pen, (1, 0, 0, -1, 0, 880)))
        data = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">\n'
            f"  <title>{char} · U+{ord(char):04X}</title>\n"
            f'  <path fill="#A62052" d="{pen.getCommands()}"/>\n</svg>\n'
        )
        item = ZipInfo(f"{index:04d}-{char}-U{ord(char):04X}.svg")
        bundle.writestr(item, data.encode("utf-8"), compress_type=ZIP_DEFLATED)
