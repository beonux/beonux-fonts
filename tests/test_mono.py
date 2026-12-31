"""Beonux Sans Mono: six weights that every app lists, one cell, and the code that builds them."""
import importlib.util
import itertools
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from fontTools.pens.areaPen import AreaPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from programs import start

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "fonts/beonux-sans-mono"
sys.path.insert(0, str(ROOT / "scripts"))
import box_glyphs  # noqa: E402
import type_proportions  # noqa: E402

WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "Semibold": 600, "Bold": 700, "Heavy": 800}


def builder():
    """The build script as a module."""
    spec = importlib.util.spec_from_file_location("build_mono", ROOT / "scripts/build-mono-font.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestMono(unittest.TestCase):
    """What a person sees in a terminal and in a font menu."""

    def test_six_weights_have_italics_and_grow_darker(self):
        """Each has its own name and number, all in one family, and each is darker than the one before."""
        for italic in (False, True):
            ink = []
            for name, weight in WEIGHTS.items():
                style = (name + "Italic" * italic).replace("RegularItalic", "Italic")
                with self.subTest(style), TTFont(FOLDER / f"BeonuxSansMono-{style}.ttf") as font:
                    names = font["name"]
                    self.assertEqual(names.getBestFamilyName(), "Beonux Sans Mono")
                    self.assertEqual(names.getBestSubFamilyName().replace(" ", ""), style)
                    self.assertIn(names.getDebugName(2), {"Regular", "Italic", "Bold", "Bold Italic"})
                    self.assertEqual(font["OS/2"].usWeightClass, weight)
                    self.assertEqual(bool(font["OS/2"].fsSelection & 1), italic)
                    pen = AreaPen(font.getGlyphSet())
                    for letter in "Hamburgefonstiv":
                        pen.glyphSet[letter].draw(pen)
                    ink.append(abs(pen.value))
            self.assertGreater(min(b / a for a, b in itertools.pairwise(ink)), 1.05, ink)

    def test_every_style_has_the_same_characters(self):
        """A bold word never falls back to another font."""
        for italic in ("", "Italic"):
            found = []
            for name in WEIGHTS:
                with TTFont(FOLDER / f"BeonuxSansMono-{(name + italic).replace('RegularItalic', 'Italic')}.ttf") as font:
                    found.append(set(font.getBestCmap()))
            self.assertTrue(all(one == found[0] for one in found))


class TestBuild(unittest.TestCase):
    """The code, on a few letters of Beonux Sans."""

    def few_letters(self, text, folder):
        """Beonux Sans with these letters only."""
        folder.mkdir()
        for ending in ("", "-italic"):
            font = TTFont(ROOT / f"fonts/beonux-sans/beonux-sans{ending}.ttf")
            subsetter = Subsetter(Options(layout_features=["*"], name_IDs=["*"], notdef_outline=True, glyph_names=True))
            subsetter.populate(text=text, glyphs=["l", "zero.slash"])  # the builder asks for these by name
            subsetter.subset(font)
            font.save(folder / f"beonux-sans{ending}.ttf")

    def compare_with_release(self, path):
        """Every letter is drawn as in the font of the release."""
        with TTFont(path) as font, TTFont(FOLDER / path.name) as release:
            for code, name in font.getBestCmap().items():
                self.assertEqual(font["glyf"][name], release["glyf"][release.getBestCmap()[code]], (path.name, name))

    def test_a_small_font_is_built(self):
        """Letters with slabs, with an accent, a fraction, a space and a wide sign, all in one cell, in twelve styles."""
        module = builder()
        text = "HlIijȷrtfsémW%½0- 8"
        with tempfile.TemporaryDirectory() as folder:
            small, output = Path(folder) / "small", Path(folder) / "output"
            self.few_letters(text, small)
            styles = {"Medium": (500, False), "BoldItalic": (700, True)}
            with mock.patch.object(module, "STYLES", styles), mock.patch.object(sys, "argv", ["build", str(small), str(output)]):
                module.command()
            for style, (weight, _) in styles.items():
                with TTFont(output / f"BeonuxSansMono-{style}.ttf") as font:
                    self.assertEqual({width for width, _ in font["hmtx"].metrics.values()}, {module.CELL})
                    self.assertLessEqual({ord(c) for c in text}, set(font.getBestCmap()))
                    self.assertEqual(font["OS/2"].usWeightClass, weight)
            start("build-mono-font", small, Path(folder) / "all")
            self.assertEqual({path.stem.partition("-")[2] for path in (Path(folder) / "all").iterdir()}, set(module.STYLES))
            for path in output.iterdir():
                self.assertEqual((Path(folder) / "all" / path.name).read_bytes(), path.read_bytes(), path.name)
            for path in (Path(folder) / "all").iterdir():
                self.compare_with_release(path)

    def test_box_lines_meet_squarely(self):
        """How far a rail runs past the centre, for a plain line, a crossing with one line and one with two."""
        self.assertEqual(box_glyphs.rail_start("l", 0, {"l": "LIGHT"}), 0)
        self.assertEqual(box_glyphs.rail_start("l", 0, {"l": "LIGHT", "u": "HEAVY"}), box_glyphs.HEAVY / 2)
        half = box_glyphs.LIGHT / 2
        double = {"l": "SINGLE", "u": "DOUBLE"}
        self.assertEqual(box_glyphs.rail_start("l", 0, double), box_glyphs.LIGHT + half)
        self.assertEqual(box_glyphs.rail_start("l", 0, {**double, "d": "DOUBLE"}), half - box_glyphs.LIGHT)
        self.assertEqual(box_glyphs.rail_start("l", 0, {**double, "r": "SINGLE"}), 0)
        self.assertEqual(box_glyphs.arms("BOX DRAWINGS LIGHT ARC DOWN AND RIGHT"), {"d": "LIGHT", "r": "LIGHT"})


class TestProportions(unittest.TestCase):
    """The size of small raised and lowered figures."""

    def test_the_script_square_is_golden_and_the_places_stay(self):
        """A font that has places for them keeps those. One without gets golden ones."""
        kept = SimpleNamespace(ySuperscriptYOffset=700, ySubscriptYOffset=140)
        empty = SimpleNamespace(ySuperscriptYOffset=0, ySubscriptYOffset=0)
        for metrics in (kept, empty):
            type_proportions.script_metrics({"OS/2": metrics, "head": SimpleNamespace(unitsPerEm=2048)})
            self.assertEqual((metrics.ySubscriptXSize, metrics.ySuperscriptYSize), (1266, 1266))
        self.assertEqual((kept.ySuperscriptYOffset, kept.ySubscriptYOffset), (700, 140))
        self.assertEqual((empty.ySuperscriptYOffset, empty.ySubscriptYOffset), (782, 391))


if __name__ == "__main__":
    unittest.main()
