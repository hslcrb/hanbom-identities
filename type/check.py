"""Read-only checks for the hand-positioned syllables. Uses only the standard library."""

import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
SOURCES = (("a.glyphs", 785), ("b.glyphs", 785), ("c.glyphs", 780))

# Compatibility jamo in the order of modern conjoining jamo in Unicode.
INITIALS = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
VOWELS = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
FINALS = "ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"
SPLIT = {"ㅘ": "ㅗㅏ", "ㅙ": "ㅗㅐ", "ㅚ": "ㅗㅣ", "ㅝ": "ㅜㅓ",
         "ㅞ": "ㅜㅔ", "ㅟ": "ㅜㅣ", "ㅢ": "ㅡㅣ"}
ROW = re.compile(r"[가-힣](?: [ㄱ-ㅣ][0-9]{8}){2,4}")


class Box(NamedTuple):
    left: int
    top: int
    right: int
    bottom: int


def check_placement(parts, boxes):
    """Check proportions and reading order. Boxes can overlap in empty corners."""
    for part, box in zip(parts, boxes):
        if box.right - box.left < 10 or box.bottom - box.top < 10:
            yield f"{part}의 가로나 세로가 10칸 미만이거나 좌표가 뒤집혔습니다"

    if (min(b.left for b in boxes) > 15 or max(b.right for b in boxes) < 85
            or min(b.top for b in boxes) > 20 or max(b.bottom for b in boxes) < 85):
        yield "음절 외곽의 여백이 지나치게 큽니다"

    for i, part in enumerate(parts[1:], 1):
        box = boxes[i]
        above = boxes[:i]
        if part in "ㅏㅐㅑㅒㅓㅔㅕㅖㅣ":
            # ㄴ and ㄷ allow the short left-facing bar to enter the opening.
            gap = box.left - max(b.right for b in above)
            inset = 4 if parts[0] in "ㄴㄷ" and part in "ㅓㅔ" else 0
            if not -inset <= gap <= 25 or box.top > 20 or box.bottom - box.top < 40:
                yield f"세로 모음 {part}의 위치나 높이를 확인하세요"
        elif part in "ㅗㅛㅜㅠㅡ":
            gap = box.top - boxes[0].bottom
            # ㅗ can extend inside the opening under ㄱ, ㅋ and the sloping strokes.
            inset = 0
            if part in "ㅗㅛ" and parts[0] in "ㄱㅋ":
                inset = 32
            elif part == "ㅗ" and parts[0] in "ㅅㅈㅊ":
                inset = 6
            if (not -inset <= gap <= 18 or box.bottom <= boxes[0].bottom
                    or box.right - box.left < 35):
                yield f"가로 모음 {part}의 위치나 너비를 확인하세요"
        else:
            # A short ㄴ may start to the left of a descending ㅜ or ㅠ.
            gap = box.top - max(b.bottom for b in above)
            inset = 4 if part == "ㄴ" and parts[1] in "ㅜㅠ" else 0
            if (not -inset <= gap <= 12 or not 20 <= box.bottom - box.top <= 45
                    or not 75 <= box.left + box.right <= 125):
                yield f"받침 {part}의 위치나 높이를 확인하세요"


def check_row(line, index):
    if not ROW.fullmatch(line):
        yield "한 음절과 2~4개 자모가 필요합니다. 자모마다 좌표 8자리, 사이에 공백 한 칸을 씁니다"
        return
    char, *entries = line.split(" ")
    # KS X 1001 Hangul occupies 25 rows of 94 cells, B0A1 to C8FE in EUC-KR.
    row, col = divmod(index, 94)
    if char.encode("euc_kr") != bytes((0xB0 + row, 0xA1 + col)):
        yield f"{char}의 KS X 1001 순서가 다릅니다 (예정 위치 {0xB0 + row:02X}{0xA1 + col:02X})"

    syllable = unicodedata.normalize("NFD", char)
    first = INITIALS[ord(syllable[0]) - 0x1100]
    middle = VOWELS[ord(syllable[1]) - 0x1161]
    last = FINALS[ord(syllable[2]) - 0x11A8] if len(syllable) == 3 else ""
    parts = "".join(entry[0] for entry in entries)
    if parts != first + SPLIT.get(middle, middle) + last:
        yield f"{char}의 자모가 일치하지 않습니다 ({parts})"
        return
    boxes = [Box(*map(int, re.findall(r"[0-9]{2}", entry))) for entry in entries]
    for issue in check_placement(parts, boxes):
        yield f"{char} · {issue}"


def main():
    counts = Counter()
    seen = set()
    errors = []
    start = 0
    for filename, size in SOURCES:
        try:
            lines = (ROOT / filename).read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            errors.append(f"{filename} · {exc}")
            start += size
            continue
        if len(lines) != size:
            errors.append(f"{filename} · {size}행이 필요합니다. 현재 {len(lines)}행입니다")
        for number, line in enumerate(lines[:size], 1):
            location = f"{filename}:{number}"
            for issue in check_row(line, start + number - 1):
                errors.append(f"{location} · {issue}")
            if line:
                if line[0] in seen:
                    errors.append(f"{location} · {line[0]} 중복")
                seen.add(line[0])
                counts[line.count(" ")] += 1
        start += size

    if errors:
        for error in errors[:30]:
            print(error, file=sys.stderr)
        print(f"검사 실패 · 오류 {len(errors)}건", file=sys.stderr)
        return 1
    print(f"검사 통과 · KS X 1001 한글 {len(seen):,}자 · 순서, 자모, 좌표, 배치")
    print(" · ".join(f"자모 {n}개인 글자 {counts[n]:,}자" for n in (2, 3, 4)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
