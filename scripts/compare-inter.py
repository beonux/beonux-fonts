"""Check that a line set in Inter 4.1 breaks at the same words in Beonux Sans.

    compare-inter.py INTER_DIRECTORY SANS_DIRECTORY

A program lays out a line from four things: which drawing stands for a character, how wide it is, and the rules for
exchanging and for kerning drawings. If all four are the same, every line is as long as before.
"""
import argparse
from pathlib import Path

from fontTools.misc.xmlWriter import XMLWriter
from fontTools.ttLib import TTFont

WEIGHTS = (100, 250, 400, 550, 700, 900)
SIZES = (14, 20, 26, 32)
# Private numbers that Beonux Sans leaves out on purpose, so that a copied text keeps its signs.
PRIVATE = range(0xE000, 0xF900)


class Lines(list):
    """Takes what a table says about itself."""

    def write(self, data):
        """Keep one piece."""
        self.append(data)


def rules(font, table):
    """All that a table says, with the names of the drawings instead of their numbers."""
    said = Lines()
    font[table].toXML(XMLWriter(said), font)
    return said


def characters(inter, sans):
    """The characters of both fonts. None of Inter may be missing, and each has the drawing with the same name."""
    theirs, ours = inter.getBestCmap(), sans.getBestCmap()
    public = [code for code in theirs if code not in PRIVATE]
    other = [f"U+{code:04X}" for code in public if ours.get(code) != theirs[code]]
    assert not other, f"another drawing or none: {other}"
    return {code: theirs[code] for code in public}


def compare(inter, sans):
    """Compare one pair of fonts. Returns how many widths there were."""
    names = characters(inter, sans)
    for table in ("GPOS", "GSUB"):
        assert rules(inter, table) == rules(sans, table), f"another {table}"
    places = [{"wght": weight, "opsz": size} for weight in WEIGHTS for size in SIZES]
    for place in places:
        theirs, ours = (font.getGlyphSet(location=place) for font in (inter, sans))
        other = {f"U+{code:04X}": (theirs[name].width, ours[name].width) for code, name in names.items()
                 if abs(theirs[name].width - ours[name].width) > .01}
        assert not other, f"another width at {place}: {other}"
    return len(names) * len(places)


def main():
    """Compare the upright and the italic font."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inter", type=Path)
    parser.add_argument("sans", type=Path)
    args = parser.parse_args()
    for theirs, ours in (("InterVariable", "beonux-sans"), ("InterVariable-Italic", "beonux-sans-italic")):
        with TTFont(args.inter / f"{theirs}.woff2") as inter, TTFont(args.sans / f"{ours}.ttf") as sans:
            print(f"{ours}: {compare(inter, sans)} widths, the kerning and the exchanges are those of Inter 4.1")


if __name__ == "__main__":
    main()
