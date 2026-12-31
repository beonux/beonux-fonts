"""A line set in Inter breaks at the same words in Beonux Sans: the comparison, and the drawing within a width."""
import tempfile
import unittest
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from programs import FONTS, load, start

PLACES = [{"wght": weight, "opsz": size} for weight in (100, 400, 900) for size in (14, 32)]


def ink(font, name, place):
    """Where the drawing begins and ends, and how wide its place is."""
    glyphs = font.getGlyphSet(location=place)
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds[0], pen.bounds[2], glyphs[name].width


class TestReleasedLetters(unittest.TestCase):
    """The l and the G as they are in the finished files."""

    def test_the_tail_stays_within_the_width_of_the_plain_l(self):
        """The stem stands a little further to the left, and the tail ends in front of the next letter."""
        for ending in ("", "-italic"):
            with TTFont(FONTS / f"beonux-sans/beonux-sans{ending}.ttf") as font:
                for place in PLACES:
                    (left, right, width), plain, tailed = (ink(font, name, place) for name in ("l", "uni04CF", "l.ss02"))
                    self.assertAlmostEqual(width, plain[2], delta=.01)
                    if ending:  # the slanted stem reaches further to both sides than its foot
                        continue
                    self.assertTrue(0 < left < plain[0])
                    # As much room behind the tail as the wide drawing has.
                    self.assertAlmostEqual(width - right, tailed[2] - tailed[1], delta=2)

    def test_the_golden_ratio_shares_the_room_that_is_lost(self):
        """The tail gives the larger part, and the space in front of the stem the smaller one."""
        with TTFont(FONTS / "beonux-sans/beonux-sans.ttf") as font:
            for place in PLACES:
                now, tailed = (ink(font, name, place) for name in ("l", "l.ss02"))
                front = tailed[0] - now[0]
                tail = tailed[1] - now[1] - front
                self.assertAlmostEqual(front + tail, tailed[2] - now[2], delta=2)
                self.assertAlmostEqual(front / (front + tail), .382, delta=.04)

    def test_a_bar_moves_with_the_stem(self):
        """The strokes through the l stand where they stood, seen from the stem."""
        glyphs = {}
        with TTFont(FONTS / "beonux-sans/beonux-sans.ttf") as font:
            for name in ("lslash", "uni019A", "lmidtilde", "ldot"):
                glyphs[name] = font["glyf"][name].components[1].x
            shift = font["glyf"]["uni04CF"].xMin - font["glyf"]["l"].xMin
        # The numbers of Inter 4.1. The dot of the ŀ stands beside the letter and stays.
        self.assertEqual(glyphs, {"lslash": -12 - shift, "uni019A": -216 - shift, "lmidtilde": -111 - shift, "ldot": 306})


class TestComparison(unittest.TestCase):
    """compare-inter.py, with Beonux Sans in both places."""

    def setUp(self):
        """Two folders with the same fonts."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.inter, self.sans = (Path(folder.name) / name for name in ("inter", "sans"))
        self.inter.mkdir()
        self.sans.mkdir()
        for theirs, ours in (("InterVariable", "beonux-sans"), ("InterVariable-Italic", "beonux-sans-italic")):
            for path in (self.inter / f"{theirs}.woff2", self.sans / f"{ours}.ttf"):
                path.write_bytes((FONTS / f"beonux-sans/{ours}.ttf").read_bytes())

    def change(self, act):
        """Change the upright font, and compare again."""
        path = self.sans / "beonux-sans.ttf"
        with TTFont(path) as font:
            act(font)
            font.save(path)
        return start("compare-inter", self.inter, self.sans)

    def test_equal_fonts_pass(self):
        """Both say how many widths there were."""
        said = start("compare-inter", self.inter, self.sans)
        self.assertRegex(said, r"beonux-sans: \d{5} widths.*\nbeonux-sans-italic: \d{5} widths")

    def test_a_wider_letter_is_found(self):
        """One unit is enough."""
        def widen(font):
            font["hmtx"]["l"] = font["hmtx"]["l"][0] + 1, font["hmtx"]["l"][1]
        with self.assertRaisesRegex(AssertionError, "another width.*U\\+006C"):
            self.change(widen)

    def test_another_drawing_and_a_missing_one_are_found(self):
        """So was it before: the l had the wide drawing of the feature cv05."""
        def exchange(font):
            for table in font["cmap"].tables:
                table.cmap[ord("l")] = "l.ss02"
        with self.assertRaisesRegex(AssertionError, "U\\+006C"):
            self.change(exchange)

        def forget(font):
            for table in font["cmap"].tables:
                table.cmap.pop(0x1C4, None)
        with self.assertRaisesRegex(AssertionError, "U\\+01C4"):
            self.change(forget)

    def test_a_private_number_may_be_missing(self):
        """Beonux Sans leaves them out on purpose."""
        path = self.inter / "InterVariable.woff2"
        with TTFont(path) as font:
            for table in font["cmap"].tables:
                table.cmap[0xE092] = "colon.case"
            font.save(path)
        self.assertIn("beonux-sans:", start("compare-inter", self.inter, self.sans))

    def test_other_kerning_is_found(self):
        """A pair that is one unit closer."""
        def kern(font):
            pairs = [getattr(table, "ExtSubTable", table) for lookup in font["GPOS"].table.LookupList.Lookup
                     for table in lookup.SubTable]
            first = next(table for table in pairs if table.LookupType == 2 and table.Format == 1)
            first.PairSet[0].PairValueRecord[0].Value1.XAdvance -= 1
        with self.assertRaisesRegex(AssertionError, "another GPOS"):
            self.change(kern)


class TestFitting(unittest.TestCase):
    """The drawing within another width, on a small letter."""

    def test_only_the_tail_gets_shorter(self):
        """The stem keeps its thickness, and what stands above the tail its place."""
        outline = [(90, -8), (40, 0), (20, 20), (20, 100), (40, 100), (40, 60), (40, 30), (50, 15), (80, 0)]
        metrics = [(0, 0), (100, 0), (0, 0), (0, 0)]
        points, shift = load("sans_outlines").fitted(outline + metrics, 84, True)
        self.assertAlmostEqual(shift, 16 * .381966, places=4)
        moved = [round(x + shift, 3) for x, _ in points]
        self.assertEqual(moved[1:7], [40, 20, 20, 40, 40, 40])
        self.assertAlmostEqual(moved[0], 90 - 16 * .618034, places=3)
        plain, shift = load("sans_outlines").fitted(outline + metrics, 84, False)
        self.assertEqual([round(x + shift, 3) for x, _ in plain], [x for x, _ in outline])


if __name__ == "__main__":
    unittest.main()
