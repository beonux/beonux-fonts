"""Build Beonux Display, nine weights upright and italic, from Beonux Sans at its display size."""
import argparse
from array import array
from math import radians, tan
from pathlib import Path

from display_outlines import closer, contours, crossing, lean_of, redraw, to_points
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.varLib.iup import iup_delta

FAMILY = "Beonux Display"
SIZE = 32
WEIGHTS = ("Ultralight", "Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black")
# Beonux Sans keeps the uncut drawing of X and x under these names, for Greek and Cyrillic.
UNCUT = {"X": "Chi", "x": "uni0445"}
# The opening of the x is its stroke divided by this power of phi. The heaviest needs a smaller one, or its arms are dots.
OPENINGS = (3, 3, 5)
SIDES = ({"wght": (-1.0, -1.0, 0.0)}, {"wght": (0.0, 1.0, 1.0)})


def spell_out(font):
    """Write out the points that a font leaves to be worked out, cut to four digits. The rest differs between computers."""
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    for name, changes in font["gvar"].variations.items():
        source, control = glyf._getCoordinatesAndControls(name, metrics)
        for change in changes:
            change.calcInferredDeltas(source, control.endPts)
            change.coordinates = [(round(x, 4), round(y, 4)) for x, y in change.coordinates]


def weights_of(font, name):
    """The points of a glyph in the regular, the lightest and the heaviest weight, with the four side points."""
    glyf = font["glyf"]
    source, control = glyf._getCoordinatesAndControls(name, font["hmtx"].metrics, None)
    masters = [list(source)]
    for side in SIDES:
        moved = source.copy()
        for change in font["gvar"].variations.get(name, []):
            if dict(change.axes) == side:
                delta = change.coordinates
                moved += GlyphCoordinates(iup_delta(delta, source, control.endPts) if None in delta else delta)
        masters.append(list(moved))
    return masters


def draw(font, name, slant):
    """Give one glyph its new outline in every weight. Its width and its spacing stay."""
    source = UNCUT.get(name, name)
    glyph = font["glyf"][source]
    masters = [contours(m[:-4], glyph.flags, glyph.endPtsOfContours) for m in weights_of(font, source)]
    if name in UNCUT:
        rings = zip(*(crossing(letter, slant, power) for letter, power in zip(masters, OPENINGS)))
    else:
        lean = lean_of(masters[0], slant)
        rings = (redraw(ring, lean) for ring in zip(*masters))
    points, flags, ends = [[], [], []], [], []
    for ring in rings:
        found, on = to_points(ring, closer)
        for all_points, new in zip(points, found):
            all_points.extend(new)
        flags += on
        ends.append(len(flags) - 1)
    return points, flags, ends


def put(font, name, drawn, sides):
    """Store an outline as the regular weight and its two changes."""
    points, flags, ends = drawn
    glyph = Glyph()
    glyph.numberOfContours, glyph.endPtsOfContours = len(ends), ends
    glyph.flags = array("B", flags)
    whole = [GlyphCoordinates([*p, *side]) for p, side in zip(points, sides)]
    for coordinates in whole:
        coordinates.toInt()
    glyph.coordinates = GlyphCoordinates(whole[0][:-4])
    glyph.program = font["glyf"][name].program
    font["glyf"][name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["gvar"].variations[name] = [TupleVariation(axes, list(heavy - whole[0]))
                                     for axes, heavy in zip(SIDES, whole[1:])]


def set_names(font, italic):
    """Name the family. The authors and the licence stay."""
    style = "Italic" if italic else "Regular"
    labels = {1: FAMILY, 2: style, 3: f"BeonuxDisplay-{style}-0.0.1", 4: f"{FAMILY} {style}", 5: "Version 0.0.1",
              6: f"BeonuxDisplay-{style}", 16: FAMILY, 17: style, 25: "BeonuxDisplay" + ("Italic" if italic else "")}
    for record in font["name"].names:
        text = record.toUnicode()
        if record.nameID in labels:
            record.string = labels[record.nameID]
        elif record.nameID >= 256 and "Inter" in text:
            record.string = text.replace("InterVariable", "BeonuxDisplay").replace("Inter", "Beonux")


def name_weights(font, italic):
    """Give each of the nine weights its name, so that every app can list them."""
    names, instances = font["name"], []
    for step, weight in enumerate(WEIGHTS, 1):
        style = f"{weight} Italic" if italic else weight
        one = NamedInstance()
        one.coordinates = {"wght": step * 100}
        one.subfamilyNameID = names.addMultilingualName({"en": "Italic" if style == "Regular Italic" else style}, font)
        one.postscriptNameID = names.addName(f"BeonuxDisplay-{style.replace(' ', '')}")
        instances.append(one)
    font["fvar"].instances = instances
    weights = [{"value": step * 100, "name": weight, **({"flags": 2, "linkedValue": 700} if weight == "Regular" else {})}
               for step, weight in enumerate(WEIGHTS, 1)]
    slope = {"value": 1, "name": "Italic"} if italic else {"value": 0, "name": "Roman", "flags": 2, "linkedValue": 1}
    buildStatTable(font, [{"tag": "wght", "name": "Weight", "ordering": 0, "values": weights},
                          {"tag": "ital", "name": "Italic", "ordering": 1, "values": [slope]}])


def redraw_all(font):
    """Draw every glyph anew, and tell the metrics where each begins."""
    slant = tan(radians(-font["post"].italicAngle))
    simple = [n for n in font.getGlyphOrder() if font["glyf"][n].numberOfContours > 0]
    drawings = {n: (draw(font, n, slant), [m[-4:] for m in weights_of(font, n)]) for n in simple}
    for name, (drawn, sides) in drawings.items():
        put(font, name, drawn, sides)
    for name in font.getGlyphOrder():
        glyph = font["glyf"][name]
        if glyph.isComposite():
            glyph.recalcBounds(font["glyf"])
        # The left edge of a slanted curve moves, and FreeType shifts a glyph whose edge is not the one given here.
        font["hmtx"][name] = font["hmtx"][name][0], getattr(glyph, "xMin", 0)


def build(source, output, web=None):
    """Build the upright and the italic, and a copy for websites if a folder for it is given."""
    output.mkdir(parents=True, exist_ok=True)
    for italic in (False, True):
        ending = "-italic" if italic else ""
        font = TTFont(source / f"beonux-sans{ending}.ttf", recalcTimestamp=False)
        spell_out(font)
        # Optimising would leave out points again, and not the same ones on every computer.
        font = instantiateVariableFont(font, {"opsz": SIZE}, optimize=False)
        redraw_all(font)
        set_names(font, italic)
        name_weights(font, italic)
        font.save(output / f"beonux-display{ending}.ttf")
        if web:
            font.flavor = "woff2"
            font.save(web / f"beonux-display{ending}.woff2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--web", type=Path, help="an existing folder for the WOFF2 files")
    args = parser.parse_args()
    build(args.source, args.output, args.web)
