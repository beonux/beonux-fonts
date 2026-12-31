"""Cut the X and x of Beonux Serif Display into four arms, in every weight and size at once."""
from array import array
from copy import deepcopy
from math import dist, hypot

from display_outlines import OPENING, PHI, contours, gap, to_points
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.models import VariationModel, supportScalar

# These letters look like an x and are not one, so they keep the whole drawing.
SHARED = {"Chi": "X", "uni0425": "X", "uni0445": "x"}
PLACES = [{"wght": w, "opsz": o} for o in (0, -1, 1) for w in (0, -1, 1)]
# The opening is the heavy stroke divided by this power of phi. The heaviest needs a smaller one, or its arms are dots.
POWERS = {0: 3, -1: 3, 1: 5}


def keep_whole(font):
    """Give the Greek and Cyrillic letters their own copy of the uncut drawing."""
    for name, source in SHARED.items():
        font["glyf"][name] = deepcopy(font["glyf"][source])
        font["gvar"].variations[name] = deepcopy(font["gvar"].variations.get(source, []))


def drawing(font, name, place):
    """The points of a glyph in one weight and size, with the four side points."""
    source, control = font["glyf"]._getCoordinatesAndControls(name, font["hmtx"].metrics)
    found = source.copy()
    for change in font["gvar"].variations.get(name, []):
        part = supportScalar({k: v for k, v in place.items() if v}, change.axes)
        if part:
            delta = change.coordinates
            delta = GlyphCoordinates(iup_delta(delta, source, control.endPts) if None in delta else delta)
            delta.scale((part, part))
            found += delta
    return list(found)


def along(part, t):
    """A point on a line or a quadratic curve."""
    if len(part) == 2:
        return tuple(a + t * (b - a) for a, b in zip(*part))
    return tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(*part))


def piece(part, start, stop):
    """The part of a line or a quadratic curve between two of its places."""
    first, last = along(part, start), along(part, stop)
    if len(part) == 2:
        return first, last
    a, b, c = part
    middle = tuple((1 - start) * ((1 - stop) * x + stop * y) + start * ((1 - stop) * y + stop * z)
                   for x, y, z in zip(a, b, c))
    return first, middle, last


def turning(part, side):
    """Where along a line or curve a measure of its points changes its sign."""
    low, high = 0, 1
    rising = side(part[-1]) > side(part[0])
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if (side(along(part, middle)) < 0) == rising else (low, middle)
    return (low + high) / 2


def crossed(ring, side):
    """The segment that enters the wanted side of a cut, and the one that leaves it."""
    enter = [i for i, part in enumerate(ring) if side(part[0]) < 0 <= side(part[-1])]
    leave = [i for i, part in enumerate(ring) if side(part[-1]) < 0 <= side(part[0])]
    if len(enter) != 1 or len(leave) != 1:
        raise ValueError("a cut must cross an arm once")
    return enter[0], leave[0]


def cut(ring, point, way, where=None):
    """The part of a contour that lies from a point on, in one direction, and the two segments that are cut."""
    def side(p):
        """How far a point lies on the wanted side."""
        return (p[0] - point[0]) * way[0] + (p[1] - point[1]) * way[1]

    first, last = where or crossed(ring, side)
    kept = [piece(ring[first], turning(ring[first], side), 1)]
    index = (first + 1) % len(ring)
    while index != last:
        kept.append(ring[index])
        index = (index + 1) % len(ring)
    kept.append(piece(ring[last], 0, turning(ring[last], side)))
    kept.append((kept[-1][-1], kept[0][0]))
    return kept, (first, last)


def outline(ring):
    """A contour as a polygon that is close enough to measure with."""
    return [along(part, t) for part in ring for t in ((0,) if len(part) == 2 else (0, .25, .5, .75))]


def height(ring):
    """The lowest and the highest place of a contour."""
    levels = [p[1] for p in outline(ring)]
    return min(levels), max(levels)


def sort_strokes(letter):
    """Which contour is the heavy stroke, the lower and the upper thin arm. The rest are serifs."""
    tall = [height(ring) for ring in letter]
    low, high = min(a for a, _ in tall), max(b for _, b in tall)
    whole = high - low
    heavy = max(range(len(letter)), key=lambda i: tall[i][1] - tall[i][0])
    thin = [i for i in range(len(letter)) if i != heavy and tall[i][1] - tall[i][0] > whole * .4]
    return heavy, *sorted(thin, key=lambda i: tall[i][0])


def middle_of(ring, level):
    """The middle and the width of a stroke at one height."""
    found = [along(part, turning(part, lambda p: p[1] - level))[0] for part in ring
             if (part[0][1] - level) * (part[-1][1] - level) < 0]
    return (min(found) + max(found)) / 2, max(found) - min(found)


def axis(ring, low, high):
    """The way a stroke runs, measured between two heights, as a middle point, a direction and a width."""
    (a, wide), (b, _) = middle_of(ring, low), middle_of(ring, high)
    long = hypot(b - a, high - low)
    way = ((b - a) / long, (high - low) / long)
    return ((a + b) / 2, (low + high) / 2), way, wide * way[1]


def cross(one, two):
    """Where two lines meet."""
    (p, v, _), (q, w, _) = one, two
    t = ((q[0] - p[0]) * w[1] - (q[1] - p[1]) * w[0]) / (v[0] * w[1] - v[1] * w[0])
    return p[0] + t * v[0], p[1] + t * v[1]


def frame(letter, roles):
    """The centre of an x, the ways of its two strokes, and the width of the heavy one."""
    heavy, below, above = (letter[i] for i in roles)
    low, high = height(heavy)
    whole = high - low
    stroke = axis(heavy, low + whole * .4, low + whole * .6)
    (a, _), (b, _) = middle_of(below, low + whole * .3), middle_of(above, low + whole * .7)
    long = hypot(b - a, whole * .4)
    thin = ((a + b) / 2, low + whole / 2), ((b - a) / long, whole * .4 / long), 0
    return cross(stroke, thin), stroke[1], thin[1], stroke[2]


def four_arms(letter, roles, reach, known=(None,) * 4):
    """The four arms, each cut square across its stroke at one distance from the centre."""
    centre, heavy, thin, _ = frame(letter, roles)
    found, places = [], []
    for ring, way, sign, where in zip((roles[0], roles[0], roles[1], roles[2]), (heavy, heavy, thin, thin),
                                      (-1, 1, -1, 1), known):
        step = sign * way[0], sign * way[1]
        point = centre[0] + step[0] * reach, centre[1] + step[1] * reach
        arm, place = cut(letter[ring], point, step, where)
        found.append(arm)
        places.append(place)
    return found, places


def on_grid(arms):
    """The arms on whole units, as the font file holds them, without sides that have no length left."""
    found = [[tuple((round(x), round(y)) for x, y in part) for part in arm] for arm in arms]
    return [[part for part in arm[:-1] if len(set(part)) > 1] + arm[-1:] for arm in found]


def opening_of(arms):
    """The least distance between two arms."""
    shapes = [outline(arm) for arm in arms]
    return min(gap(a, b) for i, a in enumerate(shapes) for b in shapes[i + 1:])


def stroke_of(arms):
    """The width of the heavy stroke, which is the length of its two square cuts."""
    return sum(dist(arm[-1][0], arm[-1][-1]) for arm in arms[:2]) / 2


def golden(arms, power):
    """The opening that belongs to a stroke."""
    return max(stroke_of(arms) / PHI ** power, OPENING)


def reach_for(letter, roles, power, known=(None,) * 4):
    """How far from the centre the arms must stop for the golden opening."""
    low, high = height(letter[roles[0]])
    near, far = 1, (high - low) * .45
    for _ in range(24):
        reach = (near + far) / 2
        arms = on_grid(four_arms(letter, roles, reach, known)[0])
        near, far = (reach, far) if opening_of(arms) < golden(arms, power) else (near, reach)
    return far


def in_every_place(drawn):
    """The points of each place, and the flags and ends that all of them share."""
    points, flags, ends = [[] for _ in PLACES], [], []
    for ring in zip(*drawn):
        found, on = to_points(ring)
        for all_points, new in zip(points, found):
            all_points.extend(new)
        flags += on
        ends.append(len(flags) - 1)
    return points, flags, ends


def cut_x(font, italic):
    """Give X and x four arms that do not touch. Widths, serifs and spacing stay."""
    glyf = font["glyf"]
    for name in ("X", "x"):
        glyph = glyf[name]
        whole = [drawing(font, name, place) for place in PLACES]
        letters = [contours(points[:-4], glyph.flags, glyph.endPtsOfContours) for points in whole]
        roles = sort_strokes(letters[0])
        drawn, known = [], (None,) * 4
        for place, letter in zip(PLACES, letters):
            arms, known = four_arms(letter, roles, reach_for(letter, roles, POWERS[place["wght"]], known), known)
            drawn.append([ring for i, ring in enumerate(letter) if i not in roles] + arms)
        store(font, name, *in_every_place(drawn), [w[-4:] for w in whole])


def store(font, name, points, flags, ends, sides):
    """Store an outline as the regular weight and its changes along both axes."""
    model = VariationModel([{k: v for k, v in place.items() if v} for place in PLACES], ["wght", "opsz"])
    glyph = Glyph()
    glyph.numberOfContours, glyph.endPtsOfContours = len(ends), ends
    glyph.flags = array("B", flags)
    whole = [GlyphCoordinates([*p, *side]) for p, side in zip(points, sides)]
    for coordinates in whole:
        coordinates.toInt()
    deltas, supports = model.getDeltasAndSupports(whole)
    glyph.coordinates = GlyphCoordinates(deltas[0][:-4])
    glyph.program = font["glyf"][name].program
    font["glyf"][name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = font["hmtx"][name][0], glyph.xMin
    changes = []
    for support, delta in zip(supports[1:], deltas[1:]):
        delta.toInt()
        changes.append(TupleVariation(support, list(delta)))
    font["gvar"].variations[name] = changes
