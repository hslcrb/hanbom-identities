"""Compare 0.700 review notes, pen drawings and outlines with the 0.600 release.

Use --partial before the font is built. No files are written in either mode.
"""

import argparse
from collections import Counter
from io import BytesIO
from pathlib import Path
from subprocess import check_output

from fontTools.ttLib import TTFont

from check import BLOCKS, CHARS, LOGO, check
from check_forks import opening
from compile import truetype
from ink import read_row
from terminals import PUBLIC, branches, coordinates, inspect

ROOT = PUBLIC.parent
BASELINE = "905bbc36bd8e072fea46e9fa3f0b0630d07900fa"
FONT = "public/fonts/HanbomDisplay.ttf"
FINALS = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"
# Count paths at the end of existing drawings only, to distinguish changes in
# the final consonant from changes elsewhere in the same syllable.
CLUSTERS = {"ㄳ": 3, "ㄵ": 4, "ㄶ": 4, "ㄺ": 2, "ㄻ": 2, "ㄼ": 3,
            "ㄽ": 3, "ㄾ": 3, "ㄿ": 5, "ㅀ": 4, "ㅄ": 4}


def baseline(directory):
    def read(name):
        if directory:
            return (directory / name).read_bytes()
        return check_output(["git", "show", f"{BASELINE}:{name}"], cwd=ROOT)

    for name in ("public/characters.txt", "public/logos/hanbom-fulllogo.svg", "type/logotype.map"):
        assert read(name) == (ROOT / name).read_bytes(), name
    old = {}
    for group, _, _ in BLOCKS:
        for line in read(f"type/pen/{group}.pen").decode("utf-8").splitlines():
            ch, *paths = line.split()
            old[ch] = paths
    return old, read(FONT)


def records(folder, changed, partial):
    pages = sorted(folder.glob("[0-9]*.md"))
    count = 0
    for page, file in enumerate(pages, 1):
        assert file.name == f"{page:02}.md", ("missing or misnumbered page", page)
        before = count
        for line in file.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                continue
            fields = [s.strip() for s in line.strip("|").split("|")]
            if fields[0] in ("순번", "---:"):
                continue
            assert len(fields) == 4 and fields[3], (file, line)
            number, ch, action, _ = fields
            assert count < len(CHARS) and number == str(count + 1) and ch == CHARS[count], (
                file, "expected row", count + 1, "found", number, ch
            )
            expected = "원본" if ch in LOGO else "수정" if ch in changed else "유지"
            assert action == expected, (file, ch, action, "expected", expected)
            count += 1
        if partial and file == pages[-1]:
            assert 1 <= count - before <= 94, file
        else:
            assert count - before == 94, (file, count - before)
    assert count and (partial or count == len(CHARS)), ("reviewed", count, "of", len(CHARS))
    covered = CHARS[:count]
    missing = changed.difference(covered)
    assert not missing, ("changes without notes", sorted(missing))
    return covered


def geometry(glyph):
    return glyph.coordinates, glyph.flags, glyph.endPtsOfContours


def check_outlines(old, new, src, changed, partial):
    assert old["name"].getDebugName(5) == "Version 0.600"
    cmap = new.getBestCmap()
    assert cmap == old.getBestCmap()
    if partial:
        # Only substitute whole drawings in a temporary copy of the old TTF.
        for ch in changed:
            _, drawing = read_row(" ".join([ch, *src[ch]]))
            new["glyf"][cmap[ord(ch)]] = truetype(drawing)
    else:
        assert new["name"].getDebugName(5) == "Version 0.700"
    for ch in CHARS:
        name = cmap[ord(ch)]
        edited = geometry(old["glyf"][name]) != geometry(new["glyf"][name])
        assert edited == (ch in changed), (ch, "outline change disagrees with pen")

    # inspect checks symmetry, stem thickness and all four straight terminal
    # edges of each ㅆ and ㅉ. Check their actual inner vertices as well.
    guides = inspect(new)
    for ch, row in guides.items():
        glyph = new["glyf"][cmap[ord(ch)]]
        for (path, other, _), guide in zip(branches(ch, src[ch]), row, strict=True):
            if other is None:
                assert opening(glyph, guide) == coordinates(path)[8][1], (ch, "inner vertex")


def fork_values(paths):
    points = coordinates(paths[-2])
    return points[5][1] - points[4][1], points[8][1]


def report(covered, old, src, changed, rows):
    totals, edits = Counter(), Counter()
    for ch in covered:
        if ch in LOGO:
            continue
        first, rest = divmod(ord(ch) - 0xAC00, 588)
        final = FINALS[rest % 28]
        if final in ("ㅁ", "ㄻ", "ㅂ", "ㄼ"):
            # Both ㅁ and ㅂ enclose a counter. Only ㅁ has a closed outer path.
            assert src[ch][-1].endswith("Z") == (final in "ㅁㄻ"), (ch, final, "check top edge")
        parts = []
        if first == 10:
            parts.append(("초성 ㅆ", slice(2)))
        if first == 13:
            parts.append(("초성 ㅉ", slice(4)))
        if final in "ㄲㅆ":
            parts.append(("받침 " + final, slice(-2, None)))
        if final in CLUSTERS:
            parts.append(("겹받침", slice(-CLUSTERS[final], None)))
        for label, section in parts:
            totals[label] += 1
            a, b = old[ch][section], src[ch][section]
            if a == b:
                continue
            edits[label] += 1
            if rows:
                if label.endswith(("ㅆ", "ㅉ")):
                    w0, y0 = fork_values(a)
                    w1, y1 = fork_values(b)
                    print(ch, label, f"굵기 {w0}→{w1} · 갈림 {y0}→{y1}")
                else:
                    print(ch, label + (" " + final if label == "겹받침" else ""))
    original = len(set(covered).intersection(LOGO))
    print(f"기록 {len(covered)}/{len(CHARS)} · 원본 {original} · 수정 {len(changed)}"
          f" · 유지 {len(covered) - len(changed) - original}")
    print("해당 부분 수정 / 기록한 글자 수")
    for label, total in totals.items():
        print(label, f"{edits[label]}/{total}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true", help="check a consecutive prefix before release")
    parser.add_argument("--old-root", type=Path, help="0.600 source tree for checkouts without history")
    parser.add_argument("--rows", action="store_true", help="show edits in repeated or clustered consonants")
    args = parser.parse_args()
    old, previous = baseline(args.old_root)
    source = check()
    assert list(source) == list(old)
    changed = {ch for ch in source if source[ch] != old[ch]}
    covered = records(ROOT / "docs/review-0700", changed, args.partial)
    target = BytesIO(previous) if args.partial else ROOT / FONT
    with TTFont(BytesIO(previous)) as before, TTFont(target) as after:
        check_outlines(before, after, source, changed, args.partial)
    report(covered, old, source, changed, args.rows)


if __name__ == "__main__":
    main()
