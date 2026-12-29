"""Read complete, absolute pen paths. No Hangul decomposition or component table."""

from pathlib import Path
import re
import pathops

PAPER = Path(__file__).parent / "pen"


def filled(spec):
    """Read a closed outline in absolute 1/1000 em coordinates without stroking it."""
    if not re.fullmatch(r"F[0-9]{6}(?:[0-9]{6}|Q[0-9]{12}|C[0-9]{18})+Z", spec):
        raise ValueError("outline syntax " + spec)
    p = pathops.Path()
    p.moveTo(int(spec[1:4]) / 10, int(spec[4:7]) / 10)
    for part in re.findall(r"Q[0-9]{12}|C[0-9]{18}|[0-9]{6}", spec[7:-1]):
        cmd = {"Q": p.quadTo, "C": p.cubicTo}.get(part[0], p.lineTo)
        cmd(*(int(n) / 10 for n in re.findall(r"[0-9]{3}", part)))
    p.close()
    # Give filled paths the same winding as the outside of expanded pen strokes.
    if p.clockwise:
        p.reverse()
    return p


def outline(spec):
    if spec.startswith("F"):
        return filled(spec)
    token, colon, path = spec.partition(":")
    width = float(token) if colon else 12
    if not colon:
        path = token
    if not 3 <= width <= 18:
        raise ValueError("bad pen width " + spec)
    p = pathops.Path()
    if re.fullmatch(r"O[0-9]{6}", path):
        x, y, d = (int(path[i : i + 2]) for i in (1, 3, 5))
        if d <= 2 * width:
            raise ValueError("closed counter " + spec)
        r = (d - width) / 2
        a = r * 0.55228474983
        p.moveTo(x, y - r)
        p.cubicTo(x + a, y - r, x + r, y - a, x + r, y)
        p.cubicTo(x + r, y + a, x + a, y + r, x, y + r)
        p.cubicTo(x - a, y + r, x - r, y + a, x - r, y)
        p.cubicTo(x - r, y - a, x - a, y - r, x, y - r)
        p.close()
    else:
        if not re.fullmatch(r"[0-9]{4}(?:[0-9]{4}|Q[0-9]{8}|C[0-9]{12})+Z?", path):
            raise ValueError("pen syntax " + spec)
        p.moveTo(int(path[:2]), int(path[2:4]))
        for step in re.findall(r"Q[0-9]{8}|C[0-9]{12}|[0-9]{4}|Z", path[4:]):
            cmd = {"Q": p.quadTo, "C": p.cubicTo, "Z": p.close}.get(step[0], p.lineTo)
            cmd(*map(int, re.findall("[0-9]{2}", step)))
    # Skia can flatten a small counter to four quadratics at 100 units/em.
    # Expand the same pen at a higher resolution before returning its outline.
    scale = 4 if path.startswith("O") else 1
    if scale != 1:
        p = p.transform(scaleX=scale, scaleY=scale)
    p.stroke(width * scale, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 2)
    p.convertConicsToQuads(0.025)
    if scale != 1:
        return p.transform(scaleX=1 / scale, scaleY=1 / scale)
    return p


def read_row(line):
    ch, *strokes = line.split()
    if len(ch) != 1 or not strokes:
        raise ValueError("missing character or paths")
    drawing = pathops.Path()
    for stroke in strokes:
        drawing.addPath(outline(stroke))
    final = pathops.simplify(drawing, clockwise=False)
    if not final.verbs:
        raise ValueError("empty letter")
    return ch, final


def load(files):
    drawings = {}
    errors = []
    for file in files:
        for index, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith("#"):
                continue
            try:
                char, path = read_row(line)
                if char in drawings:
                    raise ValueError("duplicate letter")
                x, y, X, Y = path.bounds
                if x < -0.04 or y < -0.04 or X > 100.04 or Y > 100.04:
                    raise ValueError("bounds " + str(path.bounds))
                drawings[char] = path
            except Exception as error:
                errors.append(f"{file.name}:{index} {line} → {error}")
    if errors:
        raise ValueError("\n" + "\n".join(errors))
    return drawings


if __name__ == "__main__":
    import sys

    files = [PAPER / f for f in sys.argv[1:]] or sorted(PAPER.glob("*.pen"))
    print(len(load(files)), "letters")
