"""Check type size, baseline, reading order and font identity in a finished proof."""

import argparse
import json
from pathlib import Path

import pymupdf

public = Path(__file__).resolve().parents[1] / "public"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--large", action="store_true", help="Check the large A3 proof")
parser.add_argument("pdf", type=Path, nargs="?")
args = parser.parse_args()
default = "Hanbom-Proof-Large.pdf" if args.large else "Hanbom-Proof.pdf"
letters = (public / "characters.txt").read_text(encoding="utf-8")
assert len(letters) == 2350
font = "HanbomDisplay-Regular"
logo = "한봄고등학교"


def samples(page):
    """Only the Hanbom specimens, excluding captions in Pretendard."""
    return [
        span
        for block in page.get_text("dict", sort=True)["blocks"]
        if block["type"] == 0
        for line in block["lines"]
        for span in line["spans"]
        if span["font"].startswith(font)
    ]


def paired_rows(page, expected, size, divider):
    spans = samples(page)
    assert len(spans) == 2 * len(expected), (page.number, len(spans))
    bottom = 0
    for row, text in enumerate(expected):
        source, comparison = spans[row * 2 : row * 2 + 2]
        assert source["text"] == logo
        assert comparison["text"] == text, (page.number, row)
        assert source["font"] == comparison["font"] == font
        assert source["size"] == comparison["size"] == size
        assert source["origin"][1] == comparison["origin"][1]
        assert source["bbox"][2] < divider < comparison["bbox"][0]
        assert comparison["bbox"][2] < page.rect.width - 36
        assert bottom < source["bbox"][1]
        bottom = source["bbox"][3]
    assert bottom < page.rect.height - 36


def introduction(book):
    originals = samples(book[0])
    assert len(originals) == 12
    assert "".join(span["text"] for span in originals[::2]) == logo
    assert all(span["size"] == 38 for span in originals)
    assert all(len(span["text"]) == 7 for span in originals[1::2])
    comparisons = samples(book[1])
    assert len(comparisons) == 12
    # PyMuPDF may shorten a span's font name to 24 characters. Check the
    # complete subset names in the page resources before comparing spans.
    resources = {entry[3].split("+")[-1] for entry in book.get_page_fonts(1)}
    assert {font, font + "-0500"} <= resources
    examples = ["시씨사싸상쌍", "지찌자짜장짱", "쌔째써쩌쎄쩨", "쏘쪼쑤쭈쓰쯔", "갔했썼있봤짰"]
    measurements = json.loads((public / "guides.json").read_text(encoding="utf-8"))
    guides = [d["rect"] for d in book[1].get_drawings() if abs(d["width"] - 0.55) < 0.001]
    # Six single initials, eighteen double initials and six double finals.
    assert len(guides) == (6 + 18 * 2 + 6 * 2) * 3
    marks = iter(guides)
    for row, expected in enumerate(examples):
        before, after = comparisons[2 * row : 2 * row + 2]
        assert before["font"].startswith(font + "-05") and after["font"] == font
        assert before["size"] == after["size"] == 42
        assert before["text"] == after["text"] == expected
        assert before["origin"][1] == after["origin"][1]
        x, baseline = after["origin"]
        scale = after["size"] / 1000
        for col, char in enumerate(expected):
            # 썼 and 짰 have four pairs. Only the two bottom pairs belong to this row.
            for left, right, bottom, pen, *bar in measurements[char]:
                if row == 4 and bottom < 800:
                    continue
                base, first, last = next(marks), next(marks), next(marks)
                assert base.height == first.width == last.width == 0
                assert abs(first.x0 - x - col * 64 - left * scale) < 0.01
                assert abs(last.x0 - x - col * 64 - right * scale) < 0.01
                assert abs(base.y0 - baseline - (bottom - 880) * scale) < 0.01
                assert base.x0 < first.x0 < last.x0 < base.x1
                top = bar[0] if bar else bottom - pen
                for side in (first, last):
                    assert 162 < side.y0 < baseline + (top - 880) * scale < base.y0 < side.y1 < 452
    assert next(marks, None) is None
    off, on = comparisons[-2:]
    assert on["font"] == off["font"] == font
    assert on["text"] == off["text"] == "시장 쌍수 글씨 쓰기"
    assert on["size"] == off["size"] == 31
    assert on["origin"][1] == off["origin"][1]
    widths = [span["bbox"][2] - span["origin"][0] for span in (off, on)]
    assert abs(widths[0] - widths[1] - 31 * (24 + 68 + 16 + 72) / 1000) < 0.01
    assert "0.500" in book[1].get_text() and "0.600" in book[1].get_text()


with pymupdf.open(args.pdf or public / default) as book:
    if args.large:
        assert len(book) == 470 and len(book.get_toc()) == 47
        assert "한봄체 0.600" in book[0].get_text()
        for index, page in enumerate(book):
            start = index * 5
            data = letters[start : start + 5]
            paired_rows(page, data, 114, 828)
            metadata = page.get_text().splitlines()
            for row, ch in enumerate(data):
                assert f"{start + row + 1:04d}" in metadata
                assert f"U+{ord(ch):04X}" in metadata
        print("470 pages, 2,350 individual comparisons in order at 114 pt.")
    else:
        assert len(book) == 27
        introduction(book)
        for index, page in enumerate(book.pages(2)):
            data = letters[index * 94 : index * 94 + 94]
            paired_rows(page, [data[i : i + 10] for i in range(0, 94, 10)], 31, 318)
        print("27 pages, 250 paired rows, 2,350 characters in order at 31 pt.")
