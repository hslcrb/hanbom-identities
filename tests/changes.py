"""Verify the reading order, 96pt specimens and measurements in the 52-page comparison."""
from pathlib import Path
from subprocess import check_output
import sys

import pymupdf

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "type"))
from check_forks import BASELINE
from check import CHARS, LOGO, check

old = {}
for path in sorted((root / "type/pen").glob("*.pen")):
    lines = check_output(["git", "show", f"{BASELINE}:type/pen/{path.name}"], cwd=root, text=True)
    old.update((ch, paths) for ch, *paths in map(str.split, lines.splitlines()))
changed = [ch for ch, paths in check().items() if paths != old[ch]]
assert len(changed) == 312
with pymupdf.open(root / "public/Hanbom-Changes.pdf") as pdf:
    assert len(pdf) == len(pdf.get_toc()) == 52
    for i, page in enumerate(pdf):
        labels = page.get_text()
        spans = [s for b in page.get_text("dict", sort=True)["blocks"]
                 for line in b["lines"] for s in line["spans"] if s["size"] == 96]
        assert len(spans) == 18, (i, len(spans))
        for row in range(6):
            logo, before, after = spans[row * 3:row * 3 + 3]
            assert logo["text"] == LOGO
            assert before["text"] == after["text"] == (ch := changed[6 * i + row])
            assert f"{CHARS.index(ch) + 1:04d}" in labels and f"U+{ord(ch):04X}" in labels
            assert logo["font"] == after["font"] == "HanbomDisplay-Regular"
            assert before["font"].startswith(after["font"] + "-05")
            assert len({a["origin"][1] for a in (logo, before, after)}) == 1
            assert logo["bbox"][2] < before["bbox"][0] < before["bbox"][2] < after["bbox"][0]
            assert after["bbox"][2] < 990
            if ch == "씨":
                assert "737" in labels and "574" in labels
print("52 pages · all 312 revised rows match the changed pen files, in order at 96 pt.")
