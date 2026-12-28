"""Measure Beonux Serif in the finished font files."""
from serif_outlines import PLACES, POWERS, contours, drawing, on_grid, opening_of, stroke_of


def serif_openings(font):
    """Yield the power of phi, the stroke and the opening of X and x in each drawn weight and size, in thousandths."""
    for name in ("X", "x"):
        glyph = font["glyf"][name]
        for place in PLACES:
            rings = contours(drawing(font, name, place)[:-4], glyph.flags, glyph.endPtsOfContours)
            arms = on_grid(rings[-4:])
            yield POWERS[place["wght"]], round(1000 * stroke_of(arms)), round(1000 * opening_of(arms))


def line_of(font):
    """The em, the height of the capitals, and how far a line reaches up and down."""
    line, metrics = font["hhea"], font["OS/2"]
    if (line.ascent, line.descent, line.lineGap) != (metrics.sTypoAscender, metrics.sTypoDescender, metrics.sTypoLineGap):
        raise ValueError("two tables of the font disagree about its line")
    return font["head"].unitsPerEm, metrics.sCapHeight, line.ascent + line.lineGap, -line.descent
