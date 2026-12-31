"""Build Beonux Sans Mono, the fixed-width cut, from the Beonux Sans variable fonts.

    build-mono-font.py SANS_DIRECTORY OUTPUT

Every character fills one cell. A letter takes its heights from the wanted weight and its
widths from a heavier or lighter one, so a narrowed stem keeps its thickness.
"""
import argparse
from math import radians, tan
from pathlib import Path

from box_glyphs import box_glyphs
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from sans_outlines import alternates
from type_proportions import script_metrics

CELL, EM, ASCENT, DESCENT = 1229, 2048, 2090, -610
WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "Semibold": 600, "Bold": 700, "Heavy": 800}
STYLES = {(name + "Italic" * italic).replace("RegularItalic", "Italic"): (weight, italic)
          for italic in (False, True) for name, weight in WEIGHTS.items()}
# The four styles that every app groups into one family. The others also get a family name of their own.
GROUPED = {"Regular", "Bold", "Italic", "BoldItalic"}
SLANT = tan(radians(9.4))
WIDE, MIDDLE = 58, 640
STRETCH = {"r": 1.24, "t": 1.28, "f": 1.28, "s": 1.1}
# Which slabs carry a narrow letter across its cell: top left, both top sides, foot.
SLABS = {"dotlessi": "tf", "uni0237": "t", "l": "t", "uni04CF": "t", "I": "Tf"}


def bounds(recording):
    """Return the ink box of a recorded drawing."""
    pen = BoundsPen(None)
    recording.replay(pen)
    return pen.bounds


class Cut:
    """One static style, drawn from two locations of the variable master."""

    def __init__(self, source, weight, italic):
        """Hold the master, its metrics and the wanted stem."""
        self.font, self.weight, self.slant = source, weight, SLANT if italic else 0
        self.order = source.getGlyphOrder()
        # The cell has room for the whole tail of the l, which is shorter in Beonux Sans.
        wide = alternates(source)
        self.names = {code: wide.get(name, name) for code, name in source.getBestCmap().items()} | {ord("0"): "zero.slash"}
        self.sets = {}
        self.stems = {w: self.stem(w) for w in range(100, 901, 50)}
        _, foot, _, top = bounds(self.draw(self.names[ord("-")], weight))
        self.bar = top - foot

    def draw(self, name, weight):
        """Record one glyph at a weight, upright and without components."""
        if weight not in self.sets:
            self.sets[weight] = self.font.getGlyphSet(location={"wght": weight, "opsz": 14})
        pen = DecomposingRecordingPen(self.sets[weight])
        self.sets[weight][name].draw(pen)
        upright = RecordingPen()
        upright.value = [(op, tuple((x - y * self.slant, y) for x, y in points)) for op, points in pen.value]
        return upright

    def stem(self, weight):
        """Measure the thickness of a straight capital stem."""
        left, _, right, _ = bounds(self.draw(self.names[ord("I")], weight))
        return right - left

    def base(self, name):
        """Name the letter under an accented one, so both share their widths."""
        glyph = self.font["glyf"][name]
        while glyph.isComposite():
            name = glyph.components[0].glyphName
            glyph = self.font["glyf"][name]
        return name.split(".")[0]

    def scale(self, name, code):
        """Choose how far the letter widens or narrows to suit the cell."""
        base = self.base(name)
        advance = self.sets[self.weight][name].width if self.weight in self.sets else CELL
        box = bounds(self.draw(base if base in self.font["glyf"].glyphs else name, self.weight))
        ink = box[2] - box[0]
        letter = chr(code).isalpha() or chr(code).isdigit()
        factor = STRETCH.get(base, min(CELL / max(advance, 1), 1.12) if letter and base not in SLABS else 1)
        whole = bounds(self.draw(name, self.weight))
        # A fraction or numeral is several full glyphs side by side: fit all of it.
        ink = whole[2] - whole[0] if whole[2] - whole[0] > 1.35 * ink else ink
        return min(factor, (CELL - 2 * WIDE) / ink)

    def matching_weight(self, scale):
        """Find the weight whose stem, once scaled, is closest to the wanted one."""
        wanted = self.stems[self.weight] * (min(1, scale ** .35) if scale < 1 else 1)
        return min(self.stems, key=lambda w: abs(self.stems[w] * scale - wanted))

    def glyph(self, name, code):
        """Compose one character in its cell."""
        tall = self.draw(name, self.weight)
        if not tall.value:
            return TTGlyphPen(None).glyph()
        scale = self.scale(name, code)
        wide = self.draw(name, self.matching_weight(scale))
        ops = [(op, [(x * scale, y) for (x, _), (_, y) in zip(broad, high, strict=True)])
               for (op, broad), (_, high) in zip(wide.value, tall.value, strict=True)]
        slabs = SLABS.get(self.base(name), "")
        ops = self.placed(ops, self.base(name), slabs)
        pen = TTGlyphPen(None)
        for op, points in ops:
            getattr(pen, op)(*[(round(x + (y - MIDDLE) * self.slant), round(y)) for x, y in points])
        return pen.glyph()

    def placed(self, ops, base, slabs):
        """Centre the drawing on its base letter and add the slabs it needs."""
        recording = RecordingPen()
        recording.value = ops
        left, _, right, _ = bounds(recording)
        middle = (left + right) / 2
        if not slabs:
            return [(op, [(x + CELL / 2 - middle, y) for x, y in points]) for op, points in ops]
        stem_left, stem_right = self.stem_edges(ops)
        nudge = {"uni0237": 130, "l": -10, "uni04CF": -10, "I": 0}.get(base, 50)
        shift = CELL / 2 + nudge - (stem_left + stem_right) / 2
        ops = [(op, [(x + shift, y) for x, y in points]) for op, points in ops]
        return ops + self.slab_ops(slabs, base, stem_left + shift, stem_right + shift)

    def stem_edges(self, ops):
        """Read the left and right edges of the main stem from its longest contour."""
        contours, current = [], []
        for op, points in ops:
            current += points
            if op == "closePath":
                contours.append(current)
                current = []
        tall = max(contours, key=lambda c: max(y for _, y in c) - min(y for _, y in c))
        top = max(y for _, y in tall)
        xs = [x for x, y in tall if y > top - 5]
        return min(xs), max(xs)

    def slab_ops(self, slabs, base, left, right):
        """Draw the slabs as plain bars that overlap the stem."""
        height = self.font["OS/2"].sCapHeight if base in "I" else self.font["OS/2"].sxHeight
        if base in {"l", "uni04CF"}:
            height = bounds(self.draw("l", self.weight))[3]
        bars = []
        if "t" in slabs:
            bars.append((left - 270, height - self.bar, right - 5, height))
        if "T" in slabs:
            bars.append((left - 275, height - self.bar, right + 275, height))
        if "f" in slabs:
            bars.append((left - (275 if base == "I" else 330), 0, right + (275 if base == "I" else 290), self.bar))
        return [step for x0, y0, x1, y1 in bars for step in
                (("moveTo", [(x0, y0)]), ("lineTo", [(x0, y1)]), ("lineTo", [(x1, y1)]), ("lineTo", [(x1, y0)]),
                 ("closePath", []))]


def style_names(source, style):
    """The names of one style. Old apps know four styles in a family, so the others carry their weight in its name."""
    label = style.replace("Italic", " Italic").strip()
    names = {"copyright": source["name"].getDebugName(0), "familyName": "Beonux Sans Mono", "styleName": label,
             "uniqueFontIdentifier": f"BeonuxSansMono-{style}-0.0.1", "fullName": f"Beonux Sans Mono {label}",
             "version": "Version 0.0.1", "psName": f"BeonuxSansMono-{style}",
             "licenseDescription": source["name"].getDebugName(13), "licenseInfoURL": source["name"].getDebugName(14)}
    if style not in GROUPED:
        names |= {"familyName": f"Beonux Sans Mono {label.removesuffix(' Italic')}",
                  "styleName": "Italic" if style.endswith("Italic") else "Regular",
                  "typographicFamily": "Beonux Sans Mono", "typographicSubfamily": label}
    return names


def drawings(cut):
    """Every character of the master in its cell, the box drawings, and which character has which."""
    glyphs, cmap = {".notdef": TTGlyphPen(None).glyph()}, {}
    for code, name in sorted(cut.names.items()):
        cmap[code] = name if name not in glyphs else f"u{code:04X}"
        glyphs[cmap[code]] = cut.glyph(name, code)
    for code, glyph in box_glyphs(CELL, ASCENT, DESCENT).items():
        cmap[code] = f"u{code:04X}"
        glyphs[cmap[code]] = glyph
    return glyphs, cmap


def set_weight(builder, source, weight, italic):
    """The marks by which programs know a bold and an italic font, and that every character is as wide as the others."""
    selection = 0x01 * italic | 0x20 * (weight == 700) or 0x40
    builder.setupOS2(version=4, sTypoAscender=ASCENT, sTypoDescender=DESCENT, usWinAscent=ASCENT, usWinDescent=-DESCENT,
                     usWeightClass=weight, fsType=0, fsSelection=selection | 0x80, xAvgCharWidth=CELL,
                     sxHeight=source["OS/2"].sxHeight, sCapHeight=source["OS/2"].sCapHeight)
    builder.font["OS/2"].panose.bFamilyType = 2
    builder.font["OS/2"].panose.bProportion = 9
    script_metrics(builder.font)
    builder.setupPost(isFixedPitch=1, italicAngle=-9.4 * italic)
    builder.font["head"].macStyle = 1 * (weight == 700) | 2 * italic


def build_style(source, style, output):
    """Write one static font with every character of the master plus the box drawings."""
    weight, italic = STYLES[style]
    glyphs, cmap = drawings(Cut(source, weight, italic))
    builder = FontBuilder(EM, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    table = builder.font["glyf"]
    builder.setupHorizontalMetrics({n: (CELL, getattr(table[n], "xMin", 0)) for n in glyphs})
    builder.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
    builder.setupNameTable(style_names(source, style))
    set_weight(builder, source, weight, italic)
    builder.font["head"].created = builder.font["head"].modified = source["head"].modified
    builder.font.recalcTimestamp = False
    builder.save(output / f"BeonuxSansMono-{style}.ttf")


def main(sans, output):
    """Build six weights, upright and italic."""
    output.mkdir(parents=True, exist_ok=True)
    for style, (_, italic) in STYLES.items():
        name = "beonux-sans-italic.ttf" if italic else "beonux-sans.ttf"
        build_style(TTFont(sans / name), style, output)


def command():
    """Read the folders from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sans", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    main(arguments.sans, arguments.output)


if __name__ == "__main__":
    command()
