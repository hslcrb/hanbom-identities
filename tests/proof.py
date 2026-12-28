"""Inspect the finished proof, including the type size and baseline of every row."""

from pathlib import Path

import pymupdf

public = Path(__file__).resolve().parents[1] / "public"
letters = (public / "characters.txt").read_text(encoding="utf-8")
assert len(letters) == 2350
with pymupdf.open(public / "Hanbom-Proof.pdf") as book:
    assert len(book) == 27
    for index, page in enumerate(book.pages(2)):
        spans = [
            s
            for b in page.get_text("dict", sort=True)["blocks"]
            if b["type"] == 0
            for line in b["lines"]
            for s in line["spans"]
            if 90 < s["bbox"][1] < 535
        ]
        assert len(spans) == 20, page.number
        sample = letters[index * 94 : index * 94 + 94]
        for row in range(10):
            source, comparison = spans[row * 2 : row * 2 + 2]
            assert source["text"] == "한봄고등학교"
            assert comparison["text"] == sample[row * 10 : row * 10 + 10]
            assert source["font"] == comparison["font"] == "HanbomDisplay-Regular"
            assert source["size"] == comparison["size"] == 31
            assert source["origin"][1] == comparison["origin"][1]
            assert source["bbox"][2] < 318 < comparison["bbox"][0]
            assert comparison["bbox"][2] < page.rect.width - 36
print("27 pages, 250 paired rows, 2,350 characters in order at 31 pt.")
