"""Measure the golden proportions of Beonux Display in the finished font files."""
import string
from itertools import combinations, product
from math import dist, radians, tan
from pathlib import Path

from display_outlines import (
    contours,
    corners,
    gap,
    handles,
    is_circle,
    lean_of,
    read_quadratics,
    shape,
    turn_of,
    unit_corner,
    upright,
)
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

SOURCE = Path(__file__).resolve().parents[1] / "fonts/beonux-sans"
DRAWN = {"X": "X", "x": "x"}
# The three drawn weights, and the power of phi that divides the stroke of their x.
WEIGHTS = {400: 3, 100: 3, 900: 5}
# Letters whose curves turn from level to upright in one go.
# A corner point is on the grid, and the source is not.
LIMIT = .8
ROUND = [c for c in string.ascii_letters if c not in "xX"]


def outline(font, name, weight):
    """The segments of a glyph in one weight."""
    axes = {axis.axisTag for axis in font["fvar"].axes}
    pen = DecomposingRecordingPen(font.getGlyphSet(location={"wght": weight, **({"opsz": 32} if "opsz" in axes else {})}))
    pen.glyphSet[name].draw(pen)
    points, flags, ends = [], [], []
    for operation, args in pen.value:
        if operation in ("moveTo", "lineTo"):
            points.append(args[0])
            flags.append(1)
        elif operation == "qCurveTo":
            points += args
            flags += [0] * (len(args) - 1) + [1]
        elif operation == "closePath":
            if len(points) > 1 and points[-1] == points[ends[-1] + 1 if ends else 0]:
                points.pop()
                flags.pop()
            ends.append(len(points) - 1)
    return contours(points, flags, ends)


def stroke_of(arms):
    """The width of the foot of the arm that stands on the line."""
    low = min(p[1] for arm in arms for p in arm)
    standing = max(arms, key=lambda arm: (sum(p[1] == low for p in arm), -arm[0][0]))
    foot = sorted(p[0] for p in standing if p[1] == low)
    return foot[1] - foot[0]


def openings(font):
    """Yield the power of phi, the stroke and the opening of X and x in each drawn weight, in thousandths of a unit."""
    for name, (weight, power) in product(DRAWN, WEIGHTS.items()):
        arms = [[part[0] for part in ring] for ring in outline(font, name, weight)]
        if len(arms) != 4 or {len(arm) for arm in arms} != {4}:
            raise ValueError(f"{name} has not four arms of four points")
        space = min(gap(a, b) for a, b in combinations(arms, 2))
        yield power, round(1000 * stroke_of(arms)), round(1000 * space)


def rounded_corners(font, source, char):
    """Yield, for every corner that was redrawn: its sides, what the source left free, and the area left free now."""
    names = font.getBestCmap()
    before = [outline(source, names[ord(char)], weight) for weight in WEIGHTS]
    after = [outline(font, names[ord(char)], weight) for weight in WEIGHTS]
    slant = lean_of(before[0], tan(radians(-font["post"].italicAngle)))
    for number, ring in enumerate(zip(*before)):
        if is_circle(ring[0]):
            continue
        ring, runs = corners(ring, slant)
        for first, last, leans in runs:
            for old, new, lean in zip(ring, after, leans) if leans else ():
                yield corner_facts(old[first:last], new[number], lean)


def corner_facts(old, ring, slant):
    """Compare one corner of the source with the same corner of the finished font."""
    turn = turn_of(old, slant)
    one, two = handles(old, old[0][0], turn, old[-1][-1], slant)
    begin = min(range(len(ring)), key=lambda i: dist(ring[i][0], old[0][0]))
    parts = ring[begin:] + ring[:begin]
    end = min(range(len(parts)), key=lambda i: dist(parts[i][-1], old[-1][-1]))
    parts = parts[:end + 1]
    if max(dist(parts[0][0], old[0][0]), dist(parts[-1][-1], old[-1][-1])) > LIMIT:
        raise ValueError(f"A corner has moved from {old[0][0]} to {parts[0][0]}")
    (sx, sy), (ex, ey) = upright(parts[0][0], slant), upright(parts[-1][-1], slant)
    wide, high = abs(ex - sx), abs(ey - sy)
    area = shape(read_quadratics(parts, unit_corner(parts[0][0], turn_of(parts, slant), parts[-1][-1], slant)))[0]
    free = 1 - one, 1 - two
    return round(wide), round(high), round(1e6 * sum(free)), round(1e6 * free[0] * free[1]), round(area * wide * high)


def source_of(path):
    """The Beonux Sans that a Display file is drawn from."""
    return TTFont(SOURCE / path.name.replace("display", "sans"))
