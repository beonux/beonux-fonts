"""Optical drawings for Beonux Sans, in the coordinate system of each Inter master."""
from copy import deepcopy
from unicodedata import category
from unicodedata import name as unicode_name

from fontTools.misc.roundTools import otRound
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.models import VariationModel, supportScalar


def rounder_dot(points, i, box, _caption):
    """Shift diagonal controls outwards while retaining four cardinal extrema."""
    (x, y), (xmin, ymin, width, height) = points[i], box
    u, v = (x - xmin) / width, (y - ymin) / height
    x += width * .12 * (u - .5) * (1 - abs(2*u - 1))
    y += height * .12 * (v - .5) * (1 - abs(2*v - 1))
    return x, y


def open_e(points, i, box, caption):
    """Open the aperture of the e."""
    (x, y), (xmin, ymin, width, height) = points[i], box
    u, v = (x - xmin) / width, (y - ymin) / height
    aperture = max(0, 1 - abs(v - .25) / .20) * max(0, (u - .60) / .40)
    x -= width * (.10 if caption else .065) * aperture
    y -= height * .028 * aperture
    return x, y


def open_a(points, i, box, caption):
    """Shorten the terminal of the a."""
    (x, y), (xmin, ymin, width, height) = points[i], box
    u, v = (x - xmin) / width, (y - ymin) / height
    terminal = max(0, 1 - abs(v - .73) / .20) * max(0, (.39 - u) / .39)
    x += width * (.066 if caption else .040) * terminal
    return x, y


def shorter_leg(points, i, box, _caption):
    """Raise the foot of the R leg."""
    x, y = points[i]
    if i == len(points) - 4:
        y += min(box[3] * .055, .34 * abs(points[-1][0] - x))
    return x, y


def wider_bar(points, i, box, _caption):
    """Move the bar of the G."""
    x, y = points[i]
    return (x + box[2] * .032 if i == len(points) - 4 else x), y


def raised_flag(points, i, _box, _caption):
    """Raise the flag of the numeral one."""
    x, y = points[i]
    return x, (y + .20 * abs(points[6][1] - y) if i == 5 else y)


REFINED = {"period": rounder_dot, "e": open_e, "a": open_a, "R": shorter_leg, "G.1": wider_bar, "one": raised_flag}


def optical_points(points, name, caption):
    """Refine apertures, the R leg, the numeral flag and the rounded-square dot."""
    points = [tuple(point) for point in points]
    if name not in REFINED:
        return points
    xs, ys = zip(*points)
    box = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    return [REFINED[name](points, i, box, caption) for i in range(len(points))]


def draw_variable(font, name, caption=False):
    """Rebuild the changed outline at every gvar peak and interpolate matching points."""
    glyf = font["glyf"]
    source, control = glyf._getCoordinatesAndControls(name, font["hmtx"].metrics, None)
    tuples = font["gvar"].variations[name]
    locations = [{}] + [{axis: support[1] for axis, support in item.axes.items()} for item in tuples]
    supports = [(t.axes, GlyphCoordinates(iup_delta(t.coordinates, source, control.endPts)
                if None in t.coordinates else t.coordinates)) for t in tuples]
    masters = []
    for location in locations:
        coords = source.copy()
        for support, delta in supports:
            scalar = supportScalar(location, support)
            if scalar:
                coords += delta * scalar
        new_points = optical_points(coords[:-4], name, caption)
        drawn = GlyphCoordinates(new_points + list(coords[-4:]))
        drawn.toInt()
        masters.append(drawn)
    glyf[name].coordinates = GlyphCoordinates(masters[0][:-4])
    glyf[name].recalcBounds(glyf)
    model = VariationModel(locations)
    deltas = model.getDeltas(masters)
    font["gvar"].variations[name] = [TupleVariation(s, list(d)) for s, d in zip(model.supports[1:], deltas[1:])]


def preserve_script_forms(font):
    """Give Greek, Cyrillic and Roman numerals an X of their own, which Beonux Display leaves whole."""
    glyf, variations = font["glyf"], font["gvar"].variations
    backups = {"X": "Chi", "x": "uni0445"}
    for original, backup in backups.items():
        glyf[backup] = deepcopy(glyf[original])
        variations[backup] = deepcopy(variations[original])
    for name in font.getGlyphOrder():
        if name.startswith(("uni04", "roman", "uni217")):
            for component in getattr(glyf[name], "components", ()):
                component.glyphName = backups.get(component.glyphName, component.glyphName)


def complete_digraph(font):
    """Complete the Croatian uppercase/titlecase/lowercase DŽ family at U+01C4."""
    font.ensureDecompiled()
    base, new = "uni01F1", "uni01C4"
    glyf = font["glyf"]
    order = font.getGlyphOrder().copy()
    glyph = deepcopy(glyf[base])
    assert glyph.components[1].glyphName == "Z"
    glyph.components[1].glyphName = font.getBestCmap()[ord("Ž")]
    glyf[new] = glyph
    font.setGlyphOrder(order + [new])
    font["gvar"].variations[new] = deepcopy(font["gvar"].variations[base])
    font["hmtx"][new] = font["hmtx"][base]
    for field in ("AdvWidthMap", "LsbMap", "RsbMap"):
        mapping = getattr(font["HVAR"].table, field)
        if mapping:
            mapping.mapping[new] = mapping.mapping[base]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x01C4] = new
    glyph.recalcBounds(glyf)


def is_latin_letter(char):
    """Letters of the Latin script, and no sign or figure."""
    return "LATIN" in unicode_name(char, "") and category(char).startswith("L")


def new_widths(font, compact):
    """How much wider or narrower each glyph gets."""
    glyf, metrics = font["glyf"], font["hmtx"]
    changes = {}
    for cp, glyph in font.getBestCmap().items():
        if is_latin_letter(chr(cp)):
            # Preserve a right bearing even on the heaviest weights; omit negative bearings.
            room = max(0, metrics[glyph][0] - glyf[glyph].xMax)
            changes[glyph] = -min(otRound(room * .30), 42) if compact else 24
    changes.update({glyph: -40 if compact else 12 for glyph in ("space", "uni00A0") if glyph in metrics.metrics})
    return changes


def narrow_inside(font, glyph):
    """Close space between uprights while preserving the outside stem widths. Returns how much was closed."""
    glyf, metrics = font["glyf"], font["hmtx"]
    g = glyf[glyph]
    left, right = g.xMin, g.xMax
    inset = .21 * (right-left)
    reduction = otRound(.10 * (right-left))
    for i, (x, y) in enumerate(g.coordinates):
        fraction = min(1, max(0, (x-left-inset) / (right-left-2*inset)))
        g.coordinates[i] = x - otRound(reduction*fraction), y
    g.recalcBounds(glyf)
    metrics[glyph] = metrics[glyph][0] - reduction, metrics[glyph][1]
    return reduction


def follow_base(font, composite, base, reduction):
    """A letter with a mark takes the width of its base, and the mark stays over the middle."""
    parts = getattr(font["glyf"][composite], "components", [])
    if not parts or parts[0].glyphName != base:
        return
    font["hmtx"][composite] = font["hmtx"][base]
    for mark in parts[1:]:
        if hasattr(mark, "x"):
            mark.x -= reduction // 2


def fit_companion(font, compact):
    """Set script-specific sidebearings and shorten the interior spans of broad Latin letters."""
    metrics = font["hmtx"]
    changes = new_widths(font, compact)
    for glyph, delta in changes.items():
        advance, bearing = metrics[glyph]
        metrics[glyph] = advance + delta, bearing
    for glyph in ("M", "W", "m", "w") if compact else ():
        reduction = narrow_inside(font, glyph)
        for composite in changes:
            follow_base(font, composite, glyph, reduction)
