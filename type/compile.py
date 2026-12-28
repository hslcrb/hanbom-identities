"""Compile the explicit component drawings and authored placements into TrueType.

No Unicode decomposition, syllable enumeration or default placements. Only the
designs in the source files are encoded. A missing row cannot be reconstructed.
"""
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
PUBLIC = SRC.parent / 'public'
DEST = PUBLIC / 'fonts'
DRAWINGS = {}


def lines(file):
    for line in (SRC/file).read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            yield line


for line in lines('masters.ink'):
    if line.startswith('['):
        name, x, y = line.strip('[]').split()
        instructions = []
        DRAWINGS[name] = float(x), float(y), instructions
    else:
        instructions.append(line.split())


def coord(token, size, stroke):
    if token[0] in 'amz':
        return {'a':0,'m':.5,'z':1}[token[0]] * size + float(token[1:] or 0)*stroke
    return float(token) * size * .01


def place(pen, name, box):
    left, top, right, bottom = box
    w, h = right-left, bottom-top
    xlim, ylim, drawing = DRAWINGS[name]
    if name == 'ㅇ':
        diameter = min(w,h)
        left += (w-diameter)/2
        top += (h-diameter)/2
        w = h = diameter
    sx = sy = min(11, w/xlim, h/ylim)
    def xy(u, v):
        return left + coord(u,w,sx), top + coord(v,h,sy)
    for row in drawing:
        if row[0] == '@':
            place(pen, row[1], (*xy(*row[2:4]),*xy(*row[4:6])))
            continue
        out, axis = [], 0
        for token in row:
            if token in ('M','L','Q','C','Z'):
                out.append(token)
            else:
                offset, span, stem = (left,w,sx) if axis==0 else (top,h,sy)
                out.append(str(offset+coord(token,span,stem)))
                axis ^= 1
        parse_path(' '.join(out),pen)


def artwork():
    svg = ElementTree.parse(PUBLIC/'logos/hanbom-fulllogo.svg').getroot()[0]
    for row in lines('logotype.map'):
        char, center, *ranges = row.split()
        path = pathops.Path()
        scale = .388
        pen = TransformPen(path.getPen(),(scale,0,0,scale,50-scale*float(center),50-205*scale))
        for span in ranges:
            index, start, end = map(int,span.split('/'))
            record = RecordingPen()
            parse_path(svg[index].attrib['d'],record)
            replayRecording(record.value[start:end],pen)
        yield char, path


def truetype(path):
    pen = TTGlyphPen(None)
    shape = pathops.simplify(path,clockwise=False)
    shape.draw(TransformPen(Cu2QuPen(pen,1.0),(10,0,0,-10,0,880)))
    return pen.glyph()


def compile_font():
    logo = dict(artwork())
    cuts = {}
    for item in lines('alternates.txt'):
        letter, index, name = item.split()
        cuts[letter, int(index)] = name
    forms = {'.notdef':TTGlyphPen(None).glyph(), 'space':TTGlyphPen(None).glyph()}
    cmap = {32:'space'}
    missing = pathops.Path()
    parse_path('M 10 10 L 90 10 90 90 10 90 Z M 18 18 L 18 82 82 82 82 18 Z',missing.getPen())
    forms['.notdef'] = truetype(missing)
    for source in ['a.glyphs','b.glyphs','c.glyphs']:
        for row in lines(source):
            char, *components = row.split()
            glyphname = 'uni%04X' % ord(char)
            assert glyphname not in forms
            cmap[ord(char)] = glyphname
            path = pathops.Path()
            for index, part in enumerate(components):
                drawing = cuts.pop((char,index), part[0])
                assert drawing.startswith(part[0]), row
                place(path.getPen(),drawing,[int(part[i:i+2]) for i in (1,3,5,7)])
            forms[glyphname] = truetype(logo.get(char,path))
    assert not cuts, cuts
    fb = FontBuilder(1000,isTTF=True)
    fb.setupGlyphOrder(list(forms))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(forms)
    fb.setupHorizontalMetrics({k:(330 if k=='space' else 1000,getattr(g,'xMin',0)) for k,g in forms.items()})
    fb.setupHorizontalHeader(ascent=900,descent=-160,lineGap=0)
    fb.setupNameTable(dict(familyName={'en':'Hanbom Display','ko':'한봄체'},
                           styleName='Regular', uniqueFontIdentifier='0.200;HanbomDisplay-Regular',
                           fullName='Hanbom Display Regular', psName='HanbomDisplay-Regular',
                           version='Version 0.200'))
    fb.font['head'].fontRevision = .2
    fb.setupOS2(sTypoAscender=900,sTypoDescender=-160,usWinAscent=900,usWinDescent=160,
                sTypoLineGap=0,usWeightClass=400,fsSelection=64)
    fb.setupPost()
    fb.font['head'].created = fb.font['head'].modified = 3881260800
    fb.font.recalcTimestamp = False
    DEST.mkdir(exist_ok=True)
    for flavor in ('ttf','woff2'):
        file = DEST/('HanbomDisplay.'+flavor)
        fb.font.flavor = None if flavor == 'ttf' else flavor
        fb.save(file)
        with TTFont(file) as readback:
            assert readback.getBestCmap()==cmap and len(cmap)==2351
            for n in list(forms)[2:]:
                g = readback['glyf'][n]
                assert g.numberOfContours>0 and g.xMin>=0 and g.xMax<=1000 and g.yMin>=-160 and g.yMax<=900, n
        print(file, file.stat().st_size, 'bytes')


if __name__ == '__main__':
    compile_font()
