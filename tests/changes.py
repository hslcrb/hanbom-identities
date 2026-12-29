"""Check every 96 pt comparison against the previous and current TTFs."""

import argparse
from io import BytesIO
from pathlib import Path
from subprocess import check_output

import pymupdf
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
public = root / "public"
baseline = "905bbc36bd8e072fea46e9fa3f0b0630d07900fa"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--old-font", type=Path, help="0.600 TTF for checkouts without history")
parser.add_argument("pdf", nargs="?", type=Path, default=public / "Hanbom-Changes.pdf")
args = parser.parse_args()
old_font = args.old_font or BytesIO(check_output(
    ["git", "show", f"{baseline}:public/fonts/HanbomDisplay.ttf"], cwd=root
))
letters = (public / "characters.txt").read_text(encoding="utf-8")
logo = "한봄고등학교"
family = "HanbomDisplay-Regular"
assert len(letters) == len(set(letters)) == 2350


def signature(g):
    return tuple(g.coordinates), bytes(g.flags), tuple(g.endPtsOfContours)


def drawings(path, version):
    with TTFont(path) as face:
        assert face["name"].getDebugName(5) == f"Version {version}"
        cmap = face.getBestCmap()
        return {ch: signature(face["glyf"][cmap[ord(ch)]]) for ch in letters}


def size(shape):
    x, y = zip(*shape[0])
    return max(x) - min(x), max(y) - min(y)


def embedded_drawings(book):
    """A correctly labelled font can still have the wrong glyphs inside."""
    outlines = {family: set(), family + "-0600": set()}
    for xref, _, _, name, *_ in book.get_page_fonts(0):
        name = name.split("+")[-1]
        if name not in outlines:
            continue
        with TTFont(BytesIO(book.extract_font(xref)[-1])) as face:
            for glyph in face.getGlyphOrder()[1:]:
                g = face["glyf"][glyph]
                if g.numberOfContours:
                    outlines[name].add(signature(g))
    return outlines


old = drawings(old_font, "0.600")
new = drawings(public / "fonts/HanbomDisplay.ttf", "0.700")
changed = [ch for ch in letters if old[ch] != new[ch]]
assert not set(changed) & set(logo)
count = len(changed)
pages = max(1, (count + 5) // 6)
with pymupdf.open(args.pdf) as pdf:
    contents = pdf.get_toc()
    assert len(pdf) == len(contents) == pages
    assert f"바뀐 {count:,}자" in pdf.metadata["title"]
    if changed:
        embedded = embedded_drawings(pdf)
        assert embedded[family + "-0600"] == {old[ch] for ch in changed}
        assert embedded[family] == {new[ch] for ch in changed + list(logo)}
    for i, page in enumerate(pdf):
        group = changed[i * 6 : i * 6 + 6]
        labels = page.get_text()
        assert "이전판  0.600" in labels and "교정판  0.700" in labels
        assert f"바뀐 {count:,}자" in labels and f"{i + 1}    /    {pages}" in labels
        depth, bookmark, target = contents[i]
        assert (depth, target) == (1, i + 1)
        if group:
            assert bookmark.startswith(f"{6*i+1:04d}") and bookmark.endswith(group[-1])
            if len(group) > 1:
                assert f"{6*i+len(group):04d}" in bookmark and group[0] in bookmark
        else:
            assert "바뀐 글자 없음" in bookmark
        spans = [s for b in page.get_text("dict", sort=True)["blocks"] if b["type"] == 0
                 for line in b["lines"] for s in line["spans"] if s["size"] == 96]
        assert len(spans) == 3 * len(group), (i, len(spans))
        for row, ch in enumerate(group):
            original, before, after = spans[row * 3:row * 3 + 3]
            assert original["text"] == logo
            assert before["text"] == after["text"] == ch
            assert original["font"] == after["font"] == family
            assert before["font"].startswith(family + "-06")
            assert len({a["origin"][1] for a in (original, before, after)}) == 1
            assert original["bbox"][2] < before["bbox"][0] < before["bbox"][2] < after["bbox"][0]
            assert after["bbox"][2] < 990
            top = 95 + row * 111
            assert top < after["bbox"][1] < after["bbox"][3] < top + 111
            label = page.get_text(clip=pymupdf.Rect(980, top, page.rect.width - 42, top + 111))
            assert f"{letters.index(ch) + 1:04d}" in label and f"U+{ord(ch):04X}" in label
            assert "폭" in label and "높이" in label
            for a, b in zip(size(old[ch]), size(new[ch])):
                assert f"{a}   →   {b}" in label, (ch, label)
print(f"{pages} pages · {count} changed glyphs and their measurements verified at 96 pt.")
