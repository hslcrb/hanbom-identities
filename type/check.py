"""Read-only source checks for all KS X 1001 syllables. No font dependencies."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHARS = (ROOT.parent / "public/characters.txt").read_text(encoding="utf-8")
LOGO = "한봄고등학교"
BLOCKS = (("a", 0, 564), ("b", 564, 1128), ("d", 1128, 1692), ("c", 1692, 2350))
PATH = re.compile(
    r"F[0-9]{6}(?:[0-9]{6}|Q[0-9]{12}|C[0-9]{18})+Z|"
    r"(?:(?:[1-9]|1[0-8])(?:\.[05])?:)?(?:O[0-9]{6}|[0-9]{4}(?:[0-9]{4}|Q[0-9]{8}|C[0-9]{12})+Z?)"
)


def check():
    assert len(CHARS) == len(set(CHARS)) == 2350
    for i, char in enumerate(CHARS):
        row, col = divmod(i, 94)
        assert char.encode("euc-kr") == bytes([0xB0 + row, 0xA1 + col]), char
    originals = [
        row.split()[0]
        for row in (ROOT / "logotype.map").read_text(encoding="utf-8").splitlines()
        if row and not row.startswith("#")
    ]
    assert "".join(originals) == LOGO
    source = {}
    for name, first, last in BLOCKS:
        file = ROOT / "pen" / (name + ".pen")
        letters = []
        for i, row in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            char, *paths = row.split(" ")
            assert len(char) == 1 and paths and char not in source, (file, i, char)
            for path in paths:
                assert PATH.fullmatch(path), (file, i, char, path)
            source[char] = paths
            letters.append(char)
        assert letters == [c for c in CHARS[first:last] if c not in LOGO], file
    assert len(source) == 2344 and not (set(source) & set(LOGO))
    return source


if __name__ == "__main__":
    strokes = check()
    print(
        f"KS X 1001 · 교명 6자 + 펜 원고 {len(strokes):,}자 · {sum(map(len, strokes.values())):,}개 경로"
    )
