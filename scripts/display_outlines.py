"""Draw the letters of Beonux Display from the display size of Beonux Sans.

A letter is a list of contours, a contour a list of segments, and a segment the points of one line, or of one
quadratic or cubic curve. Every weight is drawn with the same segments, so that the weights blend.
"""
from itertools import pairwise, product
from math import dist, hypot, sqrt

from fontTools.cu2qu import curves_to_quadratic

PHI = (1 + sqrt(5)) / 2
FULLNESS = PHI ** -4  # how far each handle of a corner moves on towards the corner
LEVEL = .02  # a direction this close to level or upright counts as such
OPENING = 26  # the least opening in the middle of an x, in font units
THINNEST = .45  # an x never has less than this part of its stroke


def contours(points, flags, ends):
    """Split the points of one weight into contours of segments."""
    start, letter = 0, []
    for end in ends:
        letter.append(segments(points[start:end + 1], flags[start:end + 1]))
        start = end + 1
    return letter


def segments(points, flags):
    """Turn one ring of points into lines and quadratic curves, with the points that TrueType leaves out."""
    ring = []
    for i, (point, on) in enumerate(zip(points, flags)):
        if not on and not flags[i - 1]:
            before = points[i - 1]
            ring.append((((before[0] + point[0]) / 2, (before[1] + point[1]) / 2), 1))
        ring.append((point, on & 1))
    first = next(i for i, (_, on) in enumerate(ring) if on)
    ring = ring[first:] + ring[:first + 1]
    found, part = [], [ring[0][0]]
    for point, on in ring[1:]:
        part.append(point)
        if on:
            found.append(tuple(part))
            part = [point]
    return found


def upright(point, slant):
    """Take the slant out of a point."""
    return point[0] - slant * point[1], point[1]


def direction(a, b, slant):
    """Say whether the way from a to b is level (H), upright (V) or neither."""
    (ax, ay), (bx, by) = upright(a, slant), upright(b, slant)
    length = hypot(bx - ax, by - ay)
    if length < .5:
        return None
    if abs(by - ay) < LEVEL * length:
        return "H"
    return "V" if abs(bx - ax) < LEVEL * length else None


def shared(ring, index, ends, slants):
    """The direction at one end of a segment, if every weight has the same one."""
    ways = {direction(weight[index][ends[0]], weight[index][ends[1]], slant) for weight, slant in zip(ring, slants)}
    return ways.pop() if len(ways) == 1 else None


def corner(ring, first, slants):
    """The last segment of the curve that turns from level to upright, or back, from the first one on."""
    begin = shared(ring, first, (0, 1), slants)
    if not begin or len(ring[0][first]) == 2:
        return None
    for last in range(first, len(ring[0])):
        if len(ring[0][last]) == 2:
            return None
        end = shared(ring, last, (-2, -1), slants)
        if end:
            simple = end != begin and all(
                is_quarter(weight[first:last + 1], slant) for weight, slant in zip(ring, slants))
            return last if simple else None
    return None


def is_quarter(parts, slant):
    """A round corner. A long sweep that only ends level and upright, as in an S, is left as drawn."""
    return turns_once(parts, slant) and .2 < space_left(parts, slant) < 2.2


def space_left(parts, slant):
    """What a curve leaves of its corner: u + v + uv, with u and v the parts of the sides its two handles leave free."""
    start, end = parts[0][0], parts[-1][-1]
    return (20 * shape(read_quadratics(parts, unit_corner(start, turn_of(parts, slant), end, slant)))[0] - 1) / 3


def turn_of(parts, slant):
    """The point where the two sides of a corner meet, in upright coordinates."""
    (sx, sy), (ex, ey) = upright(parts[0][0], slant), upright(parts[-1][-1], slant)
    return (ex, sy) if direction(*parts[0][:2], slant) == "H" else (sx, ey)


def turns_once(parts, slant):
    """A corner only turns one way, and never runs back. The curve of an infinity sign does both."""
    points = [upright(parts[0][0], slant)] + [upright(p, slant) for part in parts for p in part[1:]]
    steps = [(b[0] - a[0], b[1] - a[1]) for a, b in pairwise(points) if dist(a, b) > 1]
    turns = [a[0] * b[1] - a[1] * b[0] for a, b in pairwise(steps)]
    one_way = min(turns, default=0) > -40 or max(turns, default=0) < 40
    return one_way and all(min(way) > -1 or max(way) < 1 for way in zip(*steps))


def along(ways, slant):
    """How much of the straight lines runs in this slant. Short ones do not count."""
    return sum(abs(y) for x, y in ways if abs(y) > 20 and abs(x - slant * y) < LEVEL * abs(y))


def lean_of(letter, slant):
    """The slant of a glyph. Signs such as a square stand upright in the italic too."""
    straight = [part for ring in letter for part in ring if len(part) == 2]
    ways = [(bx - ax, by - ay) for (ax, ay), (bx, by) in straight]
    return 0 if along(ways, 0) > along(ways, slant) else slant


def is_round(ways, lean):
    """Whether these ways from the centre are equally long, within the grid, once the slant is taken out."""
    radii = [hypot(x - lean * y, y) for x, y in ways]
    return max(radii) - min(radii) < max(.012 * max(radii), 1.5)


def is_circle(ring):
    """A true circle stays one, within the grid. In the italic it leans, each by a slant of its own, so all are tried."""
    if any(len(part) != 3 for part in ring):
        return False
    points = [p for part in ring for p in (part[0], middle(part))]
    across, up = ((min(line) + max(line)) / 2 for line in zip(*points))
    ways = [(x - across, y - up) for x, y in points]
    return any(is_round(ways, lean / 200) for lean in range(41))


def middle(part):
    """The point in the middle of a quadratic curve."""
    return tuple((a + 2 * b + c) / 4 for a, b, c in zip(*part))


def shape(curve):
    """The area under a curve in a unit corner, and the balance of that area.

    The curve is a list of (x, y, dx, weight): the points where it was read, for Simpson's rule.
    """
    return sum(y * dx * w for _, y, dx, w in curve), sum(x * y * dx * w for x, y, dx, w in curve)


def read_quadratics(parts, place):
    """Read a run of quadratic curves in the unit corner."""
    found = []
    for part in parts:
        a, b, c = (place(p) for p in part)
        for i in range(9):
            t = i / 8
            u = 1 - t
            x, y = (u * u * a[k] + 2 * u * t * b[k] + t * t * c[k] for k in (0, 1))
            found.append((x, y, 2 * u * (b[0] - a[0]) + 2 * t * (c[0] - b[0]), (1 if i in (0, 8) else 2 + 2 * (i % 2)) / 24))
    return found


def read_cubic(k1, k2):
    """Read the cubic curve with these two handles in the unit corner."""
    found = []
    for i in range(17):
        t = i / 16
        u = 1 - t
        x = 3 * k1 * t * u * u + 3 * t * t * u + t ** 3
        y = 3 * (1 - k2) * t * t * u + t ** 3
        dx = 3 * k1 * u * u + 6 * (1 - k1) * u * t
        found.append((x, y, dx, (1 if i in (0, 16) else 2 + 2 * (i % 2)) / 48))
    return found


def unit_corner(start, turn, end, slant):
    """A function that places a point in the corner, from (0, 0) at the level end to (1, 1)."""
    (sx, sy), (ex, ey) = upright(start, slant), upright(end, slant)
    level = turn[1] == sy

    def place(point):
        x, y = upright(point, slant)
        across, up = (x - sx) / (ex - sx), (y - sy) / (ey - sy)
        return (across, up) if level else (up, across)
    return place


def handles(parts, start, turn, end, slant):
    """The two handles of the single cubic curve with the same area as a run of quadratic ones, and the nearest balance.

    The area gives one handle for each choice of the other. Solving for both at once does not settle for
    every letter, because very different handles have nearly the same area and balance.
    """
    balance = shape(read_quadratics(parts, unit_corner(start, turn, end, slant)))[1]
    free = space_left(parts, slant)

    def other(k1):
        return 1 - (free - 1 + k1) / (2 - k1)

    def error(k1):
        # Rounded, so that every computer makes the same choice between two that are equally near.
        return round(abs(shape(read_cubic(k1, other(k1)))[1] - balance), 9)

    choices = [i / 100 for i in range(20, 96) if .2 <= other(i / 100) <= .95]
    best = min(choices, key=error)
    best = min((best + i / 2000 for i in range(-20, 21)), key=error)
    return best, other(best)


def fuller(parts, slant, fullness):
    """One cubic curve in place of a corner, a little closer to the corner."""
    start, end = parts[0][0], parts[-1][-1]
    turn = turn_of(parts, slant)
    k1, k2 = (k + (1 - k) * fullness for k in handles(parts, start, turn, end, slant))
    tx, ty = turn[0] + slant * turn[1], turn[1]
    return (start, (start[0] + k1 * (tx - start[0]), start[1] + k1 * (ty - start[1])),
            (end[0] + k2 * (tx - end[0]), end[1] + k2 * (ty - end[1])), end)


def redraw(ring, slant, fullness=FULLNESS):
    """Give the corners of one contour fuller curves, in every weight at once."""
    if is_circle(ring[0]):
        return ring
    ring, runs = corners(ring, slant)
    return [[part for first, last, leans in runs
             for part in ([fuller(weight[first:last], leans[i], fullness)] if leans else weight[first:last])]
            for i, weight in enumerate(ring)]


def corners(ring, slant):
    """Turn a contour to begin with a line or a corner, and list its runs of segments with the slant of each corner.

    An italic letter turns along its slant at a stem, and at a truly upright edge where it is round.
    Each weight has its own slant, as the light c does the first and the bold c the second.
    """
    ways = list(dict.fromkeys(product((slant, 0), repeat=len(ring))))
    count = len(ring[0])
    begin = next((i for i in range(count) if len(ring[0][i]) == 2 or any(shared(ring, i, (0, 1), way) for way in ways)), 0)
    ring = [weight[begin:] + weight[:begin] for weight in ring]
    runs, i = [], 0
    while i < count:
        last, leans = next(((last, way) for way in ways if (last := corner(ring, i, way)) is not None), (i, None))
        runs.append((i, last + 1, leans))
        i = runs[-1][1]
    return ring, runs


def clip(polygon, point, way):
    """Keep the part of a polygon that lies from the point on, in the given direction."""
    side = [(x - point[0]) * way[0] + (y - point[1]) * way[1] for x, y in polygon]
    kept = []
    for i, (here, s) in enumerate(zip(polygon, side)):
        before, r = polygon[i - 1], side[i - 1]
        if (r < 0) != (s < 0):
            t = r / (r - s)
            kept.append((before[0] + t * (here[0] - before[0]), before[1] + t * (here[1] - before[1])))
        if s >= 0:
            kept.append(here)
    return kept


def gap(one, two):
    """The distance between two polygons that do not touch, or 0."""
    return min(to_side(p, b[i - 1], b[i]) for a, b in ((one, two), (two, one)) for p in a for i in range(len(b)))


def to_side(p, a, b):
    """The distance from a point to a side."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def strokes(letter, slant, thin):
    """The two strokes of an x as polygons, thinner by a factor, with the feet kept in place."""
    points = [p for ring in letter for part in ring for p in (part[0], part[-1])]
    low, high = min(p[1] for p in points), max(p[1] for p in points)
    foot = sorted({round(p[0] - slant * p[1], 1) for p in points if p[1] < low + 4})
    head = sorted({round(p[0] - slant * p[1], 1) for p in points if p[1] > high - 4})
    wide = (foot[1] - foot[0]) * thin
    rise = [(foot[0], low), (foot[0] + wide, low), (head[-1], high), (head[-1] - wide * .97, high)]
    fall = [(foot[-1] - wide, low), (foot[-1], low), (head[0] + wide * .97, high), (head[0], high)]
    return rise, fall, wide


def arms(stroke, centre, reach):
    """Both ends of a stroke, cut square at a distance from the centre. Each has four points."""
    (ax, low), (bx, _), (cx, high), (dx, _) = stroke
    way = ((cx + dx - ax - bx) / 2, high - low)
    long = hypot(*way)
    found = []
    for sign in (-1, 1):
        step = (sign * way[0] / long, sign * way[1] / long)
        found.append(clip(stroke, (centre[0] + step[0] * reach, centre[1] + step[1] * reach), step))
    return found


def cut_open(rise, fall, wide, opening):
    """Cut both strokes back from the middle until the arms are `opening` apart. Returns how far, and the arms."""
    low, high = rise[0][1], rise[2][1]
    middle_x = (sum(p[0] for p in rise) + sum(p[0] for p in fall)) / 8
    near, far = 0, (high - low) / 2
    for _ in range(24):
        reach = (near + far) / 2
        one, two = (arms(stroke, (middle_x, (low + high) / 2), reach) for stroke in (rise, fall))
        touching = min(gap(a, b) for a in one for b in two) < opening or reach < wide / 2
        near, far = (reach, far) if touching else (near, reach)
    return far, one + two


def crossing(letter, slant, power):
    """Draw an x as four arms that do not touch. The opening is the stroke divided by a power of phi."""
    for step in range(23):
        rise, fall, wide = strokes(letter, slant, 1 - step * (1 - THINNEST) / 22)
        far, parts = cut_open(rise, fall, wide, max(wide / PHI ** power, OPENING))
        half = (rise[2][1] - rise[0][1]) / 2
        if far <= hypot((rise[2][0] + rise[3][0] - rise[0][0] - rise[1][0]) / 4, half) / PHI ** 2:
            break
    lean = [[(x + slant * y, y) for x, y in arm] for arm in parts]
    if any(len(arm) != 4 for arm in lean):
        raise ValueError("an arm of the x lost its foot")
    return [[(arm[i], arm[(i + 1) % 4]) for i in range(4)] for arm in (sorted_ring(arm) for arm in lean)]


def sorted_ring(arm):
    """Start an arm at its lowest, leftmost point and run it clockwise, as TrueType fills."""
    turn = sum(arm[i - 1][0] * arm[i][1] - arm[i][0] * arm[i - 1][1] for i in range(4))
    arm = arm if turn < 0 else arm[::-1]
    first = arm.index(min(arm, key=lambda p: (round(p[1]), p[0])))
    return arm[first:] + arm[:first]


def closer(curve):
    """How far a TrueType curve of Beonux Display may be from the one it stands for, in units of the font.

    A small corner, as in the tail of the l, allows less.
    """
    (sx, sy), (ex, ey) = curve[0], curve[-1]
    return min(.9, max(min(abs(ex - sx), abs(ey - sy)) / PHI ** 10, .3))


def to_points(ring, limit=None):
    """Turn one contour, in every weight, into TrueType points and flags that match between the weights.

    The last digits of a calculation differ between computers, so they are cut before anything is chosen by them.
    """
    points, flags = [[] for _ in ring], []
    for parts in zip(*ring):
        if len(parts[0]) == 4:
            parts = [[(round(x, 3), round(y, 3)) for x, y in part] for part in parts]
            parts = curves_to_quadratic(parts, [limit(part) if limit else .9 for part in parts])
        for found, part in zip(points, parts):
            found.extend((round(x, 6), round(y, 6)) for x, y in part[:-1])
        flags += [1] + [0] * (len(parts[0]) - 2)
    return points, flags
