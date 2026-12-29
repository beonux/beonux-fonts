"""Beonux Serif: its names and licence, its place beside Beonux Sans, its x, and the code that builds it."""
import importlib.util
import itertools
import shutil
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest import mock

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from programs import start

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "fonts/beonux-serif"
sys.path.insert(0, str(ROOT / "scripts"))
import serif_facts  # noqa: E402
import serif_outlines  # noqa: E402

ENDINGS = ("", "-italic")
WEIGHTS = ["Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black"]
NOTICES = {0, 7, 10}  # who made the source, whose mark its name is, and what it was adapted from


def builder():
    """The build script as a module."""
    spec = importlib.util.spec_from_file_location("build_serif", ROOT / "scripts/build-serif-font.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rings(font, char, **place):
    """How many contours a letter has."""
    pen = DecomposingRecordingPen(font.getGlyphSet(location=place))
    pen.glyphSet[font.getBestCmap()[ord(char)]].draw(pen)
    return sum(operation == "closePath" for operation, _ in pen.value)


class TestSerif(unittest.TestCase):
    """What a person sees, and what the licence asks for."""

    def test_the_reserved_word_is_only_in_the_notices(self):
        """Adobe keeps the word Source for itself. The credit, the trade mark notice and the licence stay."""
        for path in [*FOLDER.glob("*.ttf"), *(ROOT / "fonts/web").glob("beonux-serif*")]:
            with self.subTest(path.name), TTFont(path) as font:
                names = font["name"]
                self.assertEqual([r.toUnicode() for r in names.names if r.nameID not in NOTICES
                                  and "source" in r.toUnicode().lower()], [])
                self.assertIn("Reserved Font Name", names.getDebugName(0))
                self.assertIn("Adobe", names.getDebugName(7))
                self.assertIn("SIL Open Font License", names.getDebugName(13))
        self.assertIn("Reserved Font Name", (FOLDER / "OFL.txt").read_text(encoding="utf-8"))

    def test_a_change_of_font_moves_no_line(self):
        """Capitals and lines are as high as in Beonux Sans, in every weight."""
        with TTFont(ROOT / "fonts/beonux-sans/beonux-sans.ttf") as sans:
            for path in FOLDER.glob("*.ttf"):
                with TTFont(path) as font:
                    self.assertEqual(serif_facts.line_of(font), serif_facts.line_of(sans), path.name)
                    moved = {r.ValueTag for r in font["MVAR"].table.ValueRecord} & {"hasc", "hdsc", "hlgp", "hcla", "hcld"}
                    self.assertEqual(moved, set())

    def test_eight_weights_have_names_and_grow_darker(self):
        """Every app lists them, and each is darker than the one before."""
        for cut, ending in itertools.product(("", "-display"), ENDINGS):
            with self.subTest(cut + ending), TTFont(FOLDER / f"beonux-serif{cut}{ending}.ttf") as font:
                names, ink = font["name"], []
                self.assertEqual(names.getDebugName(1), "Beonux Serif" + " Display" * bool(cut))
                wanted = [(w + " Italic" * bool(ending)).replace("Regular Italic", "Italic") for w in WEIGHTS]
                self.assertEqual([names.getDebugName(i.subfamilyNameID) for i in font["fvar"].instances], wanted)
                for one in font["fvar"].instances:
                    pen = AreaPen(font.getGlyphSet(location=one.coordinates))
                    for letter in "Hamburgefonstiv":
                        pen.glyphSet[letter].draw(pen)
                    ink.append(abs(pen.value))
                self.assertGreater(min(b / a for a, b in itertools.pairwise(ink)), 1.05)

    def test_only_the_latin_x_of_titles_is_open(self):
        """The four arms belong to titles. Text, Greek, Cyrillic and the multiplication sign keep whole letters."""
        for ending in ENDINGS:
            with (TTFont(FOLDER / f"beonux-serif{ending}.ttf") as text,
                  TTFont(FOLDER / f"beonux-serif-display{ending}.ttf") as title):
                self.assertEqual([rings(title, c) - rings(text, c) for c in "XxΧχХх×"], [1, 1, 0, 0, 0, 0, 0])
                for weight in (200, 400, 900):
                    ours, theirs = (f.getGlyphSet(location={"wght": weight, "opsz": 48}) for f in (title, text))
                    for name in ("X", "x"):
                        self.assertAlmostEqual(ours[name].width, theirs[name].width, delta=4)  # of 2048

    def test_the_x_stays_open_between_the_drawn_weights(self):
        """No weight or size that a person can choose closes it."""
        for ending in ENDINGS:
            with TTFont(FOLDER / f"beonux-serif-display{ending}.ttf") as font:
                for name in ("X", "x"):
                    glyph = font["glyf"][name]
                    for weight, size in itertools.product((-1, -.5, 0, .25, .5, .75, 1), (-1, 0, .5, 1)):
                        points = serif_outlines.drawing(font, name, {"wght": weight, "opsz": size})[:-4]
                        arms = serif_outlines.contours(points, glyph.flags, glyph.endPtsOfContours)[-4:]
                        found = serif_outlines.opening_of(serif_outlines.on_grid(arms))
                        self.assertGreaterEqual(found, 25, (ending, name, weight, size))

    def test_the_serif_has_every_european_letter_and_currency(self):
        """A page in any of them needs no second font."""
        letters = "ÀÆÇÐÉÑÖØŒÞßẞĄČĎĘĞĦŁŇŐŘŞŤŮŴŶŹΑΩαωάώЂЇЉЎАЯаяёџ" + "$¢£¥€₹₽₩₿₺₫₴₦" + "“”„‘’«»–—…№½⅓→"
        for path in FOLDER.glob("*.ttf"):
            with TTFont(path) as font:
                self.assertEqual([c for c in letters if ord(c) not in font.getBestCmap()], [], path.name)

    def test_the_left_edge_of_every_serif_letter_is_the_one_in_the_table(self):
        """FreeType moves a letter whose edge is another one."""
        for path in FOLDER.glob("*.ttf"):
            with TTFont(path) as font:
                wrong = [n for n in font.getGlyphOrder() if font["hmtx"][n][1] != getattr(font["glyf"][n], "xMin", 0)]
                self.assertEqual(wrong, [], path.name)

    def test_the_web_files_are_the_same_fonts(self):
        """A website shows the letters that Lean checked."""
        for path in FOLDER.glob("*.ttf"):
            with TTFont(path) as font, TTFont(ROOT / f"fonts/web/{path.stem}.woff2") as web:
                self.assertEqual(web.getBestCmap(), font.getBestCmap())
                self.assertEqual(web["hmtx"].metrics, font["hmtx"].metrics)
                for name in font.getGlyphOrder():
                    self.assertEqual(web["glyf"][name], font["glyf"][name], name)
                    self.assertEqual(web["gvar"].variations.get(name), font["gvar"].variations.get(name), name)


class TestBuild(unittest.TestCase):
    """The code, on a small copy of the source: a few letters on its grid of 1000."""

    @classmethod
    def setUpClass(cls):
        """Build all four files once from the small copy."""
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.small, cls.output, cls.web = (Path(cls.folder.name) / n for n in ("small", "output", "web"))
        cls.small.mkdir()
        cls.module, sources = builder(), {}
        options = Options(layout_features=[], name_IDs=["*"], notdef_outline=True, glyph_names=True)
        for italic, ending in enumerate(ENDINGS):
            font = TTFont(FOLDER / f"beonux-serif{ending}.ttf")
            subsetter = Subsetter(options)
            subsetter.populate(text="HoXxΧχХх")
            subsetter.subset(font)
            font["head"].unitsPerEm = 2224
            scale_upem(font, 1000)
            path = cls.small / f"small{ending}.ttf"
            font.save(path)
            sources[bool(italic)] = (path.name, sha256(path.read_bytes()).hexdigest())
        cls.sources = mock.patch.object(cls.module, "SOURCES", sources)
        with cls.sources:
            cls.module.build(cls.small, cls.output, cls.web)

    def test_every_serif_file_is_built(self):
        """Four fonts, and four for websites, with capitals as high as in Beonux Sans."""
        self.assertEqual(sorted(p.stem for p in self.output.iterdir()), sorted(p.stem for p in self.web.iterdir()))
        self.assertEqual(len(list(self.output.iterdir())), 4)
        for path in self.output.iterdir():
            with TTFont(path) as font:
                self.assertAlmostEqual(font["glyf"]["H"].yMax, 1490, delta=2)
                self.assertEqual(font["OS/2"].achVendID, "BNUX")

    def test_the_openings_are_golden(self):
        """Lean checks this for the real files. Here every weight and size of the small ones is measured."""
        for path in self.output.glob("*display*"):
            with TTFont(path) as font:
                facts = list(serif_facts.serif_openings(font))
                self.assertEqual(len(facts), 18)
                for power, stroke, opening in facts:
                    wanted = max(stroke / serif_outlines.PHI ** power, 1000 * serif_outlines.OPENING)
                    self.assertAlmostEqual(opening, wanted, delta=1000)

    def test_no_folder_for_websites_makes_no_website_files(self):
        """They are written only when asked for. An altered source is refused."""
        with tempfile.TemporaryDirectory() as folder, self.sources:
            only = {True: self.module.SOURCES[True]}
            with (mock.patch.object(self.module, "SOURCES", only),
                  mock.patch.object(self.module, "CUTS", {"Beonux Serif": (8, 14, 60)}),
                  mock.patch.object(sys, "argv", ["build", str(self.small), folder])):
                self.module.main()
            self.assertEqual([p.name for p in Path(folder).iterdir()], ["beonux-serif-italic.ttf"])
            (self.small / "changed.ttf").write_bytes(b"not the pinned file")
            with (mock.patch.object(self.module, "SOURCES", {False: ("changed.ttf", "0")}),
                  self.assertRaisesRegex(ValueError, "pinned")):
                self.module.build(self.small, Path(folder))
            shutil.copy(self.small / "changed.ttf", self.small / "SourceSerif4Variable-Roman.ttf")
            with self.assertRaisesRegex(ValueError, "pinned Source Serif 4.005 master"):
                start("build-serif-font", self.small, folder)

    def test_a_cut_that_misses_an_arm_is_refused(self):
        """A square is crossed once by a line through it, and not by one beside it."""
        corners = [(0, 0), (10, 0), (10, 10), (0, 10)]
        square = [(corners[i - 1], corners[i]) for i in range(4)]
        kept, _ = serif_outlines.cut(square, (0, 4), (0, 1))
        self.assertEqual({round(p[1], 6) for part in kept for p in part}, {4, 10})
        with self.assertRaisesRegex(ValueError, "once"):
            serif_outlines.cut(square, (0, 20), (0, 1))

    def test_a_font_that_disagrees_with_itself_is_refused(self):
        """Some systems read one table for the line, and some the other."""
        with TTFont(FOLDER / "beonux-serif.ttf") as font:
            font["hhea"].ascent += 1
            with self.assertRaisesRegex(ValueError, "disagree"):
                serif_facts.line_of(font)


if __name__ == "__main__":
    unittest.main()
