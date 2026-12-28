"""Typeset the 0.200 vs 0.300 comparison and the final Hangul repertoire.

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
    "--old-font", type=Path, help="Path to the 0.200 TTF if git history is unavailable"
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
            "824578505d95f0cce10d1fb875c92b29c555926c:public/fonts/HanbomDisplay.ttf",
        ],
        cwd=root,
    )
)
current = (fonts / "HanbomDisplay.ttf").read_bytes()

for name, data, version in [("new", current, "0.300"), ("old", previous, "0.200")]:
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
pdf.setSubject("한봄체 0.200과 0.300의 자모 교정 및 전체 글자 비교")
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
        "한봄고등학교 아이덴티티     ·     한봄체 0.300     /     KS X 1001",
        9.5,
        "ui",
        grey,
    )
    write(width - 36, 573, "%02d   /   27" % num, 9.5, "heading", ruby, True)


def specimen(x, y, chars, sz, gap, ft, co):
    for k, c in enumerate(chars):
        write(x + k * gap, y, c, sz, ft, co)


logo = "한봄고등학교"
setup(1, "한봄체   /   원본과 나란히")
write(36, 95, "한봄체 교정표", 32, "heading")
write(
    36,
    124,
    "왼쪽은 로고에서 가져온 글자입니다. 오른쪽은 획의 굵기와 모양을 비교할 수 있도록 골랐습니다.",
    12,
    "ui",
    grey,
)
write(36, 168, "원본", 12, "heading", ruby)
write(126, 168, "새로 그린 글자", 12, "heading")
write(535, 168, "살펴볼 곳", 12, "heading")
for i, (reference, letters, label) in enumerate(
    [
        ("한", "하함핫할항핸헌", "ㅎ의 원과 가로획이 만나는 곳"),
        ("봄", "보복봅봉봇본볼", "ㅂ과 ㅗ를 잇는 기둥, 아래쪽 모서리"),
        ("고", "곡곤골공곰곱곳", "ㄱ의 어깨와 안쪽으로 올라간 ㅗ"),
        ("등", "드득든들듬듭듯", "ㄷ의 왼쪽 모서리와 ㅡ의 두께"),
        ("학", "각강악약작착탁", "ㅏ의 윗부분과 받침 ㄱ의 끝"),
        ("교", "굔굘굡굣규요효", "ㅛ의 두 세로획과 양옆의 여백"),
    ]
):
    y = 181 + i * 60
    line(36, width - 36, y)
    write(38, y + 44, reference, 38, "new", ruby)
    specimen(125, y + 44, letters, 38, 54, "new", ink)
    write(535, y + 34, label, 12, "ui", grey)
pdf.showPage()
setup(2, "한봄체   /   두 버전 비교")
write(36, 93, "같은 크기로 살펴보기", 28, "heading")
write(
    36,
    119,
    "0.300은 원본 여섯 글자를 그대로 두고 나머지 2,344자는 한 글자씩 다시 그렸습니다.",
    12,
    "ui",
    grey,
)
write(36, 158, "이전판  0.200", 11, "heading", grey)
write(427, 158, "교정판  0.300", 11, "heading", ruby)
for i, letters in enumerate(
    [
        "가나라마사자차하",
        "각간감갑같받밝닭",
        "앙옹항홍앓옳흖흥",
        "곡논룰몸붑솟숫응",
        "쌔쎄쩌쪄쇄쇌쉔웬",
    ]
):
    y = 170 + 53 * i
    line(36, width - 36, y)
    specimen(36, y + 38, letters, 32, 47, "old", grey)
    specimen(427, y + 38, letters, 32, 47, "new", ruby)
line(36, width - 36, 438)
write(36, 483, "한봄의 하늘 아래 함께 걷는 우리", 32, "new", ink)
write(
    36,
    525,
    "3쪽부터는 매 줄 왼쪽에 원본 여섯 글자를 놓고 오른쪽에 한글 2,350자를 차례로 실었습니다.",
    11.8,
    "ui",
    grey,
)
pdf.showPage()
text = (root / "public/characters.txt").read_text(encoding="utf-8")
assert len(text) == 2350
for idx, start in enumerate(range(0, len(text), 94)):
    data = text[start : start + 94]
    setup(3 + idx, "글자표   /   %04d — %04d" % (start + 1, start + 94))
    write(36, 76, "원본 교명", 12, "heading", ruby)
    write(340, 76, data[0] + "  —  " + data[-1], 15, "heading")
    write(width - 36, 76, "한 줄 10자    /    이 장 94자", 10.5, "ui", grey, True)
    for row in range(10):
        y = 90 + row * 45
        if row % 2 == 0:
            box(36, y, width - 72, 45, paperfill)
        specimen(43, y + 34, logo, 31, 46.7, "new", ruby)
        specimen(340, y + 34, data[row * 10 : row * 10 + 10], 31, 47.1, "new", ink)
    pdf.setStrokeColor(HexColor(hair))
    pdf.line(318, height - 90, 318, height - 540)
    pdf.showPage()
pdf.save()
