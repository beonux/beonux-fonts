"""The build of Beonux Sans and the script that verifies it, on a small stand-in for the Inter masters."""
import json
import re
import tempfile
import unicodedata
import unittest
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest import mock

from fontTools.ttLib import TTFont
from programs import ENDINGS, FONTS, LETTERS, ROOT, load, small, start

WORDS = "ẊÉẋéẌẍǄǅǆǇǈǉǊǋǌǱǲǳİŽẂẅℓ\u00a0 0123456789:%" + "XxΧХхⅩⅹ×" + "łŀƚɫɬƓ"
FILES = {f"beonux-sans{role}{ending}.{kind}" for role in ("", "-caption", "-compact") for ending in ENDINGS
         for kind in ("ttf", "woff2")}
FILES |= {f"BeonuxSans-{cut}.ttf" for cut in ("Regular", "Bold", "SemiBold", "Italic", "BoldItalic")}


def master(source, target):
    """Turn Beonux Sans back into what the build expects: names of Inter, its l without a tail, and no letter U+01C4."""
    labels = (ROOT / "docs/typography-labels.tsv").read_text(encoding="utf-8")
    small(source, target, LETTERS + WORDS.replace("Ǆ", "") + re.sub(r"\s", " ", labels), ["uni04CF", "l.ss02", "G.1", "one", "period", "colon.case", "rrthook"])
    font = TTFont(target, recalcTimestamp=False)
    for table in font["cmap"].tables:
        table.cmap.update({0xE092: "colon.case", 0xE05D: "rrthook"})
    font["glyf"]["l"] = deepcopy(font["glyf"]["uni04CF"])
    font["gvar"].variations["l"] = deepcopy(font["gvar"].variations["uni04CF"])
    for name in ("uni0425", "uni2179", "romanten"):
        for part in font["glyf"][name].components:
            part.glyphName = {"Chi": "X", "uni0445": "x"}.get(part.glyphName, part.glyphName)
    for record in font["name"].names:
        record.string = record.toUnicode().replace("BeonuxSans", "InterVariable").replace("Beonux Sans", "Inter Variable")
    font.flavor = "woff2"
    font.save(target)
    font.close()


class Shaper:
    """A stand-in for HarfBuzz: one glyph with its width for each character, and one fault if a test asks for it."""

    def __init__(self, fault=None):
        """Remember the fault, and open each font only once."""
        self.fault, self.fonts = fault, {}

    def opened(self, path):
        """The names and the widths of a font."""
        if path not in self.fonts:
            with TTFont(path) as font:
                self.fonts[path] = font.getBestCmap(), font["hmtx"].metrics
        return self.fonts[path]

    def __call__(self, command, text):
        """Answer as `hb-shape --output-format=json` does."""
        assert command[0] == "hb-shape" and text
        words, features = unicodedata.normalize("NFC", command[2]), command[-1]
        names, metrics = self.opened(command[1])
        found = [names.get(ord(char), ".notdef") for char in words]
        if self.fault == "accent" and words != command[2]:
            found.append("acutecomb")
        if "tnum" in features:  # figures that share one width, unless the fault is that they do not
            return json.dumps([{"g": name, "ax": 1000 + (self.fault == "clock" and name == "one")} for name in found])
        return json.dumps([{"g": name, "ax": metrics.get(name, (0,))[0]} for name in found])


class TestSans(unittest.TestCase):
    """Build once, then look at the files."""

    @classmethod
    def setUpClass(cls):
        """Draw the small masters, name them as the pinned ones, and build."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.masters, cls.output = (Path(folder.name) / name for name in ("masters", "output"))
        sources = {}
        for style, ending, name in (("Regular", "", "InterVariable"), ("Italic", "-italic", "InterVariable-Italic")):
            path = cls.masters / f"{name}.woff2"
            master(FONTS / f"beonux-sans/beonux-sans{ending}.ttf", path)
            sources[style] = path.name, sha256(path.read_bytes()).hexdigest()
        module = load("build-sans-font")
        with mock.patch.object(module, "SOURCES", sources):
            module.build(cls.masters, cls.output)

    def built(self, name):
        """Open one of the built fonts, and close it after the test."""
        font = TTFont(self.output / name)
        self.addCleanup(font.close)
        return font

    def verify(self, fault=None):
        """Run the script that compares the fonts with their masters, with the stand-in for HarfBuzz."""
        with mock.patch("subprocess.check_output", Shaper(fault)):
            return start("verify-sans-font", self.masters, self.output)

    def test_every_file_is_built(self):
        """Three sizes in two formats, and the cuts for print, each under its own name."""
        self.assertEqual({path.name for path in self.output.iterdir()}, FILES)
        for name, family, style in (("beonux-sans.ttf", "Beonux Sans", "Regular"),
                                    ("beonux-sans-italic.woff2", "Beonux Sans", "Italic"),
                                    ("beonux-sans-compact.ttf", "Beonux Sans Compact", "Regular"),
                                    ("beonux-sans-caption-italic.ttf", "Beonux Sans Caption", "Italic"),
                                    ("BeonuxSans-SemiBold.ttf", "Beonux Sans", "SemiBold")):
            names = self.built(name)["name"]
            self.assertEqual((names.getDebugName(1), names.getDebugName(2)), (family, style), name)
            self.assertEqual([r.toUnicode() for r in names.names if r.nameID != 0 and "Inter" in r.toUnicode()
                              and r.nameID >= 256], [], name)

    def test_each_size_has_the_axes_it_needs(self):
        """The main font keeps both, the companions their weight, and a cut for print has none."""
        for name, axes in (("beonux-sans.ttf", {"opsz", "wght"}), ("beonux-sans-caption.ttf", {"wght"})):
            self.assertEqual({axis.axisTag for axis in self.built(name)["fvar"].axes}, axes)
        for cut, weight in (("Regular", 400), ("Bold", 700), ("SemiBold", 600), ("BoldItalic", 700)):
            font = self.built(f"BeonuxSans-{cut}.ttf")
            self.assertNotIn("fvar", font)
            self.assertEqual(font["OS/2"].usWeightClass, weight)

    def test_letters_that_look_alike_have_their_own_drawing(self):
        """l has a tail and G a spur. The letters that only look like an X have a drawing of their own."""
        font = self.built("beonux-sans.ttf")
        names, glyphs = font.getBestCmap(), font["glyf"]
        self.assertEqual([names[ord(c)] for c in "lGH"], ["l", "G", "H"])
        self.assertEqual(glyphs["G"], glyphs["G.1"])
        self.assertEqual([len(glyphs[name].coordinates) for name in ("l", "l.ss02", "uni04CF")], [16, 16, 4])
        self.assertEqual([part.glyphName for part in glyphs["uni01C4"].components], ["D", "Zcaron"])
        self.assertEqual(names[0x1C4], "uni01C4")
        self.assertEqual(font["hmtx"]["uni01C4"], font["hmtx"]["uni01F1"])
        for name, own, other in (("uni0425", "Chi", "X"), ("romanten", "Chi", "X"), ("uni2179", "uni0445", "x")):
            self.assertEqual([part.glyphName for part in glyphs[name].components], [own])
            self.assertEqual(glyphs[own], glyphs[other])

    def test_a_bar_through_the_l_moves_with_its_stem(self):
        """The dot of the ŀ stands beside the letter and stays. No width changes."""
        before, after = TTFont(self.masters / "InterVariable.woff2"), self.built("beonux-sans.ttf")
        self.addCleanup(before.close)
        shift = after["glyf"]["l"].xMin - before["glyf"]["l"].xMin
        self.assertLess(shift, 0)
        for name, step in (("lslash", shift), ("uni019A", shift), ("lmidtilde", shift), ("ldot", 0)):
            places = [font["glyf"][name].components[1].x for font in (before, after)]
            self.assertEqual(places[1] - places[0], step, name)
            self.assertEqual(before["hmtx"][name][0], after["hmtx"][name][0], name)

    def test_a_raised_colon_is_still_a_colon_in_a_pdf(self):
        """It has no number of its own that a PDF could keep instead. A sign that nothing else names keeps its one."""
        for name in ("beonux-sans.ttf", "BeonuxSans-Regular.ttf", "beonux-sans-compact-italic.ttf"):
            font = self.built(name)
            self.assertIn("colon.case", font.getGlyphOrder(), name)
            private = {code: sign for code, sign in font.getBestCmap().items() if 0xE000 <= code <= 0xF8FF}
            self.assertEqual(private, {0xE05D: "rrthook"}, name)

    def test_small_text_is_wider_and_compact_text_narrower(self):
        """Caption is more open than the main size, Compact is narrower, and an accent moves with its letter."""
        plain, caption, compact = (self.built(f"beonux-sans{role}.ttf") for role in ("", "-caption", "-compact"))
        for name in ("a", "H", "M"):
            self.assertEqual(caption["hmtx"][name][0], plain["hmtx"][name][0] + 24)
            self.assertLess(compact["hmtx"][name][0], plain["hmtx"][name][0])
        self.assertEqual([font["hmtx"]["space"][0] - plain["hmtx"]["space"][0] for font in (caption, compact)], [12, -40])
        self.assertEqual(caption["hmtx"]["zero"], plain["hmtx"]["zero"])
        for char, base in ("ẂW", "ẅw"):
            name = compact.getBestCmap()[ord(char)]
            self.assertEqual(compact["hmtx"][name], compact["hmtx"][base])
            inner = [(font["glyf"][base].xMax - font["glyf"][base].xMin) for font in (plain, compact)]
            self.assertAlmostEqual(inner[1] / inner[0], .9, places=2)
            marks = [font["glyf"][name].components[1].x for font in (plain, compact)]
            self.assertAlmostEqual(marks[0] - marks[1], (inner[0] - inner[1]) / 2, delta=1)

    def test_an_altered_master_is_refused(self):
        """The program itself asks for the pinned Inter files, which these are not."""
        with self.assertRaisesRegex(ValueError, "pinned Inter 4.1 Regular master"):
            start("build-sans-font", self.masters, self.output)

    def test_the_fonts_are_verified(self):
        """Every combination passes, and a label is shorter in Compact."""
        said = self.verify()
        self.assertIn("40 style, weight and optical-size combinations passed", said)
        widths = [tuple(map(float, found)) for found in re.findall(r": ([\d.]+) → ([\d.]+) px", said)]
        self.assertGreater(len(widths), 10)
        self.assertTrue(all(compact < wide for wide, compact in widths))
        fits = [sum(pair[i] <= 144 for pair in widths) for i in (0, 1)]
        self.assertIn(f"Sans {fits[0]}, Compact {fits[1]}", said)

    def test_faults_of_shaping_are_found(self):
        """An accent that is not joined to its letter, and a clock whose width changes with the time."""
        for fault, words in (("accent", "NON"), ("clock", "wght=100")):
            with self.assertRaisesRegex(AssertionError, words):
                self.verify(fault)

    def test_a_changed_x_is_found(self):
        """Reading text has the whole x of the master. Rounding may move a point by one unit, not by two."""
        path = self.output / "beonux-sans.ttf"
        before = path.read_bytes()
        self.addCleanup(path.write_bytes, before)
        with TTFont(path) as font:
            font["glyf"]["x"].coordinates[0] = font["glyf"]["x"].coordinates[0][0], 2
            font.save(path)
        with self.assertRaisesRegex(AssertionError, "'x'"):
            self.verify()


class TestDrawing(unittest.TestCase):
    """How far each letter is redrawn, on a square of 100 units."""

    def moved(self, name, points, caption=False):
        """The steps by which the points move, without those that stay."""
        after = load("sans_outlines").optical_points(points, name, caption)
        return {i: (round(x - a, 3), round(y - b, 3)) for i, ((a, b), (x, y)) in enumerate(zip(points, after))
                if (round(x - a, 3), round(y - b, 3)) != (0, 0)}

    def test_the_dot_grows_at_its_corners_only(self):
        """The four outermost points stay, so its size does too."""
        points = [(0, 50), (25, 75), (50, 100), (100, 50), (75, 25), (50, 0)]
        self.assertEqual(self.moved("period", points), {1: (-1.5, 1.5), 4: (1.5, -1.5)})

    def test_openings_grow_more_in_small_text(self):
        """The arm of the e is drawn back, the one of the a moves inwards, and the rest of the letter stays."""
        points = [(0, 0), (100, 25), (100, 100), (0, 73), (50, 50)]
        self.assertEqual(self.moved("e", points), {1: (-6.5, -2.8)})
        self.assertEqual(self.moved("e", points, caption=True), {1: (-10, -2.8)})
        self.assertEqual(self.moved("a", points), {3: (4, 0)})
        self.assertEqual(self.moved("a", points, caption=True), {3: (6.6, 0)})

    def test_one_point_of_a_letter_moves(self):
        """The leg of the R, the spur of the G and the flag of the one. Another letter stays as it is."""
        points = [(0, 0), (100, 0), (100, 100), (0, 100), (50, 50), (40, 50), (60, 80)]
        self.assertEqual(self.moved("R", points), {3: (0, 5.5)})
        self.assertEqual(self.moved("G.1", points), {3: (3.2, 0)})
        self.assertEqual(self.moved("one", points), {5: (0, 6)})
        self.assertEqual(self.moved("H", points), {})


if __name__ == "__main__":
    unittest.main()
