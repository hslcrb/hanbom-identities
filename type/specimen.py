"""Typeset the 0.300 vs 0.400 comparison or a large, one-syllable-per-row proof.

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
from reportlab.lib.pagesizes import landscape, A3, A4

root = Path(__file__).resolve().parents[1]
fonts = root / "public/fonts"
logo = "한봄고등학교"
text = (root / "public/characters.txt").read_text(encoding="utf-8")
assert len(text) == 2350
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--old-font", type=Path, help="Path to the 0.300 TTF if git history is unavailable"
)
parser.add_argument(
    "--large", action="store_true", help="A3 pages with five comparisons at 114 pt"
)
parser.add_argument("--out", type=Path)
opt = parser.parse_args()
if opt.out is None:
    target = "Hanbom-Proof-Large.pdf" if opt.large else "Hanbom-Proof.pdf"
    opt.out = root / ".work" / target


def register(name, data, version):
    with OpenFont(BytesIO(data)) as font:
        assert font["name"].getDebugName(5) == "Version " + version
    face = TTFont(name, BytesIO(data))
    # ReportLab otherwise reuses a registered dynamic font with the same
    # PostScript name, even if the second TTF contains different outlines.
    if name == "old":
        face.face.name += b"-0300"
    pdfmetrics.registerFont(face)


register("new", (fonts / "HanbomDisplay.ttf").read_bytes(), "0.400")
if not opt.large:
    previous = (
        opt.old_font.read_bytes()
        if opt.old_font
        else check_output(
            [
                "git",
                "show",
                "fe8a778d85cd97d054e2844e5299f86b45b0c218:public/fonts/HanbomDisplay.ttf",
            ],
            cwd=root,
        )
    )
    register("old", previous, "0.300")

for name, weight in [("ui", 460), ("heading", 710)]:
    with OpenFont(fonts / "PretendardVariable.woff2", recalcTimestamp=False) as font:
        font.flavor = None
        instantiateVariableFont(font, {"wght": weight}, inplace=True)
        buf = BytesIO()
        font.save(buf)
        buf.seek(0)
        face = TTFont(name, buf)
        face.face.name += f"-{weight}".encode("ascii")
        pdfmetrics.registerFont(face)

opt.out.parent.mkdir(parents=True, exist_ok=True)
paper = landscape(A3 if opt.large else A4)
width, height = paper
ink = "#231f24"
grey = "#676166"
ruby = "#a62052"
hair = "#dedbdd"
paperfill = "#f9f6f7"
pdf = Canvas(str(opt.out), pagesize=paper, pageCompression=1, invariant=1)
pdf.setTitle("한봄체 확대 교정표 · 한글 2,350자" if opt.large else "한봄체 교정표 · 한글 2,350자")
pdf.setAuthor("Hanbom Identities")
pdf.setSubject(
    "교명 원본과 한봄체 0.400 한글 2,350자의 일대일 대조"
    if opt.large
    else "한봄체 0.300과 0.400의 획 굵기와 비율 비교"
)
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
        "한봄고등학교 아이덴티티     ·     한봄체 0.400     /     KS X 1001",
        9.5,
        "ui",
        grey,
    )
    write(width - 36, 573, "%02d   /   27" % num, 9.5, "heading", ruby, True)


def specimen(x, y, chars, sz, gap, ft, co):
    for k, c in enumerate(chars):
        write(x + k * gap, y, c, sz, ft, co)


def large_proof():
    rows = 5
    size = 114
    total = len(text) // rows
    for start in range(0, len(text), rows):
        index = start // rows + 1
        data = text[start : start + rows]
        if start % 50 == 0:
            anchor = f"range-{start}"
            pdf.bookmarkPage(anchor)
            pdf.addOutlineEntry(
                f"{start + 1:04d} – {start + 50:04d}    {data[0]} – {text[start + 49]}",
                anchor,
            )
        write(44, 39, "한봄체   /   확대 교정표", 16, "heading", ruby)
        write(
            width - 44, 39,
            f"{start + 1:04d} – {start + len(data):04d}     /     2,350자",
            14, "ui", grey, True,
        )
        write(60, 77, "원본 교명", 14, "heading", ruby)
        write(852, 77, "비교 글자", 14, "heading")
        write(1000, 77, "순번 · 유니코드", 14, "ui", grey)
        for row, ch in enumerate(data):
            top = 92 + row * 136
            line(44, width - 44, top)
            specimen(60, top + 110, logo, size, 126, "new", ruby)
            write(852, top + 110, ch, size, "new")
            write(1000, top + 63, f"{start + row + 1:04d}", 19, "heading")
            write(1000, top + 89, f"U+{ord(ch):04X}", 14, "ui", grey)
        line(44, width - 44, 772)
        pdf.line(828, height - 92, 828, height - 772)
        write(44, 809, "한봄체 0.400     /     KS X 1001     /     114 pt", 12, "ui", grey)
        write(width - 44, 809, f"{index:03d}   /   {total}", 12, "heading", ruby, True)
        pdf.showPage()


if opt.large:
    large_proof()
    pdf.save()
    raise SystemExit(0)

setup(1, "한봄체   /   원본과 나란히")
write(36, 95, "한봄체 교정표", 32, "heading")
write(
    36,
    124,
    "원본 교명 여섯 글자 옆에 같은 크기로 견본을 놓았습니다. 획의 굵기와 글자 안의 여백을 비교해 보세요.",
    12,
    "ui",
    grey,
)
write(36, 168, "원본", 12, "heading", ruby)
write(126, 168, "비교 글자", 12, "heading")
write(535, 168, "살펴볼 곳", 12, "heading")
for i, (reference, letters, label) in enumerate(
    [
        ("한", "하해햇핸함항헌", "ㅎ의 원과 가로획이 만나는 곳"),
        ("봄", "보복봅봉본볼몸", "ㅂ과 ㅗ를 잇는 기둥과 받침의 높이"),
        ("고", "가각곡곤공구긴", "ㄱ의 오른쪽 모서리와 세로획의 길이"),
        ("등", "다당드득든둥듬", "ㄷ의 왼쪽 모서리와 가로획 사이의 틈"),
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
write(36, 93, "획의 굵기와 글자의 비율", 28, "heading")
write(
    36,
    119,
    "원본 교명을 기준으로 글자마다 획의 굵기와 길이, 받침이 차지하는 높이를 다시 살폈습니다.",
    12,
    "ui",
    grey,
)
write(36, 158, "이전판  0.300", 11, "heading", grey)
write(427, 158, "교정판  0.400", 11, "heading", ruby)
for i, letters in enumerate(
    [
        "복본보공곰몽묶밖",
        "둥뚫딸땀띠라롤뇰",
        "앙응승증층킁흥잉",
        "하함항핫헨혠힘힝",
        "찮앵없섞셕쫘팎툴",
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
