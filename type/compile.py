"""Package complete drawings in TrueType and WOFF2. Add pair positioning after converting outlines."""

from check import check, CHARS, LOGO
from ink import load, PAPER
from kerning import add_kerning
from pathlib import Path
from xml.etree import ElementTree
import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

SRC = Path(__file__).parent
PUBLIC = SRC.parent / "public"
DEST = PUBLIC / "fonts"


def lines(file):
    for line in (SRC / file).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            yield line


def artwork():
    svg = ElementTree.parse(PUBLIC / "logos/hanbom-fulllogo.svg").getroot()[0]
    for row in lines("logotype.map"):
        char, center, *ranges = row.split()
        path = pathops.Path()
        scale = 0.388
        pen = TransformPen(
            path.getPen(),
            (scale, 0, 0, scale, 50 - scale * float(center), 50 - 205 * scale),
        )
        for span in ranges:
            index, start, end = map(int, span.split("/"))
            record = RecordingPen()
            parse_path(svg[index].attrib["d"], record)
            replayRecording(record.value[start:end], pen)
        yield char, path


def truetype(path):
    pen = TTGlyphPen(None)
    shape = pathops.simplify(path, clockwise=False)
    shape.draw(TransformPen(Cu2QuPen(pen, 1.0), (10, 0, 0, -10, 0, 880)))
    return pen.glyph()


def compile_font():
    logo = dict(artwork())
    check()
    assert "".join(logo) == LOGO
    drawings = load(sorted(PAPER.glob("*.pen")))
    assert len(drawings) == 2344 and set(drawings).isdisjoint(logo)
    drawings.update(logo)
    assert set(drawings) == set(CHARS)
    forms = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}
    cmap = {32: "space"}
    missing = pathops.Path()
    parse_path(
        "M 10 10 L 90 10 90 90 10 90 Z M 18 18 L 18 82 82 82 82 18 Z", missing.getPen()
    )
    forms[".notdef"] = truetype(missing)
    for char in CHARS:
        name = "uni%04X" % ord(char)
        cmap[ord(char)] = name
        forms[name] = truetype(drawings[char])
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(forms))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(forms)
    fb.setupHorizontalMetrics(
        {
            k: (330 if k == "space" else 1000, getattr(g, "xMin", 0))
            for k, g in forms.items()
        }
    )
    fb.setupHorizontalHeader(ascent=900, descent=-160, lineGap=0)
    fb.setupNameTable(
        dict(
            familyName={"en": "Hanbom Display", "ko": "한봄체"},
            styleName="Regular",
            uniqueFontIdentifier="0.700;HanbomDisplay-Regular",
            fullName="Hanbom Display Regular",
            psName="HanbomDisplay-Regular",
            version="Version 0.700",
        )
    )
    fb.font["head"].fontRevision = 0.7
    fb.setupOS2(
        sTypoAscender=900,
        sTypoDescender=-160,
        usWinAscent=900,
        usWinDescent=160,
        sTypoLineGap=0,
        usWeightClass=400,
        fsSelection=64,
    )
    fb.setupPost()
    add_kerning(fb.font)
    fb.font["head"].created = fb.font["head"].modified = 3881260800
    fb.font.recalcTimestamp = False
    DEST.mkdir(exist_ok=True)
    for flavor in ("ttf", "woff2"):
        file = DEST / ("HanbomDisplay." + flavor)
        fb.font.flavor = None if flavor == "ttf" else flavor
        fb.save(file)
        with TTFont(file) as readback:
            assert readback.getBestCmap() == cmap and len(cmap) == 2351
            for n in list(forms)[2:]:
                g = readback["glyf"][n]
                assert (
                    g.numberOfContours > 0
                    and g.xMin >= 0
                    and g.xMax <= 1000
                    and g.yMin >= -160
                    and g.yMax <= 900
                ), n
        print(file, file.stat().st_size, "bytes")


if __name__ == "__main__":
    compile_font()
