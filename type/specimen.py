"""Typeset the 0.100 vs 0.200 comparison and the final Hangul repertoire.

Use the repository's font files. This command only writes a PDF.
"""

import argparse
from io import BytesIO
from pathlib import Path
from subprocess import check_output

from fontTools.ttLib import TTFont as OpenFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, A4

root = Path(__file__).resolve().parents[1]
fonts = root / "public/fonts"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--old-font", type=Path, help="Path to the 0.100 TTF if git history is unavailable"
)
parser.add_argument("--out", type=Path, default=root / ".work/Hanbom-Proof.pdf")
opt = parser.parse_args()
previous = (
    opt.old_font.read_bytes()
    if opt.old_font
    else check_output(
        [
            "git",
            "show",
            "f4a7bca7a53140ee6788c87541232405bac33bc7:public/fonts/HanbomDisplay.ttf",
        ],
        cwd=root,
    )
)
current = (fonts / "HanbomDisplay.ttf").read_bytes()

for name, data, version in [("new", current, "0.200"), ("old", previous, "0.100")]:
    with OpenFont(BytesIO(data)) as font:
        assert font["name"].getDebugName(5) == "Version " + version
    pdfmetrics.registerFont(TTFont(name, BytesIO(data)))
for name, weight in [("ui", 460), ("heading", 710)]:
    with OpenFont(fonts / "PretendardVariable.woff2", recalcTimestamp=False) as font:
        font.flavor = None
        instantiateVariableFont(font, {"wght": weight}, inplace=True)
        buf = BytesIO()
        font.save(buf)
        buf.seek(0)
        pdfmetrics.registerFont(TTFont(name, buf))

opt.out.parent.mkdir(parents=True, exist_ok=True)
paper = landscape(A4)
width, height = paper
ink = "#231f24"
grey = "#676166"
ruby = "#a62052"
hair = "#dedbdd"
paperfill = "#f9f6f7"
pdf = Canvas(str(opt.out), pagesize=paper, pageCompression=1, invariant=1)
pdf.setTitle("한봄체 교정표 · 한글 2,350자")
pdf.setAuthor("Hanbom Identities")
pdf.setSubject("한봄체 0.100과 0.200의 자모 교정 및 전체 글자 비교")
pdf.setCreator("Hanbom Identities")


def write(x, y, s, size=11, style="ui", color=ink, right=False):
    pdf.setFont(style, size)
    pdf.setFillColor(HexColor(color))
    (pdf.drawRightString if right else pdf.drawString)(x, height - y, s)


def line(x1, x2, y, col=hair, weight=0.6):
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(weight)
    pdf.line(x1, height - y, x2, height - y)


def box(x, y, w, h, col):
    pdf.setFillColor(HexColor(col))
    pdf.rect(x, height - y - h, w, h, fill=1, stroke=0)


def setup(num, section):
    line(36, width - 36, 46)
    write(36, 34, "HANBOM   /   TYPE SPECIMEN", 10.4, "heading", ruby)
    write(width - 36, 34, section, 10.4, "heading", ink, True)
    line(36, width - 36, 552)
    write(
        36,
        573,
        "한봄고등학교 아이덴티티     ·     한봄체 0.200     /     KS X 1001",
        9.5,
        "ui",
        grey,
    )
    write(width - 36, 573, "%02d   /   12" % num, 9.5, "heading", ruby, True)


def specimen(x, y, chars, sz, gap, ft, co):
    for k, c in enumerate(chars):
        write(x + k * gap, y, c, sz, ft, co)


setup(1, "한봄체   /   교정 전후")
write(36, 99, "한봄체 교정표", 33, "heading")
write(
    36,
    126,
    "같은 음절 안에서 반복되는 원과 획을 나란히 비교하고, 3쪽부터 한글 2,350자를 차례로 살펴볼 수 있습니다.",
    12,
    "ui",
    grey,
)
write(215, 174, "교정 전   0.100", 12, "heading", grey)
write(532, 174, "교정 후   0.200", 12, "heading", ruby)
for j, (topic, detail, chars) in enumerate(
    [
        ("두 원의 지름", "초성 ㅇ과 받침 ㅇ", "앙앵영잉옹융"),
        ("ㅎ 안의 원", "가로획과 원의 접점", "항헹형홍황흥"),
        ("위아래 자음", "두 자음의 폭과 중심", "곡논룰몸붑숫"),
        ("다리 끝의 굵기", "세로로 길게 놓인 글자", "사자차싸짜찌"),
        ("받침이 달라도 같은 ㅎ", "가로모음 위의 ㅎ", "혹혼홀홍훙휠"),
        ("교명 원본", "기준이 된 여섯 글자", "한봄고등학교"),
    ]
):
    y = 188 + j * 60
    line(36, width - 36, y)
    write(36, y + 26, topic, 13.5, "heading")
    write(36, y + 43, detail, 10, "ui", grey)
    specimen(214, y + 43, chars, 35, 45, "old", "#777175")
    specimen(531, y + 43, chars, 35, 45, "new", ruby)
pdf.showPage()
setup(2, "한봄체   /   원과 획")
write(36, 94, "한 글자 안의 두 원", 28, "heading")
write(
    36,
    119,
    "한 글자 칸의 높이를 100으로 놓고 위쪽과 아래쪽 원의 바깥지름을 쟀습니다. 아래 네 글자는 같은 크기로 조판했습니다.",
    11.8,
    "ui",
    grey,
)
for idx, (char, diameter) in enumerate(
    [("앙", 36), ("옹", 34), ("항", 36), ("홍", 28)]
):
    x = 36 + idx * 195
    box(x, 145, 184, 200, paperfill)
    write(x + 29, 275, char, 126, "new", ink)
    write(x + 15, 325, "위  %s" % diameter, 12, "heading", ruby)
    write(x + 169, 325, "아래  %s" % diameter, 12, "heading", ruby, True)
write(36, 385, "문장으로 읽기", 17, "heading")
line(36, width - 36, 398)
write(36, 451, "한봄의 하늘 아래 함께 걷는 우리", 36, "new", ruby)
write(36, 495, "아침 햇살에 눈을 뜨고 오늘도 학교로 향합니다", 23, "new", ink)
write(36, 531, "마음을 모아 작은 꿈을 키우고 새봄을 맞이합니다", 16, "new", ink)
pdf.showPage()
text = (root / "public/characters.txt").read_text(encoding="utf-8")
for idx, start in enumerate(range(0, len(text), 240)):
    data = text[start : start + 240]
    setup(3 + idx, "글자표   /   %04d — %04d" % (start + 1, start + len(data)))
    write(36, 81, data[0] + "  —  " + data[-1], 21, "heading")
    write(
        width - 36,
        80,
        "한 줄 20자     /     이 장 %d자" % len(data),
        10.5,
        "ui",
        grey,
        True,
    )
    unit = (width - 72) / 20
    for rid, row in enumerate(range(0, len(data), 20)):
        y = 98 + rid * 36.75
        if rid % 2 == 0:
            box(36, y, width - 72, 36.75, paperfill)
        specimen(
            36 + (unit - 26.5) / 2, y + 28, data[row : row + 20], 26.5, unit, "new", ink
        )
    pdf.showPage()
pdf.save()
