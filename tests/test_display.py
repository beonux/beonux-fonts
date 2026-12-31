"""The code that draws and measures Beonux Display, on a few letters."""
import unittest
from itertools import combinations

from fontTools.ttLib import TTFont
from programs import ENDINGS, FONTS, LETTERS, display_tree, load

display_facts, outlines = load("display_facts"), load("display_outlines")


def leaning(points, slant):
    """The same points in a slanted letter."""
    return tuple((x + slant * y, y) for x, y in points)


class TestBuild(unittest.TestCase):
    """The build script, run from its first line."""

    @classmethod
    def setUpClass(cls):
        """Build the upright and the italic once."""
        cls.fonts = display_tree() / "fonts"

    def test_the_letters_are_those_of_the_release(self):
        """The same outlines, weights and widths as in the font that Lean checked."""
        for ending in ENDINGS:
            with (TTFont(self.fonts / f"beonux-display/beonux-display{ending}.ttf") as ours,
                  TTFont(FONTS / f"beonux-display/beonux-display{ending}.ttf") as release):
                for char in LETTERS + "éẍẌ×∞°•■%Хх":
                    name = release.getBestCmap()[ord(char)]
                    self.assertEqual(ours.getBestCmap()[ord(char)], name)
                    self.assertEqual(ours["glyf"][name], release["glyf"][name], (ending, name))
                    self.assertEqual(ours["hmtx"][name], release["hmtx"][name], (ending, name))
                    self.assertEqual(ours["gvar"].variations[name], release["gvar"].variations[name], (ending, name))

    def test_display_credits_inter_and_a_website_gets_the_same_letters(self):
        """The credit to Inter stays, its name does not, and a website gets the same letters."""
        for ending in ENDINGS:
            with (TTFont(self.fonts / f"beonux-display/beonux-display{ending}.ttf") as font,
                  TTFont(self.fonts / f"web/beonux-display{ending}.woff2") as web):
                names = font["name"]
                self.assertEqual(names.getDebugName(6), "BeonuxDisplay-" + ("Italic" if ending else "Regular"))
                self.assertIn("Inter Project Authors", names.getDebugName(0))
                self.assertEqual([len(font["fvar"].instances), len(font["STAT"].table.DesignAxisRecord.Axis)], [9, 2])
                self.assertEqual(web.flavor, "woff2")
                self.assertEqual(web["glyf"]["a"], font["glyf"]["a"])

    def test_labels_that_name_inter_are_changed(self):
        """A label of the source that carries its name gets ours, and the rest is kept."""
        with TTFont(self.fonts / "beonux-sans/beonux-sans.ttf") as font:
            for number, text in ((400, "InterVariable-Thin"), (401, "Inter Alternates"), (402, "Open digits")):
                font["name"].setName(text, number, 3, 1, 0x409)
            load("build-display-font").set_names(font, italic=False)
            self.assertEqual([font["name"].getDebugName(n) for n in (400, 401, 402)],
                             ["BeonuxDisplay-Thin", "Beonux Alternates", "Open digits"])


class TestFacts(unittest.TestCase):
    """What the proof measures."""

    def test_a_whole_x_is_refused(self):
        """An x of normal text has no arms to measure."""
        with TTFont(FONTS / "beonux-sans/beonux-sans.ttf") as font, self.assertRaisesRegex(ValueError, "four arms"):
            list(display_facts.openings(font))

    def test_a_corner_in_another_place_is_refused(self):
        """A curve is only compared with the curve that it replaced."""
        old = [((0, 0), (100, 0), (100, 100))]
        ring = [((50, 0), (150, 0), (150, 100)), ((150, 100), (50, 100), (50, 0))]
        with self.assertRaisesRegex(ValueError, "moved"):
            display_facts.corner_facts(old, ring, 0)

    def test_a_corner_is_measured_on_its_own_sides(self):
        """A quadratic curve leaves a sixth of its square. The two handles are the ones that leave as much."""
        curve = ((0, 0), (300, 0), (300, 300))
        ring = [((300, 300), (0, 300)), ((0, 300), (0, 0)), curve]
        wide, high, both, product, area = display_facts.corner_facts([curve], ring, 0)
        self.assertEqual((wide, high, area), (300, 300, 15000))
        self.assertAlmostEqual(both + product, 1e6 * (20 / 6 - 1) / 3, delta=2)
        self.assertAlmostEqual(both, 2e6 / 3, delta=3e4)  # a third on each side, as near as the search can tell


def whole_x(wide, high, span):
    """An x of straight strokes: how wide each foot is, how high it stands, and how far its feet reach."""
    corners = [(0, 0), (wide, 0), (span / 2, high * .3), (span - wide, 0), (span, 0), (span * .6, high / 2),
               (span, high), (span - wide, high), (span / 2, high * .7), (wide, high), (0, high), (span * .4, high / 2)]
    return [[(corners[i - 1], corners[i]) for i in range(12)]]


class TestCrossing(unittest.TestCase):
    """The four arms of an x."""

    def test_the_opening_is_golden(self):
        """It is the stroke divided by the third power of phi, for an upright x and for a slanted one."""
        for slant in (0, .2):
            letter = [[leaning(part, slant) for part in whole_x(200, 1000, 900)[0]]]
            arms = [[part[0] for part in arm] for arm in outlines.crossing(letter, slant, 3)]
            self.assertEqual(list(map(len, arms)), [4] * 4)
            upright = [leaning(arm, -slant) for arm in arms]
            opening = min(outlines.gap(a, b) for a, b in combinations(upright, 2))
            foot = sorted(x for x, y in upright[0] if abs(y) < 1e-6)
            self.assertAlmostEqual(opening, (foot[1] - foot[0]) / outlines.PHI ** 3, delta=.01)

    def test_an_x_without_room_for_arms_is_refused(self):
        """A low x with heavy strokes would lose its feet to the opening."""
        with self.assertRaisesRegex(ValueError, "lost its foot"):
            outlines.crossing(whole_x(400, 200, 900), 0, 3)


if __name__ == "__main__":
    unittest.main()
